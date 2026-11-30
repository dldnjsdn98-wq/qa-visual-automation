// Standalone sandbox-compatible preload script for the local Electron app shell.
// Exposes only a frozen minimal whitelist on window.qaDesktop; never exposes raw ipcRenderer.
export const DEFAULT_API_BASE_URL = "http://127.0.0.1:8001";
export const QA_STATUS_CHANNEL = "qa:status";
export const API_BASE_URL_ARG_PREFIX = "--qa-api-base-url=";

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
}

export interface PreloadIpcRenderer {
  invoke(channel: string): Promise<DesktopAppStatus>;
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

export function createDesktopBridge(ipcRenderer: PreloadIpcRenderer, argv: readonly string[] = process.argv): QaDesktopBridge {
  const apiBaseUrl = resolveApiBaseUrl(argv);
  return Object.freeze({
    apiBaseUrl,
    getStatus: () => ipcRenderer.invoke(QA_STATUS_CHANNEL),
  });
}

export function installDesktopAppBridge(electron: PreloadElectronModule, argv: readonly string[] = process.argv): QaDesktopBridge {
  const bridge = createDesktopBridge(electron.ipcRenderer, argv);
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
  installDesktopAppBridge(electron, process.argv);
}
