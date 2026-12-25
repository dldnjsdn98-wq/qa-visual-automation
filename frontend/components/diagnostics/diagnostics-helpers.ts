"use client";
/** 환경 진단 도메인의 순수 계산과 공용 훅. 새 진단 항목은 여기에 상태 판정을 추가하고 카드에서 표시합니다. */
import { useEffect, useRef, useState } from "react";
import type { GoIosAvailability, IosDiagnosticsInfo, RuntimeSource, SystemDiagnostics } from "../../lib/types";

export type Tone = "ok" | "warn" | "error";

/** While the iOS 17+ admin tunnel is pending, diagnostics are silently re-checked at this interval. */
export const DIAGNOSTICS_IOS_POLL_MS = 3000;

export const sourceLabels: Record<RuntimeSource, string> = { env: "환경 변수", bundle: "앱 번들", app_data: "앱 데이터", legacy_cache: "레거시 캐시", missing: "없음" };

export function ocrTone(status: SystemDiagnostics["ocr"]["status"]): Tone { return status === "ok" ? "ok" : status === "legacy_cache" ? "warn" : "error"; }
export function ocrLabel(status: SystemDiagnostics["ocr"]["status"]): string { return status === "ok" ? "OK" : status === "legacy_cache" ? "레거시 캐시" : "미설치"; }

/** Normalized iOS toolchain view; `null` means the backend did not report that field. */
export interface IosDiagnosticsView {
  goIosAvailable: boolean;
  goIosPath: string | null;
  wintunAvailable: boolean | null;
  wintunPath: string | null;
  tunnelRunning: boolean | null;
  requiresAdminTunnel: boolean;
  adminCommand: string;
  deviceCount: number | null;
  error: string | null;
}

type RawIosDiagnostics = Partial<IosDiagnosticsInfo> & Partial<GoIosAvailability>;

export function asBool(value: unknown): boolean | null { return typeof value === "boolean" ? value : null; }
export function asText(value: unknown): string | null { return typeof value === "string" && value.trim() ? value.trim() : null; }

/**
 * Merges `go_ios` (minimal `{available, path}` or rich shape) and `ios` (rich shape, wins on conflict).
 * Returns null when neither block is present (legacy backend) so the card is omitted.
 */
export function normalizeIosDiagnostics(data: SystemDiagnostics): IosDiagnosticsView | null {
  const blocks = [data.go_ios, data.ios].filter((block): block is IosDiagnosticsInfo | GoIosAvailability => block != null && typeof block === "object");
  if (!blocks.length) return null;
  const raw: RawIosDiagnostics = Object.assign({}, ...blocks);
  return {
    goIosAvailable: asBool(raw.go_ios_available) ?? asBool(raw.available) ?? false,
    goIosPath: asText(raw.go_ios_path) ?? asText(raw.path),
    wintunAvailable: asBool(raw.wintun_available),
    wintunPath: asText(raw.wintun_path),
    tunnelRunning: asBool(raw.tunnel_running),
    requiresAdminTunnel: asBool(raw.requires_admin_tunnel) ?? false,
    adminCommand: asText(raw.admin_command) ?? "",
    deviceCount: typeof raw.device_count === "number" && Number.isFinite(raw.device_count) ? raw.device_count : null,
    error: asText(raw.error),
  };
}

/** The iOS 17+ admin tunnel is required but not (known to be) running. Drives the warning badge only. */
export function iosTunnelRequired(ios: IosDiagnosticsView): boolean {
  return ios.requiresAdminTunnel && ios.tunnelRunning !== true;
}

/**
 * The tunnel is pending AND the user can act on it (go-ios installed + admin command provided).
 * Gates both the visible admin-command box and the silent 3s polling so they stay in sync —
 * hosts without go-ios (e.g. Windows payload with requires_admin_tunnel=true) never poll invisibly.
 */
export function iosTunnelPending(ios: IosDiagnosticsView | null): boolean {
  return Boolean(ios && ios.goIosAvailable && iosTunnelRequired(ios) && ios.adminCommand);
}

export function iosBadge(ios: IosDiagnosticsView): { tone: Tone; label: string } {
  if (!ios.goIosAvailable) return { tone: "error", label: "미설치" };
  if (iosTunnelRequired(ios)) return { tone: "warn", label: "터널 필요" };
  return { tone: "ok", label: "OK" };
}

export type HealthChipKey = "adb" | "scrcpy" | "ios" | "ocr" | "db";
export interface HealthChip { key: HealthChipKey; label: string; tone: Tone; text: string }
export interface DiagnosticsHealth {
  /** Live QA can start: at least one device toolchain (ADB or iOS) is ready. */
  ready: boolean;
  title: string;
  description: string;
  chips: HealthChip[];
}

/**
 * One-glance summary for the top card. A chip is `error` only when it blocks Live QA (no usable device toolchain);
 * everything else that is not ready is `warn`, because Live QA works without it. Blocks the backend did not report are omitted.
 */
export function summarizeDiagnosticsHealth(data: SystemDiagnostics): DiagnosticsHealth {
  const ios = normalizeIosDiagnostics(data);
  const iosState = ios && iosBadge(ios);
  const adbReady = data.adb.status === "ok";
  const iosReady = iosState?.tone === "ok";
  const ready = adbReady || iosReady;
  const missingToolTone: Tone = ready ? "warn" : "error";

  const chips: HealthChip[] = [{ key: "adb", label: "ADB", tone: adbReady ? "ok" : missingToolTone, text: adbReady ? "정상" : "미설치" }];
  if (data.scrcpy_server && typeof data.scrcpy_server === "object") {
    const available = asBool(data.scrcpy_server.available) === true;
    chips.push({ key: "scrcpy", label: "scrcpy", tone: available ? "ok" : "warn", text: available ? "정상" : "미설치 (선택)" });
  }
  if (iosState) {
    chips.push({ key: "ios", label: "iOS", tone: iosState.tone === "error" ? missingToolTone : iosState.tone, text: iosReady ? "정상" : iosState.label });
  }
  chips.push({ key: "ocr", label: "OCR", tone: data.ocr.status === "ok" ? "ok" : "warn", text: data.ocr.status === "ok" ? "정상" : ocrLabel(data.ocr.status) });
  chips.push({ key: "db", label: "DB", tone: data.database.status === "ok" ? "ok" : "warn", text: data.database.status === "ok" ? "정상" : "연결 안 됨" });

  if (!ready) {
    return {
      ready, chips,
      title: "기기 연결 도구를 먼저 준비해 주세요",
      description: "Android는 ADB, iPhone은 go-ios가 필요해요. 아래 카드의 안내대로 준비한 뒤 새로고침해 주세요.",
    };
  }
  // An unreported iOS device count is unknown, not zero.
  const noDevices = data.adb.device_count === 0 && !(ios?.goIosAvailable && ios.deviceCount !== 0);
  const pending = chips.filter(chip => chip.tone !== "ok").map(chip => chip.label);
  return {
    ready, chips,
    title: "라이브 QA 바로 사용할 수 있어요",
    description: noDevices
      ? "아직 연결된 기기가 없어요. USB로 기기를 연결하면 바로 시작할 수 있어요."
      : pending.length
        ? `필요할 때 준비해도 되는 항목: ${pending.join(" · ")}`
        : "기기 연결 도구와 검수 엔진이 모두 준비됐어요.",
  };
}

/** Clipboard copy with a 2s "copied" state and a readable failure message. */
export function useCopyCommand() {
  const [copied, setCopied] = useState(false);
  const [copyError, setCopyError] = useState<string | null>(null);
  const timerRef = useRef<number | null>(null);
  const mountedRef = useRef(true);
  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      if (timerRef.current !== null) window.clearTimeout(timerRef.current);
    };
  }, []);

  async function copy(command: string) {
    setCopyError(null);
    try {
      if (!navigator.clipboard?.writeText) throw new Error("클립보드를 사용할 수 없습니다.");
      await navigator.clipboard.writeText(command);
      if (!mountedRef.current) return;
      setCopied(true);
      if (timerRef.current !== null) window.clearTimeout(timerRef.current);
      timerRef.current = window.setTimeout(() => { if (mountedRef.current) setCopied(false); }, 2000);
    } catch (issue) {
      if (!mountedRef.current) return;
      setCopied(false);
      setCopyError(`복사 실패: ${issue instanceof Error ? issue.message : String(issue)} — 명령을 직접 선택해 복사해 주세요.`);
    }
  }

  return { copied, copyError, copy };
}
