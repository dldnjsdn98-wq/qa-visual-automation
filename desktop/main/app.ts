import { createRequire } from "node:module";
import { resolve } from "node:path";

export const DEFAULT_FRONTEND_URL = "http://127.0.0.1:3001";
export const DEFAULT_API_BASE_URL = "http://127.0.0.1:8001";
export const QA_STATUS_CHANNEL = "qa:status";
export const API_BASE_URL_ARG_PREFIX = "--qa-api-base-url=";

export interface DesktopAppConfig {
  readonly frontendUrl: string;
  readonly frontendOrigin: string;
  readonly apiBaseUrl: string;
  readonly apiOrigin: string;
}

export type DesktopBackendState = "ready" | "unavailable";

export interface DesktopAppStatus {
  readonly mode: "desktop-app";
  readonly frontendUrl: string;
  readonly apiBaseUrl: string;
  readonly backendReady: boolean;
  readonly backendState: DesktopBackendState;
  readonly backendStatusCode: number | null;
  readonly backendError: string | null;
  readonly checkedAt: string;
}

export interface ElectronIpcInvokeEvent {
  readonly senderFrame?: { readonly url?: string } | null;
}

export interface ElectronWebContents {
  on(event: "will-navigate" | "will-redirect", listener: (navEvent: { preventDefault(): void }, url: string) => void): void;
  setWindowOpenHandler(handler: (details: { url: string }) => { action: "deny" }): void;
}

export interface ElectronBrowserWindow {
  readonly webContents: ElectronWebContents;
  loadURL(url: string): Promise<void>;
}

export interface ElectronBrowserWindowOptions {
  readonly width: number;
  readonly height: number;
  readonly minWidth: number;
  readonly minHeight: number;
  readonly title: string;
  readonly webPreferences: {
    readonly contextIsolation: true;
    readonly nodeIntegration: false;
    readonly sandbox: true;
    readonly webSecurity: true;
    readonly allowRunningInsecureContent: false;
    readonly preload: string;
    readonly additionalArguments: readonly string[];
  };
}

export interface ElectronAppRuntime {
  whenReady(): Promise<void>;
  on(event: "window-all-closed", listener: () => void): void;
  quit(): void;
}

export interface ElectronIpcMain {
  handle(channel: string, listener: (event: ElectronIpcInvokeEvent) => Promise<DesktopAppStatus>): void;
}

export interface ElectronModule {
  readonly app: ElectronAppRuntime;
  readonly ipcMain: ElectronIpcMain;
  readonly BrowserWindow: new (options: ElectronBrowserWindowOptions) => ElectronBrowserWindow;
}

export function isLoopbackHost(hostname: string): boolean {
  const normalized = hostname.toLowerCase();
  return normalized === "127.0.0.1" || normalized === "localhost" || normalized === "::1" || normalized === "[::1]";
}

export function normalizeLoopbackUrl(raw: string | undefined, fallback: string, label: string, stripPath = false): { url: string; origin: string } {
  const candidate = (raw ?? "").trim() || fallback;
  let parsed: URL;
  try {
    parsed = new URL(candidate);
  } catch {
    throw new Error(`${label} must be a valid URL`);
  }
  if ((parsed.protocol !== "http:" && parsed.protocol !== "https:") || parsed.username || parsed.password || !isLoopbackHost(parsed.hostname)) {
    throw new Error(`${label} must use an http/https loopback origin without credentials`);
  }
  return {
    url: stripPath ? parsed.origin : parsed.href,
    origin: parsed.origin,
  };
}

export function resolveAppConfig(env: Readonly<Record<string, string | undefined>> = process.env): DesktopAppConfig {
  const frontend = normalizeLoopbackUrl(env.QA_FRONTEND_URL, DEFAULT_FRONTEND_URL, "QA_FRONTEND_URL", false);
  const api = normalizeLoopbackUrl(env.QA_API_BASE_URL, DEFAULT_API_BASE_URL, "QA_API_BASE_URL", true);
  return Object.freeze({
    frontendUrl: frontend.url,
    frontendOrigin: frontend.origin,
    apiBaseUrl: api.url,
    apiOrigin: api.origin,
  });
}

export function isAllowedNavigationUrl(targetUrl: string, allowedOrigin: string): boolean {
  try {
    const parsed = new URL(targetUrl);
    return (parsed.protocol === "http:" || parsed.protocol === "https:") &&
      !parsed.username && !parsed.password &&
      isLoopbackHost(parsed.hostname) &&
      parsed.origin === allowedOrigin;
  } catch {
    return false;
  }
}

export function isAuthorizedStatusSender(event: ElectronIpcInvokeEvent | undefined, allowedOrigin: string): boolean {
  const senderUrl = event?.senderFrame?.url;
  return typeof senderUrl === "string" && isAllowedNavigationUrl(senderUrl, allowedOrigin);
}

export async function checkBackendReady(
  config: Pick<DesktopAppConfig, "frontendUrl" | "apiBaseUrl">,
  fetcher: typeof fetch = fetch,
  timeoutMs = 3000,
  now: () => Date = () => new Date(),
): Promise<DesktopAppStatus> {
  const checkedAt = now().toISOString();
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetcher(new URL("/ready", config.apiBaseUrl).href, {
      method: "GET",
      cache: "no-store",
      signal: controller.signal,
    });
    if (response.ok) {
      return Object.freeze({
        mode: "desktop-app",
        frontendUrl: config.frontendUrl,
        apiBaseUrl: config.apiBaseUrl,
        backendReady: true,
        backendState: "ready",
        backendStatusCode: response.status,
        backendError: null,
        checkedAt,
      });
    }
    return Object.freeze({
      mode: "desktop-app",
      frontendUrl: config.frontendUrl,
      apiBaseUrl: config.apiBaseUrl,
      backendReady: false,
      backendState: "unavailable",
      backendStatusCode: response.status,
      backendError: `HTTP ${response.status}`,
      checkedAt,
    });
  } catch {
    return Object.freeze({
      mode: "desktop-app",
      frontendUrl: config.frontendUrl,
      apiBaseUrl: config.apiBaseUrl,
      backendReady: false,
      backendState: "unavailable",
      backendStatusCode: null,
      backendError: "Backend /ready 연결 실패",
      checkedAt,
    });
  } finally {
    clearTimeout(timer);
  }
}

export function createStatusHandler(
  config: DesktopAppConfig,
  options: { fetcher?: typeof fetch; timeoutMs?: number; now?: () => Date } = {},
): (event: ElectronIpcInvokeEvent) => Promise<DesktopAppStatus> {
  return async (event: ElectronIpcInvokeEvent) => {
    if (!isAuthorizedStatusSender(event, config.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    return checkBackendReady(config, options.fetcher ?? fetch, options.timeoutMs ?? 3000, options.now ?? (() => new Date()));
  };
}

export function createBrowserWindowOptions(config: DesktopAppConfig, preloadPath: string): ElectronBrowserWindowOptions {
  return Object.freeze({
    width: 1440,
    height: 900,
    minWidth: 960,
    minHeight: 640,
    title: "Game Multilingual QA",
    webPreferences: Object.freeze({
      contextIsolation: true as const,
      nodeIntegration: false as const,
      sandbox: true as const,
      webSecurity: true as const,
      allowRunningInsecureContent: false as const,
      preload: preloadPath,
      additionalArguments: Object.freeze([`${API_BASE_URL_ARG_PREFIX}${config.apiOrigin}`]),
    }),
  });
}

export function attachWindowNavigationGuards(webContents: ElectronWebContents, allowedOrigin: string): void {
  const guard = (navEvent: { preventDefault(): void }, targetUrl: string) => {
    if (!isAllowedNavigationUrl(targetUrl, allowedOrigin)) {
      navEvent.preventDefault();
    }
  };
  webContents.on("will-navigate", guard);
  webContents.on("will-redirect", guard);
  webContents.setWindowOpenHandler(() => ({ action: "deny" }));
}

export async function startDesktopApp(
  electron: ElectronModule,
  options: {
    env?: Readonly<Record<string, string | undefined>>;
    preloadPath?: string;
    fetcher?: typeof fetch;
    timeoutMs?: number;
    now?: () => Date;
    platform?: NodeJS.Platform;
  } = {},
): Promise<{ readonly window: ElectronBrowserWindow; readonly config: DesktopAppConfig }> {
  const config = resolveAppConfig(options.env ?? process.env);
  const preloadPath = options.preloadPath ?? resolve(__dirname, "../preload/app.cjs");
  const platform = options.platform ?? process.platform;

  electron.ipcMain.handle(QA_STATUS_CHANNEL, createStatusHandler(config, {
    fetcher: options.fetcher,
    timeoutMs: options.timeoutMs,
    now: options.now,
  }));
  electron.app.on("window-all-closed", () => {
    if (platform !== "darwin") {
      electron.app.quit();
    }
  });

  await electron.app.whenReady();
  const win = new electron.BrowserWindow(createBrowserWindowOptions(config, preloadPath));
  attachWindowNavigationGuards(win.webContents, config.frontendOrigin);
  await win.loadURL(config.frontendUrl);
  return { window: win, config };
}

if (
  process.versions.electron &&
  (process as NodeJS.Process & { type?: string }).type === "browser" &&
  typeof require !== "undefined" &&
  require.main === module
) {
  const load = createRequire(__filename);
  const electron = load("electron") as ElectronModule;
  void startDesktopApp(electron).catch((error: unknown) => {
    console.error("Failed to start desktop app:", error instanceof Error ? error.message : String(error));
    process.exitCode = 1;
    electron.app.quit();
  });
}
