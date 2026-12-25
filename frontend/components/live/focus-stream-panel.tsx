"use client";
import { useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import type { DeviceInfo, DeviceInputPayload, RecordingDetail } from "../../lib/types";
import { formatScreenResolution } from "./live-canvas-roi";
import {
  alignDeviceCoordSize,
  computeContainedRect,
  computePointerGesture,
  SWIPE_MIN_DISTANCE_PX,
  type Point2D,
} from "./live-helpers";
import { LiveStreamCanvas } from "./live-stream-canvas";
import type { DeviceStreamState, StreamFrameListener } from "./use-device-stream-hub";

export interface FocusStreamPanelProps {
  serial: string;
  device?: DeviceInfo;
  streamState?: DeviceStreamState;
  subscribeFrames: (serial: string, listener: StreamFrameListener) => () => void;
  frozen: boolean;
  busy: boolean;
  /** Physical device capture resolution (from /screen X-Screen-Width or activeRecording). */
  deviceScreenSize: { width: number; height: number } | null;
  activeRecording: RecordingDetail | null;
  onCodecUnsupported: (reason: string) => void;
  onSwitchToSnapshot: () => void;
  onDeviceAction: (action: DeviceInputPayload) => Promise<void> | void;
  onStopRecording: () => void;
  probeFailed?: boolean;
  onRetryProbe?: () => void;
}

interface DragDraft {
  pointerId: number;
  start: Point2D;
  current: Point2D;
  boxWidth: number;
  boxHeight: number;
  startedAt: number;
}

type FeedbackDraft =
  | { kind: "tap"; p1Pct: Point2D; label: string }
  | { kind: "swipe"; p1Pct: Point2D; p2Pct: Point2D; label: string };

type FeedbackOverlay = FeedbackDraft & { id: number };

/**
 * Interactive real-time Focus stream stage (Android scrcpy H.264 + iOS WDA MJPEG):
 * supports direct click-to-tap, drag-to-swipe, platform-adaptive hardware keys,
 * visual gesture feedback, and ending a recording. The record step starts recordings and lists the steps.
 */
export function FocusStreamPanel({
  serial,
  device,
  streamState,
  subscribeFrames,
  frozen,
  busy,
  deviceScreenSize,
  activeRecording,
  onCodecUnsupported,
  onSwitchToSnapshot,
  onDeviceAction,
  onStopRecording,
  probeFailed = false,
  onRetryProbe,
}: FocusStreamPanelProps) {
  const frameRef = useRef<HTMLDivElement | null>(null);
  const [streamDims, setStreamDims] = useState<{ width: number; height: number } | null>(null);
  const [drag, setDrag] = useState<DragDraft | null>(null);
  const [feedback, setFeedback] = useState<FeedbackOverlay | null>(null);
  const feedbackTimerRef = useRef<number | null>(null);
  const feedbackSeqRef = useRef(0);

  useEffect(() => {
    setStreamDims(null);
    setDrag(null);
  }, [serial]);

  useEffect(() => () => {
    if (feedbackTimerRef.current !== null) window.clearTimeout(feedbackTimerRef.current);
  }, []);

  const isIos = device?.platform === "ios";
  const showBack = !isIos && device?.capabilities?.supports_back_key !== false;
  const effectiveStreamDims =
    streamDims ??
    (streamState && streamState.width > 0 && streamState.height > 0
      ? { width: streamState.width, height: streamState.height }
      : null);
  const effectiveCoordSize = alignDeviceCoordSize(deviceScreenSize, effectiveStreamDims);
  const interactionDisabled = frozen || busy || !effectiveStreamDims || !effectiveCoordSize;
  const codecBadgeLabel =
    streamState?.codec === "h264"
      ? "scrcpy H.264"
      : streamState?.codec === "jpeg"
        ? "WDA MJPEG"
        : "실시간 스트림";

  function showGestureFeedback(next: FeedbackDraft) {
    const id = ++feedbackSeqRef.current;
    setFeedback({ ...next, id });
    if (feedbackTimerRef.current !== null) window.clearTimeout(feedbackTimerRef.current);
    feedbackTimerRef.current = window.setTimeout(() => {
      setFeedback(curr => (curr?.id === id ? null : curr));
    }, 900);
  }

  function getPointInFrame(event: ReactPointerEvent<HTMLDivElement>): { point: Point2D; width: number; height: number } | null {
    const el = frameRef.current;
    if (!el) return null;
    const rect = el.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return null;
    return {
      point: { x: event.clientX - rect.left, y: event.clientY - rect.top },
      width: rect.width,
      height: rect.height,
    };
  }

  function handlePointerDown(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.button !== 0 || (event.pointerType === "touch" && event.isPrimary === false) || drag || interactionDisabled) return;
    const rel = getPointInFrame(event);
    if (!rel) return;
    event.currentTarget.setPointerCapture?.(event.pointerId);
    setDrag({
      pointerId: event.pointerId,
      start: rel.point,
      current: rel.point,
      boxWidth: rel.width,
      boxHeight: rel.height,
      startedAt: Date.now(),
    });
  }

  function handlePointerMove(event: ReactPointerEvent<HTMLDivElement>) {
    if (!drag || event.pointerId !== drag.pointerId) return;
    const rel = getPointInFrame(event);
    if (!rel) return;
    setDrag(prev => (prev ? { ...prev, current: rel.point, boxWidth: rel.width, boxHeight: rel.height } : null));
  }

  function handlePointerUp(event: ReactPointerEvent<HTMLDivElement>) {
    if (!drag || event.pointerId !== drag.pointerId) return;
    const currentDrag = drag;
    setDrag(null);
    if (event.currentTarget.hasPointerCapture?.(event.pointerId)) {
      event.currentTarget.releasePointerCapture?.(event.pointerId);
    }
    if (interactionDisabled || !effectiveCoordSize) return;
    const rel = getPointInFrame(event);
    const endPoint = rel?.point ?? currentDrag.current;
    const boxW = rel?.width ?? currentDrag.boxWidth;
    const boxH = rel?.height ?? currentDrag.boxHeight;
    const gesture = computePointerGesture(
      currentDrag.start,
      endPoint,
      boxW,
      boxH,
      effectiveCoordSize.width,
      effectiveCoordSize.height,
      Date.now() - currentDrag.startedAt,
      effectiveStreamDims?.width,
      effectiveStreamDims?.height,
    );
    if (!gesture) return;
    if (gesture.kind === "tap") {
      showGestureFeedback({ kind: "tap", p1Pct: gesture.p1Pct, label: `탭 (${gesture.x}, ${gesture.y})` });
      void onDeviceAction({ kind: "tap", x: gesture.x, y: gesture.y });
    } else {
      showGestureFeedback({
        kind: "swipe",
        p1Pct: gesture.p1Pct,
        p2Pct: gesture.p2Pct,
        label: `스와이프 (${gesture.x},${gesture.y}) → (${gesture.x2},${gesture.y2})`,
      });
      void onDeviceAction({
        kind: "swipe",
        x: gesture.x,
        y: gesture.y,
        x2: gesture.x2,
        y2: gesture.y2,
        duration_ms: gesture.duration_ms,
      });
    }
  }

  function handlePointerCancel(event: ReactPointerEvent<HTMLDivElement>) {
    if (!drag || event.pointerId !== drag.pointerId) return;
    setDrag(null);
  }

  // Live drag arrow preview while dragging >= SWIPE_MIN_DISTANCE_PX
  let dragPreview: { x1: number; y1: number; x2: number; y2: number } | null = null;
  if (drag) {
    const contentRect = computeContainedRect(drag.boxWidth, drag.boxHeight, effectiveStreamDims?.width, effectiveStreamDims?.height);
    if (contentRect && contentRect.width > 0 && contentRect.height > 0) {
      const clampX = (x: number) => Math.max(0, Math.min(contentRect.width, x - contentRect.offsetX));
      const clampY = (y: number) => Math.max(0, Math.min(contentRect.height, y - contentRect.offsetY));
      const sx = clampX(drag.start.x);
      const sy = clampY(drag.start.y);
      const ex = clampX(drag.current.x);
      const ey = clampY(drag.current.y);
      if (Math.hypot(ex - sx, ey - sy) >= SWIPE_MIN_DISTANCE_PX) {
        dragPreview = {
          x1: ((contentRect.offsetX + sx) / drag.boxWidth) * 100,
          y1: ((contentRect.offsetY + sy) / drag.boxHeight) * 100,
          x2: ((contentRect.offsetX + ex) / drag.boxWidth) * 100,
          y2: ((contentRect.offsetY + ey) / drag.boxHeight) * 100,
        };
      }
    }
  }

  return (
    <section className="live-card focus-stream-card" aria-label="실시간 스트림 화면">
      <div className="live-card-head">
        <h2>{device?.model || serial}</h2>
        <div className="live-inline-row">
          <span className="status-badge stream-live-badge">
            LIVE{streamState?.fps ? ` ${streamState.fps}fps` : ""} · {codecBadgeLabel}
          </span>
          <button type="button" onClick={onSwitchToSnapshot}>
            캡처 화면으로 보기
          </button>
        </div>
      </div>

      {/* Platform-adaptive control & recording bar */}
      <div className="live-toolbar-row">
        <div className="live-inline-row">
          {activeRecording && (
            <button type="button" className="rec-stop-btn" disabled={busy} onClick={onStopRecording}>
              ■ 녹화 끝내기
            </button>
          )}
          {showBack && (
            <button
              type="button"
              disabled={busy || frozen}
              onClick={() => void onDeviceAction({ kind: "keyevent", keycode: "BACK" })}
            >
              뒤로
            </button>
          )}
          <button
            type="button"
            disabled={busy || frozen}
            onClick={() => void onDeviceAction({ kind: "keyevent", keycode: "HOME" })}
          >
            홈
          </button>
        </div>
        <div className="live-inline-row">
          {effectiveCoordSize && (
            <small className="muted">좌표 기준 {formatScreenResolution(effectiveCoordSize, device?.scale_factor)}</small>
          )}
        </div>
      </div>

      <div className="focus-stream-hint-row">
        <small className="muted">
          {frozen
            ? "화면을 멈춘 동안에는 누를 수 없어요. 다시 재생한 뒤 눌러 주세요."
            : !effectiveCoordSize
              ? probeFailed
                ? "기기 화면 크기를 읽지 못했어요. 연결을 확인하고 다시 시도해 주세요."
                : "기기 화면을 준비하고 있어요…"
              : activeRecording
                ? `화면을 누르거나 끌면 그대로 기록돼요 · ${activeRecording.steps.length}스텝`
                : "화면을 누르거나 끌면 기기가 그대로 움직여요."}
        </small>
        {!frozen && !effectiveCoordSize && probeFailed && onRetryProbe && (
          <button type="button" onClick={onRetryProbe}>
            해상도 다시 동기화
          </button>
        )}
      </div>

      <div className="focus-stream-stage">
        <div
          ref={frameRef}
          role="region"
          aria-label="실시간 스트림 조작 캔버스"
          className={`focus-stream-frame ${interactionDisabled ? "focus-stream-frame-disabled" : "focus-stream-frame-interactive"}`}
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerCancel}
        >
          <LiveStreamCanvas
            serial={serial}
            subscribeFrames={subscribeFrames}
            frozen={frozen}
            onCodecUnsupported={onCodecUnsupported}
            onDimensions={(w, h) => setStreamDims({ width: w, height: h })}
          />

          {/* Live swipe drag preview */}
          {dragPreview && (
            <svg className="stream-gesture-svg" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
              <line
                x1={dragPreview.x1}
                y1={dragPreview.y1}
                x2={dragPreview.x2}
                y2={dragPreview.y2}
                vectorEffect="non-scaling-stroke"
                className="stream-swipe-preview-line"
              />
              <circle cx={dragPreview.x1} cy={dragPreview.y1} r="1.8" className="stream-swipe-start-dot" />
              <circle cx={dragPreview.x2} cy={dragPreview.y2} r="2.4" className="stream-swipe-end-ring" />
            </svg>
          )}

          {/* Ephemeral feedback marker after tap / swipe */}
          {feedback?.kind === "tap" && (
            <div
              className="stream-tap-ripple"
              style={{ left: `${feedback.p1Pct.x}%`, top: `${feedback.p1Pct.y}%` }}
              title={feedback.label}
              aria-hidden="true"
            />
          )}
          {feedback?.kind === "swipe" && (
            <svg className="stream-gesture-svg" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
              <line
                x1={feedback.p1Pct.x}
                y1={feedback.p1Pct.y}
                x2={feedback.p2Pct.x}
                y2={feedback.p2Pct.y}
                vectorEffect="non-scaling-stroke"
                className="stream-swipe-done-line"
              />
              <circle cx={feedback.p1Pct.x} cy={feedback.p1Pct.y} r="1.8" className="stream-swipe-start-dot" />
              <circle cx={feedback.p2Pct.x} cy={feedback.p2Pct.y} r="2.6" className="stream-swipe-end-ring" />
            </svg>
          )}
        </div>
      </div>
    </section>
  );
}
