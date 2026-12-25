/** QA 실행 도메인: 단일 실행·리포트·기준선, 배치/멀티 기기 작업, SSE 이벤트, DB 스크린샷 등록. */
import type { ExtensibleString, RoiRect, UUID } from "./common";
import type { DevicePlatform, DeviceScreenSize } from "./devices";

/** Mirrors backend/app/api/v1/qa_runs.py + services/qa_runner.py */
export type QaRunMode = "baseline" | "compare";
export interface QaRunExecuteRequest { serial: string; scenario_filename: string; package_name?: string | null; mode: QaRunMode; baseline_run_id?: string | null; run_ocr?: boolean; ocr_language?: string; launch_wait_s?: number; repeat_count?: number; project_slug?: string | null; platform?: DevicePlatform | null; restart_app?: boolean; dismiss_popups?: boolean }
/** M4 Part E fixed contract: POST /api/v1/qa-runs/jobs (202) · GET /api/v1/qa-runs/jobs[/{job_id}] · POST .../cancel · SSE .../events */
export type QaBatchJobStatus = ExtensibleString<"QUEUED" | "RUNNING" | "CANCELLING" | "SUCCEEDED" | "FAILED" | "CANCELLED" | "INTERRUPTED">;
export interface QaBatchJobScenarioResult { scenario_filename: string; run_id: string | null; status: QaBatchResultStatus | null; headline: string | null; error: string | null }
export interface QaBatchJob {
  job_id: string;
  group_id?: string | null;
  status: QaBatchJobStatus;
  serial: string;
  platform: DevicePlatform;
  project_slug: string | null;
  scenario_filenames: string[];
  mode: QaRunMode;
  package_name: string | null;
  baseline_run_id?: string | null;
  restart_app: boolean;
  dismiss_popups: boolean;
  run_ocr: boolean;
  ocr_language: string;
  repeat_count: number;
  total_scenarios: number;
  completed_scenarios: number;
  current_scenario: string | null;
  current_step_index: number | null;
  current_step_total: number | null;
  current_step_name: string | null;
  run_ids: string[];
  results: QaBatchJobScenarioResult[];
  error: string | null;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
}
/** Request body for POST /api/v1/qa-runs/jobs; optional fields fall back to backend defaults when omitted. */
export interface QaBatchJobCreateRequest {
  serial: string;
  scenario_filenames: string[];
  mode: QaRunMode;
  platform?: DevicePlatform | null;
  project_slug?: string | null;
  package_name?: string | null;
  /** Open each scenario's recorded app; `package_name` is then only the fallback. */
  use_scenario_app?: boolean;
  baseline_run_id?: string | null;
  restart_app?: boolean;
  dismiss_popups?: boolean;
  run_ocr?: boolean;
  ocr_language?: string;
  launch_wait_s?: number;
  repeat_count?: number;
}
export interface QaBatchJobList { items: QaBatchJob[]; active_serials: string[] }
/** Multi-device parallel batch fan-out (`POST /api/v1/qa-runs/jobs/multi`, `POST .../groups/{group_id}/cancel`). */
export type MultiDeviceOnBusy = "skip_busy" | "fail_all";
export interface MultiDeviceTarget {
  serial: string;
  platform?: DevicePlatform | null;
  package_name?: string | null;
  use_scenario_app?: boolean;
}
export interface MultiDeviceBatchCreateRequest {
  targets: MultiDeviceTarget[];
  scenario_filenames: string[];
  mode: QaRunMode;
  on_busy?: MultiDeviceOnBusy;
  project_slug?: string | null;
  restart_app?: boolean;
  dismiss_popups?: boolean;
  run_ocr?: boolean;
  ocr_language?: string;
  launch_wait_s?: number;
  repeat_count?: number;
}
export interface MultiDeviceRejectedTarget {
  serial: string;
  code: string;
  message: string;
}
export interface MultiDeviceBatchCreateResponse {
  group_id: string;
  jobs: QaBatchJob[];
  rejected: MultiDeviceRejectedTarget[];
}
export interface MultiDeviceGroupCancelResponse {
  group_id: string;
  jobs: QaBatchJob[];
  cancelled_count: number;
}
/** Terminal batch statuses: the SSE stream ends with `job_finished` and no further updates arrive. */
export const QA_BATCH_TERMINAL_STATUSES: readonly string[] = ["SUCCEEDED", "FAILED", "CANCELLED", "INTERRUPTED"];
/**
 * SSE payloads of GET /api/v1/qa-runs/jobs/{job_id}/events (backend qa_job_manager.format_sse).
 * `job_snapshot` / `job_finished` carry the full job; the others carry partial progress fields.
 */
export type QaJobEvent =
  | { type: "job_snapshot"; data: QaBatchJob }
  | { type: "scenario_started"; data: { job_id: string; scenario_index: number; scenario_filename: string; total_scenarios?: number } }
  | { type: "step_progress"; data: { job_id: string; scenario_index: number; scenario_filename: string; step_index?: number | null; total_steps?: number | null; step_name?: string | null } }
  | { type: "scenario_finished"; data: { job_id: string; scenario_index: number; result: QaBatchJobScenarioResult; completed_scenarios: number; total_scenarios?: number } }
  | { type: "job_cancelling"; data: { job_id: string; status?: QaBatchJobStatus } }
  | { type: "job_finished"; data: QaBatchJob };
export type QaJobEventType = QaJobEvent["type"];
export interface QaJobEventHandlers {
  onEvent: (event: QaJobEvent) => void;
  /** Stream closed by the browser (network loss / server gone) before `job_finished`. */
  onError?: (error: Error) => void;
}
/** M4-2a fixed contract: POST /api/v1/projects/{project_id}/qa-runs/{run_id}/register-screenshots */
export interface RegisterRunStepMapping { step_index: number; situation_id: UUID }
export interface RegisterRunScreenshotsRequest {
  build_id: UUID;
  locale_id: UUID;
  category_id: UUID;
  step_mappings: RegisterRunStepMapping[];
  project_slug?: string | null;
  trigger_ocr?: boolean;
  profile_id?: string | null;
}
export interface RegisterRunScreenshotItem {
  step_index: number;
  step_name: string | null;
  situation_id: UUID;
  screenshot_id: UUID | null;
  screenshot_replayed: boolean;
  verification_run_id: UUID | null;
  verification_replayed: boolean | null;
  error: string | null;
}
export interface RegisterRunScreenshotsResponse {
  run_id: string;
  project_id: UUID;
  registered_count: number;
  replayed_count: number;
  verification_triggered_count: number;
  items: RegisterRunScreenshotItem[];
}
/** Mirrors POST /api/v1/qa-runs/{run_id}/pin-baseline */
export interface QaBaselinePinResult { run_id: string; pinned: boolean; scenario_filename: string | null; platform: DevicePlatform; unpinned_run_ids: string[] }
export interface QaRunIteration { iteration: number; run_id: string; status: QaRunStatus; headline: string; has_changes: boolean; passed_steps: number; total_steps: number }
export type QaRunStatus = ExtensibleString<"BASELINE_SAVED" | "UNCHANGED" | "CHANGED" | "REGRESSION" | "FAILED" | "CANCELLED">;
/** Batch results add ERROR (could not run) and NO_BASELINE (nothing to compare with; not a failure). */
export type QaBatchResultStatus = ExtensibleString<QaRunStatus | "ERROR" | "NO_BASELINE">;
export type QaRoiStatus = ExtensibleString<"UNCHANGED" | "DATA_CHANGED" | "UI_CHANGED" | "REGRESSION" | "EXPECTED_CHANGE" | "CROSS_DEVICE_UNVERIFIED" | "BASELINE" | "NO_CAPTURE" | "NO_BASELINE" | "ERROR">;
export interface QaRoiResult {
  name: string;
  region: RoiRect;
  status: QaRoiStatus;
  check_visual?: boolean;
  check_ocr?: boolean;
  visual_threshold?: number;
  expected_text?: string | null;
  expect_change?: boolean;
  baseline_text?: string | null;
  current_text?: string | null;
  ocr_error?: string | null;
  visual_similarity?: number | null;
  changed_pixel_ratio?: number | null;
  visual_changed?: boolean;
  data_changed?: boolean;
  reason?: string | null;
  current_artifact?: string | null;
  baseline_artifact?: string | null;
  diff_artifact?: string | null;
}
export interface QaFullDiff { visual_similarity: number; changed_pixel_ratio: number; peak_tile_changed_ratio?: number; size_mismatch: boolean; aspect_ratio_mismatch?: boolean; visual_changed: boolean; diff_artifact: string;
  /** Changed areas in baseline pixels; the user can confirm them as normal. */
  changed_regions?: Array<{ x: number; y: number; width: number; height: number }>;
  /** Number of areas left out because the user confirmed that they always change. */
  moving_regions?: number }
/** Mirrors POST /api/v1/qa-runs/{run_id}/accept-changes */
export interface QaAcceptChangesResult { run_id: string; baseline_run_id: string; accepted_steps: number[] }
export interface QaStepResult {
  step_index: number;
  name: string;
  success: boolean;
  skipped?: boolean;
  reason: string;
  error: string | null;
  attempts: number;
  elapsed_s: number;
  detected_state: string | null;
  tap_mode?: "visual_target" | "coordinate_fallback" | "coordinate" | (string & {}) | null;
  tap_target_score?: number | null;
  screenshot_artifact: string | null;
  baseline_artifact: string | null;
  full_diff: QaFullDiff | null;
  rois: QaRoiResult[];
}
export interface QaRunSummary {
  status: QaRunStatus;
  headline: string;
  total_steps: number;
  passed_steps: number;
  total_rois: number;
  unchanged_rois: number;
  ui_changed_rois: number;
  data_changed_rois: number;
  regression_rois: number;
  expected_change_rois: number;
  cross_device_unverified_rois?: number;
  screen_changed_steps: number;
  missing_baseline_steps: number;
  has_changes: boolean;
}
export interface QaRunReport {
  run_id: string;
  mode: QaRunMode;
  scenario_filename: string;
  scenario_name: string;
  serial: string;
  adapter_id?: string | null;
  package_name: string | null;
  baseline_run_id: string | null;
  run_ocr: boolean;
  ocr_language: string;
  created_at: string;
  finished_at: string;
  video_artifact?: string | null;
  repeat_count?: number;
  iterations?: QaRunIteration[];
  steps: QaStepResult[];
  summary: QaRunSummary;
  platform?: DevicePlatform;
  screen_size?: DeviceScreenSize | null;
  aspect_ratio_bucket?: string | null;
  baseline_screen_size?: DeviceScreenSize | null;
  ui_scale_mode?: string | null;
  cross_device_aspect_mismatch?: boolean;
  pinned?: boolean;
  promoted_from_run_id?: string | null;
}
export interface QaRunListItem {
  run_id: string;
  mode: QaRunMode;
  scenario_filename: string;
  scenario_name: string | null;
  serial: string | null;
  package_name: string | null;
  baseline_run_id: string | null;
  created_at: string | null;
  finished_at: string | null;
  status: QaRunStatus | null;
  headline: string | null;
  has_changes: boolean | null;
  total_steps: number | null;
  passed_steps: number | null;
  total_rois: number | null;
  regression_rois: number | null;
  platform?: DevicePlatform;
  screen_size?: DeviceScreenSize | null;
  pinned?: boolean;
  promoted_from_run_id?: string | null;
}
export interface QaRunList {
  items: QaRunListItem[];
  latest_baselines: Record<string, string>;
  latest_baselines_by_platform?: Record<string, string>;
  pinned_baselines?: Record<string, string>;
}
