"use client";
/**
 * 라이브 화면(스테이지) 상태: 스냅샷 프레임 갱신, 보기 모드(단일/월), Focus 스트림, 물리 해상도 프로브, 기기 입력 전송.
 * 새 기기 조작이나 스트림 동작은 여기에 추가하고, ROI/감시 영역 편집은 use-live-roi에 추가합니다.
 */
import { useCallback, useEffect, useMemo, useState } from "react";
import { api, ApiError } from "../../lib/api";
import type { DeviceInputPayload, RecordedActionResult } from "../../lib/types";
import { useDeviceStreamHub, type StreamSubscriptionSpec } from "./use-device-stream-hub";
import type { useLiveDevices } from "./use-live-devices";
import type { useLiveRecordings } from "./use-live-recordings";
import { waitingDevices, waitingMessage, type MirrorState } from "./use-mirror-devices";

/** Snapshot frame token + capture error. Separate from `useLiveStage` because device loading needs its callbacks first. */
export function useLiveFrame() {
  const [frameTick, setFrameTick] = useState(() => Date.now());
  const [screenError, setScreenError] = useState<string | null>(null);
  const refreshFrame = useCallback(() => setFrameTick(Date.now()), []);
  const resetScreenError = useCallback(() => setScreenError(null), []);
  return { frameTick, screenError, setScreenError, refreshFrame, resetScreenError };
}

export type LiveCanvasViewMode = "single" | "wall";

export interface UseLiveStageOptions {
  slug: string;
  frame: ReturnType<typeof useLiveFrame>;
  devices: Pick<ReturnType<typeof useLiveDevices>, "deviceData" | "selectedSerial" | "selectedDevice" | "setSelectedSerial">;
  recording: Pick<ReturnType<typeof useLiveRecordings>, "activeRecording" | "activeRecordings" | "appendRecordedStep">;
  mirror: MirrorState;
  busyAction: string | null;
  batchActive: boolean;
  setBusyAction: (label: string | null) => void;
  setError: (err: unknown) => void;
  setNotice: (msg: string | null) => void;
}

function describeInputAction(action: DeviceInputPayload): string {
  if (action.kind === "tap") return `탭 (${action.x}, ${action.y})`;
  if (action.kind === "swipe") return `스와이프 (${action.x},${action.y}) → (${action.x2},${action.y2})`;
  return action.keycode;
}

export function useLiveStage({
  slug,
  frame,
  devices: { deviceData, selectedSerial, selectedDevice, setSelectedSerial },
  recording: { activeRecording, activeRecordings, appendRecordedStep },
  mirror,
  busyAction,
  batchActive,
  setBusyAction,
  setError,
  setNotice,
}: UseLiveStageOptions) {
  const { frameTick, refreshFrame, resetScreenError } = frame;
  const [canvasViewMode, setCanvasViewMode] = useState<LiveCanvasViewMode>("single");
  const [focusStreamEnabled, setFocusStreamEnabled] = useState(false);
  const [focusStreamFrozen, setFocusStreamFrozen] = useState(false);
  const [probeFailed, setProbeFailed] = useState(false);
  const [probeRetryTick, setProbeRetryTick] = useState(0);
  const [autoRefreshMs, setAutoRefreshMs] = useState<number>(0);
  const [screenSizeState, setScreenSizeState] = useState<{ serial: string; width: number; height: number } | null>(null);
  const connectedDeviceCount = deviceData?.devices.length ?? 0;
  const platform = selectedDevice?.platform;

  useEffect(() => {
    if (canvasViewMode === "wall" || !selectedSerial || autoRefreshMs <= 0) return;
    const timer = window.setInterval(refreshFrame, autoRefreshMs);
    return () => window.clearInterval(timer);
  }, [canvasViewMode, selectedSerial, autoRefreshMs, refreshFrame]);

  useEffect(() => {
    if (canvasViewMode === "wall" && connectedDeviceCount < 2) setCanvasViewMode("single");
  }, [canvasViewMode, connectedDeviceCount]);

  const focusStreamSubs = useMemo<StreamSubscriptionSpec[]>(
    () => (
      canvasViewMode === "single" && focusStreamEnabled && selectedSerial
        ? [{ serial: selectedSerial, platform, profile: "focus" as const }]
        : []
    ),
    [canvasViewMode, focusStreamEnabled, selectedSerial, platform],
  );
  const focusStreamHub = useDeviceStreamHub(focusStreamSubs, focusStreamSubs.length > 0);
  const focusStreamState = selectedSerial ? focusStreamHub.states[selectedSerial] : undefined;
  const focusStreamLive = focusStreamEnabled && focusStreamState?.phase === "live";

  const screenSize = useMemo(
    () => (screenSizeState && screenSizeState.serial === selectedSerial ? { width: screenSizeState.width, height: screenSizeState.height } : null),
    [screenSizeState, selectedSerial],
  );

  const activeRecordingForDevice = activeRecording && activeRecording.serial === selectedSerial ? activeRecording : null;

  const resolvedDeviceScreenSize = useMemo<{ width: number; height: number } | null>(() => {
    if (activeRecordingForDevice && activeRecordingForDevice.screen_width > 0 && activeRecordingForDevice.screen_height > 0) {
      return { width: activeRecordingForDevice.screen_width, height: activeRecordingForDevice.screen_height };
    }
    if (screenSize && screenSize.width > 0 && screenSize.height > 0) return screenSize;
    const devSize = selectedDevice?.screen_size;
    if (devSize && devSize.width > 0 && devSize.height > 0) {
      return { width: devSize.width, height: devSize.height };
    }
    return null;
  }, [activeRecordingForDevice, screenSize, selectedDevice?.screen_size]);

  // If Focus stream is enabled before a snapshot <img> has loaded, probe X-Screen-Width/Height once
  // (with 1 automatic retry) so scaled H.264 stream clicks still map to exact physical coordinates.
  useEffect(() => {
    if (!focusStreamLive || !selectedSerial || resolvedDeviceScreenSize) {
      setProbeFailed(false);
      return;
    }
    const controller = new AbortController();
    let retryTimer: ReturnType<typeof setTimeout> | null = null;

    const runProbe = async (attempt: number) => {
      const attemptController = new AbortController();
      const onOuterAbort = () => attemptController.abort();
      controller.signal.addEventListener("abort", onOuterAbort, { once: true });
      const timeoutId = setTimeout(() => attemptController.abort(), 5000);
      try {
        const probeUrl = api.deviceScreenUrl(selectedSerial, Date.now(), {
          maxWidth: 120,
          format: "jpeg",
          quality: 60,
          platform,
        });
        const res = await fetch(probeUrl, { signal: attemptController.signal });
        void res.body?.cancel();
        if (controller.signal.aborted) return;
        if (res.ok) {
          const w = Number.parseInt(res.headers.get("X-Screen-Width") || "", 10);
          const h = Number.parseInt(res.headers.get("X-Screen-Height") || "", 10);
          if (Number.isFinite(w) && w > 0 && Number.isFinite(h) && h > 0) {
            setScreenSizeState({ serial: selectedSerial, width: w, height: h });
            setProbeFailed(false);
            return;
          }
        }
      } catch {
        if (controller.signal.aborted) return;
      } finally {
        clearTimeout(timeoutId);
        controller.signal.removeEventListener("abort", onOuterAbort);
      }
      if (attempt < 1 && !controller.signal.aborted) {
        retryTimer = setTimeout(() => {
          if (!controller.signal.aborted) void runProbe(attempt + 1);
        }, 1500);
      } else if (!controller.signal.aborted) {
        setProbeFailed(true);
      }
    };

    setProbeFailed(false);
    void runProbe(0);
    return () => {
      controller.abort();
      if (retryTimer !== null) clearTimeout(retryTimer);
    };
  }, [focusStreamLive, selectedSerial, platform, resolvedDeviceScreenSize, probeRetryTick]);

  /** Send a tap / swipe / key to the device, or append it to the active recording of the same device. */
  async function handleDeviceAction(action: DeviceInputPayload) {
    if (!selectedSerial || busyAction || batchActive) return;
    const label = describeInputAction(action);
    const rec = activeRecordingForDevice;
    setBusyAction(rec ? `녹화 중: ${label} 기록…` : `${label} 입력 전송 중…`);
    setError(null);
    try {
      if (rec) {
        const step: RecordedActionResult = slug
          ? await api.recordAction(rec.recording_id, action, undefined, slug)
          : await api.recordAction(rec.recording_id, action);
        appendRecordedStep(rec.recording_id, step);
        for (const other of step.linked ?? []) if (other.step) appendRecordedStep(other.recording_id, other.step);
        if (activeRecordings.length > 1) {
          const missed = waitingDevices(step.linked ?? []);
          // Helping one device leaves the others waiting with their earlier message.
          const open = new Set((step.waiting ?? []).map(w => w.serial));
          mirror.setWaiting(prev => [...prev.filter(w => !missed.some(m => m.serial === w.serial)), ...missed].filter(w => open.has(w.serial)));
          mirror.refreshPreviews();
          setNotice(open.size > 0
            ? `${open.size}대에서는 아직 누르지 못했어요. 노란 칸에 표시된 기기에서 직접 눌러 주세요.`
            : `기기 ${activeRecordings.length}대에 스텝 #${step.step_index}을 기록했어요.`);
        } else {
          setNotice(`녹화 스텝 #${step.step_index} 기록됨: ${label} · 이전 화면 간격 ${step.delay_before_s}초`);
        }
        if (!focusStreamLive) refreshFrame();
      } else if (activeRecordings.length === 0 && mirror.enabled && !mirror.waiting.some(w => w.serial === selectedSerial)) {
        const result = await api.mirrorDeviceInput(selectedSerial, mirror.others.map(d => d.serial), action);
        const missed = waitingDevices(result.targets);
        mirror.setWaiting(missed);
        mirror.refreshPreviews();
        setNotice(missed.length > 0
          ? `${missed.length}대에서는 누르지 못했어요. 노란 칸에 표시된 기기에서 직접 눌러 주세요.`
          : `기기 ${result.targets.length + 1}대에서 함께 눌렀어요.`);
        if (!focusStreamLive) refreshFrame();
      } else {
        // A waiting device catches up alone; the others already did this step.
        mirror.setWaiting(prev => prev.filter(w => w.serial !== selectedSerial));
        await api.sendDeviceInput(selectedSerial, action);
        setNotice(`원격 조작 전송: ${label}`);
        if (!focusStreamLive) window.setTimeout(refreshFrame, 350);
      }
    } catch (err) {
      if (err instanceof ApiError && err.code === "LINKED_DEVICE_WAITING") {
        mirror.setWaiting(err.details.map(d => ({ serial: d.reason, message: waitingMessage(null) })));
        setNotice("아직 앞 스텝을 누르지 못한 기기가 있어요. 노란 칸에 표시된 기기에서 먼저 눌러 주세요.");
      } else setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  /** Show another device of the group large, so the user operates it. */
  function handleOperate(serial: string) {
    setSelectedSerial(serial);
    refreshFrame();
    mirror.refreshPreviews();
    setNotice(mirror.waiting.some(w => w.serial === serial) ? "이 화면에서 같은 버튼을 눌러 주세요." : null);
  }

  /** Go on without the open step on a device whose screen does not need it. */
  async function handleSkipWaiting(serial: string) {
    const rec = activeRecordings.find(r => r.serial === serial);
    if (!rec || busyAction) return;
    setBusyAction("건너뛰는 중…");
    setError(null);
    try {
      const { waiting } = slug ? await api.skipRecordingStep(rec.recording_id, undefined, slug) : await api.skipRecordingStep(rec.recording_id);
      mirror.setWaiting(prev => prev.filter(w => waiting.some(open => open.serial === w.serial)));
      setNotice("그 기기에서는 이 스텝을 건너뛰었어요. 계속 눌러 주세요.");
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  function handleScreenLoad(naturalWidth: number, naturalHeight: number) {
    resetScreenError();
    if (naturalWidth > 0 && naturalHeight > 0 && selectedSerial) {
      setScreenSizeState({ serial: selectedSerial, width: naturalWidth, height: naturalHeight });
    }
  }

  /** Show one device live (used by quick record and the wall's live tiles). */
  function openFocusStream() {
    setFocusStreamEnabled(true);
    setFocusStreamFrozen(false);
    setCanvasViewMode("single");
  }

  return {
    frame,
    canvasViewMode,
    setCanvasViewMode,
    connectedDeviceCount,
    focusStreamEnabled,
    focusStreamFrozen,
    focusStreamHub,
    focusStreamState,
    focusStreamLive,
    toggleFocusStream: () => { setFocusStreamEnabled(prev => !prev); setFocusStreamFrozen(false); },
    toggleFocusStreamFrozen: () => setFocusStreamFrozen(prev => !prev),
    closeFocusStream: () => setFocusStreamEnabled(false),
    openFocusStream,
    probeFailed,
    retryProbe: () => { setProbeFailed(false); setProbeRetryTick(t => t + 1); },
    autoRefreshMs,
    setAutoRefreshMs,
    screenSrc: selectedSerial ? api.deviceScreenUrl(selectedSerial, frameTick) : "",
    screenSize,
    resolvedDeviceScreenSize,
    activeRecordingForDevice,
    handleScreenLoad,
    handleDeviceAction,
    handleOperate,
    handleSkipWaiting,
  };
}

export type LiveStageState = ReturnType<typeof useLiveStage>;
