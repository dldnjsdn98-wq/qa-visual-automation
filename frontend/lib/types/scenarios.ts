/** 시나리오 파일 도메인: 목록/상세/검증, 템플릿 크롭, 공유 시나리오 가져오기. 시나리오 API 필드는 여기에 추가합니다. */
import type { ExtensibleString } from "./common";
import type { DevicePlatform } from "./devices";

/** Mirrors backend/app/api/v1/scenarios.py */
export type ScenarioFormat = "yaml" | "json";
export type ScenarioUiScaleMode = "stretch" | "match_width" | "match_height" | "expand" | "shrink" | "letterbox";
/** Device a scenario was recorded on; the first one is the scenario's main device. */
export interface ScenarioDevice { platform: DevicePlatform | null; app_id: string | null; screen_size: { width: number; height: number } | null }
export interface ScenarioParsedSummary {
  name: string;
  ambiguity_margin: number;
  states: number;
  steps: number;
  ui_scale_mode?: ExtensibleString<ScenarioUiScaleMode>;
  tap_targets?: number;
  app_id?: string | null;
  devices?: ScenarioDevice[];
}
export interface ScenarioListItem { filename: string; format: ScenarioFormat; name: string | null; state_count: number | null; step_count: number | null; valid: boolean; error: string | null; updated_at: string; size_bytes: number; /** App the scenario was recorded in. */ app_id?: string | null; devices?: ScenarioDevice[] }
export interface ScenarioDetail { filename: string; format: ScenarioFormat; content: string; parsed_summary: ScenarioParsedSummary | null; valid: boolean; error: string | null; updated_at: string }
export interface ScenarioValidationResult { valid: boolean; error: string | null; summary: ScenarioParsedSummary | null }
/** Mirrors POST /api/v1/scenarios/crop-template */
export interface CropTemplateResult { template_path: string; width: number; height: number; sha256: string }
/** Mirrors POST /api/v1/scenarios/import-shared (copy shared scenarios into a project workspace). */
export interface ScenarioImportSharedResult { project_slug: string; imported: string[]; skipped: string[]; errors: Array<{ filename: string; reason: string }> }
