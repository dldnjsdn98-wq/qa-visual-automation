/** 좌표·제스처 계산: ROI 드래그, 탭/스와이프, 레터박스 보정, 캔버스 오버레이 박스. DOM/React에 의존하지 않는 순수 함수만 둡니다. */
import type { RoiRect } from "../../../lib/types";

export interface Point2D {
  x: number;
  y: number;
}

/** Convert two client-relative points inside a rendered image box into clamped device pixel coordinates. */
export function computeRoiFromDrag(
  start: Point2D,
  end: Point2D,
  boxWidth: number,
  boxHeight: number,
  naturalWidth: number,
  naturalHeight: number,
): RoiRect | null {
  if (boxWidth <= 0 || boxHeight <= 0 || naturalWidth <= 0 || naturalHeight <= 0) return null;
  const clamp = (v: number, max: number) => Math.max(0, Math.min(max, v));
  const sx = clamp(start.x, boxWidth) * (naturalWidth / boxWidth);
  const sy = clamp(start.y, boxHeight) * (naturalHeight / boxHeight);
  const ex = clamp(end.x, boxWidth) * (naturalWidth / boxWidth);
  const ey = clamp(end.y, boxHeight) * (naturalHeight / boxHeight);
  const x1 = Math.floor(Math.min(sx, ex));
  const y1 = Math.floor(Math.min(sy, ey));
  const x2 = Math.ceil(Math.max(sx, ex));
  const y2 = Math.ceil(Math.max(sy, ey));
  const width = Math.max(1, Math.min(naturalWidth - x1, x2 - x1));
  const height = Math.max(1, Math.min(naturalHeight - y1, y2 - y1));
  if (width < 4 || height < 4) return null;
  return { x: x1, y: y1, width, height };
}

export function computeTapPoint(
  point: Point2D,
  boxWidth: number,
  boxHeight: number,
  naturalWidth: number,
  naturalHeight: number,
): Point2D | null {
  if (boxWidth <= 0 || boxHeight <= 0 || naturalWidth <= 0 || naturalHeight <= 0) return null;
  const x = Math.round(Math.max(0, Math.min(boxWidth, point.x)) * (naturalWidth / boxWidth));
  const y = Math.round(Math.max(0, Math.min(boxHeight, point.y)) * (naturalHeight / boxHeight));
  return { x: Math.min(naturalWidth - 1, x), y: Math.min(naturalHeight - 1, y) };
}

/** Minimum pointer drag distance (CSS px) before a press-release is classified as a swipe rather than a tap. */
export const SWIPE_MIN_DISTANCE_PX = 14;

export interface ContainedRect {
  offsetX: number;
  offsetY: number;
  width: number;
  height: number;
}

/**
 * Computes the rendered content box inside an `object-fit: contain` element so pointer coordinates
 * map accurately to video/image pixels even when letterboxed.
 */
export function computeContainedRect(
  boxWidth: number,
  boxHeight: number,
  contentWidth?: number | null,
  contentHeight?: number | null,
): ContainedRect | null {
  if (boxWidth <= 0 || boxHeight <= 0) return null;
  if (!contentWidth || !contentHeight || contentWidth <= 0 || contentHeight <= 0) {
    return { offsetX: 0, offsetY: 0, width: boxWidth, height: boxHeight };
  }
  const boxRatio = boxWidth / boxHeight;
  const contentRatio = contentWidth / contentHeight;
  if (Math.abs(boxRatio - contentRatio) < 0.002) {
    return { offsetX: 0, offsetY: 0, width: boxWidth, height: boxHeight };
  }
  if (contentRatio > boxRatio) {
    const height = boxWidth / contentRatio;
    return { offsetX: 0, offsetY: (boxHeight - height) / 2, width: boxWidth, height };
  }
  const width = boxHeight * contentRatio;
  return { offsetX: (boxWidth - width) / 2, offsetY: 0, width, height: boxHeight };
}

/**
 * Aligns a device's capture pixel resolution with the live video stream's current orientation
 * (portrait <-> landscape rotation), without shrinking coordinates down to a scaled stream size.
 */
export function alignDeviceCoordSize(
  baseSize: { width: number; height: number } | null | undefined,
  streamSize: { width: number; height: number } | null | undefined,
): { width: number; height: number } | null {
  const validBase = baseSize && baseSize.width > 0 && baseSize.height > 0 ? baseSize : null;
  const validStream = streamSize && streamSize.width > 0 && streamSize.height > 0 ? streamSize : null;
  // Never substitute a downscaled video stream size for unknown physical device dimensions (Code-M1).
  if (!validBase) return null;
  if (!validStream) return validBase;
  const basePortrait = validBase.height > validBase.width;
  const streamPortrait = validStream.height > validStream.width;
  if (validBase.width !== validBase.height && validStream.width !== validStream.height && basePortrait !== streamPortrait) {
    return { width: validBase.height, height: validBase.width };
  }
  return validBase;
}

export type ComputedPointerGesture =
  | {
      kind: "tap";
      x: number;
      y: number;
      p1Pct: Point2D;
    }
  | {
      kind: "swipe";
      x: number;
      y: number;
      x2: number;
      y2: number;
      duration_ms: number;
      p1Pct: Point2D;
      p2Pct: Point2D;
    };

/**
 * Converts a pointer press/release gesture over a live stream element into a clamped device
 * `tap` or `swipe` payload plus normalized 0..100% overlay coordinates.
 */
export function computePointerGesture(
  start: Point2D,
  end: Point2D,
  boxWidth: number,
  boxHeight: number,
  targetWidth: number,
  targetHeight: number,
  elapsedMs: number,
  contentWidth?: number | null,
  contentHeight?: number | null,
): ComputedPointerGesture | null {
  if (targetWidth <= 0 || targetHeight <= 0) return null;
  const rect = computeContainedRect(boxWidth, boxHeight, contentWidth, contentHeight);
  if (!rect || rect.width <= 0 || rect.height <= 0) return null;

  // Reject taps/swipes that start inside letterbox bars outside the rendered video rect.
  if (
    start.x < rect.offsetX ||
    start.x > rect.offsetX + rect.width ||
    start.y < rect.offsetY ||
    start.y > rect.offsetY + rect.height
  ) {
    return null;
  }

  const toLocal = (pt: Point2D): Point2D => ({
    x: Math.max(0, Math.min(rect.width, pt.x - rect.offsetX)),
    y: Math.max(0, Math.min(rect.height, pt.y - rect.offsetY)),
  });
  const s = toLocal(start);
  const e = toLocal(end);
  const p1 = computeTapPoint(s, rect.width, rect.height, targetWidth, targetHeight);
  const p2 = computeTapPoint(e, rect.width, rect.height, targetWidth, targetHeight);
  if (!p1 || !p2) return null;

  // Overlay percentages are expressed relative to the full frame element (boxWidth x boxHeight)
  // so ripples/arrows align even when the video is letterboxed or pillarboxed (Code-M2).
  const p1Pct = { x: ((rect.offsetX + s.x) / boxWidth) * 100, y: ((rect.offsetY + s.y) / boxHeight) * 100 };
  const p2Pct = { x: ((rect.offsetX + e.x) / boxWidth) * 100, y: ((rect.offsetY + e.y) / boxHeight) * 100 };
  const distCss = Math.hypot(e.x - s.x, e.y - s.y);
  if (distCss < SWIPE_MIN_DISTANCE_PX) {
    return { kind: "tap", x: p1.x, y: p1.y, p1Pct };
  }
  const duration_ms = Math.round(Math.max(120, Math.min(2500, Number.isFinite(elapsedMs) ? elapsedMs : 300)));
  return {
    kind: "swipe",
    x: p1.x,
    y: p1.y,
    x2: p2.x,
    y2: p2.y,
    duration_ms,
    p1Pct,
    p2Pct,
  };
}

export interface NormalizedRect {
  x: number;
  y: number;
  width: number;
  height: number;
}

export type CanvasOverlayKind = "watch" | "anchor" | "ignore";

export interface CanvasOverlayItem {
  kind: CanvasOverlayKind;
  label: string;
  /** Device pixel rectangle. */
  region?: RoiRect;
  /** Fraction-of-frame rectangle (0..1). */
  normalizedRegion?: NormalizedRect;
}

/** `50.0% (960px)`; falls back to `960px` when the total is unknown. */
export function formatDualCoord(px: number, total: number): string {
  const value = Math.round(px);
  if (!Number.isFinite(total) || total <= 0 || !Number.isFinite(px)) return `${value}px`;
  return `${((px / total) * 100).toFixed(1)}% (${value}px)`;
}

/** CSS percentage box for an overlay; pixel regions need the screen size, normalized ones do not. */
export function overlayBoxPercent(item: CanvasOverlayItem, screenSize: { width: number; height: number } | null): { left: number; top: number; width: number; height: number } | null {
  if (item.normalizedRegion) {
    const r = item.normalizedRegion;
    return { left: r.x * 100, top: r.y * 100, width: r.width * 100, height: r.height * 100 };
  }
  if (item.region && screenSize && screenSize.width > 0 && screenSize.height > 0) {
    const r = item.region;
    return { left: (r.x / screenSize.width) * 100, top: (r.y / screenSize.height) * 100, width: (r.width / screenSize.width) * 100, height: (r.height / screenSize.height) * 100 };
  }
  return null;
}
