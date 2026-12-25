// @vitest-environment node
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import vm from "node:vm";
import { describe, expect, it, vi } from "vitest";
import {
  API_BASE_URL_ARG_PREFIX,
  attachWindowBoundsPersistence,
  attachWindowNavigationGuards,
  checkBackendReady,
  clampWindowBounds,
  createBrowserWindowOptions,
  createStatusHandler,
  DEFAULT_API_BASE_URL,
  DEFAULT_FRONTEND_URL,
  isAllowedNavigationUrl,
  loadWindowBounds,
  MIN_WINDOW_HEIGHT,
  MIN_WINDOW_WIDTH,
  QA_STATUS_CHANNEL,
  resolveAppConfig,
  saveWindowBounds,
  startDesktopApp,
  windowBoundsPath,
  type ElectronBrowserWindow,
  type ElectronBrowserWindowOptions,
  type ElectronIpcInvokeEvent,
  type ElectronModule,
  type ElectronWebContents,
} from "../../desktop/main/app";
import {
  createDesktopBridge,
  installDesktopAppBridge,
  resolveApiBaseUrl,
} from "../../desktop/preload/app";

describe("desktop local Electron app shell (main)", () => {
  it("uses loopback defaults and allows valid loopback overrides", () => {
    expect(resolveAppConfig({})).toEqual({
      frontendUrl: `${DEFAULT_FRONTEND_URL}/`,
      frontendOrigin: DEFAULT_FRONTEND_URL,
      apiBaseUrl: DEFAULT_API_BASE_URL,
      apiOrigin: DEFAULT_API_BASE_URL,
    });
    expect(resolveAppConfig({
      QA_FRONTEND_URL: "http://localhost:3100/app#projects",
      QA_API_BASE_URL: "http://[::1]:8100/ignored-path",
    })).toEqual({
      frontendUrl: "http://localhost:3100/app#projects",
      frontendOrigin: "http://localhost:3100",
      apiBaseUrl: "http://[::1]:8100",
      apiOrigin: "http://[::1]:8100",
    });
  });

  it.each([
    ["https://example.com", "remote host"],
    ["file:///C:/Windows/win.ini", "file scheme"],
    ["javascript:alert(1)", "javascript scheme"],
    ["http://user:pass@127.0.0.1:3001", "embedded credentials"],
    ["not-a-url", "invalid URL"],
  ])("rejects unsafe QA_FRONTEND_URL (%s: %s)", url => {
    expect(() => resolveAppConfig({ QA_FRONTEND_URL: url })).toThrow();
  });

  it("creates hardened BrowserWindow options with preload and apiBaseUrl argument", () => {
    const config = resolveAppConfig({ QA_API_BASE_URL: "http://127.0.0.1:8010" });
    const options = createBrowserWindowOptions(config, "C:\\app\\dist\\preload\\app.cjs");
    expect(options.webPreferences).toMatchObject({
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
      allowRunningInsecureContent: false,
      preload: "C:\\app\\dist\\preload\\app.cjs",
      additionalArguments: [`${API_BASE_URL_ARG_PREFIX}http://127.0.0.1:8010`],
    });
  });

  it("blocks external navigations and redirects and denies all window.open popups", () => {
    const listeners = new Map<string, (event: { preventDefault(): void }, url: string) => void>();
    let openHandler: ((details: { url: string }) => { action: "deny" }) | undefined;
    const webContents: ElectronWebContents = {
      on: (event, listener) => { listeners.set(event, listener); },
      setWindowOpenHandler: handler => { openHandler = handler; },
    };
    attachWindowNavigationGuards(webContents, "http://127.0.0.1:3001");

    expect(listeners.has("will-navigate")).toBe(true);
    expect(listeners.has("will-redirect")).toBe(true);

    for (const eventName of ["will-navigate", "will-redirect"] as const) {
      const listener = listeners.get(eventName)!;
      const allowed = { preventDefault: vi.fn() };
      listener(allowed, "http://127.0.0.1:3001/#/screenshots");
      expect(allowed.preventDefault).not.toHaveBeenCalled();

      for (const blockedUrl of [
        "https://example.com/",
        "http://127.0.0.1:8001/api/v1/projects",
        "file:///C:/temp/test.html",
        "javascript:alert(1)",
      ]) {
        const blocked = { preventDefault: vi.fn() };
        listener(blocked, blockedUrl);
        expect(blocked.preventDefault).toHaveBeenCalledTimes(1);
      }
    }

    expect(isAllowedNavigationUrl("http://127.0.0.1:3001/", "http://127.0.0.1:3001")).toBe(true);
    expect(isAllowedNavigationUrl("https://evil.example/", "http://127.0.0.1:3001")).toBe(false);
    expect(openHandler!({ url: "https://example.com" })).toEqual({ action: "deny" });
    expect(openHandler!({ url: "http://127.0.0.1:3001/" })).toEqual({ action: "deny" });
  });

  it("reports backend /ready status for 200, non-2xx, and network errors", async () => {
    const config = resolveAppConfig({});
    const fixedNow = () => new Date("2026-11-29T15:00:00.000Z");

    const okFetcher = vi.fn<typeof fetch>().mockResolvedValue(Response.json({ status: "ok" }, { status: 200 }));
    await expect(checkBackendReady(config, okFetcher, 1000, fixedNow)).resolves.toEqual({
      mode: "desktop-app",
      frontendUrl: "http://127.0.0.1:3001/",
      apiBaseUrl: "http://127.0.0.1:8001",
      backendReady: true,
      backendState: "ready",
      backendStatusCode: 200,
      backendError: null,
      checkedAt: "2026-11-29T15:00:00.000Z",
    });
    expect(okFetcher).toHaveBeenCalledWith("http://127.0.0.1:8001/ready", expect.objectContaining({ method: "GET", cache: "no-store" }));

    const downFetcher = vi.fn<typeof fetch>().mockResolvedValue(new Response("db down", { status: 503 }));
    await expect(checkBackendReady(config, downFetcher, 1000, fixedNow)).resolves.toMatchObject({
      backendReady: false,
      backendState: "unavailable",
      backendStatusCode: 503,
      backendError: "HTTP 503",
    });

    const errFetcher = vi.fn<typeof fetch>().mockRejectedValue(new TypeError("ECONNREFUSED"));
    await expect(checkBackendReady(config, errFetcher, 1000, fixedNow)).resolves.toMatchObject({
      backendReady: false,
      backendState: "unavailable",
      backendStatusCode: null,
      backendError: "Backend /ready 연결 실패",
    });
  });

  it("authorizes qa:status IPC only for the configured frontend origin", async () => {
    const config = resolveAppConfig({ QA_FRONTEND_URL: "http://127.0.0.1:3001" });
    const fetcher = vi.fn<typeof fetch>().mockResolvedValue(Response.json({ status: "ok" }, { status: 200 }));
    const handler = createStatusHandler(config, { fetcher });

    await expect(handler({ senderFrame: { url: "http://127.0.0.1:3001/#/projects" } })).resolves.toMatchObject({
      backendReady: true,
      apiBaseUrl: "http://127.0.0.1:8001",
    });

    for (const badEvent of [
      {} as ElectronIpcInvokeEvent,
      { senderFrame: null },
      { senderFrame: { url: "https://example.com/" } },
      { senderFrame: { url: "http://127.0.0.1:9999/" } },
    ]) {
      await expect(handler(badEvent)).rejects.toThrow("Unauthorized desktop status sender");
    }
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it("wires ipcMain, BrowserWindow, navigation guards, loadURL and quit lifecycle", async () => {
    const handlers = new Map<string, (event: ElectronIpcInvokeEvent) => Promise<unknown>>();
    let closedListener: (() => void) | undefined;
    let capturedOptions: ElectronBrowserWindowOptions | undefined;
    const loadURL = vi.fn().mockResolvedValue(undefined);
    const quit = vi.fn();
    const webContents: ElectronWebContents = {
      on: vi.fn(),
      setWindowOpenHandler: vi.fn(),
    };
    class FakeBrowserWindow implements ElectronBrowserWindow {
      readonly webContents = webContents;
      constructor(options: ElectronBrowserWindowOptions) { capturedOptions = options; }
      loadURL = loadURL;
    }
    const electron: ElectronModule = {
      app: {
        whenReady: () => Promise.resolve(),
        on: (_event, listener) => { closedListener = listener; },
        quit,
      },
      ipcMain: {
        handle: (channel, listener) => { handlers.set(channel, listener); },
      },
      BrowserWindow: FakeBrowserWindow,
    };
    const fetcher = vi.fn<typeof fetch>().mockResolvedValue(Response.json({ ok: true }, { status: 200 }));

    const started = await startDesktopApp(electron, {
      env: { QA_FRONTEND_URL: "http://127.0.0.1:3001", QA_API_BASE_URL: "http://127.0.0.1:8005" },
      preloadPath: "C:\\preload\\app.cjs",
      fetcher,
      platform: "win32",
      windowBoundsFile: null,
    });

    expect(started.config.apiBaseUrl).toBe("http://127.0.0.1:8005");
    expect(capturedOptions?.webPreferences.preload).toBe("C:\\preload\\app.cjs");
    expect(loadURL).toHaveBeenCalledWith("http://127.0.0.1:3001/");
    expect(handlers.has(QA_STATUS_CHANNEL)).toBe(true);
    await expect(handlers.get(QA_STATUS_CHANNEL)!({ senderFrame: { url: "http://127.0.0.1:3001/" } })).resolves.toMatchObject({
      backendReady: true,
      apiBaseUrl: "http://127.0.0.1:8005",
    });

    closedListener!();
    expect(quit).toHaveBeenCalledTimes(1);
  });
});

describe("desktop local Electron preload bridge", () => {
  it("resolves valid loopback apiBaseUrl from argv and rejects unsafe values", () => {
    expect(resolveApiBaseUrl(["electron", "--qa-api-base-url=http://127.0.0.1:8011/v1"])).toBe("http://127.0.0.1:8011");
    expect(resolveApiBaseUrl(["electron", "--qa-api-base-url=http://localhost:8012"])).toBe("http://localhost:8012");
    expect(resolveApiBaseUrl(["electron", "--qa-api-base-url=https://evil.example"])).toBe(DEFAULT_API_BASE_URL);
    expect(resolveApiBaseUrl(["electron", "--qa-api-base-url=http://user:pass@127.0.0.1:8011"])).toBe(DEFAULT_API_BASE_URL);
    expect(resolveApiBaseUrl(["electron"])).toBe(DEFAULT_API_BASE_URL);
  });

  it("exposes a frozen minimal qaDesktop whitelist with fixed qa:status channel only", async () => {
    const status = {
      mode: "desktop-app" as const,
      frontendUrl: "http://127.0.0.1:3001/",
      apiBaseUrl: "http://127.0.0.1:8015",
      backendReady: true,
      backendState: "ready" as const,
      backendStatusCode: 200,
      backendError: null,
      checkedAt: "2026-11-29T15:00:00.000Z",
    };
    const invoke = vi.fn().mockResolvedValue(status);
    const exposeInMainWorld = vi.fn();

    const bridge = installDesktopAppBridge(
      { contextBridge: { exposeInMainWorld }, ipcRenderer: { invoke } },
      ["electron", "--qa-api-base-url=http://127.0.0.1:8015"],
    );

    expect(exposeInMainWorld).toHaveBeenCalledWith("qaDesktop", bridge);
    expect(Object.isFrozen(bridge)).toBe(true);
    expect(Object.keys(bridge).sort()).toEqual(["apiBaseUrl", "getStatus"]);
    expect(bridge.apiBaseUrl).toBe("http://127.0.0.1:8015");
    await expect(bridge.getStatus()).resolves.toEqual(status);
    expect(invoke).toHaveBeenCalledWith(QA_STATUS_CHANNEL);

    const direct = createDesktopBridge({ invoke }, []);
    expect(direct.apiBaseUrl).toBe(DEFAULT_API_BASE_URL);
  });

  it("runs compiled dist/preload/app.cjs in a sandbox without exports/module and remains Node-requirable", async () => {
    const preloadCjs = resolve(__dirname, "../../desktop/dist/preload/app.cjs");
    const buildAppScript = resolve(__dirname, "../../desktop/scripts/build-app.mjs");
    if (!existsSync(preloadCjs)) {
      execFileSync(process.execPath, [buildAppScript], { stdio: "pipe" });
    }
    const source = readFileSync(preloadCjs, "utf8");

    const status = {
      mode: "desktop-app" as const,
      frontendUrl: "http://127.0.0.1:3001/",
      apiBaseUrl: "http://127.0.0.1:8022",
      backendReady: true,
      backendState: "ready" as const,
      backendStatusCode: 200,
      backendError: null,
      checkedAt: "2026-11-29T15:00:00.000Z",
    };
    const invoke = vi.fn().mockResolvedValue(status);
    let exposedKey = "";
    let exposedBridge: { apiBaseUrl: string; getStatus(): Promise<typeof status> } | undefined;
    const exposeInMainWorld = vi.fn((key: string, api: { apiBaseUrl: string; getStatus(): Promise<typeof status> }) => {
      exposedKey = key;
      exposedBridge = api;
    });

    // Simulate Electron sandbox: true preload (no exports/module globals).
    const sandboxContext = {
      URL,
      process: {
        versions: { electron: "45.2.1" },
        type: "renderer",
        argv: ["electron", "--qa-api-base-url=http://127.0.0.1:8022"],
      },
      require: (id: string) => {
        if (id !== "electron") throw new Error(`Unexpected sandbox require: ${id}`);
        return { contextBridge: { exposeInMainWorld }, ipcRenderer: { invoke } };
      },
    };
    vm.runInNewContext(source, sandboxContext, { filename: "dist/preload/app.cjs" });

    expect(exposedKey).toBe("qaDesktop");
    expect(exposedBridge).toBeDefined();
    expect(Object.isFrozen(exposedBridge)).toBe(true);
    expect(exposedBridge!.apiBaseUrl).toBe("http://127.0.0.1:8022");
    await expect(exposedBridge!.getStatus()).resolves.toEqual(status);
    expect(invoke).toHaveBeenCalledWith(QA_STATUS_CHANNEL);
    expect("exports" in sandboxContext).toBe(false);

    // Also verify standard Node require compatibility.
    const nodeRequire = createRequire(__filename);
    delete nodeRequire.cache[preloadCjs];
    const required = nodeRequire(preloadCjs) as Record<string, unknown>;
    expect(typeof required.resolveApiBaseUrl).toBe("function");
    expect(typeof required.installDesktopAppBridge).toBe("function");
  });

  it("saves, clamps, restores, and maximizes BrowserWindow bounds safely (M4-4c)", async () => {
    const dir = mkdtempSync(join(tmpdir(), "qa-desktop-bounds-"));
    try {
      const boundsFile = windowBoundsPath(dir);
      const primaryDisplay = { workArea: { x: 0, y: 0, width: 1920, height: 1040 } };

      // Clamping enforces minimum dimensions and drops off-screen monitor coordinates.
      expect(clampWindowBounds({ x: 120, y: 80, width: 500, height: 400 }, [primaryDisplay])).toEqual({
        x: 120,
        y: 80,
        width: MIN_WINDOW_WIDTH,
        height: MIN_WINDOW_HEIGHT,
      });
      expect(clampWindowBounds({ x: 3500, y: 100, width: 1280, height: 800 }, [primaryDisplay])).toEqual({
        width: 1280,
        height: 800,
      });

      // Corrupt JSON falls back cleanly to null without throwing.
      writeFileSync(boundsFile, "{not-valid-json", "utf8");
      expect(loadWindowBounds(boundsFile, [primaryDisplay])).toBeNull();

      // Atomic save + reload roundtrip.
      expect(saveWindowBounds(boundsFile, { x: 80, y: 60, width: 1120, height: 760, maximized: true })).toBe(true);
      expect(loadWindowBounds(boundsFile, [primaryDisplay])).toEqual({
        x: 80,
        y: 60,
        width: 1120,
        height: 760,
        maximized: true,
      });

      // Full startDesktopApp wiring: restores saved geometry, calls maximize(), and persists on close.
      const windowListeners = new Map<string, () => void>();
      let capturedOptions: ElectronBrowserWindowOptions | undefined;
      let maximizeCalled = false;
      let currentBounds = { x: 80, y: 60, width: 1120, height: 760 };
      let maximized = true;
      let minimized = false;

      class FakeWindow implements ElectronBrowserWindow {
        readonly webContents: ElectronWebContents = {
          on: vi.fn(),
          setWindowOpenHandler: vi.fn(),
        };
        constructor(options: ElectronBrowserWindowOptions) {
          capturedOptions = options;
        }
        loadURL = vi.fn().mockResolvedValue(undefined);
        getBounds = () => currentBounds;
        getNormalBounds = () => ({ x: 200, y: 120, width: 1024, height: 720 });
        isMaximized = () => maximized;
        isMinimized = () => minimized;
        maximize = () => { maximizeCalled = true; };
        on = (event: "resize" | "move" | "close", listener: () => void) => {
          windowListeners.set(event, listener);
        };
      }

      const fakeElectron: ElectronModule = {
        app: {
          whenReady: () => Promise.resolve(),
          on: vi.fn(),
          quit: vi.fn(),
        },
        ipcMain: { handle: vi.fn() },
        BrowserWindow: FakeWindow,
        screen: { getAllDisplays: () => [primaryDisplay] },
      };

      await startDesktopApp(fakeElectron, {
        env: { QA_FRONTEND_URL: "http://127.0.0.1:3001", QA_API_BASE_URL: "http://127.0.0.1:8001" },
        windowBoundsFile: boundsFile,
      });

      expect(capturedOptions).toMatchObject({ x: 80, y: 60, width: 1120, height: 760 });
      expect(maximizeCalled).toBe(true);

      // Minimizing from maximized and closing retains both normal geometry and maximized: true.
      minimized = true;
      currentBounds = { x: -32000, y: -32000, width: 160, height: 28 };
      windowListeners.get("close")?.();
      expect(loadWindowBounds(boundsFile, [primaryDisplay])).toEqual({
        x: 80,
        y: 60,
        width: 1120,
        height: 760,
        maximized: true,
      });

      // Unmaximize, move/resize, then minimize before closing — minimized coords must NOT overwrite normal bounds.
      minimized = false;
      maximized = false;
      currentBounds = { x: 200, y: 120, width: 1024, height: 720 };
      windowListeners.get("resize")?.();
      minimized = true;
      currentBounds = { x: -32000, y: -32000, width: 160, height: 28 };
      windowListeners.get("close")?.();

      expect(loadWindowBounds(boundsFile, [primaryDisplay])).toEqual({
        x: 200,
        y: 120,
        width: 1024,
        height: 720,
      });

      // Helper cleanup check when window lacks optional hooks.
      const noopCleanup = attachWindowBoundsPersistence(
        { webContents: { on: vi.fn(), setWindowOpenHandler: vi.fn() }, loadURL: vi.fn().mockResolvedValue(undefined) },
        boundsFile,
      );
      expect(() => noopCleanup()).not.toThrow();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
});
