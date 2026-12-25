"use client";
/** 녹화 스텝 편집: 화면 간격(초)·이름·스텝 제거·감시 영역(ROI) 연결. 편집 상태는 RecordingStudio가 보관하고 여기서는 변경만 알립니다. */
import { useState } from "react";
import type { RecordingDetail, RecordingStep, RoiRect } from "../../lib/types";
import { Empty } from "../common";
import { formatActionSummary, recordingMediaUrl, SwipeMarkerOverlay } from "./recording-visuals";

export interface RecordingStepEditorProps {
  recording: RecordingDetail;
  steps: RecordingStep[];
  hasUnsavedEdits: boolean;
  /** ROI currently dragged on the live canvas; can be attached to a step. */
  selectedRoi: RoiRect | null;
  busy: boolean;
  onStepsChange: (update: (steps: RecordingStep[]) => RecordingStep[]) => void;
  onRevert: () => void;
  onSave: () => void;
  projectSlug?: string | null;
}

export function RecordingStepEditor({
  recording,
  steps,
  hasUnsavedEdits,
  selectedRoi,
  busy,
  onStepsChange,
  onRevert,
  onSave,
  projectSlug,
}: RecordingStepEditorProps) {
  const [roiLabelDraft, setRoiLabelDraft] = useState("watched_data");

  function updateStep(stepIndex: number, patch: Partial<RecordingStep>) {
    onStepsChange(prev => prev.map(s => (s.step_index === stepIndex ? { ...s, ...patch } : s)));
  }

  function removeStep(stepIndex: number) {
    onStepsChange(prev => prev.filter(s => s.step_index !== stepIndex));
  }

  function attachCurrentRoiToStep(stepIndex: number) {
    if (!selectedRoi) return;
    const name = roiLabelDraft.trim() || `roi_${stepIndex}`;
    onStepsChange(prev =>
      prev.map(s => {
        if (s.step_index !== stepIndex) return s;
        const nextList = (s.watch_regions || []).filter(r => r.name !== name);
        nextList.push({
          name,
          region: { ...selectedRoi },
          check_visual: true,
          visual_threshold: 0.98,
          check_ocr: true,
        });
        return { ...s, watch_regions: nextList };
      }),
    );
  }

  return (
    <>
      <div className="live-card-head" style={{ marginBottom: 10 }}>
        <h3>스텝별 화면 간격(초) &amp; 스크린샷 타임라인 ({steps.length}개 액션)</h3>
        <div className="live-inline-row">
          {hasUnsavedEdits && <span className="status-badge quality-review">미저장 변경</span>}
          <button
            type="button"
            onClick={onRevert}
            disabled={busy || !hasUnsavedEdits || recording.status === "recording"}
          >
            원래대로 되돌리기
          </button>
          <button
            type="button"
            onClick={onSave}
            disabled={busy || recording.status === "recording"}
          >
            간격/스텝 편집 저장
          </button>
        </div>
      </div>

      {steps.length === 0 ? (
        <Empty>기록된 액션 스텝이 없습니다. 녹화 중 화면을 클릭해 액션을 기록해 주세요.</Empty>
      ) : (
        <div className="rec-filmstrip">
          {steps.map(step => (
            <div key={step.step_index} className="rec-step-card">
              <div className="rec-interval-pill">
                <label htmlFor={`rec-delay-${step.step_index}`}>이전 화면 후 대기 간격(초):</label>
                <input
                  id={`rec-delay-${step.step_index}`}
                  type="number"
                  step="0.1"
                  min={0}
                  max={60}
                  value={step.delay_before_s}
                  onChange={e => updateStep(step.step_index, { delay_before_s: Math.max(0, Number(e.target.value) || 0) })}
                  style={{ width: 84 }}
                />
                <span>초</span>
                <span className="muted">· 시각 {(step.timestamp_ms / 1000).toFixed(1)}s</span>
              </div>

              <div className="rec-step-header">
                <div className="live-inline-row" style={{ flex: 1 }}>
                  <strong>Step #{step.step_index}</strong>
                  <input
                    aria-label={`스텝 ${step.step_index} 이름`}
                    value={step.name}
                    onChange={e => updateStep(step.step_index, { name: e.target.value })}
                    style={{ maxWidth: 220 }}
                  />
                  <span className="status-badge processing-running">{formatActionSummary(step.action)}</span>
                </div>
                <button type="button" onClick={() => removeStep(step.step_index)}>
                  스텝 제거
                </button>
              </div>

              <div className="rec-step-screens">
                <figure>
                  <figcaption>입력 직전 화면 (Before)</figcaption>
                  <div className="live-screen-frame">
                    <img
                      src={recordingMediaUrl(recording.recording_id, step.before_frame, projectSlug)}
                      alt={`Step ${step.step_index} 입력 직전`}
                    />
                    {step.action.kind === "tap" && typeof step.action.x === "number" && typeof step.action.y === "number" && recording.screen_width > 0 && (
                      <div
                        className="rec-tap-ring"
                        style={{
                          left: `${(step.action.x / recording.screen_width) * 100}%`,
                          top: `${(step.action.y / recording.screen_height) * 100}%`,
                        }}
                      />
                    )}
                    <SwipeMarkerOverlay
                      action={step.action}
                      width={recording.screen_width}
                      height={recording.screen_height}
                    />
                  </div>
                </figure>

                <figure>
                  <figcaption>입력 직후 화면 (After)</figcaption>
                  <img
                    src={recordingMediaUrl(recording.recording_id, step.after_frame, projectSlug)}
                    alt={`Step ${step.step_index} 입력 직후`}
                  />
                </figure>

                {step.tap_crop && (
                  <figure className="rec-crop-fig">
                    <figcaption>자동 인식 버튼 크롭</figcaption>
                    <img
                      src={recordingMediaUrl(recording.recording_id, step.tap_crop, projectSlug)}
                      alt={`Step ${step.step_index} 버튼 크롭`}
                    />
                  </figure>
                )}
              </div>

              {/* Optional ROI attachment to this recorded step */}
              <div className="rec-step-roi-row">
                <small>
                  감시 영역(ROI):{" "}
                  {step.watch_regions.length > 0
                    ? step.watch_regions.map(r => `${r.name} (${r.region.width}×${r.region.height})`).join(", ")
                    : "없음"}
                </small>
                <div className="live-inline-row">
                  <input
                    aria-label={`스텝 ${step.step_index} 감시 영역 이름`}
                    value={roiLabelDraft}
                    onChange={e => setRoiLabelDraft(e.target.value)}
                    placeholder="ROI 이름"
                    style={{ width: 130 }}
                  />
                  <button
                    type="button"
                    disabled={!selectedRoi}
                    onClick={() => attachCurrentRoiToStep(step.step_index)}
                    title={selectedRoi ? "라이브 화면에서 드래그한 영역을 이 스텝의 감시 영역으로 추가" : "먼저 라이브 화면에서 영역을 드래그해 주세요"}
                  >
                    드래그한 ROI를 이 스텝에 추가
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
