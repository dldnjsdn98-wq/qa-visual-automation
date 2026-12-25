/** 화면 표시용 상수·라벨·배지 색조. 새 상태값의 한국어 라벨/색상은 여기에 추가합니다. */
import type { QaRoiStatus, QaRunStatus } from "../../../lib/types";

export const DEFAULT_DEMO_APK_PATH = "demo_game/android/build/star-tap-quest.apk";

export function formatSimilarityPercent(value: number | null | undefined): string {
  if (typeof value !== "number" || !Number.isFinite(value)) return "—";
  return `${(value * 100).toFixed(2)}%`;
}

export function runStatusTone(status: QaRunStatus | null | undefined): string {
  switch (status) {
    case "BASELINE_SAVED":
    case "UNCHANGED":
      return "quality-pass";
    case "CHANGED":
      return "quality-review";
    case "REGRESSION":
    case "FAILED":
      return "quality-fail";
    default:
      return "quality-unknown";
  }
}

/** 사용자에게 보여 주는 실행 결과 이름. 모르는 상태는 원문 그대로 표시합니다. */
export function runStatusLabel(status: QaRunStatus | null | undefined): string {
  switch (status) {
    case "BASELINE_SAVED": return "기준 저장됨";
    case "UNCHANGED": return "이상 없음";
    case "CHANGED": return "달라진 곳 있음";
    case "REGRESSION": return "문제 발견";
    case "FAILED":
    case "ERROR": return "실행 실패";
    case "NO_BASELINE": return "기준 화면 없음";
    case "CANCELLED": return "중지됨";
    default: return status || "알 수 없음";
  }
}

export function roiStatusTone(status: QaRoiStatus | null | undefined): string {
  switch (status) {
    case "UNCHANGED":
    case "BASELINE":
    case "EXPECTED_CHANGE":
      return "quality-pass";
    case "DATA_CHANGED":
    case "UI_CHANGED":
      return "quality-review";
    case "REGRESSION":
    case "NO_CAPTURE":
    case "ERROR":
      return "quality-fail";
    default:
      return "quality-unknown";
  }
}

export function roiStatusLabel(status: QaRoiStatus): string {
  switch (status) {
    case "UNCHANGED": return "동일 (UNCHANGED)";
    case "DATA_CHANGED": return "데이터 변경 (DATA_CHANGED)";
    case "UI_CHANGED": return "UI 변경 (UI_CHANGED)";
    case "REGRESSION": return "회귀 (REGRESSION)";
    case "EXPECTED_CHANGE": return "예상된 변경";
    case "CROSS_DEVICE_UNVERIFIED": return "교차 기기 미검증 (CROSS_DEVICE_UNVERIFIED)";
    case "BASELINE": return "기준선 저장";
    case "NO_CAPTURE": return "캡처 없음";
    case "NO_BASELINE": return "기준선 없음";
    case "ERROR": return "오류";
    default: return status;
  }
}

export function tapModeLabel(tapMode?: string | null, score?: number | null): string | null {
  if (tapMode === "visual_target") {
    const pct = typeof score === "number" && Number.isFinite(score) ? ` ${Math.round(score * 100)}%` : "";
    return `비주얼 타깃 탭${pct}`;
  }
  if (tapMode === "coordinate_fallback") return "좌표 폴백";
  return null;
}
