/** 매크로 녹화 도메인: 프레임·스텝·녹화 상세/목록·시나리오 내보내기 결과. */
import type { RoiRect } from "./common";
import type { DevicePlatform, MirrorTargetResult } from "./devices";
import type { ScenarioUiScaleMode } from "./scenarios";

/** Mirrors backend/app/api/v1/recordings.py + services/recorder.py */
export interface RecordingFrame {
  index: number;
  timestamp_ms: number;
  filename: string;
  kind: "start" | "ambient" | "action_before" | "action_after" | (string & {});
  step_index: number | null;
  action_marker: { kind?: string; x?: number; y?: number; x2?: number; y2?: number; keycode?: string } | null;
}
export interface RecordingStep {
  step_index: number;
  name: string;
  timestamp_ms: number;
  after_timestamp_ms: number;
  delay_before_s: number;
  action: { kind: string; x?: number; y?: number; x2?: number; y2?: number; duration_ms?: number; keycode?: string };
  before_frame: string;
  after_frame: string;
  tap_crop: string | null;
  tap_crop_region: RoiRect | null;
  after_anchor: string | null;
  after_anchor_region: RoiRect | null;
  watch_regions: Array<{ name: string; region: RoiRect; check_visual?: boolean; visual_threshold?: number; check_ocr?: boolean; expected_text?: string; expect_change?: boolean }>;
}
/** One device of a recording; `linked` devices are operated and recorded together with the main one. */
export interface RecordingDevice { serial: string; platform?: DevicePlatform | null; package_name?: string | null }
export interface RecordingLink { recording_id: string; serial: string }
/** Mirrors POST /recordings/{id}/action; the extra fields are there when devices are recorded together. */
export interface RecordedActionResult extends RecordingStep {
  linked?: Array<MirrorTargetResult & { recording_id: string; step: RecordingStep | null }>;
  waiting?: RecordingLink[];
}
export interface RecordingDetail {
  recording_id: string;
  name: string;
  serial: string;
  package_name: string | null;
  status: "recording" | "completed" | (string & {});
  screen_width: number;
  screen_height: number;
  frame_interval_ms: number;
  created_at: string;
  finished_at: string | null;
  duration_s: number;
  video_artifact: string | null;
  initial_frame: string;
  /** Recordings made together with this one on other devices. */
  linked?: RecordingLink[];
  /** Only in the start response. */
  linked_recordings?: RecordingDetail[];
  frames: RecordingFrame[];
  steps: RecordingStep[];
}
export interface RecordingListItem {
  recording_id: string;
  name: string | null;
  serial: string | null;
  package_name: string | null;
  status: string | null;
  duration_s: number;
  step_count: number;
  linked?: RecordingLink[];
  /** Main recording this one belongs to. */
  linked_to?: string | null;
  frame_count: number;
  video_artifact: string | null;
  created_at: string | null;
  finished_at: string | null;
}
export interface RecordingList { items: RecordingListItem[] }
export interface RecordingExportResult { filename: string; name: string; states: number; steps: number; /** Devices this scenario has its own screens for. */ devices?: number; valid: boolean; ui_scale_mode?: ScenarioUiScaleMode }
