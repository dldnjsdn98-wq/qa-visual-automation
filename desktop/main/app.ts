import { existsSync, lstatSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";
import {
  buildErrorHtml,
  buildSplashHtml,
  DesktopRuntimeSupervisor,
  resolveRuntimePaths,
  type DesktopRuntimeSupervisorOptions,
  type ManagedRuntimeStatus,
  type RuntimePathsConfig,
  type RuntimePhase,
  type RuntimePorts,
} from "./runtime-supervisor";

export type { ManagedRuntimeStatus, RuntimePhase } from "./runtime-supervisor";

export const DEFAULT_FRONTEND_URL = "http://127.0.0.1:3001";
export const DEFAULT_API_BASE_URL = "http://127.0.0.1:8001";
export const QA_STATUS_CHANNEL = "qa:status";
export const QA_RUNTIME_STATUS_CHANNEL = "qa:runtime-status";
export const QA_RESTART_BACKEND_CHANNEL = "qa:restart-backend";
export const QA_OPEN_PATH_CHANNEL = "qa:open-path";
export const QA_SELECT_INSTALLER_CHANNEL = "qa:select-installer-file";
export const API_BASE_URL_ARG_PREFIX = "--qa-api-base-url=";
export const WINDOW_BOUNDS_FILENAME = "window-bounds.json";
export const DEFAULT_WINDOW_WIDTH = 1440;
export const DEFAULT_WINDOW_HEIGHT = 900;
export const MIN_WINDOW_WIDTH = 960;
export const MIN_WINDOW_HEIGHT = 640;
export const MAX_WINDOW_WIDTH = 16384;
export const MAX_WINDOW_HEIGHT = 16384;
const MAX_WINDOW_BOUNDS_FILE_BYTES = 16384;
const MIN_VISIBLE_OVERLAP_X = 100;
const MIN_VISIBLE_OVERLAP_Y = 50;
const SPLASH_DATA_URL_PREFIX = "data:text/html;charset=utf-8,";

export interface DisplayWorkArea {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

export interface ElectronScreen {
  getAllDisplays(): ReadonlyArray<{ readonly workArea: DisplayWorkArea }>;
}

export interface SavedWindowBounds {
  readonly x?: number;
  readonly y?: number;
  readonly width: number;
  readonly height: number;
  readonly maximized?: boolean;
}

export type OpenPathTarget = "data" | "logs" | "project";

export interface OpenPathResult {
  readonly ok: boolean;
  readonly path: string;
  readonly error?: string;
}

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
  getBounds?(): { x: number; y: number; width: number; height: number };
  getNormalBounds?(): { x: number; y: number; width: number; height: number };
  isMaximized?(): boolean;
  isMinimized?(): boolean;
  maximize?(): void;
  on?(event: "resize" | "move" | "close", listener: () => void): void;
}

export interface ElectronBrowserWindowOptions {
  readonly x?: number;
  readonly y?: number;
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
  readonly isPackaged?: boolean;
  whenReady(): Promise<void>;
  on(event: "window-all-closed" | "before-quit", listener: (event?: { preventDefault(): void }) => void): void;
  quit(): void;
}

export interface ElectronIpcMain {
  handle(channel: string, listener: (event: ElectronIpcInvokeEvent, ...args: unknown[]) => Promise<unknown>): void;
}

/** The subset of DesktopRuntimeSupervisor used by the app shell (injectable for tests). */
export interface DesktopRuntimeController {
  readonly paths?: RuntimePathsConfig;
  allocatePorts(): Promise<RuntimePorts>;
  start(): Promise<ManagedRuntimeStatus>;
  restartBackend(): Promise<ManagedRuntimeStatus>;
  stop(): Promise<void>;
  getStatus(): ManagedRuntimeStatus;
}

type ConfigSource = DesktopAppConfig | (() => DesktopAppConfig);

function readConfig(source: ConfigSource): DesktopAppConfig {
  return typeof source === "function" ? source() : source;
}

export interface ElectronShell {
  openPath(path: string): Promise<string>;
}

export interface ElectronDialog {
  showOpenDialog(options: {
    title?: string;
    properties?: readonly string[];
    filters?: readonly { name: string; extensions: readonly string[] }[];
  }): Promise<{ canceled: boolean; filePaths: readonly string[] }>;
}

export interface ElectronModule {
  readonly app: ElectronAppRuntime;
  readonly ipcMain: ElectronIpcMain;
  readonly BrowserWindow: new (options: ElectronBrowserWindowOptions) => ElectronBrowserWindow;
  readonly shell?: ElectronShell;
  readonly dialog?: ElectronDialog;
  readonly screen?: ElectronScreen;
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

/**
 * URLs the main process itself may pass to `win.loadURL`: the configured frontend origin, plus the
 * self-contained startup splash / failure `data:text/html` pages built by the runtime supervisor.
 * Renderer-initiated navigations stay locked to `isAllowedNavigationUrl` (no data: URLs).
 */
export function isAllowedLoadUrl(targetUrl: string, allowedOrigin: string): boolean {
  if (typeof targetUrl !== "string") return false;
  if (targetUrl.startsWith(SPLASH_DATA_URL_PREFIX)) return true;
  return isAllowedNavigationUrl(targetUrl, allowedOrigin);
}

export function isAuthorizedStatusSender(event: ElectronIpcInvokeEvent | undefined, allowedOrigin: string): boolean {
  const senderUrl = event?.senderFrame?.url;
  return typeof senderUrl === "string" && isAllowedNavigationUrl(senderUrl, allowedOrigin);
}

export function configFromRuntimeStatus(status: Pick<ManagedRuntimeStatus, "frontendUrl" | "apiBaseUrl">): DesktopAppConfig {
  return resolveAppConfig({ QA_FRONTEND_URL: status.frontendUrl, QA_API_BASE_URL: status.apiBaseUrl });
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
  config: ConfigSource,
  options: { fetcher?: typeof fetch; timeoutMs?: number; now?: () => Date } = {},
): (event: ElectronIpcInvokeEvent) => Promise<DesktopAppStatus> {
  return async (event: ElectronIpcInvokeEvent) => {
    const current = readConfig(config);
    if (!isAuthorizedStatusSender(event, current.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    return checkBackendReady(current, options.fetcher ?? fetch, options.timeoutMs ?? 3000, options.now ?? (() => new Date()));
  };
}

export interface RuntimeHandlerOptions {
  /** Present only in managed all-in-one mode. */
  readonly supervisor?: DesktopRuntimeController | null;
  readonly fetcher?: typeof fetch;
  readonly timeoutMs?: number;
  readonly now?: () => Date;
}

async function unmanagedRuntimeStatus(config: DesktopAppConfig, options: RuntimeHandlerOptions): Promise<ManagedRuntimeStatus> {
  const status = await checkBackendReady(config, options.fetcher ?? fetch, options.timeoutMs ?? 3000, options.now ?? (() => new Date()));
  return Object.freeze({
    managed: false,
    phase: status.backendReady ? "ready" : "error",
    frontendUrl: status.frontendUrl,
    apiBaseUrl: status.apiBaseUrl,
    backendReady: status.backendReady,
    dbMode: "external",
    lastError: status.backendError,
    logsDir: null,
    updatedAt: status.checkedAt,
  });
}

export function createRuntimeStatusHandler(
  config: ConfigSource,
  options: RuntimeHandlerOptions = {},
): (event: ElectronIpcInvokeEvent) => Promise<ManagedRuntimeStatus> {
  return async (event: ElectronIpcInvokeEvent) => {
    const current = readConfig(config);
    if (!isAuthorizedStatusSender(event, current.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    if (options.supervisor) {
      return options.supervisor.getStatus();
    }
    return unmanagedRuntimeStatus(current, options);
  };
}

export function createRestartBackendHandler(
  config: ConfigSource,
  options: RuntimeHandlerOptions = {},
): (event: ElectronIpcInvokeEvent) => Promise<ManagedRuntimeStatus> {
  return async (event: ElectronIpcInvokeEvent) => {
    const current = readConfig(config);
    if (!isAuthorizedStatusSender(event, current.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    const supervisor = options.supervisor;
    if (!supervisor) {
      // Not managed: the shell does not own the backend process, report current status only.
      return unmanagedRuntimeStatus(current, options);
    }
    try {
      return await supervisor.restartBackend();
    } catch {
      return supervisor.getStatus();
    }
  };
}

export function createOpenPathHandler(
  config: ConfigSource,
  paths: RuntimePathsConfig,
  shell?: ElectronShell,
): (event: ElectronIpcInvokeEvent, target?: unknown) => Promise<OpenPathResult> {
  return async (event: ElectronIpcInvokeEvent, target?: unknown) => {
    const current = readConfig(config);
    if (!isAuthorizedStatusSender(event, current.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    if (target !== "data" && target !== "logs" && target !== "project") {
      throw new Error("Invalid openPath target");
    }
    const targetPath =
      target === "data" ? paths.appDataDir
      : target === "logs" ? paths.logsDir
      : (paths.repoRoot ?? paths.appDataDir);
    if (!targetPath || !existsSync(targetPath)) {
      return Object.freeze({ ok: false, path: targetPath, error: "Directory does not exist" });
    }
    const st = lstatSync(targetPath);
    if (st.isSymbolicLink() || !st.isDirectory()) {
      return Object.freeze({ ok: false, path: targetPath, error: "Target is not a regular directory" });
    }
    if (!shell?.openPath) {
      return Object.freeze({ ok: false, path: targetPath, error: "Shell openPath is unavailable" });
    }
    const err = await shell.openPath(targetPath);
    return Object.freeze(err ? { ok: false, path: targetPath, error: err } : { ok: true, path: targetPath });
  };
}

export function createSelectInstallerFileHandler(
  config: ConfigSource,
  dialog?: ElectronDialog,
): (event: ElectronIpcInvokeEvent) => Promise<string | null> {
  return async (event: ElectronIpcInvokeEvent) => {
    const current = readConfig(config);
    if (!isAuthorizedStatusSender(event, current.frontendOrigin)) {
      throw new Error("Unauthorized desktop status sender");
    }
    if (!dialog?.showOpenDialog) {
      return null;
    }
    const result = await dialog.showOpenDialog({
      title: "모바일 앱 설치 파일 선택 (.apk / .ipa)",
      properties: ["openFile"],
      filters: [{ name: "Mobile App Packages", extensions: ["apk", "ipa"] }],
    });
    if (result.canceled || !result.filePaths.length) {
      return null;
    }
    const chosen = result.filePaths[0];
    if (typeof chosen !== "string" || !chosen.trim() || chosen.includes("\0")) {
      return null;
    }
    const lower = chosen.toLowerCase();
    if (!lower.endsWith(".apk") && !lower.endsWith(".ipa")) {
      return null;
    }
    try {
      const st = lstatSync(chosen);
      if (st.isSymbolicLink() || !st.isFile()) {
        return null;
      }
    } catch {
      return null;
    }
    return chosen;
  };
}

export function windowBoundsPath(appDataDir: string): string {
  return resolve(appDataDir, WINDOW_BOUNDS_FILENAME);
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value);
}

function workAreaOverlap(
  bounds: { x: number; y: number; width: number; height: number },
  area: DisplayWorkArea,
): { overlapX: number; overlapY: number; titlebarVisible: boolean } {
  const overlapX = Math.min(bounds.x + bounds.width, area.x + area.width) - Math.max(bounds.x, area.x);
  const overlapY = Math.min(bounds.y + bounds.height, area.y + area.height) - Math.max(bounds.y, area.y);
  // Titlebar top must not be lost far above the display workArea top edge.
  const titlebarVisible = bounds.y >= area.y - 20 && bounds.y < area.y + area.height - 30;
  return { overlapX, overlapY, titlebarVisible };
}

export function clampWindowBounds(
  raw: unknown,
  displays?: ReadonlyArray<{ readonly workArea: DisplayWorkArea }>,
): SavedWindowBounds | null {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const candidate = raw as Record<string, unknown>;
  if (!isFiniteNumber(candidate.width) || !isFiniteNumber(candidate.height)) return null;
  let width = Math.min(MAX_WINDOW_WIDTH, Math.max(MIN_WINDOW_WIDTH, Math.round(candidate.width)));
  let height = Math.min(MAX_WINDOW_HEIGHT, Math.max(MIN_WINDOW_HEIGHT, Math.round(candidate.height)));
  const hasPosition = isFiniteNumber(candidate.x) && isFiniteNumber(candidate.y);
  let x = hasPosition ? Math.round(candidate.x as number) : undefined;
  let y = hasPosition ? Math.round(candidate.y as number) : undefined;
  const maximized = candidate.maximized === true;

  const validDisplays = (displays ?? []).filter(
    d => d?.workArea && isFiniteNumber(d.workArea.x) && isFiniteNumber(d.workArea.y) && isFiniteNumber(d.workArea.width) && isFiniteNumber(d.workArea.height) && d.workArea.width > 0 && d.workArea.height > 0,
  );
  if (validDisplays.length > 0) {
    if (x !== undefined && y !== undefined) {
      const matched = validDisplays.find(d => {
        const { overlapX, overlapY, titlebarVisible } = workAreaOverlap({ x: x!, y: y!, width, height }, d.workArea);
        return titlebarVisible && overlapX >= Math.min(MIN_VISIBLE_OVERLAP_X, d.workArea.width) && overlapY >= Math.min(MIN_VISIBLE_OVERLAP_Y, d.workArea.height);
      });
      if (matched) {
        if (matched.workArea.width >= MIN_WINDOW_WIDTH) width = Math.min(width, Math.round(matched.workArea.width));
        if (matched.workArea.height >= MIN_WINDOW_HEIGHT) height = Math.min(height, Math.round(matched.workArea.height));
      } else {
        // Saved display was likely disconnected; drop coordinates so Electron centers on the primary monitor.
        x = undefined;
        y = undefined;
        const primary = validDisplays[0].workArea;
        if (primary.width >= MIN_WINDOW_WIDTH) width = Math.min(width, Math.round(primary.width));
        if (primary.height >= MIN_WINDOW_HEIGHT) height = Math.min(height, Math.round(primary.height));
      }
    } else {
      const primary = validDisplays[0].workArea;
      if (primary.width >= MIN_WINDOW_WIDTH) width = Math.min(width, Math.round(primary.width));
      if (primary.height >= MIN_WINDOW_HEIGHT) height = Math.min(height, Math.round(primary.height));
    }
  }

  return Object.freeze({
    ...(x !== undefined && y !== undefined ? { x, y } : {}),
    width,
    height,
    ...(maximized ? { maximized: true } : {}),
  });
}

export function loadWindowBounds(
  boundsFile: string,
  displays?: ReadonlyArray<{ readonly workArea: DisplayWorkArea }>,
): SavedWindowBounds | null {
  if (!boundsFile || !existsSync(boundsFile)) return null;
  try {
    const st = lstatSync(boundsFile);
    if (st.isSymbolicLink() || !st.isFile() || st.size <= 0 || st.size > MAX_WINDOW_BOUNDS_FILE_BYTES) {
      return null;
    }
    const parsed: unknown = JSON.parse(readFileSync(boundsFile, "utf8"));
    return clampWindowBounds(parsed, displays);
  } catch {
    return null;
  }
}

export function saveWindowBounds(boundsFile: string, bounds: SavedWindowBounds): boolean {
  const sanitized = clampWindowBounds(bounds);
  if (!boundsFile || !sanitized) return false;
  let tmpPath: string | null = null;
  try {
    if (existsSync(boundsFile)) {
      const st = lstatSync(boundsFile);
      if (st.isSymbolicLink() || !st.isFile()) return false;
    }
    mkdirSync(dirname(boundsFile), { recursive: true });
    tmpPath = `${boundsFile}.${process.pid}.${Date.now()}.${Math.random().toString(36).slice(2, 8)}.tmp`;
    writeFileSync(tmpPath, `${JSON.stringify(sanitized, null, 2)}\n`, { encoding: "utf8", mode: 0o600, flag: "wx" });
    renameSync(tmpPath, boundsFile);
    tmpPath = null;
    return true;
  } catch {
    if (tmpPath) {
      try { rmSync(tmpPath, { force: true }); } catch { /* ignore cleanup error */ }
    }
    return false;
  }
}

export function attachWindowBoundsPersistence(
  win: ElectronBrowserWindow,
  boundsFile: string,
  options: { debounceMs?: number; initialBounds?: SavedWindowBounds | null } = {},
): () => void {
  if (!boundsFile || typeof win.on !== "function" || typeof win.getBounds !== "function") {
    return () => undefined;
  }
  const debounceMs = options.debounceMs ?? 250;
  let lastNormalBounds: SavedWindowBounds | null = options.initialBounds
    ? Object.freeze({
      ...(options.initialBounds.x !== undefined && options.initialBounds.y !== undefined
        ? { x: options.initialBounds.x, y: options.initialBounds.y }
        : {}),
      width: options.initialBounds.width,
      height: options.initialBounds.height,
    })
    : null;
  let lastMaximized = options.initialBounds?.maximized === true;
  let timer: ReturnType<typeof setTimeout> | null = null;

  const readNormalBounds = (): SavedWindowBounds | null => {
    const raw = typeof win.getNormalBounds === "function" ? win.getNormalBounds() : win.getBounds?.();
    return clampWindowBounds(raw);
  };

  const captureCurrent = (): SavedWindowBounds | null => {
    try {
      if (win.isMinimized?.()) {
        return lastNormalBounds ? Object.freeze({ ...lastNormalBounds, ...(lastMaximized ? { maximized: true } : {}) }) : null;
      }
      const maximized = win.isMaximized?.() === true;
      lastMaximized = maximized;
      if (maximized) {
        const normal = typeof win.getNormalBounds === "function" ? clampWindowBounds(win.getNormalBounds()) : lastNormalBounds;
        const base = normal ?? lastNormalBounds ?? clampWindowBounds(win.getBounds?.());
        if (normal) lastNormalBounds = normal;
        return base ? Object.freeze({ ...base, maximized: true }) : null;
      }
      const current = readNormalBounds();
      if (current) {
        lastNormalBounds = current;
        return current;
      }
      return lastNormalBounds;
    } catch {
      return lastNormalBounds;
    }
  };

  const flush = () => {
    if (timer !== null) {
      clearTimeout(timer);
      timer = null;
    }
    const payload = captureCurrent();
    if (payload) saveWindowBounds(boundsFile, payload);
  };

  const schedule = () => {
    // Track normal bounds & maximized state eagerly so minimize+close retains both.
    if (!win.isMinimized?.()) {
      try {
        lastMaximized = win.isMaximized?.() === true;
        if (!lastMaximized || typeof win.getNormalBounds === "function") {
          const normal = readNormalBounds();
          if (normal) lastNormalBounds = normal;
        }
      } catch { /* ignore transient window query failure */ }
    }
    if (timer !== null) clearTimeout(timer);
    timer = setTimeout(() => {
      timer = null;
      const payload = captureCurrent();
      if (payload) saveWindowBounds(boundsFile, payload);
    }, debounceMs);
  };

  win.on("resize", schedule);
  win.on("move", schedule);
  win.on("close", flush);
  return () => {
    if (timer !== null) {
      clearTimeout(timer);
      timer = null;
    }
  };
}

export function createBrowserWindowOptions(
  config: DesktopAppConfig,
  preloadPath: string,
  savedBounds: SavedWindowBounds | null = null,
): ElectronBrowserWindowOptions {
  const validBounds = savedBounds ? clampWindowBounds(savedBounds) : null;
  return Object.freeze({
    ...(validBounds && validBounds.x !== undefined && validBounds.y !== undefined ? { x: validBounds.x, y: validBounds.y } : {}),
    width: validBounds?.width ?? DEFAULT_WINDOW_WIDTH,
    height: validBounds?.height ?? DEFAULT_WINDOW_HEIGHT,
    minWidth: MIN_WINDOW_WIDTH,
    minHeight: MIN_WINDOW_HEIGHT,
    title: "QA Visual Automation",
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

export function attachWindowNavigationGuards(webContents: ElectronWebContents, allowedOrigin: string | (() => string)): void {
  const guard = (navEvent: { preventDefault(): void }, targetUrl: string) => {
    const origin = typeof allowedOrigin === "function" ? allowedOrigin() : allowedOrigin;
    if (!isAllowedNavigationUrl(targetUrl, origin)) {
      navEvent.preventDefault();
    }
  };
  webContents.on("will-navigate", guard);
  webContents.on("will-redirect", guard);
  webContents.setWindowOpenHandler(() => ({ action: "deny" }));
}

export interface StartDesktopAppOptions {
  env?: Readonly<Record<string, string | undefined>>;
  preloadPath?: string;
  fetcher?: typeof fetch;
  timeoutMs?: number;
  now?: () => Date;
  platform?: NodeJS.Platform;
  /** Force managed all-in-one mode (otherwise `QA_MANAGED_RUNTIME=1` enables it). */
  managedRuntime?: boolean;
  /** Injected runtime controller (managed mode); defaults to a new DesktopRuntimeSupervisor. */
  supervisor?: DesktopRuntimeController;
  /** Extra options for the default DesktopRuntimeSupervisor. */
  supervisorOptions?: DesktopRuntimeSupervisorOptions;
  /** Override window bounds JSON path (pass `null` to disable bounds persistence). */
  windowBoundsFile?: string | null;
}

export interface StartedDesktopApp {
  readonly window: ElectronBrowserWindow;
  readonly config: DesktopAppConfig;
  readonly managed?: boolean;
  readonly supervisor?: DesktopRuntimeController;
  readonly runtimeStatus?: ManagedRuntimeStatus;
}

export function isManagedRuntimeRequested(options: Pick<StartDesktopAppOptions, "env" | "managedRuntime"> = {}): boolean {
  if (options.managedRuntime !== undefined) return options.managedRuntime === true;
  return (options.env ?? process.env).QA_MANAGED_RUNTIME === "1";
}

async function loadAllowedUrl(win: ElectronBrowserWindow, url: string, allowedOrigin: string): Promise<void> {
  if (!isAllowedLoadUrl(url, allowedOrigin)) {
    throw new Error("Refusing to load a non-loopback or unexpected URL in the desktop window");
  }
  await win.loadURL(url);
}

async function startManagedDesktopApp(electron: ElectronModule, options: StartDesktopAppOptions): Promise<StartedDesktopApp> {
  const env = options.env ?? process.env;
  const preloadPath = options.preloadPath ?? resolve(__dirname, "../preload/app.cjs");
  const platform = options.platform ?? process.platform;
  let win: ElectronBrowserWindow | null = null;
  let splashActive = false;
  let lastSplashPhase: RuntimePhase | null = null;
  // Managed mode owns the frontend/API origins; QA_FRONTEND_URL/QA_API_BASE_URL are not used.
  let activeConfig: DesktopAppConfig = resolveAppConfig({});
  const getConfig = () => activeConfig;
  const userOnStatusChange = options.supervisorOptions?.onStatusChange;
  const handleStatusChange = (nextStatus: ManagedRuntimeStatus) => {
    userOnStatusChange?.(nextStatus);
    if (!splashActive || !win || nextStatus.phase === lastSplashPhase) return;
    if (nextStatus.phase === "starting-db" || nextStatus.phase === "starting-backend" || nextStatus.phase === "starting-web") {
      lastSplashPhase = nextStatus.phase;
      void loadAllowedUrl(win, buildSplashHtml(nextStatus), activeConfig.frontendOrigin).catch(() => undefined);
    }
  };
  const supervisor: DesktopRuntimeController = options.supervisor ?? new DesktopRuntimeSupervisor({
    env,
    platform,
    packaged: electron.app.isPackaged === true,
    fetcher: options.fetcher,
    now: options.now,
    ...options.supervisorOptions,
    onStatusChange: handleStatusChange,
  });
  const runtimePaths = supervisor.paths ?? options.supervisorOptions?.paths ?? resolveRuntimePaths({
    env,
    platform,
    packaged: electron.app.isPackaged === true,
  });
  const handlerOptions = { supervisor, fetcher: options.fetcher, timeoutMs: options.timeoutMs, now: options.now };

  electron.ipcMain.handle(QA_STATUS_CHANNEL, createStatusHandler(getConfig, handlerOptions));
  electron.ipcMain.handle(QA_RUNTIME_STATUS_CHANNEL, createRuntimeStatusHandler(getConfig, handlerOptions));
  electron.ipcMain.handle(QA_RESTART_BACKEND_CHANNEL, createRestartBackendHandler(getConfig, handlerOptions));
  electron.ipcMain.handle(QA_OPEN_PATH_CHANNEL, createOpenPathHandler(getConfig, runtimePaths, electron.shell));
  electron.ipcMain.handle(QA_SELECT_INSTALLER_CHANNEL, createSelectInstallerFileHandler(getConfig, electron.dialog));
  electron.app.on("window-all-closed", () => {
    if (platform !== "darwin") {
      electron.app.quit();
    }
  });
  let cleanupStarted = false;
  let cleanupDone = false;
  electron.app.on("before-quit", quitEvent => {
    if (cleanupDone) return;
    // Hold the quit until the child process trees are stopped, then quit again.
    quitEvent?.preventDefault();
    if (cleanupStarted) return;
    cleanupStarted = true;
    void Promise.resolve()
      .then(() => supervisor.stop())
      .catch((error: unknown) => {
        console.error("Failed to stop managed runtime:", error instanceof Error ? error.message : String(error));
      })
      .finally(() => {
        cleanupDone = true;
        electron.app.quit();
      });
  });

  await electron.app.whenReady();

  let portError: string | null = null;
  try {
    await supervisor.allocatePorts();
    activeConfig = configFromRuntimeStatus(supervisor.getStatus());
  } catch (error) {
    portError = error instanceof Error ? error.message : String(error);
  }

  // The window is created before any child process starts so the user gets immediate feedback;
  // ports are already known so the preload receives the final API origin.
  const boundsFile = options.windowBoundsFile === undefined ? windowBoundsPath(runtimePaths.appDataDir) : options.windowBoundsFile;
  const displays = electron.screen?.getAllDisplays?.();
  const savedBounds = boundsFile ? loadWindowBounds(boundsFile, displays) : null;
  win = new electron.BrowserWindow(createBrowserWindowOptions(activeConfig, preloadPath, savedBounds));
  if (savedBounds?.maximized && typeof win.maximize === "function") {
    win.maximize();
  }
  if (boundsFile) {
    attachWindowBoundsPersistence(win, boundsFile, { initialBounds: savedBounds });
  }
  attachWindowNavigationGuards(win.webContents, () => activeConfig.frontendOrigin);

  const showError = async (status: ManagedRuntimeStatus): Promise<StartedDesktopApp> => {
    splashActive = false;
    await loadAllowedUrl(win!, buildErrorHtml(status), activeConfig.frontendOrigin);
    return { window: win!, config: activeConfig, managed: true, supervisor, runtimeStatus: status };
  };

  if (portError !== null) {
    return showError(Object.freeze({ ...supervisor.getStatus(), phase: "error" as const, backendReady: false, lastError: portError }));
  }

  const initialStatus = supervisor.getStatus();
  lastSplashPhase = initialStatus.phase;
  splashActive = true;
  await loadAllowedUrl(win, buildSplashHtml(initialStatus), activeConfig.frontendOrigin);

  let status: ManagedRuntimeStatus;
  try {
    status = await supervisor.start();
  } catch (error) {
    const current = supervisor.getStatus();
    const message = error instanceof Error ? error.message : String(error);
    return showError(current.phase === "error" ? current : Object.freeze({ ...current, phase: "error" as const, lastError: current.lastError ?? message }));
  }
  splashActive = false;
  try {
    activeConfig = configFromRuntimeStatus(status);
    await loadAllowedUrl(win, status.frontendUrl, activeConfig.frontendOrigin);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return showError(Object.freeze({ ...supervisor.getStatus(), phase: "error" as const, lastError: message }));
  }
  return { window: win, config: activeConfig, managed: true, supervisor, runtimeStatus: status };
}

export async function startDesktopApp(
  electron: ElectronModule,
  options: StartDesktopAppOptions = {},
): Promise<StartedDesktopApp> {
  if (isManagedRuntimeRequested(options)) {
    return startManagedDesktopApp(electron, options);
  }
  const env = options.env ?? process.env;
  const config = resolveAppConfig(env);
  const preloadPath = options.preloadPath ?? resolve(__dirname, "../preload/app.cjs");
  const platform = options.platform ?? process.platform;
  const runtimePaths = resolveRuntimePaths({ env, platform, packaged: electron.app.isPackaged === true });

  const handlerOptions = { fetcher: options.fetcher, timeoutMs: options.timeoutMs, now: options.now };
  electron.ipcMain.handle(QA_STATUS_CHANNEL, createStatusHandler(config, handlerOptions));
  electron.ipcMain.handle(QA_RUNTIME_STATUS_CHANNEL, createRuntimeStatusHandler(config, handlerOptions));
  electron.ipcMain.handle(QA_RESTART_BACKEND_CHANNEL, createRestartBackendHandler(config, handlerOptions));
  electron.ipcMain.handle(QA_OPEN_PATH_CHANNEL, createOpenPathHandler(config, runtimePaths, electron.shell));
  electron.ipcMain.handle(QA_SELECT_INSTALLER_CHANNEL, createSelectInstallerFileHandler(config, electron.dialog));
  electron.app.on("window-all-closed", () => {
    if (platform !== "darwin") {
      electron.app.quit();
    }
  });

  await electron.app.whenReady();
  const boundsFile = options.windowBoundsFile === undefined ? windowBoundsPath(runtimePaths.appDataDir) : options.windowBoundsFile;
  const displays = electron.screen?.getAllDisplays?.();
  const savedBounds = boundsFile ? loadWindowBounds(boundsFile, displays) : null;
  const win = new electron.BrowserWindow(createBrowserWindowOptions(config, preloadPath, savedBounds));
  if (savedBounds?.maximized && typeof win.maximize === "function") {
    win.maximize();
  }
  if (boundsFile) {
    attachWindowBoundsPersistence(win, boundsFile, { initialBounds: savedBounds });
  }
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
