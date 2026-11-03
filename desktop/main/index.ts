import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { bindStartupContext, decodeStartupContext, encodeStartupAck, StartupProtocolError, type ProcessIdentity } from "./control-request-boundary";

export interface NativeBDelivery {
  getStaticExpectation(): { profile: "closed-startup/1"; recipient: "M"; bImageSha256: string; allowedMainRelativePath: "dist/main/index.cjs" };
  getObservedFacts(): { server: ProcessIdentity & { image_sha256: string }; self: ProcessIdentity };
  readContextFrame(): Promise<Uint8Array>;
  writeAckFrame(frame: Uint8Array): Promise<void>;
  onLoss(callback: (reason: string) => void): () => void;
  isActive(): boolean;
  revoke(reason: string): void;
  closeAndDrain(deadlineMs: number): Promise<"DRAINED" | "UNKNOWN">;
}
export interface NativeAddon {
  openBStartupDelivery(options: { pipeName: string; inheritedBHandle: string; deadlineMs: number }): Promise<NativeBDelivery>;
}
export interface MainRuntime { exit(code: number): void }
export type StartupResult = "CLOSED_STARTUP_EXIT_REQUESTED" | "REJECTED_EXIT_REQUESTED" | "UNKNOWN";
// UNKNOWN must not allow GC to release a native reference while IO remains live.
const retained = new Set<NativeBDelivery>();

export function parseStartupLocators(args: readonly string[]) {
  if (args.length !== 4 || args[0] !== "--b-pipe" || args[2] !== "--b-handle") throw new StartupProtocolError();
  const pipeName = args[1]; const inheritedBHandle = args[3];
  const prefix = "\\\\.\\pipe\\qa-desktop-";
  if (typeof pipeName !== "string" || !pipeName.startsWith(prefix) ||
    !/^[0-9a-f]{32}-M$/.test(pipeName.slice(prefix.length)) || pipeName.length !== prefix.length + 34 ||
    typeof inheritedBHandle !== "string" || !/^[1-9][0-9]{0,19}$/.test(inheritedBHandle) ||
    BigInt(inheritedBHandle).toString() !== inheritedBHandle ||
    BigInt(inheritedBHandle) > BigInt("18446744073709551615")) throw new StartupProtocolError();
  return Object.freeze({ pipeName, inheritedBHandle });
}

// Production-used entry body. Injection is a module test seam, never CLI/env/renderer input.
export async function runClosedStartup(addon: NativeAddon, runtime: MainRuntime, args: readonly string[], now = () => performance.now()): Promise<StartupResult> {
  let delivery: NativeBDelivery | undefined;
  let binding: ReturnType<typeof bindStartupContext> | undefined;
  let lost = false; let acknowledged = false; let revocationFailed = false;
  let settleLoss!: () => void;
  const loss = new Promise<void>(resolveLoss => { settleLoss = resolveLoss; });
  let timer: ReturnType<typeof setTimeout> | undefined;
  const started = now();
  const revoke = () => {
    if (lost) return;
    lost = true;
    try { delivery?.revoke("M_STARTUP_REVOKED"); }
    catch { revocationFailed = true; }
    finally { binding?.revoke(); settleLoss(); }
  };
  try {
    const locators = parseStartupLocators(args);
    // B owns the shared first-resume5s deadline; this M-local cap never extends it.
    delivery = await addon.openBStartupDelivery({ ...locators, deadlineMs: 5000 });
    retained.add(delivery);
    delivery.onLoss(revoke);
    const remaining = 5000 - (now() - started);
    if (remaining <= 0 || !delivery.isActive()) throw new StartupProtocolError();
    timer = setTimeout(revoke, remaining);
    const fixed = delivery.getStaticExpectation(); const observed = delivery.getObservedFacts();
    if (fixed.profile !== "closed-startup/1" || fixed.recipient !== "M" || fixed.allowedMainRelativePath !== "dist/main/index.cjs" ||
      typeof fixed.bImageSha256 !== "string" || fixed.bImageSha256.length !== 64 || !/^[0-9a-f]{64}$/.test(fixed.bImageSha256) ||
      observed.server.image_sha256 !== fixed.bImageSha256 || !Number.isInteger(observed.server.pid) || observed.server.pid < 1 ||
      observed.server.pid > 0xffffffff || typeof observed.server.creation_id !== "string" || observed.server.creation_id.length !== 31 ||
      !/^win32-filetime:[0-9a-f]{16}$/.test(observed.server.creation_id)) throw new StartupProtocolError();
    const channel = delivery;
    const stage = <T>(work: () => Promise<T>) => Promise.race([
      Promise.resolve().then(() => { if (lost || !channel.isActive()) throw new StartupProtocolError(); return work(); }),
      loss.then(() => { throw new StartupProtocolError(); }),
    ]);
    const frame = await stage(() => channel.readContextFrame());
    if (lost || !delivery.isActive()) throw new StartupProtocolError();
    const context = decodeStartupContext(frame);
    binding = bindStartupContext(context, { process_identity: observed.self });
    if (lost || !delivery.isActive()) throw new StartupProtocolError();
    await stage(() => channel.writeAckFrame(encodeStartupAck(context)));
    if (lost || !delivery.isActive()) throw new StartupProtocolError();
    acknowledged = true;
    clearTimeout(timer); timer = undefined;
    // ACK registers CLOSED only. Do not quit, close the pipe or release protection here.
    await loss;
  } catch {
    // No raw context/locator/error serialization or automatic reconnect.
  } finally {
    if (timer !== undefined) clearTimeout(timer);
  }
  try { revoke(); } catch { return "UNKNOWN"; }
  if (delivery) {
    let drainTimer: ReturnType<typeof setTimeout> | undefined;
    try {
      const timeout = new Promise<"UNKNOWN">(resolveTimeout => { drainTimer = setTimeout(() => resolveTimeout("UNKNOWN"), 10000); });
      const status = await Promise.race([delivery.closeAndDrain(10000), timeout]);
      if (status !== "DRAINED") return "UNKNOWN";
    } catch { return "UNKNOWN"; }
    finally { if (drainTimer !== undefined) clearTimeout(drainTimer); }
  }
  if (revocationFailed) return "UNKNOWN";
  runtime.exit(acknowledged ? 0 : 1); // Exit request only; B observes the actual process handle.
  return acknowledged ? "CLOSED_STARTUP_EXIT_REQUESTED" : "REJECTED_EXIT_REQUESTED";
}

export function requireConfiguredPolicy(value: unknown): void {
  if (!value || typeof value !== "object") throw new StartupProtocolError();
  const policy = value as Record<string, unknown>;
  if (policy.schema_version !== 1 || policy.profile !== "closed-startup/1" ||
    policy.production_build_and_launch_authorized !== true ||
    !policy.tuf_root_anchor || !policy.publisher_constraints || !policy.custodian || !policy.root_location_policy) throw new StartupProtocolError();
  // This public policy gate is NOT installed V or peer authentication. Native pins still apply.
}

async function productionMain(): Promise<void> {
  const load = createRequire(__filename);
  const app = (load("electron") as { app: MainRuntime }).app;
  try {
    const root = resolve(__dirname, "../..");
    requireConfiguredPolicy(JSON.parse(readFileSync(resolve(root, "bootstrap/trust-policy.json"), "utf8")));
    const pkg = JSON.parse(readFileSync(resolve(root, "package.json"), "utf8")) as { qaRuntime: { electron: string } };
    if (process.platform !== "win32" || (process as NodeJS.Process & { type?: string }).type !== "browser" ||
      process.versions.electron !== pkg.qaRuntime.electron || process.execArgv.length !== 0 ||
      process.env.NODE_OPTIONS || process.env.ELECTRON_RUN_AS_NODE || resolve(__filename) !== resolve(root, "dist/main/index.cjs")) throw new StartupProtocolError();
    const native: unknown = load(resolve(root, "dist/native/qa_b_startup_peer.node"));
    if (!native || typeof native !== "object" || Object.keys(native).length !== 1 ||
      typeof (native as NativeAddon).openBStartupDelivery !== "function") throw new StartupProtocolError();
    await runClosedStartup(native as NativeAddon, app, process.argv.slice(2));
  } catch { app.exit(1); }
}

// Source tests import runClosedStartup without Electron or addon load. A real M entry calls it.
if (process.versions.electron && (process as NodeJS.Process & { type?: string }).type === "browser") {
  void productionMain();
} else if (typeof require !== "undefined" && require.main === module) {
  throw new StartupProtocolError();
}
