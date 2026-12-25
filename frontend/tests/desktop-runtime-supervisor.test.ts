// @vitest-environment node
import { EventEmitter } from "node:events";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { createServer, type AddressInfo } from "node:net";
import { join, resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import {
  QA_OPEN_PATH_CHANNEL,
  QA_RESTART_BACKEND_CHANNEL,
  QA_RUNTIME_STATUS_CHANNEL,
  QA_SELECT_INSTALLER_CHANNEL,
  QA_STATUS_CHANNEL,
  attachWindowNavigationGuards,
  createBrowserWindowOptions,
  isAllowedLoadUrl,
  isAllowedNavigationUrl,
  startDesktopApp,
  type ElectronBrowserWindow,
  type ElectronBrowserWindowOptions,
  type ElectronIpcInvokeEvent,
  type ElectronModule,
  type ElectronWebContents,
} from "../../desktop/main/app";
import { createDesktopBridge } from "../../desktop/preload/app";
import {
  DesktopRuntimeSupervisor,
  buildErrorHtml,
  buildSplashHtml,
  findAvailablePort,
  resolveRuntimePaths,
  type DesktopRuntimeSupervisorOptions,
  type ManagedRuntimeStatus,
  type RuntimePhase,
} from "../../desktop/main/runtime-supervisor";

const BASE_TIME = new Date("2026-12-01T00:00:00.000Z");
const PYTHON = "C:\\repo\\.venv\\Scripts\\python.exe";
const SERVER = "C:\\repo\\frontend\\.next\\standalone\\server.js";
const APP_DATA = "C:\\data\\QAVisualAutomation";

class FakeChild extends EventEmitter {
  exitCode: number | null = null;
  readonly kill = vi.fn(() => true);
  constructor(readonly pid: number | undefined) {
    super();
  }
  exit(code: number | null, signal: string | null = null): void {
    if (this.exitCode !== null) return;
    this.exitCode = code ?? 1;
    this.emit("exit", code, signal);
  }
}

interface SpawnCall {
  readonly command: string;
  readonly args: readonly string[];
  readonly options: { env?: Record<string, string | undefined>; shell?: boolean; windowsHide?: boolean; cwd?: string };
  readonly child: FakeChild;
}

function createHarness(overrides: Partial<DesktopRuntimeSupervisorOptions> & {
  readyAfter?: number;
  webAfter?: number;
  statusFiles?: unknown[];
} = {}) {
  const spawns: SpawnCall[] = [];
  const children = new Map<number, FakeChild>();
  const phases: RuntimePhase[] = [];
  const events: string[] = [];
  let nextPid = 1001;
  let readyCalls = 0;
  let webCalls = 0;
  const statusFiles = [...(overrides.statusFiles ?? [])];
  const paths = resolveRuntimePaths({ env: { QA_APP_DATA_DIR: APP_DATA }, platform: "win32", repoRoot: "C:\\repo" });

  const spawnFn = vi.fn((command: string, args: readonly string[], options: SpawnCall["options"]) => {
    const child = new FakeChild(nextPid++);
    children.set(child.pid!, child);
    spawns.push({ command, args, options, child });
    events.push(`spawn:${command === PYTHON ? "backend" : "web"}`);
    return child;
  });
  const fetcher = vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input);
    events.push(`fetch:${url}`);
    if (url.endsWith("/ready")) {
      readyCalls += 1;
      return readyCalls > (overrides.readyAfter ?? 0) ? new Response("ok", { status: 200 }) : new Response("starting", { status: 503 });
    }
    webCalls += 1;
    if (webCalls <= (overrides.webAfter ?? 0)) throw new TypeError("ECONNREFUSED");
    return new Response("<html></html>", { status: 200 });
  }) as unknown as typeof fetch;
  const killTree = vi.fn(async (pid: number, force: boolean) => {
    events.push(`kill:${pid}:${force ? "force" : "soft"}`);
    children.get(pid)?.exit(force ? null : 0, force ? "SIGKILL" : null);
    return true;
  });
  const readStatusFile = vi.fn(() => (statusFiles.length > 1 ? statusFiles.shift() : statusFiles[0]) ?? null);
  const findPort = vi.fn(async (preferred: number) => preferred);

  const options: DesktopRuntimeSupervisorOptions = {
    paths,
    dbMode: "embedded",
    preferredPorts: { apiPort: 8105, webPort: 3105, dbPort: 55433 },
    spawnFn: spawnFn as unknown as DesktopRuntimeSupervisorOptions["spawnFn"],
    fetcher,
    findPort,
    readStatusFile,
    killTree,
    now: () => BASE_TIME,
    sleep: async () => undefined,
    fileExists: () => true,
    openLog: () => "ignore",
    stopGraceMs: 20,
    onStatusChange: status => { if (phases[phases.length - 1] !== status.phase) phases.push(status.phase); },
    ...overrides,
  };
  return { options, spawns, children, phases, events, spawnFn, fetcher, killTree, readStatusFile, findPort, paths };
}

describe("runtime paths and ports", () => {
  it("resolves dev checkout vs packaged resources paths", () => {
    const dev = resolveRuntimePaths({ env: { LOCALAPPDATA: "C:\\Users\\u\\AppData\\Local" }, platform: "win32", repoRoot: "C:\\repo" });
    expect(dev).toMatchObject({
      packaged: false,
      repoRoot: "C:\\repo",
      resourcesRoot: null,
      backendCwd: "C:\\repo",
      pythonExecutable: join("C:\\repo", ".venv", "Scripts", "python.exe"),
      frontendStandaloneServer: join("C:\\repo", "frontend", ".next", "standalone", "server.js"),
      appDataDir: join("C:\\Users\\u\\AppData\\Local", "QAVisualAutomation"),
    });
    expect(dev.logsDir).toBe(join(dev.appDataDir, "logs"));
    expect(dev.statusFile).toBe(join(dev.appDataDir, "runtime-status.json"));

    const packaged = resolveRuntimePaths({ env: { QA_APP_DATA_DIR: APP_DATA }, platform: "win32", packaged: true, resourcesPath: "C:\\Program Files\\QA\\resources" });
    expect(packaged).toMatchObject({
      packaged: true,
      repoRoot: null,
      resourcesRoot: "C:\\Program Files\\QA\\resources",
      backendCwd: join("C:\\Program Files\\QA\\resources", "backend"),
      appDataDir: APP_DATA,
      pythonExecutable: join("C:\\Program Files\\QA\\resources", "runtime", "python", "python.exe"),
      frontendStandaloneServer: join("C:\\Program Files\\QA\\resources", "frontend", "server.js"),
    });

    const posix = resolveRuntimePaths({ env: {}, platform: "linux", repoRoot: "/repo", homeDir: "/home/u" });
    expect(posix.pythonExecutable).toBe(join("/repo", ".venv", "bin", "python"));
    expect(posix.appDataDir).toBe(join("/home/u", ".local", "share", "qa-visual-automation"));
    // Relative overrides are ignored (no cwd-relative app data dir).
    expect(resolveRuntimePaths({ env: { QA_APP_DATA_DIR: "relative\\dir" }, platform: "linux", repoRoot: "/repo", homeDir: "/home/u" }).appDataDir)
      .toBe(posix.appDataDir);
  });

  it("finds loopback-only ports and falls back when the preferred port is busy", async () => {
    const blocker = createServer();
    await new Promise<void>(done => blocker.listen(0, "127.0.0.1", () => done()));
    const busyPort = (blocker.address() as AddressInfo).port;
    try {
      const port = await findAvailablePort(busyPort);
      expect(port).not.toBe(busyPort);
      expect(port).toBeGreaterThan(0);
      const free = await findAvailablePort(port);
      expect(free).toBe(port);
    } finally {
      await new Promise<void>(done => blocker.close(() => done()));
    }
    await expect(findAvailablePort(3001, "0.0.0.0")).rejects.toThrow(/loopback/);
    await expect(findAvailablePort(3001, "192.168.0.10")).rejects.toThrow(/loopback/);
  });
});

describe("DesktopRuntimeSupervisor lifecycle", () => {
  it("spawns backend and Next.js standalone with exact loopback args, env and status progression", async () => {
    const h = createHarness({
      readyAfter: 2,
      webAfter: 1,
      statusFiles: [
        { phase: "starting_db", updated_at: BASE_TIME.toISOString() },
        { phase: "migrating_db", updated_at: BASE_TIME.toISOString() },
        { phase: "starting_backend", updated_at: BASE_TIME.toISOString() },
      ],
    });
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    const status = await supervisor.start();

    expect(h.spawns).toHaveLength(2);
    const [backend, web] = h.spawns;
    expect(backend.command).toBe(PYTHON);
    expect(backend.args).toEqual([
      "-m", "backend.desktop.all_in_one",
      "--host", "127.0.0.1",
      "--port", "8105",
      "--db-mode", "embedded",
      "--db-port", "55433",
      "--app-data-dir", APP_DATA,
      "--status-file", join(APP_DATA, "runtime-status.json"),
    ]);
    expect(backend.options).toMatchObject({ shell: false, windowsHide: true, cwd: "C:\\repo" });
    expect(backend.options.env).toMatchObject({ QA_APP_DATA_DIR: APP_DATA, QA_MANAGED_RUNTIME: "1" });
    expect(backend.options.env?.ELECTRON_RUN_AS_NODE).toBeUndefined();

    expect(web.command).toBe(process.execPath);
    expect(web.args).toEqual([SERVER]);
    expect(web.options).toMatchObject({ shell: false, windowsHide: true });
    expect(web.options.env).toMatchObject({
      ELECTRON_RUN_AS_NODE: "1",
      HOSTNAME: "127.0.0.1",
      PORT: "3105",
      NEXT_PUBLIC_API_BASE_URL: "http://127.0.0.1:8105",
    });

    // Every probe targets loopback only.
    for (const call of vi.mocked(h.fetcher).mock.calls) {
      expect(new URL(String(call[0])).hostname).toBe("127.0.0.1");
    }
    expect(h.events.indexOf("spawn:web")).toBeGreaterThan(h.events.lastIndexOf("fetch:http://127.0.0.1:8105/ready"));
    expect(h.phases).toEqual(["starting-db", "starting-backend", "starting-web", "ready"]);
    expect(status).toEqual({
      managed: true,
      phase: "ready",
      frontendUrl: "http://127.0.0.1:3105/",
      apiBaseUrl: "http://127.0.0.1:8105",
      backendReady: true,
      dbMode: "embedded",
      lastError: null,
      logsDir: join(APP_DATA, "logs"),
      updatedAt: BASE_TIME.toISOString(),
    });
    expect(Object.isFrozen(status)).toBe(true);
    // A second start() while ready is a no-op.
    await supervisor.start();
    expect(h.spawns).toHaveLength(2);
  });

  it("uses an injected nodeExecutable without ELECTRON_RUN_AS_NODE and keeps auto DB port unprobed", async () => {
    const h = createHarness({ nodeExecutable: "C:\\node\\node.exe", dbMode: "auto" });
    await new DesktopRuntimeSupervisor(h.options).start();
    expect(h.spawns[1].command).toBe("C:\\node\\node.exe");
    expect(h.spawns[1].options.env?.ELECTRON_RUN_AS_NODE).toBeUndefined();
    expect(h.findPort.mock.calls.map(call => call[0])).toEqual([8105, 3105]);
    expect(h.spawns[0].args).toContain("auto");
  });

  it("fails fast when the backend exits before /ready and never starts the web server", async () => {
    const h = createHarness({ readyAfter: Number.POSITIVE_INFINITY });
    vi.mocked(h.fetcher).mockImplementation(async (input: RequestInfo | URL) => {
      if (String(input).endsWith("/ready")) h.spawns[0].child.exit(3);
      throw new TypeError("ECONNREFUSED");
    });
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await expect(supervisor.start()).rejects.toThrow(/exited before becoming ready \(exit code 3\)/);
    expect(h.spawns).toHaveLength(1);
    expect(supervisor.getStatus()).toMatchObject({ phase: "error", backendReady: false });
    expect(supervisor.getStatus().lastError).toMatch(/backend\.log/);
  });

  it("fails on a fresh status-file error but ignores a stale one from a previous run", async () => {
    const stale = createHarness({
      statusFiles: [{ phase: "error", error_message: "old failure", updated_at: "2026-11-01T00:00:00.000Z" }],
    });
    await expect(new DesktopRuntimeSupervisor(stale.options).start()).resolves.toMatchObject({ phase: "ready" });

    const fresh = createHarness({
      readyAfter: Number.POSITIVE_INFINITY,
      statusFiles: [{ phase: "error", error_code: "EMBEDDED_PG_BINARIES_MISSING", error_message: "EMBEDDED_PG_BINARIES_MISSING: no binaries", updated_at: BASE_TIME.toISOString() }],
    });
    const supervisor = new DesktopRuntimeSupervisor(fresh.options);
    await expect(supervisor.start()).rejects.toThrow(/EMBEDDED_PG_BINARIES_MISSING/);
    expect(fresh.killTree).toHaveBeenCalledWith(1001, false);
    expect(supervisor.getStatus().phase).toBe("error");
  });

  it("cleans up the backend tree when the web server exits early", async () => {
    const h = createHarness();
    vi.mocked(h.fetcher).mockImplementation(async (input: RequestInfo | URL) => {
      if (String(input).endsWith("/ready")) return new Response("ok", { status: 200 });
      h.spawns[1].child.exit(1);
      throw new TypeError("ECONNREFUSED");
    });
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await expect(supervisor.start()).rejects.toThrow(/Next\.js web server exited before becoming ready/);
    expect(h.killTree).toHaveBeenCalledWith(1001, false);
    expect(h.killTree).not.toHaveBeenCalledWith(1002, expect.anything());
    expect(supervisor.getStatus()).toMatchObject({ phase: "error", backendReady: false });
  });

  it("times out when /ready never succeeds", async () => {
    let tick = 0;
    const h = createHarness({
      readyAfter: Number.POSITIVE_INFINITY,
      backendStartTimeoutMs: 5000,
      now: () => new Date(BASE_TIME.getTime() + (tick++) * 1000),
    });
    await expect(new DesktopRuntimeSupervisor(h.options).start()).rejects.toThrow(/did not become ready/);
    expect(h.killTree).toHaveBeenCalledWith(1001, false);
  });

  it("refuses to spawn when runtime files are missing", async () => {
    const h = createHarness({ fileExists: path => path !== SERVER });
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await expect(supervisor.start()).rejects.toThrow(/Next\.js standalone server not found/);
    expect(h.spawns).toHaveLength(0);
  });

  it("restartBackend restarts only the backend and preserves the web server", async () => {
    const h = createHarness();
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await supervisor.start();
    h.phases.length = 0;

    const [first, second] = [supervisor.restartBackend(), supervisor.restartBackend()];
    expect(first).toBe(second); // concurrent calls share one restart
    await expect(first).resolves.toMatchObject({ phase: "ready", backendReady: true });

    expect(h.spawns.map(s => s.command)).toEqual([PYTHON, process.execPath, PYTHON]);
    expect(h.spawns[2].args).toEqual(h.spawns[0].args); // same API port
    expect(h.killTree).toHaveBeenCalledWith(1001, false);
    expect(h.killTree).not.toHaveBeenCalledWith(1002, expect.anything());
    expect(h.phases).toEqual(["restarting", "ready"]);
  });

  it("reports an unexpected backend exit after ready", async () => {
    const h = createHarness();
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await supervisor.start();
    h.spawns[0].child.exit(9);
    expect(supervisor.getStatus()).toMatchObject({ phase: "error", backendReady: false });
    expect(supervisor.getStatus().lastError).toMatch(/Backend process exited unexpectedly \(exit code 9\)/);
  });

  it("stop() kills web then backend trees once and is idempotent", async () => {
    const h = createHarness();
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await supervisor.start();

    await Promise.all([supervisor.stop(), supervisor.stop()]);
    await supervisor.stop();
    expect(h.events.filter(e => e.startsWith("kill:"))).toEqual(["kill:1002:soft", "kill:1001:soft"]);
    expect(supervisor.getStatus()).toMatchObject({ phase: "idle", backendReady: false });
  });

  it("falls back to a forced tree kill when graceful stop is undeliverable or ignored", async () => {
    const h = createHarness();
    h.killTree.mockImplementation(async (pid: number, force: boolean) => {
      h.events.push(`kill:${pid}:${force ? "force" : "soft"}`);
      if (force) h.children.get(pid)?.exit(null, "SIGKILL");
      // Web: graceful request undeliverable (e.g. taskkill without /F). Backend: delivered but ignored.
      return force || pid === 1001;
    });
    const supervisor = new DesktopRuntimeSupervisor(h.options);
    await supervisor.start();
    await supervisor.stop();
    expect(h.events.filter(e => e.startsWith("kill:"))).toEqual([
      "kill:1002:soft", "kill:1002:force",
      "kill:1001:soft", "kill:1001:force",
    ]);
  });
});

describe("startup splash / error HTML", () => {
  const hostile: ManagedRuntimeStatus = {
    managed: true,
    phase: "error",
    frontendUrl: "http://127.0.0.1:3105/",
    apiBaseUrl: "http://127.0.0.1:8105",
    backendReady: false,
    dbMode: "embedded",
    lastError: "<script>alert(\"x\")</script><a href=\"https://evil.example\">x</a>",
    logsDir: "C:\\logs\\<img src=x onerror=alert(1)>",
    updatedAt: "2026-12-01T00:00:00.000Z\"><iframe>",
  };

  it("escapes all dynamic values and references no external resources", () => {
    for (const url of [buildSplashHtml(hostile), buildErrorHtml(hostile)]) {
      expect(url.startsWith("data:text/html;charset=utf-8,")).toBe(true);
      const html = decodeURIComponent(url.slice("data:text/html;charset=utf-8,".length));
      // Only the fixed template tags exist; hostile input survives solely as escaped text.
      const tags = new Set([...html.matchAll(/<\/?([a-z][a-z0-9]*)/gi)].map(match => match[1].toLowerCase()));
      expect([...tags].every(tag => ["html", "head", "meta", "title", "style", "body", "main", "div", "h1", "p", "pre", "dl", "dt", "dd"].includes(tag))).toBe(true);
      expect(html).not.toMatch(/<[^>]*\s(src|href|on[a-z]+)\s*=/i);
      expect(html).not.toMatch(/<[^>]*https?:/i);
      expect(html).not.toMatch(/url\(/i);
      expect(html).toMatch(/Content-Security-Policy/);
    }
    const errorHtml = decodeURIComponent(buildErrorHtml(hostile).split(",").slice(1).join(","));
    expect(errorHtml).toContain("&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;");
    expect(errorHtml).toContain("C:\\logs\\&lt;img src=x onerror=alert(1)&gt;");
  });
});

interface FakeElectron {
  readonly electron: ElectronModule;
  readonly handlers: Map<string, (event: ElectronIpcInvokeEvent, ...args: unknown[]) => Promise<unknown>>;
  readonly appListeners: Map<string, (event?: { preventDefault(): void }) => void>;
  readonly navListeners: Map<string, (event: { preventDefault(): void }, url: string) => void>;
  readonly loadURL: ReturnType<typeof vi.fn>;
  readonly quit: ReturnType<typeof vi.fn>;
  readonly windowOptions: ElectronBrowserWindowOptions[];
}

function createFakeElectron(events: string[]): FakeElectron {
  const handlers = new Map<string, (event: ElectronIpcInvokeEvent, ...args: unknown[]) => Promise<unknown>>();
  const appListeners = new Map<string, (event?: { preventDefault(): void }) => void>();
  const navListeners = new Map<string, (event: { preventDefault(): void }, url: string) => void>();
  const windowOptions: ElectronBrowserWindowOptions[] = [];
  const loadURL = vi.fn(async (url: string) => { events.push(`load:${url.startsWith("data:") ? "data" : url}`); });
  const quit = vi.fn(() => { events.push("quit"); });
  const webContents: ElectronWebContents = {
    on: (event, listener) => { navListeners.set(event, listener); },
    setWindowOpenHandler: vi.fn(),
  };
  class FakeBrowserWindow implements ElectronBrowserWindow {
    readonly webContents = webContents;
    constructor(options: ElectronBrowserWindowOptions) {
      windowOptions.push(options);
      events.push("window");
    }
    loadURL = loadURL;
  }
  const electron: ElectronModule = {
    app: {
      isPackaged: false,
      whenReady: () => Promise.resolve(),
      on: (event, listener) => { appListeners.set(event, listener); },
      quit,
    },
    ipcMain: { handle: (channel, listener) => { handlers.set(channel, listener); } },
    BrowserWindow: FakeBrowserWindow,
  };
  return { electron, handlers, appListeners, navListeners, loadURL, quit, windowOptions };
}

const flush = () => new Promise(done => setTimeout(done, 0));

describe("startDesktopApp managed all-in-one mode", () => {
  it("shows the splash first, then loads the managed frontend and authorizes only its origin", async () => {
    const h = createHarness({
      readyAfter: 1,
      statusFiles: [{ phase: "starting_backend", updated_at: BASE_TIME.toISOString() }],
    });
    const fake = createFakeElectron(h.events);
    const statusFetcher = vi.fn<typeof fetch>().mockResolvedValue(new Response("ok", { status: 200 }));
    const started = await startDesktopApp(fake.electron, {
      env: { QA_MANAGED_RUNTIME: "1", QA_FRONTEND_URL: "http://127.0.0.1:3001" },
      preloadPath: "C:\\preload\\app.cjs",
      platform: "win32",
      fetcher: statusFetcher,
      supervisorOptions: h.options,
    });

    // Window + splash before any child process; splash updates live across startup phases; then managed frontend URL.
    expect(h.events.indexOf("window")).toBeLessThan(h.events.indexOf("spawn:backend"));
    expect(h.events.indexOf("load:data")).toBeLessThan(h.events.indexOf("spawn:backend"));
    const loadedUrls = fake.loadURL.mock.calls.map(call => String(call[0]));
    expect(loadedUrls.length).toBeGreaterThanOrEqual(2);
    for (const splashUrl of loadedUrls.slice(0, -1)) {
      expect(splashUrl.startsWith("data:text/html;charset=utf-8,%")).toBe(true);
    }
    const decodedSplashes = loadedUrls.slice(0, -1).map(u => decodeURIComponent(u));
    expect(decodedSplashes.some(html => html.includes("starting-db"))).toBe(true);
    expect(decodedSplashes.some(html => html.includes("starting-backend"))).toBe(true);
    expect(decodedSplashes.some(html => html.includes("starting-web"))).toBe(true);
    expect(loadedUrls[loadedUrls.length - 1]).toBe("http://127.0.0.1:3105/");
    expect(fake.windowOptions[0].title).toBe("QA Visual Automation");
    expect(fake.windowOptions[0].webPreferences.additionalArguments).toEqual(["--qa-api-base-url=http://127.0.0.1:8105"]);
    expect(started.managed).toBe(true);
    expect(started.config).toMatchObject({ frontendOrigin: "http://127.0.0.1:3105", apiOrigin: "http://127.0.0.1:8105" });
    expect(started.runtimeStatus?.phase).toBe("ready");

    // Navigation guards follow the active origin and never allow data: URLs from the renderer.
    for (const eventName of ["will-navigate", "will-redirect"] as const) {
      const listener = fake.navListeners.get(eventName)!;
      const ok = { preventDefault: vi.fn() };
      listener(ok, "http://127.0.0.1:3105/projects");
      expect(ok.preventDefault).not.toHaveBeenCalled();
      for (const bad of ["data:text/html;charset=utf-8,%3Ch1%3Ex", "http://127.0.0.1:3001/", "http://127.0.0.1:8105/ready", "https://example.com/"]) {
        const blocked = { preventDefault: vi.fn() };
        listener(blocked, bad);
        expect(blocked.preventDefault).toHaveBeenCalledTimes(1);
      }
    }

    const good = { senderFrame: { url: "http://127.0.0.1:3105/#/projects" } };
    await expect(fake.handlers.get(QA_RUNTIME_STATUS_CHANNEL)!(good)).resolves.toMatchObject({ managed: true, phase: "ready", backendReady: true });
    await expect(fake.handlers.get(QA_STATUS_CHANNEL)!(good)).resolves.toMatchObject({ backendReady: true, apiBaseUrl: "http://127.0.0.1:8105" });
    expect(statusFetcher).toHaveBeenCalledWith("http://127.0.0.1:8105/ready", expect.anything());

    const spawnCount = h.spawns.length;
    for (const channel of [QA_STATUS_CHANNEL, QA_RUNTIME_STATUS_CHANNEL, QA_RESTART_BACKEND_CHANNEL]) {
      for (const badEvent of [
        {} as ElectronIpcInvokeEvent,
        { senderFrame: null },
        { senderFrame: { url: "data:text/html;charset=utf-8,x" } },
        { senderFrame: { url: "http://127.0.0.1:3001/" } },
        { senderFrame: { url: "https://evil.example/" } },
      ]) {
        await expect(fake.handlers.get(channel)!(badEvent)).rejects.toThrow("Unauthorized desktop status sender");
      }
    }
    expect(h.spawns).toHaveLength(spawnCount);

    await expect(fake.handlers.get(QA_RESTART_BACKEND_CHANNEL)!(good)).resolves.toMatchObject({ phase: "ready", managed: true });
    expect(h.spawns.map(s => s.command)).toEqual([PYTHON, process.execPath, PYTHON]);
  });

  it("holds before-quit until the runtime trees are stopped, then quits once", async () => {
    const h = createHarness();
    const fake = createFakeElectron(h.events);
    await startDesktopApp(fake.electron, { managedRuntime: true, platform: "win32", supervisorOptions: h.options, preloadPath: "C:\\p.cjs" });

    const firstQuit = { preventDefault: vi.fn() };
    fake.appListeners.get("before-quit")!(firstQuit);
    fake.appListeners.get("before-quit")!({ preventDefault: vi.fn() }); // re-entrant quit while stopping
    expect(firstQuit.preventDefault).toHaveBeenCalledTimes(1);
    for (let i = 0; i < 5; i += 1) await flush();

    expect(h.events.filter(e => e.startsWith("kill:"))).toEqual(["kill:1002:soft", "kill:1001:soft"]);
    expect(h.events.indexOf("quit")).toBeGreaterThan(h.events.indexOf("kill:1001:soft"));
    expect(fake.quit).toHaveBeenCalledTimes(1);

    const finalQuit = { preventDefault: vi.fn() };
    fake.appListeners.get("before-quit")!(finalQuit);
    expect(finalQuit.preventDefault).not.toHaveBeenCalled();
    expect(fake.quit).toHaveBeenCalledTimes(1);

    fake.appListeners.get("window-all-closed")!();
    expect(fake.quit).toHaveBeenCalledTimes(2);
  });

  it("loads the escaped error page instead of crashing when startup fails", async () => {
    const h = createHarness({ readyAfter: Number.POSITIVE_INFINITY });
    vi.mocked(h.fetcher).mockImplementation(async () => {
      h.spawns[0].child.exit(2);
      throw new TypeError("ECONNREFUSED");
    });
    const fake = createFakeElectron(h.events);
    const started = await startDesktopApp(fake.electron, { managedRuntime: true, platform: "win32", supervisorOptions: h.options, preloadPath: "C:\\p.cjs" });

    expect(started.runtimeStatus).toMatchObject({ phase: "error", backendReady: false });
    expect(fake.loadURL.mock.calls.length).toBeGreaterThanOrEqual(2);
    const errorUrl = String(fake.loadURL.mock.calls[fake.loadURL.mock.calls.length - 1][0]);
    expect(errorUrl.startsWith("data:text/html;charset=utf-8,")).toBe(true);
    expect(decodeURIComponent(errorUrl)).toContain("exited before becoming ready (exit code 2)");
    expect(fake.loadURL.mock.calls.some(call => String(call[0]).startsWith("http"))).toBe(false);
    expect(h.spawns).toHaveLength(1);
  });

  it("keeps non-managed default behavior and serves unmanaged runtime status", async () => {
    const events: string[] = [];
    const fake = createFakeElectron(events);
    const fetcher = vi.fn<typeof fetch>().mockResolvedValue(new Response("down", { status: 503 }));
    const started = await startDesktopApp(fake.electron, {
      env: { QA_FRONTEND_URL: "http://127.0.0.1:3001", QA_API_BASE_URL: "http://127.0.0.1:8005" },
      fetcher,
      platform: "win32",
      preloadPath: "C:\\p.cjs",
      now: () => BASE_TIME,
    });
    expect(started.managed).toBeUndefined();
    expect(fake.loadURL.mock.calls).toEqual([["http://127.0.0.1:3001/"]]);
    expect(fake.appListeners.has("before-quit")).toBe(false);

    const good = { senderFrame: { url: "http://127.0.0.1:3001/" } };
    const expected = {
      managed: false,
      phase: "error",
      frontendUrl: "http://127.0.0.1:3001/",
      apiBaseUrl: "http://127.0.0.1:8005",
      backendReady: false,
      dbMode: "external",
      lastError: "HTTP 503",
      logsDir: null,
      updatedAt: BASE_TIME.toISOString(),
    };
    await expect(fake.handlers.get(QA_RUNTIME_STATUS_CHANNEL)!(good)).resolves.toEqual(expected);
    await expect(fake.handlers.get(QA_RESTART_BACKEND_CHANNEL)!(good)).resolves.toEqual(expected);
    await expect(fake.handlers.get(QA_RESTART_BACKEND_CHANNEL)!({ senderFrame: { url: "http://127.0.0.1:9999/" } })).rejects.toThrow("Unauthorized");

    fetcher.mockResolvedValue(new Response("ok", { status: 200 }));
    await expect(fake.handlers.get(QA_RUNTIME_STATUS_CHANNEL)!(good)).resolves.toMatchObject({ managed: false, phase: "ready", backendReady: true });
  });

  it("allows data:text/html only for main-process loads, never for renderer navigation", () => {
    const splash = buildSplashHtml(new DesktopRuntimeSupervisor(createHarness().options).getStatus());
    expect(isAllowedLoadUrl(splash, "http://127.0.0.1:3105")).toBe(true);
    expect(isAllowedLoadUrl("http://127.0.0.1:3105/", "http://127.0.0.1:3105")).toBe(true);
    expect(isAllowedLoadUrl("https://example.com/", "http://127.0.0.1:3105")).toBe(false);
    expect(isAllowedLoadUrl("data:text/javascript,alert(1)", "http://127.0.0.1:3105")).toBe(false);
    expect(isAllowedNavigationUrl(splash, "http://127.0.0.1:3105")).toBe(false);

    let origin = "http://127.0.0.1:3001";
    const listeners = new Map<string, (event: { preventDefault(): void }, url: string) => void>();
    attachWindowNavigationGuards({ on: (event, listener) => { listeners.set(event, listener); }, setWindowOpenHandler: vi.fn() }, () => origin);
    origin = "http://127.0.0.1:3105";
    const blocked = { preventDefault: vi.fn() };
    listeners.get("will-navigate")!(blocked, "http://127.0.0.1:3001/");
    expect(blocked.preventDefault).toHaveBeenCalledTimes(1);
  });
});

describe("preload runtime bridge", () => {
  it("adds frozen runtime controls bound to fixed channels when runtime controls are enabled", async () => {
    const invoke = vi.fn().mockResolvedValue({ managed: true });
    const bridge = createDesktopBridge({ invoke }, ["electron", "--qa-api-base-url=http://127.0.0.1:8105"], { runtimeControls: true });
    expect(Object.isFrozen(bridge)).toBe(true);
    expect(Object.keys(bridge).sort()).toEqual([
      "apiBaseUrl",
      "getRuntimeStatus",
      "getStatus",
      "openPath",
      "restartBackend",
      "selectInstallerFile",
    ]);
    await bridge.getRuntimeStatus!();
    await bridge.restartBackend!();
    await bridge.getStatus();
    await bridge.openPath!("logs");
    await bridge.selectInstallerFile!();
    await expect(bridge.openPath!("invalid" as "logs")).rejects.toThrow("Invalid openPath target");
    expect(invoke.mock.calls).toEqual([
      [QA_RUNTIME_STATUS_CHANNEL],
      [QA_RESTART_BACKEND_CHANNEL],
      [QA_STATUS_CHANNEL],
      [QA_OPEN_PATH_CHANNEL, "logs"],
      [QA_SELECT_INSTALLER_CHANNEL],
    ]);
    expect("ipcRenderer" in bridge).toBe(false);
    expect(Object.keys(createDesktopBridge({ invoke }, [])).sort()).toEqual(["apiBaseUrl", "getStatus"]);
  });

  it("authorizes openPath and selectInstallerFile IPC handlers and enforces allowlists", async () => {
    const { mkdtempSync, rmSync, writeFileSync } = await import("node:fs");
    const { tmpdir } = await import("node:os");
    const sandboxDir = mkdtempSync(join(tmpdir(), "qa-desktop-ipc-"));
    try {
      const apk = join(sandboxDir, "demo.apk");
      writeFileSync(apk, "PK");
      const openPathSpy = vi.fn(async () => "");
      const showOpenDialogSpy = vi.fn(async () => ({ canceled: false, filePaths: [apk] }));
      const h = createHarness({
        paths: resolveRuntimePaths({ env: { QA_APP_DATA_DIR: sandboxDir }, platform: "win32", repoRoot: sandboxDir }),
      });
      const fake = createFakeElectron(h.events);
      const electronWithShell: ElectronModule = {
        ...fake.electron,
        shell: { openPath: openPathSpy },
        dialog: { showOpenDialog: showOpenDialogSpy },
      };
      await startDesktopApp(electronWithShell, {
        managedRuntime: true,
        platform: "win32",
        preloadPath: "C:\\preload\\app.cjs",
        supervisorOptions: h.options,
      });

      const good = { senderFrame: { url: "http://127.0.0.1:3105/" } };
      const bad = { senderFrame: { url: "https://evil.example/" } };

      await expect(fake.handlers.get(QA_OPEN_PATH_CHANNEL)!(bad, "data")).rejects.toThrow("Unauthorized");
      await expect(fake.handlers.get(QA_OPEN_PATH_CHANNEL)!(good, "etc")).rejects.toThrow("Invalid openPath target");
      await expect(fake.handlers.get(QA_OPEN_PATH_CHANNEL)!(good, "data")).resolves.toEqual({ ok: true, path: sandboxDir });
      expect(openPathSpy).toHaveBeenCalledWith(sandboxDir);

      await expect(fake.handlers.get(QA_SELECT_INSTALLER_CHANNEL)!(bad)).rejects.toThrow("Unauthorized");
      await expect(fake.handlers.get(QA_SELECT_INSTALLER_CHANNEL)!(good)).resolves.toBe(apk);
      expect(createBrowserWindowOptions({ frontendUrl: "http://127.0.0.1:3105/", frontendOrigin: "http://127.0.0.1:3105", apiBaseUrl: "http://127.0.0.1:8105", apiOrigin: "http://127.0.0.1:8105" }, "C:\\p.cjs").title).toBe("QA Visual Automation");
    } finally {
      rmSync(sandboxDir, { recursive: true, force: true });
    }
  });

  it("compiled dist main app requires runtime-supervisor.cjs and the preload enables runtime controls", () => {
    const appCjs = resolve(__dirname, "../../desktop/dist/main/app.cjs");
    const supervisorCjs = resolve(__dirname, "../../desktop/dist/main/runtime-supervisor.cjs");
    const preloadCjs = resolve(__dirname, "../../desktop/dist/preload/app.cjs");
    if (!existsSync(appCjs) || !existsSync(supervisorCjs) || !existsSync(preloadCjs)) {
      execFileSync(process.execPath, [resolve(__dirname, "../../desktop/scripts/build-app.mjs")], { stdio: "pipe" });
    }
    expect(readFileSync(appCjs, "utf8")).toContain("require(\"./runtime-supervisor.cjs\")");
    expect(readFileSync(preloadCjs, "utf8")).toContain("runtimeControls: true");
    const nodeRequire = createRequire(__filename);
    delete nodeRequire.cache[appCjs];
    delete nodeRequire.cache[supervisorCjs];
    const loaded = nodeRequire(appCjs) as Record<string, unknown>;
    expect(loaded.QA_RUNTIME_STATUS_CHANNEL).toBe("qa:runtime-status");
    expect(loaded.QA_RESTART_BACKEND_CHANNEL).toBe("qa:restart-backend");
    expect(typeof (nodeRequire(supervisorCjs) as Record<string, unknown>).DesktopRuntimeSupervisor).toBe("function");
  });
});
