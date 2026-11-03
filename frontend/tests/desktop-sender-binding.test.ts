// @vitest-environment node
import { afterEach, describe, expect, it, vi } from "vitest";
import { bindStartupContext, decodeStartupContext, encodeStartupAck, StartupProtocolError } from "../../desktop/main/control-request-boundary";
import { parseStartupLocators, requireConfiguredPolicy, runClosedStartup, type NativeAddon, type NativeBDelivery } from "../../desktop/main/index";
import { installControlRequestBridge } from "../../desktop/preload/control-request-bridge";

const identity = { pid: 41, creation_id: "win32-filetime:0123456789abcdef" };
const context = {
  v: 1, type: "STARTUP_CONTEXT", profile: "closed-startup/1", context_id: "a".repeat(32), recipient: "M",
  root_id: "abcdef01-2345-1abc-8def-0123456789ab", launch_id: "fedcba98-7654-4fed-9cba-9876543210ab",
  epoch_u63: "9223372036854775807", release_digest: "1".repeat(64), component_digest: "2".repeat(64),
  process_identity: identity, registration_digest: "3".repeat(64), root_set_digest: "4".repeat(64),
  active_slot_digest: "5".repeat(64), ipc_version: 1, pending_schema: 1,
  service_state: "NOT_STARTED", renderer_state: "UNAVAILABLE",
};
const args = ["--b-pipe", "\\\\.\\pipe\\qa-desktop-" + "a".repeat(32) + "-M", "--b-handle", "18446744073709551615"];
function frame(text = JSON.stringify(context)) {
  const body = new TextEncoder().encode(text); const raw = new Uint8Array(body.length + 4);
  new DataView(raw.buffer).setUint32(0, body.length, true); raw.set(body, 4); return raw;
}
function deferred<T>() {
  let resolve!: (value: T) => void; let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}
async function flush() { for (let i = 0; i < 40; i += 1) await Promise.resolve(); }
const pendingFixtures: Array<() => void> = [];
afterEach(async () => {
  for (const finish of pendingFixtures.splice(0)) finish();
  await flush(); vi.useRealTimers();
});
function fixture(raw = frame()) {
  let active = true; let loss: () => void = () => {};
  const order: string[] = [];
  const drain = deferred<"DRAINED" | "UNKNOWN">();
  const exit = vi.fn((code: number) => { order.push(`exit-request:${code}`); });
  const delivery: NativeBDelivery = {
    getStaticExpectation: vi.fn<NativeBDelivery["getStaticExpectation"]>(() => ({ profile: "closed-startup/1", recipient: "M", bImageSha256: "b".repeat(64), allowedMainRelativePath: "dist/main/index.cjs" })),
    getObservedFacts: vi.fn(() => ({ server: { pid: 42, creation_id: "win32-filetime:1111111111111111", image_sha256: "b".repeat(64) }, self: identity })),
    readContextFrame: vi.fn(async () => { order.push("read"); return raw; }),
    writeAckFrame: vi.fn(async () => { order.push("ack"); }),
    onLoss: vi.fn((callback: (reason: string) => void) => { loss = () => callback("B_REVOKED"); return () => {}; }),
    isActive: () => active,
    revoke: vi.fn(() => { active = false; order.push("inactive"); }),
    closeAndDrain: vi.fn(() => { order.push("drain"); return drain.promise; }),
  };
  const addon: NativeAddon = { openBStartupDelivery: vi.fn(async () => { order.push("native-open"); return delivery; }) };
  const lose = () => { active = false; order.push("B-loss"); loss(); };
  pendingFixtures.push(() => { lose(); drain.resolve("DRAINED"); });
  return { addon, delivery, exit, order, drain, lose };
}

describe("closed-startup production M entry and native binding", () => {
  it("registers via the actual entry body, retains the lease after ACK and exits only after revoke/drain", async () => {
    const f = fixture(); let completed = false;
    const result = runClosedStartup(f.addon, { exit: f.exit }, args).then(value => { completed = true; return value; });
    await flush();
    expect(f.addon.openBStartupDelivery).toHaveBeenCalledWith({ pipeName: args[1], inheritedBHandle: args[3], deadlineMs: 5000 });
    expect(f.delivery.writeAckFrame).toHaveBeenCalledTimes(1);
    expect(completed).toBe(false); expect(f.exit).not.toHaveBeenCalled();
    expect(f.delivery.closeAndDrain).not.toHaveBeenCalled();
    const ack = vi.mocked(f.delivery.writeAckFrame).mock.calls[0][0];
    expect(ack.length).toBeLessThanOrEqual(1024);
    expect(new DataView(ack.buffer, ack.byteOffset, ack.byteLength).getUint32(0, true)).toBe(ack.length - 4);
    expect(JSON.parse(new TextDecoder().decode(ack.subarray(4)))).toEqual({
      v: 1, type: "STARTUP_ACK", profile: "closed-startup/1", context_id: context.context_id,
      recipient: "M", root_id: context.root_id, launch_id: context.launch_id, epoch_u63: context.epoch_u63,
    });
    f.lose(); await flush();
    expect(f.delivery.isActive()).toBe(false);
    expect(f.delivery.closeAndDrain).toHaveBeenCalledWith(10000);
    expect(f.exit).not.toHaveBeenCalled();
    f.drain.resolve("DRAINED");
    expect(await result).toBe("CLOSED_STARTUP_EXIT_REQUESTED");
    expect(f.order).toEqual(["native-open", "read", "ack", "B-loss", "inactive", "drain", "exit-request:0"]);
    // B retains file/self/root protection and alone observes actual process exit.
  });

  it("rejects direct M before context when the native peer factory denies", async () => {
    const open = vi.fn<NativeAddon["openBStartupDelivery"]>().mockRejectedValue(new StartupProtocolError()); const exit = vi.fn();
    expect(await runClosedStartup({ openBStartupDelivery: open }, { exit }, args)).toBe("REJECTED_EXIT_REQUESTED");
    expect(open).toHaveBeenCalledTimes(1); expect(exit).toHaveBeenCalledWith(1);
  });

  it.each(["peer", "self", "profile", "path"])("denies %s mismatch without ACK and drains before exit", async mismatch => {
    const f = fixture();
    if (mismatch === "peer") vi.mocked(f.delivery.getObservedFacts).mockReturnValue({ server: { pid: 42, creation_id: "win32-filetime:1111111111111111", image_sha256: "c".repeat(64) }, self: identity });
    if (mismatch === "self") vi.mocked(f.delivery.getObservedFacts).mockReturnValue({ server: { pid: 42, creation_id: "win32-filetime:1111111111111111", image_sha256: "b".repeat(64) }, self: { ...identity, pid: 99 } });
    if (mismatch === "profile") vi.mocked(f.delivery.getStaticExpectation).mockReturnValue({ profile: "other", recipient: "M", bImageSha256: "b".repeat(64), allowedMainRelativePath: "dist/main/index.cjs" } as never);
    if (mismatch === "path") vi.mocked(f.delivery.getStaticExpectation).mockReturnValue({ profile: "closed-startup/1", recipient: "M", bImageSha256: "b".repeat(64), allowedMainRelativePath: "other.cjs" } as never);
    const result = runClosedStartup(f.addon, { exit: f.exit }, args); await flush();
    expect(f.delivery.writeAckFrame).not.toHaveBeenCalled(); expect(f.exit).not.toHaveBeenCalled();
    f.drain.resolve("DRAINED"); expect(await result).toBe("REJECTED_EXIT_REQUESTED");
    expect(f.exit).toHaveBeenCalledWith(1);
  });

  it.each(["read", "ack"])("blocks late %s completion after native loss", async stage => {
    const f = fixture(); const lateRead = deferred<Uint8Array>(); const lateAck = deferred<void>();
    if (stage === "read") vi.mocked(f.delivery.readContextFrame).mockReturnValue(lateRead.promise);
    else vi.mocked(f.delivery.writeAckFrame).mockReturnValue(lateAck.promise);
    const result = runClosedStartup(f.addon, { exit: f.exit }, args); await flush();
    f.lose(); await flush();
    lateRead.resolve(frame()); lateAck.resolve(); await flush();
    expect(f.exit).not.toHaveBeenCalled();
    expect(f.delivery.writeAckFrame).toHaveBeenCalledTimes(stage === "read" ? 0 : 1);
    f.drain.resolve("DRAINED"); expect(await result).toBe("REJECTED_EXIT_REQUESTED");
  });

  it("keeps UNKNOWN without exit/relaunch when native drain is unconfirmed", async () => {
    const f = fixture(); const result = runClosedStartup(f.addon, { exit: f.exit }, args); await flush();
    f.lose(); f.drain.resolve("UNKNOWN"); expect(await result).toBe("UNKNOWN");
    expect(f.exit).not.toHaveBeenCalled(); expect(f.addon.openBStartupDelivery).toHaveBeenCalledTimes(1);
  });

  it("does not extend the M-local5s cap after a slow native open", async () => {
    const f = fixture(); const now = vi.fn().mockReturnValueOnce(0).mockReturnValue(5001);
    const result = runClosedStartup(f.addon, { exit: f.exit }, args, now); await flush();
    expect(f.delivery.readContextFrame).not.toHaveBeenCalled(); f.drain.resolve("DRAINED");
    expect(await result).toBe("REJECTED_EXIT_REQUESTED");
  });

  it("turns handshake/cleanup timeout into inactive UNKNOWN, never early exit", async () => {
    vi.useFakeTimers();
    const f = fixture(); vi.mocked(f.delivery.readContextFrame).mockReturnValue(new Promise(() => {}));
    try {
      const result = runClosedStartup(f.addon, { exit: f.exit }, args, () => 0); await flush();
      await vi.advanceTimersByTimeAsync(5000); expect(f.delivery.isActive()).toBe(false);
      expect(f.exit).not.toHaveBeenCalled();
      await vi.advanceTimersByTimeAsync(10000); expect(await result).toBe("UNKNOWN");
      expect(f.exit).not.toHaveBeenCalled();
    } finally { vi.useRealTimers(); }
  });

  it("matches native self facts and freezes/revokes a non-dispatchable binding", () => {
    const decoded = decodeStartupContext(frame()); const binding = bindStartupContext(decoded, { process_identity: identity });
    expect(Object.isFrozen(decoded)).toBe(true); expect(Object.isFrozen(decoded.process_identity)).toBe(true);
    expect(binding.active).toBe(true); expect(binding.dispatchAllowed).toBe(false);
    expect(decoded.epoch_u63).toBe("9223372036854775807");
    binding.revoke(); expect(binding.active).toBe(false);
    expect(() => bindStartupContext(decoded, { process_identity: { ...identity, creation_id: "win32-filetime:1111111111111111" } })).toThrow(StartupProtocolError);
  });

  it.each([0, 1, 3, 65537])("rejects invalid frame length %s", length => {
    expect(() => decodeStartupContext(new Uint8Array(length))).toThrow(StartupProtocolError);
  });
  it("checks prefix/body caps, exact one-frame framing and a subarray view", () => {
    const text = JSON.stringify(context); const full = frame(text + " ".repeat(65532 - new TextEncoder().encode(text).length));
    expect(full.length).toBe(65536); expect(decodeStartupContext(full).epoch_u63).toBe(context.epoch_u63);
    const wrapped = new Uint8Array(full.length + 2).fill(255); wrapped.set(full, 1);
    expect(decodeStartupContext(wrapped.subarray(1, -1))).toEqual(context);
    for (const raw of [full.slice(0, -1), new Uint8Array([...frame(), ...frame()]), frame("{}{}")]) {
      expect(() => decodeStartupContext(raw)).toThrow(StartupProtocolError);
    }
    expect(encodeStartupAck(decodeStartupContext(frame())).length).toBeLessThanOrEqual(1024);
  });
  it.each(["0", "01", "+1", "1e1", " 1", "1\n", "9223372036854775808", 1, null])("rejects noncanonical/out-of-range u63: %j", epoch_u63 => {
    expect(() => decodeStartupContext(frame(JSON.stringify({ ...context, epoch_u63 })))).toThrow(StartupProtocolError);
  });
  it.each(["origin", "api_trust_pin_sha256", "broker_capability", "recipient_material", "renderer_asset_digest", "extra"])("rejects prohibited field %s", key => {
    expect(() => decodeStartupContext(frame(JSON.stringify({ ...context, [key]: null })))).toThrow(StartupProtocolError);
  });
  it.each(["v", "context_id", "component_digest", "process_identity", "service_state"])("rejects missing field %s", key => {
    const value: Record<string, unknown> = { ...context }; delete value[key];
    expect(() => decodeStartupContext(frame(JSON.stringify(value)))).toThrow(StartupProtocolError);
  });
  it.each([
    { recipient: "A" }, { service_state: "READY" }, { renderer_state: "READY" }, { v: "1" },
    { context_id: "A".repeat(32) }, { root_id: context.root_id.toUpperCase() }, { component_digest: "f".repeat(63) },
    { process_identity: { ...identity, pid: 0 } }, { process_identity: { ...identity, extra: true } },
  ])("rejects invalid closed-profile fields: %j", patch => {
    expect(() => decodeStartupContext(frame(JSON.stringify({ ...context, ...patch })))).toThrow(StartupProtocolError);
  });
  it("rejects duplicate decoded fields, malformed UTF8, BOM, deep or trailing input", () => {
    const json = JSON.stringify(context);
    const duplicate = json.replace('"v":1', '"v":1,"\\u0076":1');
    const nestedDuplicate = json.replace('"pid":41', '"pid":41,"\\u0070id":41');
    const invalidUtf8 = frame(); invalidUtf8[10] = 255;
    for (const raw of [frame(duplicate), frame(nestedDuplicate), frame("\ufeff" + json), frame(json + "null"), frame("[".repeat(13) + "0" + "]".repeat(13)), invalidUtf8]) {
      expect(() => decodeStartupContext(raw)).toThrow(StartupProtocolError);
    }
  });
  it.each(["0", "01", "1\n", "18446744073709551616", "-1"])("rejects noncanonical inherited handle %j", handle => {
    expect(() => parseStartupLocators([args[0], args[1], args[2], handle])).toThrow(StartupProtocolError);
  });
  it("has no CLI anchor/transport override or renderer bridge in the closed profile", () => {
    expect(() => parseStartupLocators([...args, "--trust-any"])).toThrow(StartupProtocolError);
    expect(() => parseStartupLocators([args[0], args[1] + ".evil", args[2], "1"])).toThrow(StartupProtocolError);
    expect(() => requireConfiguredPolicy({ schema_version: 1, profile: "closed-startup/1", status: "UNCONFIGURED_NOT_FOR_DISTRIBUTION", production_build_and_launch_authorized: false })).toThrow(StartupProtocolError);
    expect(() => installControlRequestBridge()).toThrow(/forbids renderer/);
  });
});
