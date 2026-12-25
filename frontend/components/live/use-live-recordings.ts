"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../../lib/api";
import type { RecordingDetail, RecordingDevice, RecordingListItem, RecordingStep, ScenarioUiScaleMode } from "../../lib/types";

export interface UseLiveRecordingsOptions {
  slug: string;
  selectedSerial: string;
  /** App on the device screen when a recording starts. */
  appToRecord: () => Promise<string>;
  onRecordingChange?: (recording: boolean) => void;
  setBusyAction: (label: string | null) => void;
  setError: (err: unknown) => void;
  setNotice: (msg: string | null) => void;
  onRecordingStartedUi: () => void;
  onScenarioExported: (filename: string) => Promise<void>;
}

export function useLiveRecordings({
  slug,
  selectedSerial,
  appToRecord,
  onRecordingChange,
  setBusyAction,
  setError,
  setNotice,
  onRecordingStartedUi,
  onScenarioExported,
}: UseLiveRecordingsOptions) {
  const [recordings, setRecordings] = useState<RecordingListItem[]>([]);
  /** Running recordings, one per device; the first is the main one. Empty while not recording. */
  const [activeRecordings, setActiveRecordings] = useState<RecordingDetail[]>([]);
  /** The recording of the device on screen. */
  const activeRecording = activeRecordings.find(r => r.serial === selectedSerial) ?? activeRecordings[0] ?? null;
  const [selectedRecording, setSelectedRecording] = useState<RecordingDetail | null>(null);
  const [recordingStartedAt, setRecordingStartedAt] = useState<number | null>(null);
  const [recordingElapsedS, setRecordingElapsedS] = useState(0);

  const onRecordingRef = useRef(onRecordingChange);
  useEffect(() => { onRecordingRef.current = onRecordingChange; });

  const loadRecordings = useCallback(async () => {
    try {
      const data = slug ? await api.listRecordings(undefined, slug) : await api.listRecordings();
      setRecordings(data.items);
    } catch {
      /* optional until backend restarted */
    }
  }, [slug]);

  useEffect(() => {
    void loadRecordings();
  }, [loadRecordings]);

  const recordingActive = activeRecordings.length > 0;
  useEffect(() => { onRecordingRef.current?.(recordingActive); }, [recordingActive]);
  useEffect(() => () => { onRecordingRef.current?.(false); }, []);

  useEffect(() => {
    if (!recordingActive || recordingStartedAt === null) return;
    const timer = window.setInterval(() => {
      setRecordingElapsedS((Date.now() - recordingStartedAt) / 1000);
    }, 200);
    return () => window.clearInterval(timer);
  }, [recordingActive, recordingStartedAt]);

  async function handleStartRecording(name: string, main: Omit<RecordingDevice, "serial"> = {}, linked: RecordingDevice[] = []) {
    if (!selectedSerial) {
      setError(new Error("연결된 기기를 먼저 선택해 주세요."));
      return;
    }
    setBusyAction("행동 녹화 시작 중…");
    setError(null);
    setNotice(null);
    try {
      const payload = {
        serial: selectedSerial,
        name: name.trim() || undefined,
        package_name: (await appToRecord()).trim() || null,
        frame_interval_ms: 900,
        ...main,
        ...(linked.length > 0 ? { linked } : {}),
      };
      const rec = slug ? await api.startRecording(payload, undefined, slug) : await api.startRecording(payload);
      setActiveRecordings([rec, ...(rec.linked_recordings ?? [])]);
      setRecordingStartedAt(Date.now());
      setRecordingElapsedS(0);
      onRecordingStartedUi();
      setNotice(linked.length > 0 ? `기기 ${linked.length + 1}대를 함께 녹화해요. 한 기기만 누르면 돼요.` : "녹화를 시작했어요. 화면을 누르면 순서대로 기록돼요.");
      await loadRecordings();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleStopRecording() {
    const main = activeRecordings[0];
    if (!main) return;
    setBusyAction("녹화 중지 및 연속 영상 생성 중…");
    setError(null);
    setNotice(null);
    try {
      const done = slug ? await api.stopRecording(main.recording_id, undefined, slug) : await api.stopRecording(main.recording_id);
      setActiveRecordings([]);
      setRecordingStartedAt(null);
      setSelectedRecording(done);
      setNotice(`녹화 완료: 총 ${done.duration_s}초, 액션 ${done.steps.length}개, 프레임 ${done.frames.length}장 저장됨.`);
      await loadRecordings();
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleSelectRecording(recordingId: string) {
    setBusyAction("녹화 타임라인 불러오는 중…");
    setError(null);
    try {
      const detail = slug ? await api.getRecording(recordingId, undefined, slug) : await api.getRecording(recordingId);
      setSelectedRecording(detail);
    } catch (err) {
      setError(err);
    } finally {
      setBusyAction(null);
    }
  }

  async function handleSaveRecordingEdits(recordingId: string, name: string, steps: RecordingStep[]): Promise<boolean> {
    setBusyAction("녹화 스텝·간격 저장 중…");
    setError(null);
    setNotice(null);
    try {
      const payload = {
        name,
        steps: steps.map(s => ({
          step_index: s.step_index,
          name: s.name,
          delay_before_s: s.delay_before_s,
          watch_regions: s.watch_regions,
        })),
      };
      const updated = slug ? await api.updateRecording(recordingId, payload, undefined, slug) : await api.updateRecording(recordingId, payload);
      setSelectedRecording(updated);
      setNotice("녹화 스텝과 화면 간격 설정을 저장했습니다.");
      await loadRecordings();
      return true;
    } catch (err) {
      setError(err);
      return false;
    } finally {
      setBusyAction(null);
    }
  }

  async function handleExportRecordingScenario(
    recordingId: string,
    filename: string,
    uiScaleMode?: ScenarioUiScaleMode,
  ): Promise<string | null> {
    setBusyAction("녹화를 시나리오 YAML로 변환 중…");
    setError(null);
    setNotice(null);
    try {
      const scaleArg = uiScaleMode && uiScaleMode !== "stretch" ? uiScaleMode : undefined;
      const res = slug
        ? scaleArg
          ? await api.exportRecordingScenario(recordingId, filename, undefined, undefined, slug, scaleArg)
          : await api.exportRecordingScenario(recordingId, filename, undefined, undefined, slug)
        : scaleArg
          ? await api.exportRecordingScenario(recordingId, filename, undefined, undefined, undefined, scaleArg)
          : await api.exportRecordingScenario(recordingId, filename);
      setNotice(`시나리오 저장 완료: ${res.name || res.filename} (스텝 ${res.steps}개${(res.devices ?? 1) > 1 ? ` · 기기 ${res.devices}대에서 실행 가능` : ""})`);
      await onScenarioExported(res.filename);
      return res.filename;
    } catch (err) {
      setError(err);
      return null;
    } finally {
      setBusyAction(null);
    }
  }

  function appendRecordedStep(recordingId: string, step: RecordingStep) {
    setActiveRecordings(prev => prev.map(rec => (rec.recording_id === recordingId ? { ...rec, steps: [...rec.steps, step] } : rec)));
  }

  return {
    recordings,
    activeRecordings,
    activeRecording,
    selectedRecording,
    recordingElapsedS,
    recordingActive,
    loadRecordings,
    handleStartRecording,
    handleStopRecording,
    handleSelectRecording,
    handleSaveRecordingEdits,
    handleExportRecordingScenario,
    appendRecordedStep,
  };
}
