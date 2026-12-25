"use client";
/** 녹화 → 시나리오(.yaml) 내보내기: 흐름 미리보기, 파일명·스케일 설정, 저장 후 다음 단계 이동. 내보내기 옵션은 여기에 추가합니다. */
import { useEffect, useState } from "react";
import type { RecordingDetail, RecordingStep, ScenarioListItem, ScenarioUiScaleMode } from "../../lib/types";
import { AdvancedOptions } from "../live/advanced-options";
import { UI_SCALE_MODE_OPTIONS } from "../live/live-helpers";
import { formatActionSummary } from "./recording-visuals";

export type ExistingScenario = Pick<ScenarioListItem, "filename" | "name">;

export interface RecordingExportCardProps {
  recording: RecordingDetail;
  /** Edited steps (including unsaved changes); saved right before exporting. */
  steps: RecordingStep[];
  busy: boolean;
  /** `name` renames the recording, which also becomes the scenario name. `false` = not saved. */
  onSaveEdits: (name?: string) => Promise<boolean | void>;
  /** Resolves to `null` when the export failed. */
  onExportScenario: (recordingId: string, filename: string, uiScaleMode?: ScenarioUiScaleMode) => Promise<string | void | null>;
  onGoToRun?: (filename: string) => void;
  onGoToMultiBatch?: (filename: string) => void;
  connectedDeviceCount: number;
  /** Saved scenarios of this workspace, used to avoid overwriting one silently. */
  existingScenarios?: readonly ExistingScenario[];
}

/** The backend accepts ASCII `.yaml` / `.yml` names only. */
const isScenarioFilename = (value: string) => /^[A-Za-z0-9][A-Za-z0-9._-]{0,78}\.ya?ml$/.test(value) && !value.includes("..");

/**
 * File a typed scenario name is stored as. A valid `.yaml` name is used as is; anything else (e.g. `상점 구매`) becomes
 * a safe name with the recording id, so two scenarios with similar Korean names never overwrite each other.
 */
export function scenarioFilenameFor(recordingId: string, typedName: string): string {
  const typed = typedName.trim();
  if (isScenarioFilename(typed)) return typed;
  const stem = typed
    .replace(/\.ya?ml$/i, "")
    .replace(/[^A-Za-z0-9-]+/g, "_")
    .replace(/^[^A-Za-z0-9]+|[^A-Za-z0-9]+$/g, "")
    .slice(0, 40);
  return `${stem || "rec"}_${recordingId.slice(0, 6)}.yaml`;
}

export interface ExportTarget { filename: string; /** This file exists and saving replaces it; ask first. */ replaces: boolean }

/**
 * Never lands on another scenario by accident: a name that is new for this recording gets the next free file
 * (`rec_abc123_2.yaml`); only saving the same name again, or typing an existing file name, replaces that file.
 */
export function resolveExportTarget(recordingId: string, typedName: string, existing: readonly ExistingScenario[]): ExportTarget {
  const typed = typedName.trim();
  const first = scenarioFilenameFor(recordingId, typed);
  // Windows file names are case-insensitive.
  const find = (filename: string) => existing.find(item => item.filename.toLowerCase() === filename.toLowerCase());
  if (isScenarioFilename(typed)) return { filename: first, replaces: Boolean(find(first)) };
  for (let n = 1; ; n += 1) {
    const filename = n === 1 ? first : first.replace(/\.yaml$/, `_${n}.yaml`);
    const taken = find(filename);
    if (!taken || taken.name === typed) return { filename, replaces: Boolean(taken) };
  }
}

export function RecordingExportCard({
  recording,
  steps,
  busy,
  onSaveEdits,
  onExportScenario,
  onGoToRun,
  onGoToMultiBatch,
  connectedDeviceCount,
  existingScenarios = [],
}: RecordingExportCardProps) {
  const [scenarioName, setScenarioName] = useState(recording.name || "");
  const [exportScaleMode, setExportScaleMode] = useState<ScenarioUiScaleMode>("stretch");
  const [lastExported, setLastExported] = useState<{ filename: string; label: string } | null>(null);

  useEffect(() => {
    // Intentionally keyed only on recording_id so same-recording refetches (e.g. after onSaveEdits)
    // preserve the user's custom scenario name, scale mode, and post-export next-step bar.
    setExportScaleMode("stretch");
    setLastExported(null);
    setScenarioName(recording.name || "");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [recording.recording_id]);

  async function handleExport() {
    const typed = scenarioName.trim();
    const { filename: target, replaces } = resolveExportTarget(recording.recording_id, typed, existingScenarios);
    if (replaces && !window.confirm(`이미 저장한 ‘${typed}’ 시나리오가 있어요. 이 녹화로 바꿀까요?\n그 시나리오에 따로 추가한 비교·제외 영역은 사라져요.`)) return;
    // A typed file name stays a file name; any other text is the name people will see in the scenario list.
    const saved = await onSaveEdits(isScenarioFilename(typed) ? undefined : typed);
    if (saved === false) return; // Exporting now would write the old steps and hide the error.
    const exported = await onExportScenario(recording.recording_id, target, exportScaleMode);
    if (exported !== null) setLastExported({ filename: typeof exported === "string" ? exported : target, label: typed });
  }

  return (
    <>
      {/* Scenario flow summary before export */}
      {steps.length > 0 && (
        <section className="rec-scenario-preview" aria-label="시나리오 흐름 요약">
          <div className="rec-scenario-preview-head">
            <strong>이렇게 실행돼요 ({steps.length}스텝)</strong>
          </div>
          <ol className="rec-flow-list">
            {steps.map(step => (
              <li key={step.step_index} className="rec-flow-item">
                <strong>#{step.step_index}</strong>
                <span className="muted">⏱ {step.delay_before_s.toFixed(1)}s</span>
                <span>{step.name}</span>
                <code>{formatActionSummary(step.action)}</code>
              </li>
            ))}
          </ol>
        </section>
      )}

      {/* Export to YAML Scenario */}
      <div className="rec-export-bar">
        <div className="field" style={{ flex: "1 1 200px", margin: 0 }}>
          <label htmlFor="rec-export-filename">시나리오 이름</label>
          <input
            id="rec-export-filename"
            value={scenarioName}
            onChange={e => setScenarioName(e.target.value)}
            maxLength={80}
            placeholder="예: 상점 구매"
          />
        </div>
        <button
          type="button"
          className="primary"
          disabled={busy || recording.status === "recording" || steps.length === 0 || !scenarioName.trim()}
          onClick={() => void handleExport()}
        >
          시나리오로 저장
        </button>
      </div>
      <AdvancedOptions title="다른 해상도 기기 맞춤" summary={[UI_SCALE_MODE_OPTIONS.find(o => o.value === exportScaleMode)?.label ?? exportScaleMode]} customized={exportScaleMode !== "stretch"}>
        <div className="field">
          <label htmlFor="rec-export-scale-mode">UI 스케일 모드</label>
          <select
            id="rec-export-scale-mode"
            value={exportScaleMode}
            onChange={e => setExportScaleMode(e.target.value as ScenarioUiScaleMode)}
          >
            {UI_SCALE_MODE_OPTIONS.map(o => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
        <small className="muted">
          기준 해상도 {recording.screen_width}×{recording.screen_height} · 저장 파일 <code>{resolveExportTarget(recording.recording_id, scenarioName, existingScenarios).filename}</code>
        </small>
      </AdvancedOptions>

      {lastExported && (onGoToRun || (connectedDeviceCount >= 2 && onGoToMultiBatch)) && (
        <div className="rec-export-next-bar">
          <span role="status">
            ✓ <strong>{lastExported.label}</strong> 저장했어요
          </span>
          <div className="live-inline-row">
            {onGoToRun && (
              <button type="button" className="primary" onClick={() => onGoToRun(lastExported.filename)}>
                다음: 실행
              </button>
            )}
            {connectedDeviceCount >= 2 && onGoToMultiBatch && (
              <button type="button" onClick={() => onGoToMultiBatch(lastExported.filename)}>
                {connectedDeviceCount}대에서 함께 실행
              </button>
            )}
          </div>
        </div>
      )}
    </>
  );
}
