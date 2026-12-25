import { ApiError } from "./api";
import { QA_BATCH_TERMINAL_STATUSES, type QaBatchJob, type QaJobEvent } from "./types";

/** True once the job can no longer change (SUCCEEDED / FAILED / CANCELLED / INTERRUPTED). */
export function isQaJobTerminal(job: Pick<QaBatchJob, "status"> | null | undefined): boolean {
  return Boolean(job) && QA_BATCH_TERMINAL_STATUSES.includes(String(job!.status));
}

/**
 * Pure reducer for the batch-job SSE stream. Full snapshots replace local state; partial events are
 * merged onto the last known job. Events for another job id are ignored so a stale stream can never
 * overwrite the job currently on screen.
 */
export function applyQaJobEvent(job: QaBatchJob | null, event: QaJobEvent): QaBatchJob | null {
  if (event.type === "job_snapshot" || event.type === "job_finished") {
    if (job && event.data.job_id !== job.job_id) return job;
    return event.data;
  }
  if (!job || event.data.job_id !== job.job_id) return job;
  switch (event.type) {
    case "scenario_started":
      return {
        ...job,
        // The backend flips QUEUED→RUNNING without its own event; the first scenario implies it.
        status: job.status === "QUEUED" ? "RUNNING" : job.status,
        current_scenario: event.data.scenario_filename,
        current_step_index: null,
        current_step_total: null,
        current_step_name: null,
        total_scenarios: event.data.total_scenarios ?? job.total_scenarios,
      };
    case "step_progress":
      return {
        ...job,
        status: job.status === "QUEUED" ? "RUNNING" : job.status,
        current_scenario: event.data.scenario_filename ?? job.current_scenario,
        current_step_index: event.data.step_index ?? job.current_step_index,
        current_step_total: event.data.total_steps ?? job.current_step_total,
        current_step_name: event.data.step_name ?? job.current_step_name,
      };
    case "scenario_finished": {
      const result = event.data.result;
      // Index-based so a replayed event is idempotent; a gap from missed events is healed by the next snapshot.
      const results = [...job.results.slice(0, event.data.scenario_index), result];
      const runIds = result.run_id && !job.run_ids.includes(result.run_id) ? [...job.run_ids, result.run_id] : job.run_ids;
      return {
        ...job,
        results,
        run_ids: runIds,
        completed_scenarios: event.data.completed_scenarios,
        total_scenarios: event.data.total_scenarios ?? job.total_scenarios,
      };
    }
    case "job_cancelling":
      return isQaJobTerminal(job) ? job : { ...job, status: "CANCELLING" };
    default:
      return job;
  }
}

/** 0..100 progress: finished scenarios plus the fraction of the current scenario's steps. */
export function qaJobProgressPercent(job: Pick<QaBatchJob, "status" | "total_scenarios" | "completed_scenarios" | "current_step_index" | "current_step_total">): number {
  const total = Math.max(0, job.total_scenarios || 0);
  if (total === 0) return isQaJobTerminal(job) ? 100 : 0;
  const done = Math.min(total, Math.max(0, job.completed_scenarios || 0));
  let partial = 0;
  if (!isQaJobTerminal(job) && done < total && job.current_step_total && job.current_step_total > 0 && typeof job.current_step_index === "number") {
    partial = Math.min(1, Math.max(0, job.current_step_index / job.current_step_total));
  }
  return Math.round(((done + partial) / total) * 100);
}

/** Friendly copy for 409 DEVICE_BUSY (device locked by another batch job); `null` for any other error. */
export function deviceBusyMessage(error: unknown): string | null {
  if (error instanceof ApiError && error.status === 409 && error.code === "DEVICE_BUSY") {
    return "이 기기는 다른 배치 작업이 사용 중입니다. 진행 중인 작업이 끝나거나 [중지]된 뒤 다시 실행해 주세요.";
  }
  return null;
}

export const QA_JOB_STATUS_LABELS: Record<string, string> = {
  QUEUED: "대기 중",
  RUNNING: "실행 중",
  CANCELLING: "중지 중",
  SUCCEEDED: "완료",
  FAILED: "실패 포함",
  CANCELLED: "중지됨",
  INTERRUPTED: "중단됨 (앱 재시작)",
};

export function qaJobStatusLabel(status: string | null | undefined): string {
  return (status && QA_JOB_STATUS_LABELS[status]) || status || "알 수 없음";
}
