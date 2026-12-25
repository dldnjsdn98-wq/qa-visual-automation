"use client";
import { useState } from "react";
import type { DevicePlatform, QaRunListItem, QaRunMode, ScenarioListItem } from "../../lib/types";
import { Empty } from "../common";
import { AdvancedOptions } from "./advanced-options";
import { runStatusLabel, runStatusTone } from "./live-helpers";

export interface RunExecutionPanelProps {
  scenarios: ScenarioListItem[];
  selectedScenario: string;
  latestBaselines: Record<string, string>;
  baselineRunId: string;
  baselineCandidates: QaRunListItem[];
  ocrLanguage: string;
  repeatCount: number;
  runOcr: boolean;
  selectedSerial: string;
  busy: boolean;
  onRefresh: () => void;
  /** Called when the scenario select changes; the container also resets the baseline selection. */
  onScenarioChange: (filename: string) => void;
  onBaselineRunIdChange: (runId: string) => void;
  onOcrLanguageChange: (language: string) => void;
  onRepeatCountChange: (count: number) => void;
  onRunOcrChange: (enabled: boolean) => void;
  onExecuteRun: (mode: QaRunMode) => void;
  /** Platform of the selected device; candidates are expected to be pre-filtered to it. */
  activePlatform?: DevicePlatform;
  /** Same-platform active baseline (pinned first, then latest). `undefined` keeps the legacy latestBaselines lookup. */
  activeBaseline?: ActiveBaseline | null;
  /** App opened before the run; empty means the run starts from the current screen. */
  targetApp?: string;
}

export interface ActiveBaseline {
  runId: string;
  pinned: boolean;
}

/** Same-platform baseline: `pinned_baselines` → `latest_baselines_by_platform` → legacy `latest_baselines`
 *  (legacy fallback only for Android or when the backend has no per-platform map). */
export function resolveActiveBaseline(
  scenario: string,
  platform: DevicePlatform,
  maps: { latest: Record<string, string>; byPlatform?: Record<string, string>; pinned?: Record<string, string> },
): ActiveBaseline | null {
  if (!scenario) return null;
  const key = `${scenario}:${platform}`;
  const pinned = maps.pinned?.[key];
  if (pinned) return { runId: pinned, pinned: true };
  const latest = maps.byPlatform?.[key];
  if (latest) return { runId: latest, pinned: false };
  const legacy = !maps.byPlatform || platform === "android" ? maps.latest[scenario] : undefined;
  return legacy ? { runId: legacy, pinned: false } : null;
}

const PIN_LABEL = "📌 고정";

/** One-line summary shown while the advanced run options are collapsed. */
export function summarizeRunOptions({ baselineRunId, runOcr, ocrLanguage, repeatCount }: Pick<RunExecutionPanelProps, "baselineRunId" | "runOcr" | "ocrLanguage" | "repeatCount">): string[] {
  return [
    baselineRunId ? `기준선 ${baselineRunId.slice(0, 8)}` : "자동 기준선",
    runOcr ? `OCR ${ocrLanguage || "ko"}` : "OCR 끔",
    `${repeatCount}회`,
  ];
}

/** 3단계: 시나리오 하나를 골라 기준 화면을 저장하거나 비교 실행합니다. */
export function RunExecutionPanel({
  scenarios,
  selectedScenario,
  latestBaselines,
  baselineRunId,
  baselineCandidates,
  ocrLanguage,
  repeatCount,
  runOcr,
  selectedSerial,
  busy,
  onRefresh,
  onScenarioChange,
  onBaselineRunIdChange,
  onOcrLanguageChange,
  onRepeatCountChange,
  onRunOcrChange,
  onExecuteRun,
  activePlatform,
  activeBaseline,
  targetApp,
}: RunExecutionPanelProps) {
  const baseline: ActiveBaseline | null = activeBaseline !== undefined
    ? activeBaseline
    : selectedScenario && latestBaselines[selectedScenario] ? { runId: latestBaselines[selectedScenario], pinned: false } : null;
  const hasBaseline = Boolean(baseline || baselineRunId);
  const platformTag = activePlatform ? ` · ${activePlatform === "ios" ? "iOS" : "AOS"}` : "";
  return (
    <section className="live-card" aria-label="시나리오 실행">
      <div className="live-card-head">
        <h2>무엇을 실행할까요?</h2>
        <button type="button" onClick={onRefresh} disabled={busy}>
          목록 새로고침
        </button>
      </div>

      <div className="live-run-form">
        <div className="field">
          <label htmlFor="live-scenario-select">실행할 시나리오</label>
          <select
            id="live-scenario-select"
            value={selectedScenario}
            onChange={e => onScenarioChange(e.target.value)}
          >
            <option value="">시나리오 선택</option>
            {scenarios.map(s => (
              <option key={s.filename} value={s.filename}>
                {s.name ? `${s.name} (${s.filename})` : s.filename}{s.valid ? "" : " [오류]"}
              </option>
            ))}
          </select>
          {selectedScenario && baseline && (
            <small className="live-active-baseline">
              {baseline.pinned ? "고정한 기준 화면" : "최근 기준 화면"}{platformTag}: <code>{baseline.runId.slice(0, 10)}</code>
              {baseline.pinned && <span className="live-pin-badge">{PIN_LABEL}</span>}
            </small>
          )}
          {selectedScenario && !hasBaseline && (
            <small className="live-baseline-hint">
              아직 저장된 기준 화면이 없어요{platformTag}. [기준 화면 저장]을 먼저 눌러 주세요.
            </small>
          )}
        </div>

        {selectedScenario && targetApp !== undefined && (
          <small className="muted">
            {targetApp ? <>실행하면 <code>{targetApp}</code> 앱이 앞으로 와요. 녹화를 시작한 화면에 맞춰 두세요.</> : "앱을 따로 열지 않고 지금 화면에서 바로 시작해요."}
          </small>
        )}

        <div className="live-run-buttons">
          <button
            type="button"
            className={selectedScenario && !hasBaseline ? "primary" : undefined}
            onClick={() => onExecuteRun("baseline")}
            disabled={!selectedSerial || !selectedScenario || busy}
          >
            기준 화면 저장
          </button>
          <button
            type="button"
            className={!selectedScenario || hasBaseline ? "primary" : undefined}
            onClick={() => onExecuteRun("compare")}
            disabled={!selectedSerial || !selectedScenario || busy}
          >
            비교 실행
          </button>
        </div>
        <AdvancedOptions
          title="실행 옵션"
          summary={summarizeRunOptions({ baselineRunId, runOcr, ocrLanguage, repeatCount })}
          customized={Boolean(baselineRunId) || !runOcr || repeatCount !== 1}
        >
          <div className="field">
            <label htmlFor="live-baseline-select">비교 대상 기준선</label>
            <select
              id="live-baseline-select"
              value={baselineRunId}
              onChange={e => onBaselineRunIdChange(e.target.value)}
            >
              <option value="">최신 기준선 자동 선택</option>
              {baselineCandidates.map(run => (
                <option key={run.run_id} value={run.run_id}>
                  {run.pinned ? `${PIN_LABEL} · ` : ""}{run.run_id.slice(0, 8)} · {run.created_at ? run.created_at.slice(0, 19).replace("T", " ") : ""}{run.screen_size ? ` · ${run.screen_size.width}×${run.screen_size.height}` : ""}
                </option>
              ))}
            </select>
          </div>

          <div className="form-grid">
            <div className="field">
              <label htmlFor="live-ocr-lang">OCR 언어</label>
              <select id="live-ocr-lang" value={ocrLanguage} onChange={e => onOcrLanguageChange(e.target.value)}>
                <option value="ko">한국어 (ko)</option>
                <option value="en">영어 (en)</option>
                <option value="ja">일본어 (ja)</option>
                <option value="zh">중국어 (zh)</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="live-repeat-count">비교 반복 횟수</label>
              <select id="live-repeat-count" value={String(repeatCount)} onChange={e => onRepeatCountChange(Number(e.target.value))}>
                <option value="1">1회 (단일 비교)</option>
                <option value="3">3회 반복 비교</option>
                <option value="5">5회 반복 비교</option>
                <option value="10">10회 반복 비교</option>
              </select>
            </div>
            <div className="field live-span-2">
              <label className="check">
                <input type="checkbox" checked={runOcr} onChange={e => onRunOcrChange(e.target.checked)} />
                ROI OCR 데이터 비교 활성화
              </label>
            </div>
          </div>
        </AdvancedOptions>
      </div>
    </section>
  );
}

export interface RunHistoryProps {
  runs: QaRunListItem[];
  activeRunId: string | null;
  onSelectRun: (runId: string) => void;
}

/** 4단계: 지난 실행 결과 목록. 고르면 변경 리포트가 열립니다. */
export function RunHistory({ runs, activeRunId, onSelectRun }: RunHistoryProps) {
  const [limit, setLimit] = useState(12);
  return (
    <section className="live-card live-history" aria-label="실행 기록">
      <h2>실행 기록 ({runs.length}건)</h2>
      {runs.length === 0 ? (
        <Empty>아직 실행한 기록이 없어요. [실행] 단계에서 시나리오를 한 번 실행하면 여기에 결과가 쌓여요.</Empty>
      ) : (
        <ul className="live-run-list">
          {runs.slice(0, limit).map(run => (
            <li key={run.run_id}>
              <button
                type="button"
                aria-current={activeRunId === run.run_id ? "true" : undefined}
                onClick={() => onSelectRun(run.run_id)}
              >
                <div className="live-run-item-top">
                  <strong>
                    {run.scenario_filename}
                    {run.pinned && <span className="live-pin-badge">{PIN_LABEL}</span>}
                  </strong>
                  <span className={`status-badge ${runStatusTone(run.status)}`}>{runStatusLabel(run.status)}</span>
                </div>
                <small>
                  {run.mode === "baseline" ? "기준 저장" : "비교"} · {run.headline || "요약 없음"}
                </small>
              </button>
            </li>
          ))}
        </ul>
      )}
      {runs.length > limit && <button type="button" onClick={() => setLimit(value => value + 12)}>이전 기록 더 보기</button>}
    </section>
  );
}
