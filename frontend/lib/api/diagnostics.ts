/** 시스템 API: 환경 진단, OCR 캐시 마이그레이션, 저장소 사용량/정리. */
import type { MigrateOcrCacheResult, StorageCleanupRequest, StorageCleanupResponse, StorageSummary, SystemDiagnostics } from "../types";
import { projectSlugQuery, type ApiClientConstructor } from "./client";

export function withDiagnosticsApi<TBase extends ApiClientConstructor>(Base: TBase) {
  return class DiagnosticsApi extends Base {
    // M4-3b storage usage + Pin-preserving cleanup. Cleanup is a preview unless `dry_run: false` is passed explicitly.
    getStorageSummary(projectSlug?: string | null, signal?: AbortSignal) { return this.request<StorageSummary>(`/api/v1/system/storage${projectSlugQuery(projectSlug)}`, { signal }); }
    cleanupStorage(body: StorageCleanupRequest = {}, signal?: AbortSignal) {
      return this.request<StorageCleanupResponse>("/api/v1/system/storage/cleanup", { method: "POST", body: { ...body, dry_run: body.dry_run !== false }, signal, expectedStatus: 200, timeoutMs: 120_000 });
    }
    getSystemDiagnostics(signal?: AbortSignal) { return this.request<SystemDiagnostics>("/api/v1/system/diagnostics", { signal }); }
    migrateOcrCache(signal?: AbortSignal) { return this.request<MigrateOcrCacheResult>("/api/v1/system/migrate-ocr-cache", { method: "POST", body: {}, signal, expectedStatus: 200, timeoutMs: 120_000 }); }
  };
}
