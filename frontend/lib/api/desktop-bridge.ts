/** Electron 데스크톱 셸 브리지(window.qaDesktop) 타입과 안전한 접근자. */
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

/** Managed runtime phase; mirrors RuntimePhase in desktop/preload/app.ts. */
export type DesktopRuntimePhase = "idle" | "starting-db" | "starting-backend" | "starting-web" | "ready" | "restarting" | "stopping" | "error";

/** Managed runtime status; mirrors ManagedRuntimeStatus in desktop/preload/app.ts. */
export interface DesktopRuntimeStatus {
  readonly managed: boolean;
  readonly phase: DesktopRuntimePhase;
  readonly frontendUrl: string;
  readonly apiBaseUrl: string;
  readonly backendReady: boolean;
  readonly dbMode: "auto" | "embedded" | "external";
  readonly lastError: string | null;
  readonly logsDir: string | null;
  readonly updatedAt: string;
}

export type DesktopOpenPathTarget = "data" | "logs" | "project";

export interface DesktopOpenPathResult {
  readonly ok: boolean;
  readonly path: string;
  readonly error?: string;
}

export interface QaDesktopBridge {
  readonly apiBaseUrl: string;
  getStatus(): Promise<DesktopAppStatus>;
  /** Optional: only present when the desktop shell exposes runtime controls. */
  getRuntimeStatus?: () => Promise<DesktopRuntimeStatus>;
  restartBackend?: () => Promise<DesktopRuntimeStatus>;
  openPath?: (target: DesktopOpenPathTarget) => Promise<DesktopOpenPathResult>;
  selectInstallerFile?: () => Promise<string | null>;
}

declare global {
  interface Window {
    qaDesktop?: QaDesktopBridge;
  }
}

export function getDesktopBridge(): QaDesktopBridge | undefined {
  if (typeof window === "undefined") return undefined;
  const candidate = window.qaDesktop;
  if (!candidate || typeof candidate.apiBaseUrl !== "string" || typeof candidate.getStatus !== "function") return undefined;
  return candidate;
}
