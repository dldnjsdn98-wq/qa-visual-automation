"use client";
import { useEffect, useMemo, useRef, useState, type Dispatch, type SetStateAction } from "react";
import { api } from "../../lib/api";
import { applyQaJobEvent, isQaJobTerminal } from "../../lib/qa-job-events";
import type { QaBatchJob } from "../../lib/types";

/**
 * Browser HTTP/1.1 connections per origin are typically capped at 6. Keep SSE streams at <= 4
 * so regular API requests (screen refresh, cancel, reports) are never starved; automatically
 * switch to a single `listQaJobs` polling loop when 5+ jobs run concurrently.
 */
export const MULTI_JOB_SSE_MAX_STREAMS = 4;
export const MULTI_JOB_POLL_MS = 1500;

export type MultiJobTransportMode = "idle" | "sse" | "poll";

export interface MultiQaJobTracker {
  jobs: QaBatchJob[];
  setJobs: Dispatch<SetStateAction<QaBatchJob[]>>;
  activeJobs: QaBatchJob[];
  allTerminal: boolean;
  mode: MultiJobTransportMode;
  streamError: string | null;
}

/**
 * Tracks 0..N batch jobs concurrently.
 * - 1..4 active jobs: per-job SSE via `api.subscribeQaJobEvents`, falling back to per-job polling on error/SSR.
 * - 5+ active jobs: single `api.listQaJobs` polling loop to respect the browser HTTP/1.1 connection cap.
 */
export function useMultiQaJobTracker(initial: QaBatchJob[] = []): MultiQaJobTracker {
  const [jobs, setJobs] = useState<QaBatchJob[]>(initial);
  const [streamError, setStreamError] = useState<string | null>(null);

  const activeJobs = useMemo(() => jobs.filter(j => !isQaJobTerminal(j)), [jobs]);
  const allTerminal = jobs.length > 0 && activeJobs.length === 0;
  // Key changes only when the set of live job IDs or their project/group scope changes.
  const activeKey = activeJobs
    .map(j => `${j.job_id}:${j.project_slug ?? ""}:${j.group_id ?? ""}`)
    .join("|");
  const usePolling = activeJobs.length > MULTI_JOB_SSE_MAX_STREAMS;
  const mode: MultiJobTransportMode = activeJobs.length === 0 ? "idle" : usePolling ? "poll" : "sse";

  // Keep latest active job metadata accessible to the effect without restarting on every step update.
  const activeMetaRef = useRef<Array<{ job_id: string; project_slug: string | null; group_id: string | null }>>([]);
  activeMetaRef.current = activeJobs.map(j => ({
    job_id: j.job_id,
    project_slug: j.project_slug ?? null,
    group_id: j.group_id ?? null,
  }));

  useEffect(() => {
    const targets = activeMetaRef.current;
    if (targets.length === 0) {
      setStreamError(null);
      return;
    }

    let mounted = true;
    const teardowns: Array<() => void> = [];
    const timers = new Map<string, ReturnType<typeof setTimeout>>();
    const controllers = new Map<string, AbortController>();
    setStreamError(null);

    const mergeNonRegressing = (prevItem: QaBatchJob, nextItem: QaBatchJob): QaBatchJob => {
      // Never regress a locally terminal job back to an in-flight status from a stale poll response.
      if (isQaJobTerminal(prevItem) && !isQaJobTerminal(nextItem)) return prevItem;
      return nextItem;
    };

    const replaceJob = (next: QaBatchJob) => {
      setJobs(prev => prev.map(item => (item.job_id === next.job_id ? mergeNonRegressing(item, next) : item)));
    };

    const scheduleTimer = (key: string, fn: () => void) => {
      const prevTimer = timers.get(key);
      if (prevTimer !== undefined) clearTimeout(prevTimer);
      timers.set(key, setTimeout(fn, MULTI_JOB_POLL_MS));
    };

    const startSinglePoll = (jobId: string, slug: string | null) => {
      const pollOne = () => {
        if (!mounted) return;
        controllers.get(jobId)?.abort();
        const controller = new AbortController();
        controllers.set(jobId, controller);
        api.getQaJob(jobId, controller.signal, slug)
          .then(next => {
            if (!mounted) return;
            replaceJob(next);
            if (!isQaJobTerminal(next) && !controller.signal.aborted) {
              scheduleTimer(jobId, pollOne);
            }
          })
          .catch(() => {
            if (mounted && !controller.signal.aborted) {
              scheduleTimer(jobId, pollOne);
            }
          });
      };
      pollOne();
    };

    if (targets.length > MULTI_JOB_SSE_MAX_STREAMS) {
      // Single list poll covers all concurrent jobs in the same project/group.
      const firstSlug = targets[0]!.project_slug;
      const sharedGroup = targets.every(t => t.group_id && t.group_id === targets[0]!.group_id)
        ? targets[0]!.group_id
        : null;
      const trackedIds = new Set(targets.map(t => t.job_id));

      const pollList = () => {
        if (!mounted) return;
        controllers.get("__list__")?.abort();
        const controller = new AbortController();
        controllers.set("__list__", controller);
        api.listQaJobs(controller.signal, firstSlug, sharedGroup)
          .then(res => {
            if (!mounted) return;
            const byId = new Map<string, QaBatchJob>();
            for (const item of res?.items ?? []) {
              if (trackedIds.has(item.job_id)) byId.set(item.job_id, item);
            }
            if (byId.size > 0) {
              setJobs(prev => prev.map(item => {
                const next = byId.get(item.job_id);
                return next ? mergeNonRegressing(item, next) : item;
              }));
            }
          })
          .catch(() => { /* transient: keep last known snapshots and retry */ })
          .finally(() => {
            if (mounted && !controller.signal.aborted) {
              scheduleTimer("__list__", pollList);
            }
          });
      };
      pollList();
    } else {
      for (const target of targets) {
        let fellBack = false;
        const teardown = api.subscribeQaJobEvents(target.job_id, target.project_slug, {
          onEvent: event => {
            if (!mounted) return;
            setJobs(prev => prev.map(item => {
              if (item.job_id !== target.job_id) return item;
              return applyQaJobEvent(item, event) ?? item;
            }));
          },
          onError: error => {
            if (!mounted || fellBack) return;
            fellBack = true;
            setStreamError(`${error.message} 주기적 조회로 전환합니다.`);
            startSinglePoll(target.job_id, target.project_slug);
          },
        });
        if (teardown === null) {
          startSinglePoll(target.job_id, target.project_slug);
        } else {
          teardowns.push(teardown);
        }
      }
    }

    return () => {
      mounted = false;
      for (const td of teardowns) td();
      for (const t of timers.values()) clearTimeout(t);
      timers.clear();
      for (const c of controllers.values()) c.abort();
      controllers.clear();
    };
  }, [activeKey]);

  return { jobs, setJobs, activeJobs, allTerminal, mode, streamError };
}
