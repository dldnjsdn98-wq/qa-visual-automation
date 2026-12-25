"use client";
/** 매크로 녹화 탭 컨테이너: 녹화 시작/중지, 목록, 편집 상태. 재생·스텝 편집·내보내기 화면은 components/recording/ 모듈에 있습니다. */
import { useCallback, useEffect, useMemo, useState } from "react";
import type { RecordingDetail, RecordingListItem, RecordingStep, RoiRect, ScenarioUiScaleMode } from "../lib/types";
import { Empty } from "./common";
import { AdvancedOptions } from "./live/advanced-options";
import { deviceShortName, type MirrorState } from "./live/use-mirror-devices";
import { RecordingExportCard, type ExistingScenario } from "./recording/recording-export-card";
import { RecordingPlayer } from "./recording/recording-player";
import { RecordingStepEditor } from "./recording/recording-step-editor";
import { formatActionSummary } from "./recording/recording-visuals";

// Backward-compatible re-export.
export { formatActionSummary } from "./recording/recording-visuals";

export interface RecordingStudioProps {
  selectedSerial: string;
  packageName: string;
  activeRecording: RecordingDetail | null;
  recordingElapsedS: number;
  recordings: RecordingListItem[];
  selectedRecording: RecordingDetail | null;
  selectedRoi: RoiRect | null;
  busy: boolean;
  onStartRecording: (name: string) => void;
  onStopRecording: () => void;
  onSelectRecording: (recordingId: string) => void;
  onRefreshRecordings: () => void;
  onSaveEdits: (recordingId: string, name: string, steps: RecordingStep[]) => Promise<boolean | void>;
  onExportScenario: (recordingId: string, filename: string, uiScaleMode?: ScenarioUiScaleMode) => Promise<string | void | null>;
  /** Optional 1-click next-step callbacks shown right after exporting a scenario. */
  onGoToRun?: (filename: string) => void;
  onGoToMultiBatch?: (filename: string) => void;
  connectedDeviceCount?: number;
  /** Saved scenarios, so exporting never replaces one without asking. */
  existingScenarios?: readonly ExistingScenario[];
  /** Project workspace slug; media URLs carry `?project_slug=` only when non-empty (legacy shared root otherwise). */
  projectSlug?: string | null;
  /** Operate and record several devices together; offered when two or more are connected. */
  mirror?: MirrorState;
}

export function RecordingStudio({
  selectedSerial,
  activeRecording,
  recordingElapsedS,
  recordings,
  selectedRecording,
  selectedRoi,
  busy,
  onStartRecording,
  onStopRecording,
  onSelectRecording,
  onRefreshRecordings,
  onSaveEdits,
  onExportScenario,
  onGoToRun,
  onGoToMultiBatch,
  connectedDeviceCount = 0,
  existingScenarios,
  projectSlug,
  mirror,
}: RecordingStudioProps) {
  const [recNameInput, setRecNameInput] = useState("새 시나리오");
  const [editSteps, setEditSteps] = useState<RecordingStep[]>([]);
  const [editName, setEditName] = useState("");

  const resetEdits = useCallback(() => {
    setEditSteps((selectedRecording?.steps ?? []).map(s => ({ ...s, watch_regions: [...(s.watch_regions || [])] })));
    setEditName(selectedRecording?.name || "");
  }, [selectedRecording]);
  useEffect(() => { resetEdits(); }, [resetEdits]);

  const hasUnsavedEdits = useMemo(() => {
    if (!selectedRecording) return false;
    if (editName !== (selectedRecording.name || "")) return true;
    if (editSteps.length !== selectedRecording.steps.length) return true;
    return editSteps.some((step, idx) => {
      const orig = selectedRecording.steps[idx];
      if (!orig) return true;
      return (
        step.step_index !== orig.step_index ||
        step.name !== orig.name ||
        step.delay_before_s !== orig.delay_before_s ||
        JSON.stringify(step.watch_regions || []) !== JSON.stringify(orig.watch_regions || [])
      );
    });
  }, [selectedRecording, editName, editSteps]);

  // A recording made together with another device belongs to that one; it is saved with it.
  const mainRecordings = recordings.filter(item => !item.linked_to || !recordings.some(r => r.recording_id === item.linked_to));
  const linkedCount = selectedRecording?.linked?.length ?? 0;

  return (
    <section className="live-card rec-studio" aria-label="행동 녹화 및 영상 타임라인">
      <div className="live-card-head">
        <div>
          <h2>화면을 눌러 시나리오 만들기</h2>
        </div>
        <button type="button" onClick={onRefreshRecordings} disabled={busy}>
          녹화 목록 새로고침
        </button>
      </div>

      {/* Record start / stop bar */}
      <div className={`rec-bar ${activeRecording ? "rec-bar-active" : ""}`}>
        {activeRecording ? (
          <>
            <span className="rec-dot" aria-hidden="true" />
            <strong>
              녹화 중 ({activeRecording.name}) · {recordingElapsedS.toFixed(1)}초 · {activeRecording.steps.length}스텝
            </strong>
            <span className="muted">누르기·밀기·뒤로·홈이 모두 기록돼요.</span>
            <button type="button" className="rec-stop-btn" onClick={onStopRecording} disabled={busy}>
              ■ 녹화 끝내기
            </button>
          </>
        ) : (
          <>
            <div className="field" style={{ flex: "1 1 220px", margin: 0 }}>
              <label htmlFor="rec-name-input">새 녹화 이름</label>
              <input
                id="rec-name-input"
                value={recNameInput}
                onChange={e => setRecNameInput(e.target.value)}
                placeholder="예: 상점 구매 흐름"
              />
            </div>
            <button
              type="button"
              className="rec-start-btn"
              onClick={() => onStartRecording(recNameInput)}
              disabled={!selectedSerial || busy}
            >
              ● 녹화 시작
            </button>
            {mirror?.available && (
              <div className="mirror-record-options">
                <label className="check">
                  <input type="checkbox" checked={mirror.enabled} disabled={busy} onChange={e => mirror.setEnabled(e.target.checked)} />
                  <span>기기 {mirror.deviceCount}대를 함께 녹화하기</span>
                </label>
                {mirror.others.map(device => (
                  <div className="field" key={device.serial}>
                    <label htmlFor={`mirror-app-${device.serial}`}>{deviceShortName(device)}에서 여는 앱</label>
                    <input
                      id={`mirror-app-${device.serial}`}
                      value={mirror.appFor(device)}
                      onChange={e => mirror.setApp(device.serial, e.target.value)}
                      placeholder="앱 이름 (예: com.example.game)"
                    />
                  </div>
                ))}
              </div>
            )}
          </>
        )}
      </div>

      {activeRecording && activeRecording.steps.length > 0 && (
        <section className="rec-active-feed" aria-label="녹화 중 실시간 기록 내역">
          <strong>방금 기록된 행동 ({activeRecording.steps.length}개):</strong>
          <ol className="rec-flow-list">
            {activeRecording.steps.map(step => (
              <li key={step.step_index} className="rec-flow-item">
                <span>#{step.step_index}</span>
                <span>{formatActionSummary(step.action)}</span>
                <small className="muted">+{step.delay_before_s.toFixed(1)}s</small>
              </li>
            ))}
          </ol>
        </section>
      )}

      {/* Saved recordings list; out of the way while recording so only the device and the stop button matter */}
      {!activeRecording && <div className="rec-layout">
        <div className="rec-list-col">
          <h3>저장된 녹화 ({mainRecordings.length}건)</h3>
          {mainRecordings.length === 0 ? (
            <Empty>아직 녹화가 없어요. 「● 녹화 시작」을 누르고 기기 화면을 눌러 보세요.</Empty>
          ) : (
            <ul className="live-run-list">
              {mainRecordings.map(item => (
                <li key={item.recording_id}>
                  <button
                    type="button"
                    aria-current={selectedRecording?.recording_id === item.recording_id ? "true" : undefined}
                    onClick={() => onSelectRecording(item.recording_id)}
                  >
                    <div className="live-run-item-top">
                      <strong>{item.name || item.recording_id.slice(0, 8)}</strong>
                      <span className={`status-badge ${item.status === "recording" ? "quality-fail" : "quality-pass"}`}>
                        {item.status === "recording" ? "REC" : `${item.duration_s}s`}
                      </span>
                    </div>
                    <small>
                      액션 {item.step_count}개 · 프레임 {item.frame_count}장
                      {item.video_artifact ? " · 영상 포함" : ""}
                      {item.linked && item.linked.length > 0 ? ` · 기기 ${item.linked.length + 1}대` : ""}
                    </small>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Selected Recording Player & Timeline */}
        <div className="rec-detail-col">
          {!selectedRecording ? (
            recordings.length > 0 && <Empty>녹화를 고르면 영상을 다시 보고 시나리오로 저장할 수 있어요.</Empty>
          ) : (
            <>
              <div className="rec-timeline-box">
                <RecordingExportCard
                  recording={selectedRecording}
                  steps={editSteps}
                  busy={busy}
                  onSaveEdits={name => onSaveEdits(selectedRecording.recording_id, name ?? editName, editSteps)}
                  onExportScenario={onExportScenario}
                  onGoToRun={onGoToRun}
                  onGoToMultiBatch={onGoToMultiBatch}
                  connectedDeviceCount={connectedDeviceCount}
                  existingScenarios={existingScenarios}
                />
                <AdvancedOptions title="녹화 영상 보기" summary={[`${selectedRecording.duration_s}초`]}>
                  <RecordingPlayer recording={selectedRecording} projectSlug={projectSlug} />
                </AdvancedOptions>
                {linkedCount > 0 && (
                  <small className="muted">
                    기기 {linkedCount + 1}대의 화면이 시나리오 하나에 함께 저장돼요. 스텝 이름·간격·삭제는 모든 기기에, 감시 영역은 이 녹화의 화면에만 적용돼요.
                  </small>
                )}
                <AdvancedOptions title="스텝 다듬기" summary={[hasUnsavedEdits ? "저장하지 않은 변경 있음" : "이름·간격·감시 영역 (선택)"]} customized={hasUnsavedEdits}>
                  <RecordingStepEditor
                    recording={selectedRecording}
                    steps={editSteps}
                    hasUnsavedEdits={hasUnsavedEdits}
                    selectedRoi={selectedRoi}
                    busy={busy}
                    onStepsChange={setEditSteps}
                    onRevert={resetEdits}
                    onSave={() => void onSaveEdits(selectedRecording.recording_id, editName, editSteps)}
                    projectSlug={projectSlug}
                  />
                </AdvancedOptions>
              </div>
            </>
          )}
        </div>
      </div>}
    </section>
  );
}
