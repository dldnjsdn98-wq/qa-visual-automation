// Local all-in-one runtime supervisor for the Electron main process.
// Starts the Python all-in-one backend (DB + migrations + API/worker) and the Next.js standalone
// web server as loopback-only child processes (shell: false), tracks their lifecycle and stops the
// whole process tree on quit. All side effects (spawn, fetch, port probing, file reads, tree kill,
// clock) are injectable so the lifecycle can be unit-tested deterministically.
import { spawn as nodeSpawn, type SpawnOptions, type StdioOptions } from "node:child_process";
import { closeSync, existsSync, mkdirSync, openSync, readFileSync } from "node:fs";
import { createServer } from "node:net";
import { homedir } from "node:os";
import { dirname, isAbsolute, join, resolve } from "node:path";

export type RuntimePhase =
  | "idle"
  | "starting-db"
  | "starting-backend"
  | "starting-web"
  | "ready"
  | "restarting"
  | "stopping"
  | "error";

export type RuntimeDbMode = "auto" | "embedded" | "external";

export interface ManagedRuntimeStatus {
  readonly managed: boolean;
  readonly phase: RuntimePhase;
  readonly frontendUrl: string;
  readonly apiBaseUrl: string;
  readonly backendReady: boolean;
  readonly dbMode: RuntimeDbMode;
  readonly lastError: string | null;
  readonly logsDir: string | null;
  readonly updatedAt: string;
}

export interface RuntimePathsConfig {
  readonly packaged: boolean;
  /** Development checkout root (null when packaged). */
  readonly repoRoot: string | null;
  /** Packaged `process.resourcesPath` root (null in a dev checkout). */
  readonly resourcesRoot: string | null;
  /** Working directory that contains the `backend` Python package. */
  readonly backendCwd: string;
  readonly appDataDir: string;
  readonly pythonExecutable: string;
  readonly frontendStandaloneServer: string;
  readonly logsDir: string;
  readonly statusFile: string;
}

export type RuntimeEnv = Readonly<Record<string, string | undefined>>;

export const RUNTIME_LOOPBACK_HOST = "127.0.0.1";
export const DEFAULT_RUNTIME_API_PORT = 8001;
export const DEFAULT_RUNTIME_WEB_PORT = 3001;
export const DEFAULT_RUNTIME_DB_PORT = 5433;
export const APP_DATA_DIR_NAME = "QAVisualAutomation";
export const APP_DATA_DIR_NAME_LINUX = "qa-visual-automation";
const MAX_ERROR_CHARS = 2000;
const STATUS_FILE_CLOCK_SKEW_MS = 5000;

const LOOPBACK_HOSTS = new Set(["127.0.0.1", "localhost", "::1", "[::1]"]);

export function isRuntimeLoopbackHost(host: string): boolean {
  return LOOPBACK_HOSTS.has(host.toLowerCase());
}

export function parseDbMode(raw: string | undefined, fallback: RuntimeDbMode = "auto"): RuntimeDbMode {
  const value = (raw ?? "").trim().toLowerCase();
  return value === "auto" || value === "embedded" || value === "external" ? value : fallback;
}

function parsePort(raw: string | undefined, fallback: number): number {
  const value = Number((raw ?? "").trim());
  return Number.isInteger(value) && value > 0 && value < 65536 ? value : fallback;
}

function nonEmptyAbsolute(raw: string | undefined): string | null {
  const value = (raw ?? "").trim();
  return value && !value.includes("\0") && isAbsolute(value) ? value : null;
}

export function defaultAppDataDir(env: RuntimeEnv, platform: NodeJS.Platform, home: string = homedir()): string {
  const configured = nonEmptyAbsolute(env.QA_APP_DATA_DIR);
  if (configured) return configured;
  if (platform === "win32") {
    return join(nonEmptyAbsolute(env.LOCALAPPDATA) ?? join(home, "AppData", "Local"), APP_DATA_DIR_NAME);
  }
  if (platform === "darwin") {
    return join(home, "Library", "Application Support", APP_DATA_DIR_NAME);
  }
  return join(nonEmptyAbsolute(env.XDG_DATA_HOME) ?? join(home, ".local", "share"), APP_DATA_DIR_NAME_LINUX);
}

function detectRepoRoot(): string {
  // Compiled: desktop/dist/main/runtime-supervisor.cjs; source: desktop/main/runtime-supervisor.ts.
  const candidates = [resolve(__dirname, "../../.."), resolve(__dirname, "../..")];
  return candidates.find(candidate => existsSync(join(candidate, "backend", "desktop"))) ?? candidates[0];
}

export interface ResolveRuntimePathsOptions {
  readonly env?: RuntimeEnv;
  readonly platform?: NodeJS.Platform;
  readonly packaged?: boolean;
  readonly repoRoot?: string;
  readonly resourcesPath?: string;
  readonly homeDir?: string;
}

export function resolveRuntimePaths(options: ResolveRuntimePathsOptions = {}): RuntimePathsConfig {
  const env = options.env ?? process.env;
  const platform = options.platform ?? process.platform;
  const packaged = options.packaged === true;
  const appDataDir = defaultAppDataDir(env, platform, options.homeDir);
  const isWindows = platform === "win32";

  let repoRoot: string | null = null;
  let resourcesRoot: string | null = null;
  let backendCwd: string;
  let defaultPython: string;
  let frontendStandaloneServer: string;
  if (packaged) {
    const processResources = (process as NodeJS.Process & { resourcesPath?: string }).resourcesPath;
    resourcesRoot = options.resourcesPath ?? processResources ?? resolve(__dirname, "../..");
    const packagedBackendDir = join(resourcesRoot, "backend");
    const hasLegacyLayout =
      !existsSync(join(packagedBackendDir, "alembic.ini")) &&
      existsSync(join(resourcesRoot, "alembic.ini"));
    backendCwd = hasLegacyLayout ? resourcesRoot : packagedBackendDir;
    defaultPython = isWindows
      ? join(resourcesRoot, "runtime", "python", "python.exe")
      : join(resourcesRoot, "runtime", "python", "bin", "python3");
    frontendStandaloneServer = join(resourcesRoot, "frontend", "server.js");
  } else {
    repoRoot = options.repoRoot ?? detectRepoRoot();
    backendCwd = repoRoot;
    defaultPython = isWindows
      ? join(repoRoot, ".venv", "Scripts", "python.exe")
      : join(repoRoot, ".venv", "bin", "python");
    frontendStandaloneServer = join(repoRoot, "frontend", ".next", "standalone", "server.js");
  }

  return Object.freeze({
    packaged,
    repoRoot,
    resourcesRoot,
    backendCwd,
    appDataDir,
    pythonExecutable: nonEmptyAbsolute(env.QA_PYTHON_EXECUTABLE) ?? defaultPython,
    frontendStandaloneServer,
    logsDir: join(appDataDir, "logs"),
    statusFile: join(appDataDir, "runtime-status.json"),
  });
}

function listenOnce(port: number, host: string): Promise<number> {
  return new Promise((resolvePort, reject) => {
    const server = createServer();
    server.unref();
    server.once("error", reject);
    server.listen({ port, host, exclusive: true }, () => {
      const address = server.address();
      const bound = typeof address === "object" && address ? address.port : port;
      server.close(() => resolvePort(bound));
    });
  });
}

/** Returns `preferredPort` when it is free on the loopback host, otherwise an OS-assigned free loopback port. */
export async function findAvailablePort(preferredPort: number, host = RUNTIME_LOOPBACK_HOST): Promise<number> {
  if (!isRuntimeLoopbackHost(host)) {
    throw new Error(`findAvailablePort only binds loopback hosts (got ${host})`);
  }
  const bindHost = host === "[::1]" ? "::1" : host;
  if (Number.isInteger(preferredPort) && preferredPort > 0 && preferredPort < 65536) {
    try {
      return await listenOnce(preferredPort, bindHost);
    } catch {
      // Preferred port busy or not permitted: fall back to an ephemeral port.
    }
  }
  return listenOnce(0, bindHost);
}

// ---------------------------------------------------------------------------------------------
// Startup splash / failure HTML (self-contained data: URLs, no external resources, escaped text)
// ---------------------------------------------------------------------------------------------

export function escapeHtml(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

const PHASE_LABELS: Readonly<Record<RuntimePhase, string>> = Object.freeze({
  "idle": "준비 중",
  "starting-db": "데이터베이스 시작 중",
  "starting-backend": "백엔드 시작 중",
  "starting-web": "화면 서버 시작 중",
  "ready": "준비 완료",
  "restarting": "백엔드 재시작 중",
  "stopping": "종료 중",
  "error": "시작 실패",
});

export function describeRuntimePhase(phase: RuntimePhase): string {
  return PHASE_LABELS[phase] ?? String(phase);
}

const HTML_CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src 'none'; script-src 'none'; form-action 'none'; base-uri 'none'";

function htmlDocument(title: string, body: string): string {
  return [
    "<!doctype html>",
    "<html lang=\"ko\"><head><meta charset=\"utf-8\">",
    `<meta http-equiv="Content-Security-Policy" content="${HTML_CSP}">`,
    `<title>${escapeHtml(title)}</title>`,
    "<style>",
    "body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;",
    "font-family:'Segoe UI','Malgun Gothic',system-ui,sans-serif;background:#0f172a;color:#e2e8f0}",
    "main{max-width:720px;padding:32px 40px;border-radius:12px;background:#1e293b;box-shadow:0 10px 30px rgba(0,0,0,.35)}",
    "h1{font-size:20px;margin:0 0 12px}p{margin:8px 0;line-height:1.5}",
    "dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 16px;margin:16px 0 0;font-size:13px}",
    "dt{color:#94a3b8}dd{margin:0;word-break:break-all}",
    "pre{white-space:pre-wrap;word-break:break-word;background:#0b1220;padding:12px;border-radius:8px;font-size:12px;max-height:240px;overflow:auto}",
    ".spinner{width:28px;height:28px;border:3px solid #334155;border-top-color:#38bdf8;border-radius:50%;animation:spin 1s linear infinite;margin-bottom:16px}",
    "@keyframes spin{to{transform:rotate(360deg)}}",
    ".err{color:#fca5a5}",
    "</style></head><body><main>",
    body,
    "</main></body></html>",
  ].join("");
}

function toDataUrl(html: string): string {
  return `data:text/html;charset=utf-8,${encodeURIComponent(html)}`;
}

export function buildSplashHtml(status: ManagedRuntimeStatus): string {
  const body = [
    "<div class=\"spinner\" aria-hidden=\"true\"></div>",
    "<h1>QA Visual Automation</h1>",
    `<p>${escapeHtml(describeRuntimePhase(status.phase))}…</p>`,
    "<p>로컬 데이터베이스·백엔드·화면 서버를 시작하고 있습니다. 잠시만 기다려 주세요.</p>",
    "<dl>",
    `<dt>단계</dt><dd>${escapeHtml(status.phase)}</dd>`,
    `<dt>DB 모드</dt><dd>${escapeHtml(status.dbMode)}</dd>`,
    status.logsDir ? `<dt>로그</dt><dd>${escapeHtml(status.logsDir)}</dd>` : "",
    "</dl>",
  ].join("");
  return toDataUrl(htmlDocument("QA Visual Automation - 시작 중", body));
}

export function buildErrorHtml(status: ManagedRuntimeStatus): string {
  const body = [
    "<h1 class=\"err\">로컬 실행 환경을 시작하지 못했습니다</h1>",
    "<p>백엔드 또는 화면 서버가 준비되지 않았습니다. 아래 오류와 로그를 확인한 뒤 앱을 다시 실행해 주세요.</p>",
    `<pre>${escapeHtml(status.lastError ?? "알 수 없는 오류")}</pre>`,
    "<dl>",
    `<dt>단계</dt><dd>${escapeHtml(status.phase)}</dd>`,
    `<dt>DB 모드</dt><dd>${escapeHtml(status.dbMode)}</dd>`,
    `<dt>백엔드 준비</dt><dd>${status.backendReady ? "예" : "아니오"}</dd>`,
    status.logsDir ? `<dt>로그 폴더</dt><dd>${escapeHtml(status.logsDir)}</dd>` : "",
    `<dt>시각</dt><dd>${escapeHtml(status.updatedAt)}</dd>`,
    "</dl>",
  ].join("");
  return toDataUrl(htmlDocument("QA Visual Automation - 시작 실패", body));
}

// ---------------------------------------------------------------------------------------------
// Supervisor
// ---------------------------------------------------------------------------------------------

export interface ManagedChildProcess {
  readonly pid?: number;
  readonly exitCode: number | null;
  once(event: "exit" | "error", listener: (...args: any[]) => void): unknown;
  kill(signal?: NodeJS.Signals | number): boolean;
}

export type RuntimeSpawnFn = (command: string, args: readonly string[], options: SpawnOptions) => ManagedChildProcess;

/**
 * Kill a process (tree). `force=false` is a graceful request, `force=true` the hard fallback.
 * Resolving `false` means the request could not be delivered (skip the grace wait).
 */
export type RuntimeKillTreeFn = (pid: number, force: boolean) => Promise<boolean | void>;

export interface RuntimePorts {
  readonly apiPort: number;
  readonly webPort: number;
  readonly dbPort: number;
}

export interface DesktopRuntimeSupervisorOptions {
  readonly env?: RuntimeEnv;
  readonly platform?: NodeJS.Platform;
  readonly paths?: RuntimePathsConfig;
  readonly packaged?: boolean;
  readonly resourcesPath?: string;
  readonly dbMode?: RuntimeDbMode;
  readonly preferredPorts?: Partial<RuntimePorts>;
  /** Node executable for the Next.js standalone server (default: process.execPath with ELECTRON_RUN_AS_NODE=1). */
  readonly nodeExecutable?: string;
  readonly spawnFn?: RuntimeSpawnFn;
  readonly fetcher?: typeof fetch;
  readonly findPort?: (preferredPort: number, host?: string) => Promise<number>;
  readonly readStatusFile?: (path: string) => unknown;
  readonly killTree?: RuntimeKillTreeFn;
  readonly now?: () => Date;
  readonly sleep?: (ms: number) => Promise<void>;
  readonly fileExists?: (path: string) => boolean;
  /** Returns a log file descriptor for a child's stdout/stderr, or "ignore". */
  readonly openLog?: (name: "backend" | "web", logsDir: string) => number | "ignore";
  readonly pollIntervalMs?: number;
  readonly requestTimeoutMs?: number;
  readonly backendStartTimeoutMs?: number;
  readonly webStartTimeoutMs?: number;
  readonly stopGraceMs?: number;
  readonly onStatusChange?: (status: ManagedRuntimeStatus) => void;
}

interface ChildRecord {
  readonly name: "backend" | "web";
  readonly child: ManagedChildProcess;
  readonly spawnedAt: number;
  exited: boolean;
  exitCode: number | null;
  exitSignal: string | null;
  spawnError: Error | null;
  expectedExit: boolean;
  readonly exitPromise: Promise<void>;
}

class RuntimeStopRequested extends Error {
  constructor() {
    super("Runtime stop requested");
  }
}

function truncateError(message: string): string {
  return message.length > MAX_ERROR_CHARS ? `${message.slice(0, MAX_ERROR_CHARS)}…` : message;
}

function errorMessage(error: unknown): string {
  return truncateError(error instanceof Error ? error.message : String(error));
}

export function defaultReadStatusFile(path: string): unknown {
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch {
    return null;
  }
}

export function defaultKillTree(platform: NodeJS.Platform = process.platform): RuntimeKillTreeFn {
  return (pid: number, force: boolean) => new Promise<boolean>(resolveKill => {
    if (!Number.isInteger(pid) || pid <= 0) {
      resolveKill(false);
      return;
    }
    if (platform === "win32") {
      const args = ["/PID", String(pid), "/T"];
      if (force) args.push("/F");
      try {
        const killer = nodeSpawn("taskkill", args, { shell: false, windowsHide: true, stdio: "ignore" });
        killer.once("error", () => resolveKill(false));
        killer.once("exit", code => resolveKill(code === 0));
      } catch {
        resolveKill(false);
      }
      return;
    }
    try {
      process.kill(pid, force ? "SIGKILL" : "SIGTERM");
      resolveKill(true);
    } catch {
      resolveKill(false); // Already gone or not permitted.
    }
  });
}

function defaultOpenLog(name: "backend" | "web", logsDir: string): number | "ignore" {
  try {
    mkdirSync(logsDir, { recursive: true });
    return openSync(join(logsDir, `${name}.log`), "a");
  } catch {
    return "ignore";
  }
}

const STATUS_FILE_PHASES: Readonly<Record<string, RuntimePhase>> = Object.freeze({
  starting_db: "starting-db",
  migrating_db: "starting-db",
  starting_backend: "starting-backend",
  ready: "starting-backend",
});

export class DesktopRuntimeSupervisor {
  readonly paths: RuntimePathsConfig;
  readonly dbMode: RuntimeDbMode;
  private readonly env: RuntimeEnv;
  private readonly platform: NodeJS.Platform;
  private readonly spawnFn: RuntimeSpawnFn;
  private readonly fetcher: typeof fetch;
  private readonly findPort: (preferredPort: number, host?: string) => Promise<number>;
  private readonly readStatusFile: (path: string) => unknown;
  private readonly killTree: RuntimeKillTreeFn;
  private readonly now: () => Date;
  private readonly sleep: (ms: number) => Promise<void>;
  private readonly fileExists: (path: string) => boolean;
  private readonly openLog: (name: "backend" | "web", logsDir: string) => number | "ignore";
  private readonly nodeExecutable: string;
  private readonly useElectronAsNode: boolean;
  private readonly preferredPorts: RuntimePorts;
  private readonly pollIntervalMs: number;
  private readonly requestTimeoutMs: number;
  private readonly backendStartTimeoutMs: number;
  private readonly webStartTimeoutMs: number;
  private readonly stopGraceMs: number;
  private readonly onStatusChange?: (status: ManagedRuntimeStatus) => void;

  private ports: RuntimePorts | null = null;
  private portsPromise: Promise<RuntimePorts> | null = null;
  private backend: ChildRecord | null = null;
  private web: ChildRecord | null = null;
  private startPromise: Promise<ManagedRuntimeStatus> | null = null;
  private restartPromise: Promise<ManagedRuntimeStatus> | null = null;
  private stopPromise: Promise<void> | null = null;
  private stopRequested = false;
  private status: ManagedRuntimeStatus;

  constructor(options: DesktopRuntimeSupervisorOptions = {}) {
    this.env = options.env ?? process.env;
    this.platform = options.platform ?? process.platform;
    this.paths = options.paths ?? resolveRuntimePaths({
      env: this.env,
      platform: this.platform,
      packaged: options.packaged,
      resourcesPath: options.resourcesPath,
    });
    this.dbMode = options.dbMode ?? parseDbMode(this.env.QA_DB_MODE);
    this.spawnFn = options.spawnFn ?? ((command, args, spawnOptions) => nodeSpawn(command, [...args], spawnOptions));
    this.fetcher = options.fetcher ?? fetch;
    this.findPort = options.findPort ?? findAvailablePort;
    this.readStatusFile = options.readStatusFile ?? defaultReadStatusFile;
    this.killTree = options.killTree ?? defaultKillTree(this.platform);
    this.now = options.now ?? (() => new Date());
    this.sleep = options.sleep ?? (ms => new Promise(resolveSleep => setTimeout(resolveSleep, ms)));
    this.fileExists = options.fileExists ?? existsSync;
    this.openLog = options.openLog ?? defaultOpenLog;
    this.useElectronAsNode = options.nodeExecutable === undefined;
    this.nodeExecutable = options.nodeExecutable ?? process.execPath;
    this.preferredPorts = Object.freeze({
      apiPort: options.preferredPorts?.apiPort ?? parsePort(this.env.QA_API_PORT, DEFAULT_RUNTIME_API_PORT),
      webPort: options.preferredPorts?.webPort ?? parsePort(this.env.QA_WEB_PORT, DEFAULT_RUNTIME_WEB_PORT),
      dbPort: options.preferredPorts?.dbPort ?? parsePort(this.env.QA_DB_PORT, DEFAULT_RUNTIME_DB_PORT),
    });
    this.pollIntervalMs = options.pollIntervalMs ?? 500;
    this.requestTimeoutMs = options.requestTimeoutMs ?? 2000;
    this.backendStartTimeoutMs = options.backendStartTimeoutMs ?? 180_000;
    this.webStartTimeoutMs = options.webStartTimeoutMs ?? 60_000;
    this.stopGraceMs = options.stopGraceMs ?? 5000;
    this.onStatusChange = options.onStatusChange;
    this.status = this.snapshot({ phase: "idle", backendReady: false, lastError: null });
  }

  getStatus(): ManagedRuntimeStatus {
    return this.status;
  }

  getPorts(): RuntimePorts | null {
    return this.ports;
  }

  /**
   * Picks loopback ports once (cached). Exposed separately so the window can be created with the
   * final API origin before any child process is spawned.
   */
  allocatePorts(): Promise<RuntimePorts> {
    if (this.ports) return Promise.resolve(this.ports);
    if (!this.portsPromise) {
      this.portsPromise = (async () => {
        const apiPort = await this.findPort(this.preferredPorts.apiPort, RUNTIME_LOOPBACK_HOST);
        let webPort = await this.findPort(this.preferredPorts.webPort, RUNTIME_LOOPBACK_HOST);
        if (webPort === apiPort) webPort = await this.findPort(0, RUNTIME_LOOPBACK_HOST);
        // "external"/"auto" must keep the configured DB port so an existing PostgreSQL is detected;
        // only a dedicated embedded instance gets a probed free port.
        let dbPort = this.preferredPorts.dbPort;
        if (this.dbMode === "embedded") {
          dbPort = await this.findPort(this.preferredPorts.dbPort, RUNTIME_LOOPBACK_HOST);
          if (dbPort === apiPort || dbPort === webPort) dbPort = await this.findPort(0, RUNTIME_LOOPBACK_HOST);
        }
        const ports = Object.freeze({ apiPort, webPort, dbPort });
        for (const port of [apiPort, webPort, dbPort]) {
          if (!Number.isInteger(port) || port <= 0 || port >= 65536) {
            throw new Error(`Invalid runtime port allocated: ${port}`);
          }
        }
        this.ports = ports;
        this.setStatus({});
        return ports;
      })();
      this.portsPromise.catch(() => { this.portsPromise = null; });
    }
    return this.portsPromise;
  }

  start(): Promise<ManagedRuntimeStatus> {
    if (this.status.phase === "ready" && this.isAlive(this.backend) && this.isAlive(this.web)) {
      return Promise.resolve(this.status);
    }
    if (!this.startPromise) {
      this.stopRequested = false;
      const run = this.runStart();
      this.startPromise = run;
      run.then(
        () => { if (this.startPromise === run) this.startPromise = null; },
        () => { if (this.startPromise === run) this.startPromise = null; },
      );
    }
    return this.startPromise;
  }

  restartBackend(): Promise<ManagedRuntimeStatus> {
    if (this.restartPromise) return this.restartPromise;
    const run = this.runRestartBackend();
    this.restartPromise = run;
    run.then(
      () => { if (this.restartPromise === run) this.restartPromise = null; },
      () => { if (this.restartPromise === run) this.restartPromise = null; },
    );
    return run;
  }

  stop(): Promise<void> {
    if (this.stopPromise) return this.stopPromise;
    if (!this.backend && !this.web && !this.startPromise && !this.restartPromise) {
      if (this.status.phase !== "idle" && this.status.phase !== "error") {
        this.setStatus({ phase: "idle", backendReady: false });
      }
      return Promise.resolve();
    }
    this.stopRequested = true;
    const run = (async () => {
      this.setStatus({ phase: "stopping", backendReady: false });
      const web = this.web;
      const backend = this.backend;
      await this.stopChild(web);
      await this.stopChild(backend);
      if (this.web === web) this.web = null;
      if (this.backend === backend) this.backend = null;
      // Let an in-flight start/restart observe the stop request and unwind.
      await Promise.allSettled([this.startPromise, this.restartPromise].filter(Boolean));
      // A start that spawned a child after we snapshotted must be cleaned too.
      await this.stopChild(this.web);
      await this.stopChild(this.backend);
      this.web = null;
      this.backend = null;
      this.setStatus({ phase: "idle", backendReady: false });
    })();
    this.stopPromise = run;
    run.finally(() => {
      if (this.stopPromise === run) this.stopPromise = null;
    }).catch(() => undefined);
    return run;
  }

  // -- internals ------------------------------------------------------------------------------

  private snapshot(patch: Partial<Pick<ManagedRuntimeStatus, "phase" | "backendReady" | "lastError">>): ManagedRuntimeStatus {
    const previous = this.status as ManagedRuntimeStatus | undefined;
    const ports = this.ports;
    return Object.freeze({
      managed: true,
      phase: patch.phase ?? previous?.phase ?? "idle",
      frontendUrl: ports ? `http://${RUNTIME_LOOPBACK_HOST}:${ports.webPort}/` : "",
      apiBaseUrl: ports ? `http://${RUNTIME_LOOPBACK_HOST}:${ports.apiPort}` : "",
      backendReady: patch.backendReady ?? previous?.backendReady ?? false,
      dbMode: this.dbMode,
      lastError: patch.lastError !== undefined ? patch.lastError : (previous?.lastError ?? null),
      logsDir: this.paths.logsDir,
      updatedAt: this.now().toISOString(),
    });
  }

  private setStatus(patch: Partial<Pick<ManagedRuntimeStatus, "phase" | "backendReady" | "lastError">>): void {
    this.status = this.snapshot(patch);
    try {
      this.onStatusChange?.(this.status);
    } catch {
      // Observers must never break the lifecycle.
    }
  }

  private isAlive(record: ChildRecord | null): boolean {
    return !!record && !record.exited;
  }

  private checkStop(): void {
    if (this.stopRequested) throw new RuntimeStopRequested();
  }

  private async runStart(): Promise<ManagedRuntimeStatus> {
    try {
      this.setStatus({ phase: "starting-db", backendReady: false, lastError: null });
      this.preflight();
      const ports = await this.allocatePorts();
      this.checkStop();
      if (!this.isAlive(this.backend)) {
        this.backend = this.spawnBackend(ports);
      }
      await this.waitForBackendReady(this.backend!, ports);
      this.setStatus({ phase: "starting-web", backendReady: true });
      this.checkStop();
      if (!this.isAlive(this.web)) {
        this.web = this.spawnWeb(ports);
      }
      await this.waitForWebReady(this.web!, ports);
      this.checkStop();
      this.setStatus({ phase: "ready", backendReady: true, lastError: null });
      return this.status;
    } catch (error) {
      if (error instanceof RuntimeStopRequested || this.stopRequested) {
        throw new Error("Runtime start cancelled by stop()");
      }
      const message = errorMessage(error);
      // Never leave orphaned children behind after a failed start.
      const web = this.web;
      const backend = this.backend;
      await this.stopChild(web);
      await this.stopChild(backend);
      if (this.web === web) this.web = null;
      if (this.backend === backend) this.backend = null;
      this.setStatus({ phase: "error", backendReady: false, lastError: message });
      throw new Error(message);
    }
  }

  private async runRestartBackend(): Promise<ManagedRuntimeStatus> {
    if (this.startPromise) {
      try {
        await this.startPromise;
      } catch {
        // Recover below.
      }
    }
    if (this.stopPromise) await this.stopPromise;
    this.stopRequested = false;
    try {
      this.setStatus({ phase: "restarting", backendReady: false, lastError: null });
      this.preflight();
      const ports = await this.allocatePorts();
      const previous = this.backend;
      await this.stopChild(previous);
      if (this.backend === previous) this.backend = null;
      this.checkStop();
      this.backend = this.spawnBackend(ports);
      await this.waitForBackendReady(this.backend, ports, "restarting");
      this.checkStop();
      if (!this.isAlive(this.web)) {
        // Recovery path: the web server is not running (e.g. a failed first start), bring it up too.
        this.setStatus({ phase: "starting-web", backendReady: true });
        this.web = this.spawnWeb(ports);
        await this.waitForWebReady(this.web, ports);
        this.checkStop();
      }
      this.setStatus({ phase: "ready", backendReady: true, lastError: null });
      return this.status;
    } catch (error) {
      if (error instanceof RuntimeStopRequested || this.stopRequested) {
        throw new Error("Runtime restart cancelled by stop()");
      }
      const message = errorMessage(error);
      const backend = this.backend;
      await this.stopChild(backend);
      if (this.backend === backend) this.backend = null;
      this.setStatus({ phase: "error", backendReady: false, lastError: message });
      throw new Error(message);
    }
  }

  private preflight(): void {
    if (!this.fileExists(this.paths.pythonExecutable)) {
      throw new Error(`Python runtime not found: ${this.paths.pythonExecutable}`);
    }
    if (!this.fileExists(this.paths.frontendStandaloneServer)) {
      throw new Error(`Next.js standalone server not found: ${this.paths.frontendStandaloneServer} (build the frontend with output: "standalone")`);
    }
  }

  private childStdio(name: "backend" | "web"): { stdio: StdioOptions; fd: number | null } {
    const log = this.openLog(name, this.paths.logsDir);
    if (typeof log === "number") return { stdio: ["ignore", log, log], fd: log };
    return { stdio: "ignore", fd: null };
  }

  private track(name: "backend" | "web", spawnChild: () => ManagedChildProcess, fd: number | null): ChildRecord {
    let child: ManagedChildProcess;
    try {
      child = spawnChild();
    } finally {
      if (fd !== null) {
        try { closeSync(fd); } catch { /* parent copy only */ }
      }
    }
    let resolveExit!: () => void;
    const exitPromise = new Promise<void>(resolveFn => { resolveExit = resolveFn; });
    const record: ChildRecord = {
      name,
      child,
      spawnedAt: this.now().getTime(),
      exited: false,
      exitCode: null,
      exitSignal: null,
      spawnError: null,
      expectedExit: false,
      exitPromise,
    };
    const markExited = () => {
      if (record.exited) return;
      record.exited = true;
      resolveExit();
      const current = name === "backend" ? this.backend : this.web;
      if (current === record && !record.expectedExit && this.status.phase === "ready") {
        this.setStatus({
          phase: "error",
          backendReady: false,
          lastError: `${name === "backend" ? "Backend" : "Web"} process exited unexpectedly (${describeExit(record)})`,
        });
      }
    };
    child.once("exit", (code: number | null, signal: string | null) => {
      record.exitCode = code ?? null;
      record.exitSignal = signal ?? null;
      markExited();
    });
    child.once("error", (error: Error) => {
      record.spawnError = error instanceof Error ? error : new Error(String(error));
      // A spawn failure (ENOENT etc.) never emits "exit".
      if (child.pid === undefined || child.exitCode !== null) markExited();
    });
    if (child.exitCode !== null) {
      record.exitCode = child.exitCode;
      markExited();
    }
    return record;
  }

  private spawnBackend(ports: RuntimePorts): ChildRecord {
    const args = [
      "-m", "backend.desktop.all_in_one",
      "--host", RUNTIME_LOOPBACK_HOST,
      "--port", String(ports.apiPort),
      "--db-mode", this.dbMode,
      "--db-port", String(ports.dbPort),
      "--app-data-dir", this.paths.appDataDir,
      "--status-file", this.paths.statusFile,
    ];
    const { stdio, fd } = this.childStdio("backend");
    const env: Record<string, string | undefined> = {
      ...this.env,
      QA_APP_DATA_DIR: this.paths.appDataDir,
      QA_MANAGED_RUNTIME: "1",
      PYTHONUNBUFFERED: "1",
    };
    delete env.ELECTRON_RUN_AS_NODE;
    const options: SpawnOptions = {
      cwd: this.paths.backendCwd,
      env: env as NodeJS.ProcessEnv,
      shell: false,
      windowsHide: true,
      stdio,
    };
    return this.track("backend", () => this.spawnFn(this.paths.pythonExecutable, args, options), fd);
  }

  private spawnWeb(ports: RuntimePorts): ChildRecord {
    const server = this.paths.frontendStandaloneServer;
    const { stdio, fd } = this.childStdio("web");
    const env: Record<string, string | undefined> = {
      ...this.env,
      NODE_ENV: "production",
      HOSTNAME: RUNTIME_LOOPBACK_HOST,
      PORT: String(ports.webPort),
      NEXT_PUBLIC_API_BASE_URL: `http://${RUNTIME_LOOPBACK_HOST}:${ports.apiPort}`,
      NEXT_TELEMETRY_DISABLED: "1",
    };
    if (this.useElectronAsNode) {
      env.ELECTRON_RUN_AS_NODE = "1";
    }
    const options: SpawnOptions = {
      cwd: dirname(server),
      env: env as NodeJS.ProcessEnv,
      shell: false,
      windowsHide: true,
      stdio,
    };
    return this.track("web", () => this.spawnFn(this.nodeExecutable, [server], options), fd);
  }

  private earlyExitError(record: ChildRecord): Error {
    const label = record.name === "backend" ? "Backend all-in-one process" : "Next.js web server";
    if (record.spawnError) {
      return new Error(`${label} failed to start: ${record.spawnError.message}`);
    }
    return new Error(`${label} exited before becoming ready (${describeExit(record)}); see ${join(this.paths.logsDir, `${record.name}.log`)}`);
  }

  private async probe(url: string, record: ChildRecord): Promise<boolean> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.requestTimeoutMs);
    try {
      const request = this.fetcher(url, { method: "GET", cache: "no-store", redirect: "follow", signal: controller.signal })
        .then(response => response.status === 200, () => false);
      return await Promise.race([request, record.exitPromise.then(() => false)]);
    } finally {
      clearTimeout(timer);
    }
  }

  private readFreshStatusFile(record: ChildRecord): { phase: string; error: string | null } | null {
    let raw: unknown;
    try {
      raw = this.readStatusFile(this.paths.statusFile);
    } catch {
      return null;
    }
    if (!raw || typeof raw !== "object") return null;
    const data = raw as Record<string, unknown>;
    if (typeof data.phase !== "string") return null;
    const updated = typeof data.updated_at === "string" ? Date.parse(data.updated_at) : NaN;
    if (!Number.isFinite(updated) || updated < record.spawnedAt - STATUS_FILE_CLOCK_SKEW_MS) {
      return null; // Stale file from a previous run.
    }
    const errorText = typeof data.error_message === "string" ? data.error_message
      : typeof data.error_code === "string" ? data.error_code : null;
    return { phase: data.phase, error: errorText };
  }

  private async waitForBackendReady(record: ChildRecord, ports: RuntimePorts, holdPhase?: RuntimePhase): Promise<void> {
    const url = `http://${RUNTIME_LOOPBACK_HOST}:${ports.apiPort}/ready`;
    const deadline = this.now().getTime() + this.backendStartTimeoutMs;
    for (;;) {
      this.checkStop();
      if (record.exited) throw this.earlyExitError(record);
      const fileStatus = this.readFreshStatusFile(record);
      if (fileStatus) {
        if (fileStatus.phase === "error") {
          throw new Error(`Backend startup failed: ${fileStatus.error ?? "unknown error"}`);
        }
        const mapped = STATUS_FILE_PHASES[fileStatus.phase];
        if (mapped && !holdPhase && mapped !== this.status.phase) {
          this.setStatus({ phase: mapped });
        }
      }
      if (await this.probe(url, record)) {
        this.checkStop();
        if (record.exited) throw this.earlyExitError(record);
        return;
      }
      this.checkStop();
      if (record.exited) throw this.earlyExitError(record);
      if (this.now().getTime() >= deadline) {
        throw new Error(`Backend did not become ready at ${url} within ${Math.round(this.backendStartTimeoutMs / 1000)}s`);
      }
      await this.sleep(this.pollIntervalMs);
    }
  }

  private async waitForWebReady(record: ChildRecord, ports: RuntimePorts): Promise<void> {
    const url = `http://${RUNTIME_LOOPBACK_HOST}:${ports.webPort}/`;
    const deadline = this.now().getTime() + this.webStartTimeoutMs;
    for (;;) {
      this.checkStop();
      if (record.exited) throw this.earlyExitError(record);
      if (await this.probe(url, record)) {
        this.checkStop();
        if (record.exited) throw this.earlyExitError(record);
        return;
      }
      this.checkStop();
      if (record.exited) throw this.earlyExitError(record);
      if (this.now().getTime() >= deadline) {
        throw new Error(`Web server did not respond with HTTP 200 at ${url} within ${Math.round(this.webStartTimeoutMs / 1000)}s`);
      }
      await this.sleep(this.pollIntervalMs);
    }
  }

  private async waitExit(record: ChildRecord, ms: number): Promise<boolean> {
    if (record.exited) return true;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const timeout = new Promise<boolean>(resolveTimeout => {
      timer = setTimeout(() => resolveTimeout(false), ms);
    });
    try {
      return await Promise.race([record.exitPromise.then(() => true), timeout]);
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  private async stopChild(record: ChildRecord | null): Promise<void> {
    if (!record || record.exited) return;
    record.expectedExit = true;
    const pid = record.child.pid;
    if (pid === undefined) {
      // Never really started; nothing to kill.
      return;
    }
    // Graceful request: SIGTERM on POSIX, `taskkill /T` (no /F) on Windows. A plain child.kill() is
    // avoided on Windows because it terminates only the launcher and orphans its descendants.
    let delivered: boolean | void = false;
    try {
      delivered = await this.killTree(pid, false);
    } catch {
      delivered = false;
    }
    if (delivered !== false && await this.waitExit(record, this.stopGraceMs)) return;
    if (record.exited) return;
    try {
      await this.killTree(pid, true);
    } catch {
      // Best effort.
    }
    if (await this.waitExit(record, this.stopGraceMs)) return;
    try {
      record.child.kill("SIGKILL");
    } catch {
      // Best effort.
    }
  }
}

function describeExit(record: Pick<ChildRecord, "exitCode" | "exitSignal">): string {
  if (record.exitSignal) return `signal ${record.exitSignal}`;
  return `exit code ${record.exitCode ?? "unknown"}`;
}
