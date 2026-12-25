/** 카탈로그 API: 리소스 CRUD, Expected 매핑, 스크린샷, OCR 검증 실행, 문자열 가져오기/내보내기, 프로젝트 프로필. */
import type { CreateVerificationRun, Creates, ExpectedItem, ExpectedMapping, ExpectedStrings, ManualScreenshotUpload, OcrRegion, OcrSummary, Page, PageQuery, Patches, ProfileList, ProjectProfile, ProjectProfileUpsert, Query, Resource, Resources, Run, RunCreationResult, RunListQuery, RunReadResult, RunSummary, Screenshot, StringExportFormat, StringImportMultipartRequest, StringImportResult, VerificationItem, VerificationSummary } from "../types";
import { ApiError, queryString, resourcePath, validateUnicode, type ApiClientConstructor } from "./client";

export function withCatalogApi<TBase extends ApiClientConstructor>(Base: TBase) {
  return class CatalogApi extends Base {
    list<K extends Resource>(kind: K, project: string, query: Query = {}, signal?: AbortSignal) { return this.request<Page<Resources[K]>>(resourcePath(kind, project) + queryString(query), { signal }); }
    create<K extends Resource>(kind: K, project: string, body: Creates[K]) { return this.request<Resources[K]>(resourcePath(kind, project), { method: "POST", body, expectedStatus: 201 }); }
    patch<K extends Resource>(kind: K, project: string, id: string, body: Patches[K]) { return this.request<Resources[K]>(`${resourcePath(kind, project)}/${encodeURIComponent(id)}`, { method: "PATCH", body, expectedStatus: 200 }); }
    remove(kind: Resource, project: string, id: string) { return this.request<void>(`${resourcePath(kind, project)}/${encodeURIComponent(id)}`, { method: "DELETE", expectedStatus: 204 }); }
    mapping(project: string, situation: string, build: string, signal?: AbortSignal) { return this.request<ExpectedMapping>(`${resourcePath("situations", project)}/${encodeURIComponent(situation)}/expected-string-keys${queryString({ build_id: build })}`, { signal }); }
    setMapping(project: string, situation: string, build: string, stringIds: string[]) { return this.request<ExpectedMapping>(`${resourcePath("situations", project)}/${encodeURIComponent(situation)}/expected-string-keys${queryString({ build_id: build })}`, { method: "PUT", body: { string_ids: stringIds }, expectedStatus: 200 }); }
    expected(project: string, situation: string, build: string, locale: string, signal?: AbortSignal) { return this.request<ExpectedStrings>(`${resourcePath("situations", project)}/${encodeURIComponent(situation)}/expected-strings${queryString({ build_id: build, locale_id: locale })}`, { signal }); }
    screenshots(project: string, query: Query, signal?: AbortSignal) { return this.request<Page<Screenshot>>(resourcePath("screenshots", project) + queryString(query), { signal }); }
    screenshot(project: string, id: string, signal?: AbortSignal) { return this.request<Screenshot>(`${resourcePath("screenshots", project)}/${encodeURIComponent(id)}`, { signal }); }
    screenshotExpected(project: string, id: string, signal?: AbortSignal) { return this.request<ExpectedStrings>(`${resourcePath("screenshots", project)}/${encodeURIComponent(id)}/expected-strings`, { signal }); }
    ocrProfiles(project: string, signal?: AbortSignal) { return this.request<ProfileList>(`${resourcePath("projects")}/${encodeURIComponent(project)}/ocr-profiles`, { signal }); }
    verificationRuns(project: string, screenshot: string, query: RunListQuery = {}, signal?: AbortSignal) { return this.request<Page<RunSummary>>(`${this.verificationRunsPath(project, screenshot)}${queryString(query)}`, { signal }); }
    async verificationRun(project: string, screenshot: string, run: string, signal?: AbortSignal) { return (await this.verificationRunResult(project, screenshot, run, signal)).run; }
    async verificationRunResult(project: string, screenshot: string, run: string, signal?: AbortSignal): Promise<RunReadResult> {
      const { data, response } = await this.requestResponse<Run>(this.verificationRunPath(project, screenshot, run), { signal });
      return { run: data, retryAfter: response.headers.get("Retry-After") };
    }
    async createVerificationRun(project: string, screenshot: string, body: CreateVerificationRun): Promise<RunCreationResult> {
      const { data: run, response } = await this.requestResponse<Run>(this.verificationRunsPath(project, screenshot), { method: "POST", body, expectedStatus: [200, 202] });
      const replayed = response.headers.get("Idempotency-Replayed");
      const replayedValue = replayed?.toLowerCase();
      return { run, status: response.status as 200 | 202, location: response.headers.get("Location"), retryAfter: response.headers.get("Retry-After"), idempotencyReplayed: replayedValue === "true" ? true : replayedValue === "false" ? false : null };
    }
    verificationExpected(project: string, screenshot: string, run: string, query: PageQuery = {}, signal?: AbortSignal) { return this.request<Page<ExpectedItem>>(`${this.verificationRunPath(project, screenshot, run)}/expected${queryString(query)}`, { signal }); }
    ocrSummary(project: string, screenshot: string, run: string, signal?: AbortSignal) { return this.request<OcrSummary>(`${this.verificationRunPath(project, screenshot, run)}/ocr`, { signal }); }
    ocrRegions(project: string, screenshot: string, run: string, query: PageQuery = {}, signal?: AbortSignal) { return this.request<Page<OcrRegion>>(`${this.verificationRunPath(project, screenshot, run)}/ocr/regions${queryString(query)}`, { signal }); }
    verificationSummary(project: string, screenshot: string, run: string, signal?: AbortSignal) { return this.request<VerificationSummary>(`${this.verificationRunPath(project, screenshot, run)}/verification`, { signal }); }
    verificationItems(project: string, screenshot: string, run: string, query: PageQuery = {}, signal?: AbortSignal) { return this.request<Page<VerificationItem>>(`${this.verificationRunPath(project, screenshot, run)}/verification/items${queryString(query)}`, { signal }); }
    upload(project: string, file: File, metadata: ManualScreenshotUpload) {
      validateUnicode(file.name, "file.filename"); validateUnicode(metadata, "metadata");
      if (!file.size || file.size > 20971520) throw new ApiError(422, "VALIDATION_ERROR", "파일 크기를 확인해 주세요.", [{ field: "file", reason: "1 byte–20 MiB 파일이 필요합니다." }]);
      if (!["image/png", "image/jpeg"].includes(file.type)) throw new ApiError(415, "UNSUPPORTED_MEDIA_TYPE", "PNG 또는 JPEG 파일이 필요합니다.");
      const body = new FormData(); body.append("file", file); body.append("metadata", JSON.stringify(metadata));
      return this.request<Screenshot>(resourcePath("screenshots", project), { method: "POST", body, expectedStatus: 201 });
    }
    // M4-3a / M4-4b: Strings CSV / XLSX / JSON export & dry-run diff import.
    stringsExportUrl(projectId: string, format: StringExportFormat, filters: { buildId?: string; localeId?: string } = {}): string {
      const url = new URL(`/api/v1/projects/${encodeURIComponent(projectId)}/strings/export`, this.origin);
      url.searchParams.set("format", format);
      if (filters.buildId) url.searchParams.set("build_id", filters.buildId);
      if (filters.localeId) url.searchParams.set("locale_id", filters.localeId);
      return url.toString();
    }
    importStrings(projectId: string, payload: StringImportMultipartRequest, signal?: AbortSignal) {
      validateUnicode(payload.file.name, "file.filename");
      if (!payload.file.size || payload.file.size > 20971520) {
        throw new ApiError(422, "VALIDATION_ERROR", "파일 크기를 확인해 주세요.", [{ field: "file", reason: "1 byte–20 MiB 파일이 필요합니다." }]);
      }
      const body = new FormData();
      body.append("file", payload.file);
      body.append("build_id", payload.build_id);
      if (payload.locale_id) body.append("locale_id", payload.locale_id);
      if (payload.format) body.append("format", payload.format);
      body.append("auto_create_keys", String(payload.auto_create_keys !== false));
      if (payload.strip_formula_escape) body.append("strip_formula_escape", "true");
      body.append("dry_run", String(payload.dry_run !== false));
      return this.request<StringImportResult>(`/api/v1/projects/${encodeURIComponent(projectId)}/strings/import`, { method: "POST", body, signal, expectedStatus: 200, timeoutMs: 120_000 });
    }
    getProjectProfile(projectId: string, signal?: AbortSignal) { return this.request<ProjectProfile>(`/api/v1/projects/${encodeURIComponent(projectId)}/profile`, { signal }); }
    saveProjectProfile(projectId: string, body: ProjectProfileUpsert, signal?: AbortSignal) { return this.request<ProjectProfile>(`/api/v1/projects/${encodeURIComponent(projectId)}/profile`, { method: "PUT", body, signal, expectedStatus: 200 }); }
    private verificationRunsPath(project: string, screenshot: string) { return `${resourcePath("screenshots", project)}/${encodeURIComponent(screenshot)}/verification-runs`; }
    private verificationRunPath(project: string, screenshot: string, run: string) { return `${this.verificationRunsPath(project, screenshot)}/${encodeURIComponent(run)}`; }
  };
}
