"use client";
/** 배치 진행 표시: 단일 작업 상세(SingleJobProgress)와 멀티 기기 병렬 레인(MultiJobLanes). 상태 관리는 BatchJobPanel이 담당합니다. */
import { isQaJobTerminal, qaJobProgressPercent } from "../../lib/qa-job-events";
import type { DeviceInfo, QaBatchJob, QaBatchJobScenarioResult } from "../../lib/types";
import { batchScenarioRowState, deviceDisplayName, jobResultBadge, jobResultNotes, multiJobsAggregateProgress, runErrorText } from "./batch-job-helpers";

function ProgressTrack({ label, percent }: { label: string; percent: number }) {
  return (
    <div className="batch-progress-track" role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={percent}>
      <span className="batch-progress-fill" style={{ width: `${percent}%` }} />
    </div>
  );
}

function JobNotes({ job }: { job: QaBatchJob }) {
  return <>{jobResultNotes(job).map(note => <p key={note.text} className={note.failed ? "missing" : "muted"}>{note.text}</p>)}</>;
}

/** Why one scenario failed; the original text stays available as a tooltip. A missing baseline is explained once per job. */
function ScenarioError({ result }: { result: QaBatchJobScenarioResult | null }) {
  if (!result?.error || result.status === "NO_BASELINE") return null;
  return <small className="missing" title={result.error}>{runErrorText(result.error)}</small>;
}

export interface SingleJobProgressProps {
  job: QaBatchJob;
  onRunSelect?: (runId: string) => void;
}

export function SingleJobProgress({ job, onRunSelect }: SingleJobProgressProps) {
  const percent = qaJobProgressPercent(job);
  return (
    <div className="batch-progress-box" aria-live="polite">
      <div className="batch-progress-head">
        <strong>시나리오 {job.completed_scenarios} / {job.total_scenarios}</strong>
        <span className="tabular-nums">{percent}%</span>
      </div>
      <ProgressTrack label="배치 진행률" percent={percent} />
      {!isQaJobTerminal(job) && job.current_scenario && (
        <p className="batch-progress-current">
          현재 <code>{job.current_scenario}</code>
          {typeof job.current_step_index === "number" && job.current_step_total ? <> · 스텝 {job.current_step_index}/{job.current_step_total}</> : null}
          {job.current_step_name ? <> · {job.current_step_name}</> : null}
        </p>
      )}
      <JobNotes job={job} />
      <ol className="batch-scenario-status">
        {job.scenario_filenames.map((filename, index) => {
          const row = batchScenarioRowState(job, index);
          return (
            <li key={`${index}-${filename}`}>
              <span className="batch-scenario-name"><code>{filename}</code></span>
              <span className={`status-badge ${row.tone}`}>{row.label}</span>
              {row.result?.run_id && onRunSelect && (
                <button type="button" onClick={() => onRunSelect(row.result!.run_id!)}>리포트 보기</button>
              )}
              {row.result?.headline && <small>{row.result.headline}</small>}
              <ScenarioError result={row.result} />
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export interface MultiJobLanesProps {
  jobs: QaBatchJob[];
  deviceBySerial: ReadonlyMap<string, DeviceInfo>;
  selectedSerial: string;
  transportMode: string;
  cancellingIds: ReadonlySet<string>;
  onCancelJob: (job: QaBatchJob) => void;
  onSelectDevice?: (serial: string) => void;
  onRunSelect?: (runId: string) => void;
}

export function MultiJobLanes({ jobs, deviceBySerial, selectedSerial, transportMode, cancellingIds, onCancelJob, onSelectDevice, onRunSelect }: MultiJobLanesProps) {
  const agg = multiJobsAggregateProgress(jobs);
  const active = agg.activeCount > 0;
  return (
    <div className="multi-batch-container" aria-live="polite">
      <div className="multi-batch-summary">
        <div className="batch-progress-head">
          <strong>
            전체 진행 · 실행 중 {agg.activeCount}/{jobs.length}대 · 시나리오 {agg.completedScenarios}/{agg.totalScenarios}
          </strong>
          <span className="tabular-nums">
            {agg.percent}%
            {active && (
              <small className="multi-transport-tag">
                {transportMode === "poll" ? " · 몇 초마다 새로 확인" : " · 실시간"}
              </small>
            )}
          </span>
        </div>
        <ProgressTrack label="멀티 배치 전체 진행률" percent={agg.percent} />
      </div>

      <div className="multi-batch-matrix" role="list" aria-label="기기별 병렬 실행 현황">
        {jobs.map(laneJob => {
          const laneActive = !isQaJobTerminal(laneJob);
          const lanePercent = qaJobProgressPercent(laneJob);
          const devInfo = deviceBySerial.get(laneJob.serial);
          const badge = jobResultBadge(laneJob);
          const isFocused = laneJob.serial === selectedSerial;
          return (
            <article
              key={laneJob.job_id}
              role="listitem"
              className={`multi-batch-lane ${isFocused ? "is-focused" : ""}`}
            >
              <div className="multi-lane-head">
                <div className="multi-lane-title">
                  <span className={`live-platform-badge ${laneJob.platform === "ios" ? "ios" : "aos"}`}>
                    {laneJob.platform === "ios" ? "iOS" : "AOS"}
                  </span>
                  <strong>{deviceDisplayName(devInfo, laneJob.serial)}</strong>
                </div>
                <span className={`status-badge ${badge.tone}`}>{badge.label}</span>
              </div>

              <div className="batch-progress-head">
                <small>시나리오 {laneJob.completed_scenarios}/{laneJob.total_scenarios}</small>
                <small className="tabular-nums">{lanePercent}%</small>
              </div>
              <ProgressTrack label={`${laneJob.serial} 진행률`} percent={lanePercent} />

              {laneActive && laneJob.current_scenario && (
                <p className="batch-progress-current">
                  <code>{laneJob.current_scenario}</code>
                  {typeof laneJob.current_step_index === "number" && laneJob.current_step_total ? <> · {laneJob.current_step_index}/{laneJob.current_step_total}</> : null}
                  {laneJob.current_step_name ? <> · {laneJob.current_step_name}</> : null}
                </p>
              )}
              <JobNotes job={laneJob} />

              <div className="multi-lane-actions">
                {onSelectDevice && (
                  <button type="button" onClick={() => onSelectDevice(laneJob.serial)} aria-pressed={isFocused}>
                    {isFocused ? "현재 화면" : "화면 보기"}
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => onCancelJob(laneJob)}
                  disabled={!laneActive || cancellingIds.has(laneJob.job_id) || laneJob.status === "CANCELLING"}
                >
                  중지
                </button>
              </div>

              <ol className="batch-scenario-status">
                {laneJob.scenario_filenames.map((filename, idx) => {
                  const row = batchScenarioRowState(laneJob, idx);
                  return (
                    <li key={`${laneJob.job_id}-${idx}-${filename}`}>
                      <span className="batch-scenario-name"><code>{filename}</code></span>
                      <span className={`status-badge ${row.tone}`}>{row.label}</span>
                      {row.result?.run_id && onRunSelect && (
                        <button type="button" onClick={() => onRunSelect(row.result!.run_id!)}>리포트 보기</button>
                      )}
                      <ScenarioError result={row.result} />
                    </li>
                  );
                })}
              </ol>
            </article>
          );
        })}
      </div>
    </div>
  );
}
