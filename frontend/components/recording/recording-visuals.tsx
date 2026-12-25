/** 녹화 화면 공용 조각: 액션 요약 문구, 탭/스와이프 마커, 프로젝트 범위 미디어 URL. */
import { api } from "../../lib/api";
import type { RecordingStep } from "../../lib/types";

/** Media URLs carry `?project_slug=` only when non-empty (legacy shared root otherwise). */
export function recordingMediaUrl(recordingId: string, filename: string, projectSlug?: string | null): string {
  return projectSlug ? api.recordingMediaUrl(recordingId, filename, projectSlug) : api.recordingMediaUrl(recordingId, filename);
}

export function formatActionSummary(action: RecordingStep["action"]): string {
  if (action.kind === "tap") return `탭 (${action.x}, ${action.y})`;
  if (action.kind === "swipe") return `스와이프 (${action.x},${action.y}) → (${action.x2},${action.y2})`;
  if (action.kind === "keyevent") return `키 입력 (${action.keycode})`;
  return action.kind;
}

export function SwipeMarkerOverlay({
  action,
  width,
  height,
}: {
  action: { kind?: string; x?: number; y?: number; x2?: number; y2?: number } | null | undefined;
  width: number;
  height: number;
}) {
  if (
    !action ||
    action.kind !== "swipe" ||
    typeof action.x !== "number" ||
    typeof action.y !== "number" ||
    typeof action.x2 !== "number" ||
    typeof action.y2 !== "number" ||
    width <= 0 ||
    height <= 0
  ) {
    return null;
  }
  const clampPct = (v: number) => Math.max(0, Math.min(100, v));
  const x1 = clampPct((action.x / width) * 100);
  const y1 = clampPct((action.y / height) * 100);
  const x2 = clampPct((action.x2 / width) * 100);
  const y2 = clampPct((action.y2 / height) * 100);
  return (
    <svg className="rec-swipe-svg" viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="스와이프 궤적">
      <line x1={x1} y1={y1} x2={x2} y2={y2} vectorEffect="non-scaling-stroke" className="stream-swipe-done-line" />
      <circle cx={x1} cy={y1} r="2.2" className="stream-swipe-start-dot" />
      <circle cx={x2} cy={y2} r="3.0" className="stream-swipe-end-ring" />
    </svg>
  );
}
