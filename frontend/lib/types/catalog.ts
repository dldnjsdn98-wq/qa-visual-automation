/** 카탈로그 도메인: 프로젝트·프로필·빌드·로케일·문자열·스크린샷·Expected 매핑, 문자열 가져오기/내보내기, 리소스 CRUD 맵. */
import type { Json, UUID } from "./common";

export interface Audit { created_at: string; updated_at: string }
export interface Project extends Audit { id: UUID; slug: string; name: string; description: string | null }
/** Mirrors backend/app/schemas/catalog.py (M1-1a DB-backed 1:1 project profile). */
export type ProjectProfilePreset = "landscape_game" | "portrait_app" | "cross_platform" | "custom";
export type ProjectPlatform = "android" | "ios" | "both";
export type ExpectedOrientation = "landscape" | "portrait" | "any";
export interface ProjectProfile {
  project_id: UUID;
  preset: ProjectProfilePreset;
  platform: ProjectPlatform;
  android_package: string | null;
  ios_bundle_id: string | null;
  app_artifact_path: string | null;
  default_ocr_language: string;
  reference_width: number | null;
  reference_height: number | null;
  expected_orientation: ExpectedOrientation;
  visual_threshold: number;
  notes: string | null;
  created_at: string | null;
  updated_at: string | null;
  /** false when the backend returned unsaved preset defaults. */
  exists: boolean;
}
/** PUT body. Omitted preset-driven fields take the preset default; explicit null on reference size is preserved. */
export interface ProjectProfileUpsert {
  preset: ProjectProfilePreset;
  platform?: ProjectPlatform;
  android_package?: string | null;
  ios_bundle_id?: string | null;
  app_artifact_path?: string | null;
  default_ocr_language?: string;
  reference_width?: number | null;
  reference_height?: number | null;
  expected_orientation?: ExpectedOrientation;
  visual_threshold?: number;
  notes?: string | null;
}
export interface Build extends Audit { id: UUID; project_id: UUID; label: string; description: string | null }
export interface Locale extends Audit { id: UUID; project_id: UUID; code: string; name: string }
export interface Category extends Audit { id: UUID; project_id: UUID; slug: string; name: string }
export interface Situation extends Category { category_id: UUID; description: string | null }
export interface StringKey extends Audit { id: UUID; project_id: UUID; string_id: string; description: string | null }
export interface StringEntry extends Audit { id: UUID; project_id: UUID; build_id: UUID; locale_id: UUID; string_key_id: UUID; string_id: string; text: string }
export interface Page<T> { items: T[]; total: number; limit: number; offset: number }
export interface CaptureMetadata { [key: string]: Json | undefined; run_id?: string; device?: string; resolution?: { width: number; height: number }; scenario?: string; checkpoint?: string; screen_state?: string }
export interface ManualScreenshotUpload { build_id: UUID; locale_id: UUID; category_id: UUID; situation_id: UUID; source: "manual"; metadata_version?: 1; metadata?: CaptureMetadata }
export type ScreenshotSource = "manual" | "agent" | "automation";
export interface Screenshot { id: UUID; project_id: UUID; build_id: UUID; locale_id: UUID; category_id: UUID; situation_id: UUID; source: ScreenshotSource; metadata_version: 1; metadata: CaptureMetadata; original_filename: string; uploaded_at: string; file_hash: string; media_type: "image/png" | "image/jpeg"; size_bytes: number; width: number; height: number; client_upload_id: UUID | null; content_url: string }
export interface ExpectedKey { string_key_id: UUID; string_id: string; position: number }
export interface ExpectedMapping { project_id: UUID; build_id: UUID; situation_id: UUID; items: ExpectedKey[] }
export interface ExpectedString extends ExpectedKey { entry_id: UUID | null; text: string | null; translation_status: "present" | "missing" }
export interface ExpectedStrings { project_id: UUID; build_id: UUID; locale_id: UUID; situation_id: UUID; catalog_mode: "current"; items: ExpectedString[]; total: number; missing_count: number }
export interface Resources { projects: Project; builds: Build; locales: Locale; categories: Category; situations: Situation; "string-keys": StringKey; strings: StringEntry }
export interface Creates {
  projects: { slug: string; name: string; description?: string | null };
  builds: { label: string; description?: string | null };
  locales: { code: string; name: string };
  categories: { slug: string; name: string };
  situations: { category_id: UUID; slug: string; name: string; description?: string | null };
  "string-keys": { string_id: string; description?: string | null };
  strings: { build_id: UUID; locale_id: UUID; string_id: string; text: string };
}
export interface Patches {
  projects: { name?: string; description?: string | null };
  builds: { description: string | null };
  locales: { name: string };
  categories: { name: string };
  situations: { name?: string; description?: string | null };
  "string-keys": { description: string | null };
  strings: { text: string };
}
export type Resource = keyof Resources;
export type Query = Record<string, string | number | undefined>;

// M4-3a / M4-4b: Strings CSV / XLSX / JSON export & dry-run diff import.
export type StringExportFormat = "csv" | "xlsx" | "json";
export type StringImportDiffAction = "create_key_and_entry" | "create" | "update" | "unchanged" | "error";
export interface StringImportDiffItem {
  row: number;
  string_id: string;
  locale_code: string | null;
  action: StringImportDiffAction;
  before_text: string | null;
  after_text: string | null;
  error: string | null;
}
export interface StringImportResult {
  project_id: UUID;
  build_id: UUID;
  locale_id: UUID | null;
  format: StringExportFormat;
  dry_run: boolean;
  applied: boolean;
  auto_create_keys: boolean;
  strip_formula_escape?: boolean;
  total_rows: number;
  created_keys_count: number;
  created_entries_count: number;
  updated_entries_count: number;
  unchanged_count: number;
  error_count: number;
  truncated: boolean;
  diffs: StringImportDiffItem[];
}
export interface StringImportMultipartRequest {
  file: File;
  build_id: UUID;
  locale_id?: UUID | null;
  format?: StringExportFormat;
  auto_create_keys?: boolean;
  strip_formula_escape?: boolean;
  dry_run?: boolean;
}
