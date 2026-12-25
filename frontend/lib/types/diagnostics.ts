/** 시스템 도메인: 환경 진단(DB·OCR·ADB·iOS·scrcpy), OCR 캐시 마이그레이션, 저장소 사용량/정리. */
import type { ExtensibleString } from "./common";

/**
 * M4-3b storage usage / Pin-preserving cleanup (GET /api/v1/system/storage, POST /api/v1/system/storage/cleanup).
 * Only the endpoints, `dry_run` default `true` and Pin exclusion are pinned by the plan; field shapes are
 * provisional and must be reconciled with the backend OpenAPI when M4-3b lands. Unknown fields stay optional.
 */
export type StorageCategoryKey = ExtensibleString<"qa_runs" | "recordings" | "screenshots" | "scenarios" | "ocr_cache" | "logs" | "other">;
export interface StorageCategoryUsage { key: StorageCategoryKey; label?: string | null; path?: string | null; bytes: number; file_count?: number | null }
export interface StorageSummary {
  project_slug?: string | null;
  storage_root?: string | null;
  total_bytes: number;
  categories: StorageCategoryUsage[];
  pinned_run_ids?: string[];
  reclaimable_bytes?: number | null;
  checked_at?: string | null;
}
export interface StorageCleanupRequest {
  /** Defaults to `true` (preview only); `cleanupStorage` always sends it explicitly. */
  dry_run?: boolean;
  older_than_days?: number;
  keep_latest?: number;
  project_slug?: string | null;
}
export interface StorageCleanupCandidate { kind: string; id: string; project_slug?: string | null; path?: string | null; bytes: number; created_at?: string | null }
export interface StorageCleanupResponse {
  dry_run: boolean;
  candidates: StorageCleanupCandidate[];
  total_bytes: number;
  moved_bytes?: number;
  trashed_count?: number;
  skipped_pinned?: string[];
  errors?: Array<{ id?: string | null; reason: string }>;
}
// Mirrors backend/app/runtime_paths.py collect_runtime_diagnostics / migrate_legacy_ocr_cache.
export type RuntimeSource = "env" | "bundle" | "app_data" | "legacy_cache" | "missing";
export interface SystemDiagnostics {
  app_mode: "managed" | "development";
  app_data_dir: string;
  bundle_root: string | null;
  database: { status: "ok" | "error"; mode: "embedded_pg" | "external_pg"; host: string; port: number; pg_bin_available: boolean; pg_bin_dir: string | null; error: string | null };
  ocr: { status: "ok" | "legacy_cache" | "missing"; python_path: string | null; python_source: RuntimeSource; model_root: string | null; model_source: RuntimeSource; can_migrate_legacy_cache: boolean };
  adb: { status: "ok" | "missing"; available: boolean; adb_path: string | null; device_count: number };
  paths: { storage_root: string; scenarios_root: string; qa_runs_root: string; recordings_root: string };
  /**
   * Optional iOS (go-ios / Wintun tunnel) diagnostics; older backends omit it.
   * The current backend emits the minimal `go_ios: { available, path }` block;
   * the richer `IosDiagnosticsInfo` shape may arrive under either key.
   */
  go_ios?: IosDiagnosticsInfo | GoIosAvailability | null;
  ios?: IosDiagnosticsInfo | null;
  /** Optional Android scrcpy-server diagnostics for Stage 2 WebCodecs streaming; older backends omit it. */
  scrcpy_server?: ScrcpyServerAvailability | null;
  checked_at: string;
}
/** Optional scrcpy-server probe block emitted by runtime_paths.collect_runtime_diagnostics(include_scrcpy=True). */
export interface ScrcpyServerAvailability {
  available: boolean;
  path: string | null;
  version: string;
  setup_command: string | null;
}
/** Minimal go-ios probe block emitted by runtime_paths.collect_runtime_diagnostics(include_go_ios=True). */
export interface GoIosAvailability {
  available: boolean;
  path: string | null;
}
/** iOS toolchain summary that may be embedded in SystemDiagnostics. */
export interface IosDiagnosticsInfo {
  go_ios_available: boolean;
  go_ios_path: string | null;
  wintun_available: boolean;
  wintun_path: string | null;
  tunnel_running: boolean;
  requires_admin_tunnel: boolean;
  admin_command: string | null;
  device_count: number;
  error: string | null;
}
export interface MigrateOcrCacheResult {
  copied_files: number;
  total_bytes: number;
  destination: string;
  source: string;
  skipped_existing: number;
  skipped_links?: number;
  python_venv_note: string;
}
