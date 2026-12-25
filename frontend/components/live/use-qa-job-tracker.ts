"use client";
import { useEffect, useState, type Dispatch, type SetStateAction } from "react";
import { api } from "../../lib/api";
import { applyQaJobEvent, isQaJobTerminal } from "../../lib/qa-job-events";
import type { QaBatchJob } from "../../lib/types";

/** Polling interval used only when SSE is unavailable or its stream closed before `job_finished`. */
export const QA_JOB_POLL_MS = 2000;

export interface QaJobTracker {
  job: QaBatchJob | null;
  setJob: Dispatch<SetStateAction<QaBatchJob | null>>;
  /** Last stream problem (SSE closed → polling fallback). Cleared when another job is tracked. */
  streamError: string | null;
}

/**
 * Owns one batch job's live state. While the job is non-terminal it follows the SSE stream
 * (`api.subscribeQaJobEvents`) and falls back to `getQaJob` polling when SSE is unavailable or drops.
 * The subscription is torn down on unmount, on job switch and as soon as the job turns terminal.
 */
export function useQaJobTracker(initial: QaBatchJob | null = null): QaJobTracker {
  const [job, setJob] = useState<QaBatchJob | null>(initial);
  const [streamError, setStreamError] = useState<string | null>(null);
  const liveJobId = job && !isQaJobTerminal(job) ? job.job_id : null;
  const slug = job?.project_slug ?? null;

  useEffect(() => {
    if (!liveJobId) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let controller: AbortController | null = null;
    setStreamError(null);
    const merge = (next: QaBatchJob) => setJob(prev => (prev && prev.job_id === next.job_id ? next : prev));

    const poll = () => {
      if (!active) return;
      controller = new AbortController();
      const signal = controller.signal;
      api.getQaJob(liveJobId, signal, slug)
        .then(next => { if (active) merge(next); })
        .catch(() => { /* transient: keep the last known state and retry */ })
        .finally(() => { if (active && !signal.aborted) timer = setTimeout(poll, QA_JOB_POLL_MS); });
    };

    const teardown = api.subscribeQaJobEvents(liveJobId, slug, {
      onEvent: event => { if (active) setJob(prev => applyQaJobEvent(prev, event)); },
      onError: error => {
        if (!active) return;
        setStreamError(`${error.message} 주기적 조회로 전환합니다.`);
        poll();
      },
    });
    if (teardown === null) poll();

    return () => {
      active = false;
      teardown?.();
      if (timer !== undefined) clearTimeout(timer);
      controller?.abort();
    };
  }, [liveJobId, slug]);

  return { job, setJob, streamError };
}
