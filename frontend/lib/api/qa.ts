/** QA 자동화 API: 시나리오 파일, 단일 실행·기준선·리포트, 배치/멀티 기기 작업 + SSE, 매크로 녹화. */
import type { CropTemplateResult, DeviceInputPayload, MultiDeviceBatchCreateRequest, MultiDeviceBatchCreateResponse, MultiDeviceGroupCancelResponse, QaAcceptChangesResult, QaBaselinePinResult, QaBatchJob, QaBatchJobCreateRequest, QaBatchJobList, QaJobEvent, QaJobEventHandlers, QaJobEventType, QaRunExecuteRequest, QaRunList, QaRunReport, RecordedActionResult, RecordingDetail, RecordingDevice, RecordingExportResult, RecordingLink, RecordingList, RecordingStep, RegisterRunScreenshotsRequest, RegisterRunScreenshotsResponse, RoiRect, ScenarioDetail, ScenarioFormat, ScenarioImportSharedResult, ScenarioListItem, ScenarioUiScaleMode, ScenarioValidationResult } from "../types";
import { projectSlugQuery, queryString, withProjectSlug, type ApiClientConstructor } from "./client";

/** Full scenario runs (polling + per-ROI OCR) can exceed the default 60s request timeout. */
export const QA_RUN_TIMEOUT_MS = 900000;
const QA_JOB_EVENT_TYPES: readonly QaJobEventType[] = ["job_snapshot", "scenario_started", "step_progress", "scenario_finished", "job_cancelling", "job_finished"];

export function withQaApi<TBase extends ApiClientConstructor>(Base: TBase) {
  return class QaApi extends Base {
    async listScenarios(signal?: AbortSignal, projectSlug?: string | null): Promise<ScenarioListItem[]> { return (await this.request<{ items: ScenarioListItem[] }>(`/api/v1/scenarios${projectSlugQuery(projectSlug)}`, { signal })).items; }
    getScenario(filename: string, signal?: AbortSignal, projectSlug?: string | null) { return this.request<ScenarioDetail>(`/api/v1/scenarios/${encodeURIComponent(filename)}${projectSlugQuery(projectSlug)}`, { signal }); }
    validateScenario(content: string, format: ScenarioFormat, signal?: AbortSignal, projectSlug?: string | null) { return this.request<ScenarioValidationResult>(`/api/v1/scenarios/validate${projectSlugQuery(projectSlug)}`, { method: "POST", body: { content, format }, signal, expectedStatus: 200 }); }
    saveScenario(filename: string, content: string, signal?: AbortSignal, projectSlug?: string | null) { return this.request<ScenarioDetail>(`/api/v1/scenarios/${encodeURIComponent(filename)}${projectSlugQuery(projectSlug)}`, { method: "PUT", body: { content }, signal, expectedStatus: 200 }); }
    cropScenarioTemplate(serial: string, name: string, region: RoiRect, signal?: AbortSignal, projectSlug?: string | null) { return this.request<CropTemplateResult>(`/api/v1/scenarios/crop-template${projectSlugQuery(projectSlug)}`, { method: "POST", body: { serial, name, region }, signal, expectedStatus: 200 }); }
    /** Image URL for a scenario's `template_path` (`templates/a.png`, `/templates/a.png` and `a.png` are the same file). */
    scenarioTemplateUrl(templatePath: string, projectSlug?: string): string {
      const segments = templatePath.trim().replace(/\\/g, "/").split("/").filter(part => part !== "" && part !== ".");
      while (segments[0] === "templates") segments.shift();
      if (segments.length === 0 || segments.includes("..")) throw new Error("잘못된 템플릿 경로입니다.");
      return withProjectSlug(new URL(`/api/v1/scenarios/templates/${segments.map(encodeURIComponent).join("/")}`, this.origin), projectSlug);
    }
    importSharedScenarios(projectSlug: string, filenames?: string[], overwrite = false, signal?: AbortSignal) {
      return this.request<ScenarioImportSharedResult>("/api/v1/scenarios/import-shared", { method: "POST", body: filenames ? { project_slug: projectSlug, filenames, overwrite } : { project_slug: projectSlug, overwrite }, signal, expectedStatus: 200 });
    }
    // QA runs, baselines & diff reports (Module 3)
    executeQaRun(payload: QaRunExecuteRequest, signal?: AbortSignal) { return this.request<QaRunReport>("/api/v1/qa-runs/execute", { method: "POST", body: payload, signal, expectedStatus: 200, timeoutMs: QA_RUN_TIMEOUT_MS }); }
    listQaRuns(signal?: AbortSignal, projectSlug?: string | null) { return this.request<QaRunList>(`/api/v1/qa-runs${projectSlugQuery(projectSlug)}`, { signal }); }
    getQaRun(runId: string, signal?: AbortSignal, projectSlug?: string | null) { return this.request<QaRunReport>(`/api/v1/qa-runs/${encodeURIComponent(runId)}${projectSlugQuery(projectSlug)}`, { signal }); }
    pinQaBaseline(runId: string, pinned = true, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<QaBaselinePinResult>(`/api/v1/qa-runs/${encodeURIComponent(runId)}/pin-baseline${projectSlugQuery(projectSlug)}`, { method: "POST", body: { pinned }, signal, expectedStatus: 200 });
    }
    promoteQaBaseline(runId: string, pin = false, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<QaRunReport>(`/api/v1/qa-runs/${encodeURIComponent(runId)}/promote-baseline${projectSlugQuery(projectSlug)}`, { method: "POST", body: { pin }, signal, expectedStatus: 200 });
    }
    acceptQaChanges(runId: string, stepIndex?: number, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<QaAcceptChangesResult>(`/api/v1/qa-runs/${encodeURIComponent(runId)}/accept-changes${projectSlugQuery(projectSlug)}`, { method: "POST", body: { step_index: stepIndex ?? null }, signal, expectedStatus: 200 });
    }
    clearAcceptedQaChanges(runId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<{ cleared_steps: number[] }>(`/api/v1/qa-runs/${encodeURIComponent(runId)}/accept-changes${projectSlugQuery(projectSlug)}`, { method: "DELETE", signal, expectedStatus: 200 });
    }
    qaRunArtifactUrl(runId: string, filename: string, projectSlug?: string | null): string { return withProjectSlug(new URL(`/api/v1/qa-runs/${encodeURIComponent(runId)}/artifacts/${encodeURIComponent(filename)}`, this.origin), projectSlug); }
    // Async batch jobs + SSE progress (M4-1b) & multi-device parallel fan-out. `project_slug` travels in the create body; read/cancel use `?project_slug=`.
    createQaJob(payload: QaBatchJobCreateRequest, signal?: AbortSignal) { return this.request<QaBatchJob>("/api/v1/qa-runs/jobs", { method: "POST", body: payload, signal, expectedStatus: [200, 202] }); }
    createMultiQaJob(payload: MultiDeviceBatchCreateRequest, signal?: AbortSignal) { return this.request<MultiDeviceBatchCreateResponse>("/api/v1/qa-runs/jobs/multi", { method: "POST", body: payload, signal, expectedStatus: [200, 202] }); }
    listQaJobs(signal?: AbortSignal, projectSlug?: string | null, groupId?: string | null) {
      const query = queryString({
        project_slug: projectSlug || undefined,
        group_id: groupId || undefined,
      });
      return this.request<QaBatchJobList>(`/api/v1/qa-runs/jobs${query}`, { signal });
    }
    getQaJob(jobId: string, signal?: AbortSignal, projectSlug?: string | null) { return this.request<QaBatchJob>(`/api/v1/qa-runs/jobs/${encodeURIComponent(jobId)}${projectSlugQuery(projectSlug)}`, { signal }); }
    /** Strict-JSON middleware rejects body-less POSTs with 415, so cancel always sends `{}` (M4-GAP-05). */
    cancelQaJob(jobId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<QaBatchJob>(`/api/v1/qa-runs/jobs/${encodeURIComponent(jobId)}/cancel${projectSlugQuery(projectSlug)}`, { method: "POST", body: {}, signal, expectedStatus: [200, 202] });
    }
    cancelQaJobGroup(groupId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<MultiDeviceGroupCancelResponse>(`/api/v1/qa-runs/jobs/groups/${encodeURIComponent(groupId)}/cancel${projectSlugQuery(projectSlug)}`, { method: "POST", body: {}, signal, expectedStatus: [200, 202] });
    }
    /** Absolute EventSource URL for the job's SSE stream (`job_snapshot` … `job_finished`). */
    qaJobEventsUrl(jobId: string, projectSlug?: string | null): string { return withProjectSlug(new URL(`/api/v1/qa-runs/jobs/${encodeURIComponent(jobId)}/events`, this.origin), projectSlug); }
    /**
     * Subscribe to the job's SSE stream. Returns an idempotent teardown, or `null` when `EventSource` is
     * unavailable (SSR / non-browser runtime) so callers can fall back to polling `getQaJob`.
     * The stream is closed on `job_finished` so the browser never auto-reconnects to a finished job.
     */
    subscribeQaJobEvents(jobId: string, projectSlug: string | null | undefined, handlers: QaJobEventHandlers): (() => void) | null {
      const Source = typeof globalThis.EventSource === "function" ? globalThis.EventSource : undefined;
      if (!Source) return null;
      const source = new Source(this.qaJobEventsUrl(jobId, projectSlug));
      let closed = false;
      const close = () => { if (!closed) { closed = true; source.close(); } };
      for (const type of QA_JOB_EVENT_TYPES) {
        source.addEventListener(type, (message: Event) => {
          if (closed) return;
          let data: unknown;
          try { data = JSON.parse((message as MessageEvent<string>).data); } catch { return; /* malformed frame: ignore, next snapshot resyncs */ }
          if (!data || typeof data !== "object") return;
          if (type === "job_finished") close();
          handlers.onEvent({ type, data } as QaJobEvent);
        });
      }
      source.onerror = () => {
        // EventSource retries on its own while CONNECTING; only a CLOSED stream is a real failure.
        if (closed || source.readyState !== 2) return;
        close();
        handlers.onError?.(new Error("진행 상황 스트림 연결이 끊어졌습니다."));
      };
      return close;
    }
    // M4-2a: register a QA run's captures into the DB catalog (+ optional OCR verification runs).
    registerRunScreenshots(projectId: string, runId: string, body: RegisterRunScreenshotsRequest, signal?: AbortSignal) {
      return this.request<RegisterRunScreenshotsResponse>(`/api/v1/projects/${encodeURIComponent(projectId)}/qa-runs/${encodeURIComponent(runId)}/register-screenshots`, { method: "POST", body, signal, expectedStatus: [200, 201], timeoutMs: 120_000 });
    }
    /** M4-3b single-file offline HTML diff report (served as an attachment). */
    qaRunReportHtmlUrl(runId: string, projectSlug?: string | null): string { return withProjectSlug(new URL(`/api/v1/qa-runs/${encodeURIComponent(runId)}/report.html`, this.origin), projectSlug); }
    // Visual macro recorder (Module 5)
    listRecordings(signal?: AbortSignal, projectSlug?: string | null) { return this.request<RecordingList>(`/api/v1/recordings${projectSlugQuery(projectSlug)}`, { signal }); }
    startRecording(payload: RecordingDevice & { linked?: RecordingDevice[]; name?: string; frame_interval_ms?: number; project_slug?: string | null }, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<RecordingDetail>(`/api/v1/recordings/start${projectSlugQuery(projectSlug)}`, { method: "POST", body: payload, signal, expectedStatus: 200 });
    }
    recordAction(recordingId: string, payload: DeviceInputPayload & { name?: string; settle_ms?: number }, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<RecordedActionResult>(`/api/v1/recordings/${encodeURIComponent(recordingId)}/action${projectSlugQuery(projectSlug)}`, { method: "POST", body: payload, signal, expectedStatus: 200 });
    }
    /** Leave the open step out on a device that waits for the user; answers which devices still wait. */
    skipRecordingStep(recordingId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<{ recording_id: string; waiting: RecordingLink[] }>(`/api/v1/recordings/${encodeURIComponent(recordingId)}/skip-step${projectSlugQuery(projectSlug)}`, { method: "POST", body: {}, signal, expectedStatus: 200 });
    }
    stopRecording(recordingId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<RecordingDetail>(`/api/v1/recordings/${encodeURIComponent(recordingId)}/stop${projectSlugQuery(projectSlug)}`, { method: "POST", body: {}, signal, expectedStatus: 200 });
    }
    getRecording(recordingId: string, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<RecordingDetail>(`/api/v1/recordings/${encodeURIComponent(recordingId)}${projectSlugQuery(projectSlug)}`, { signal });
    }
    updateRecording(recordingId: string, payload: { name?: string; steps?: Array<{ step_index: number; name?: string; delay_before_s?: number; watch_regions?: RecordingStep["watch_regions"] }> }, signal?: AbortSignal, projectSlug?: string | null) {
      return this.request<RecordingDetail>(`/api/v1/recordings/${encodeURIComponent(recordingId)}${projectSlugQuery(projectSlug)}`, { method: "PATCH", body: payload, signal, expectedStatus: 200 });
    }
    exportRecordingScenario(
      recordingId: string,
      filename: string,
      scenarioName?: string,
      signal?: AbortSignal,
      projectSlug?: string | null,
      uiScaleMode?: ScenarioUiScaleMode,
    ) {
      const body: Record<string, string> = { filename };
      if (scenarioName) body.scenario_name = scenarioName;
      if (uiScaleMode && uiScaleMode !== "stretch") body.ui_scale_mode = uiScaleMode;
      return this.request<RecordingExportResult>(`/api/v1/recordings/${encodeURIComponent(recordingId)}/export-scenario${projectSlugQuery(projectSlug)}`, { method: "POST", body, signal, expectedStatus: 200, timeoutMs: 300_000 });
    }
    recordingMediaUrl(recordingId: string, filename: string, projectSlug?: string | null): string {
      return withProjectSlug(new URL(`/api/v1/recordings/${encodeURIComponent(recordingId)}/media/${encodeURIComponent(filename)}`, this.origin), projectSlug);
    }
  };
}
