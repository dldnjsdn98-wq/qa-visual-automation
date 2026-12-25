// Standalone sandbox-compatible preload script for the local Electron app shell.
// Exposes only a frozen minimal whitelist on window.qaDesktop; never exposes raw ipcRenderer.
export const DEFAULT_API_BASE_URL = "http://127.0.0.1:8001";
export const QA_STATUS_CHANNEL = "qa:status";
export const QA_RUNTIME_STATUS_CHANNEL = "qa:runtime-status";
export const QA_RESTART_BACKEND_CHANNEL = "qa:restart-backend";
export const QA_OPEN_PATH_CHANNEL = "qa:open-path";
export const QA_SELECT_INSTALLER_CHANNEL = "qa:select-installer-file";
export const API_BASE_URL_ARG_PREFIX = "--qa-api-base-url=";

export type OpenPathTarget = "data" | "logs" | "project";

export interface OpenPathResult {
  readonly ok: boolean;
  readonly path: string;
  readonly error?: string;
}

// Kept in sync with desktop/main/runtime-supervisor.ts (the sandboxed preload cannot import local modules).
export type RuntimePhase =
  | "idle"
  | "starting-db"
  | "starting-backend"
  | "starting-web"
  | "ready"
  | "restarting"
  | "stopping"
  | "error";

export interface ManagedRuntimeStatus {
  readonly managed: boolean;
  readonly phase: RuntimePhase;
  readonly frontendUrl: string;
  readonly apiBaseUrl: string;
  readonly backendReady: boolean;
  readonly dbMode: "auto" | "embedded" | "external";
  readonly lastError: string | null;
  readonly logsDir: string | null;
  readonly updatedAt: string;
}

export interface DesktopAppStatus {
  readonly mode: "desktop-app";
  readonly frontendUrl: string;
  readonly apiBaseUrl: string;
  readonly backendReady: boolean;
  readonly backendState: "ready" | "unavailable";
  readonly backendStatusCode: number | null;
  readonly backendError: string | null;
  readonly checkedAt: string;
}

export interface QaDesktopBridge {
  readonly apiBaseUrl: string;
  getStatus(): Promise<DesktopAppStatus>;
  /** Present when runtime controls are enabled (always in the real Electron preload). */
  getRuntimeStatus?(): Promise<ManagedRuntimeStatus>;
  /** Present when runtime controls are enabled (always in the real Electron preload). */
  restartBackend?(): Promise<ManagedRuntimeStatus>;
  /** Present when runtime controls are enabled (always in the real Electron preload). */
  openPath?(target: OpenPathTarget): Promise<OpenPathResult>;
  /** Present when runtime controls are enabled (always in the real Electron preload). */
  selectInstallerFile?(): Promise<string | null>;
}

export interface QaDesktopRuntimeBridge extends QaDesktopBridge {
  getRuntimeStatus(): Promise<ManagedRuntimeStatus>;
  restartBackend(): Promise<ManagedRuntimeStatus>;
  openPath(target: OpenPathTarget): Promise<OpenPathResult>;
  selectInstallerFile(): Promise<string | null>;
}

export interface DesktopBridgeOptions {
  /** Adds getRuntimeStatus()/restartBackend()/openPath()/selectInstallerFile(). Defaults to false for the legacy minimal bridge shape. */
  readonly runtimeControls?: boolean;
}

export interface PreloadIpcRenderer {
  invoke(channel: string, ...args: readonly unknown[]): Promise<unknown>;
}

export interface PreloadContextBridge {
  exposeInMainWorld(apiKey: string, api: QaDesktopBridge): void;
}

export interface PreloadElectronModule {
  readonly contextBridge: PreloadContextBridge;
  readonly ipcRenderer: PreloadIpcRenderer;
}

function isLoopbackHost(hostname: string): boolean {
  const normalized = hostname.toLowerCase();
  return normalized === "127.0.0.1" || normalized === "localhost" || normalized === "::1" || normalized === "[::1]";
}

export function resolveApiBaseUrl(argv: readonly string[] = process.argv, fallback = DEFAULT_API_BASE_URL): string {
  for (const arg of argv) {
    if (typeof arg !== "string" || !arg.startsWith(API_BASE_URL_ARG_PREFIX)) continue;
    const raw = arg.slice(API_BASE_URL_ARG_PREFIX.length).trim();
    if (!raw) continue;
    try {
      const parsed = new URL(raw);
      if ((parsed.protocol === "http:" || parsed.protocol === "https:") && !parsed.username && !parsed.password && isLoopbackHost(parsed.hostname)) {
        return parsed.origin;
      }
    } catch {
      // Ignore malformed argument and fall back safely.
    }
  }
  return new URL(fallback).origin;
}

export function createDesktopBridge(
  ipcRenderer: PreloadIpcRenderer,
  argv: readonly string[] = process.argv,
  options: DesktopBridgeOptions = {},
): QaDesktopBridge {
  const apiBaseUrl = resolveApiBaseUrl(argv);
  // Each method invokes one fixed whitelisted channel without forwarding renderer arguments.
  const getStatus = () => ipcRenderer.invoke(QA_STATUS_CHANNEL) as Promise<DesktopAppStatus>;
  if (options.runtimeControls !== true) {
    return Object.freeze({ apiBaseUrl, getStatus });
  }
  const runtimeBridge: QaDesktopRuntimeBridge = {
    apiBaseUrl,
    getStatus,
    getRuntimeStatus: () => ipcRenderer.invoke(QA_RUNTIME_STATUS_CHANNEL) as Promise<ManagedRuntimeStatus>,
    restartBackend: () => ipcRenderer.invoke(QA_RESTART_BACKEND_CHANNEL) as Promise<ManagedRuntimeStatus>,
    openPath: (target: OpenPathTarget) => {
      if (target !== "data" && target !== "logs" && target !== "project") {
        return Promise.reject(new Error("Invalid openPath target"));
      }
      return ipcRenderer.invoke(QA_OPEN_PATH_CHANNEL, target) as Promise<OpenPathResult>;
    },
    selectInstallerFile: () => ipcRenderer.invoke(QA_SELECT_INSTALLER_CHANNEL) as Promise<string | null>,
  };
  return Object.freeze(runtimeBridge);
}

export function installDesktopAppBridge(
  electron: PreloadElectronModule,
  argv: readonly string[] = process.argv,
  options: DesktopBridgeOptions = {},
): QaDesktopBridge {
  const bridge = createDesktopBridge(electron.ipcRenderer, argv, options);
  electron.contextBridge.exposeInMainWorld("qaDesktop", bridge);
  return bridge;
}

if (
  typeof process !== "undefined" &&
  Boolean(process.versions?.electron) &&
  (process as NodeJS.Process & { type?: string }).type === "renderer" &&
  typeof require !== "undefined"
) {
  const electron = require("electron") as PreloadElectronModule;
  installDesktopAppBridge(electron, process.argv, { runtimeControls: true });
}
