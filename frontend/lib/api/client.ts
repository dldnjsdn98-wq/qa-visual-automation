/** API 전송 계층: 오류 모델, 입력 검증, URL 도우미, 공통 요청기(ApiClientBase). 엔드포인트는 도메인 모듈에 추가합니다. */
import type { ErrorDetail, ErrorEnvelope, Resource } from "../types";
import { getDesktopBridge } from "./desktop-bridge";

export interface RequestOptions { method?: string; body?: unknown; signal?: AbortSignal; expectedStatus?: number | readonly number[]; binary?: boolean; timeoutMs?: number }

export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string, public details: ErrorDetail[] = [], public requestId: string | null = null, public retryAfter: string | null = null) { super(message); this.name = "ApiError"; }
}
export function validateUnicode(value: unknown, field = "body"): void {
  if (typeof value === "string") {
    for (const scalar of value) {
      const point = scalar.codePointAt(0)!;
      const reason = point === 0 ? "U+0000 is not allowed" : point >= 0xd800 && point <= 0xdfff ? "unpaired Unicode surrogate is not allowed" : null;
      if (reason) throw new ApiError(422, "VALIDATION_ERROR", "입력 문자를 확인해 주세요.", [{ field, reason }]);
    }
  } else if (Array.isArray(value)) value.forEach((item, index) => validateUnicode(item, `${field}[${index}]`));
  else if (value && typeof value === "object") {
    for (const [key, item] of Object.entries(value)) {
      try { validateUnicode(key, field); } catch (error) {
        if (error instanceof ApiError) error.details = error.details.map(detail => ({ field, reason: `object key ${detail.reason}` }));
        throw error;
      }
      validateUnicode(item, `${field}.${key}`);
    }
  }
}
export function scalarLength(value: string): number { validateUnicode(value); return Array.from(value).length; }
export function queryString<T extends object>(query: T = {} as T): string {
  validateUnicode(query, "query");
  const params = new URLSearchParams();
  Object.entries(query).forEach(([key, value]) => { if (value !== undefined && value !== "") params.set(key, String(value)); });
  return params.size ? `?${params}` : "";
}
export function resourcePath(resource: Resource | "screenshots", project = ""): string {
  if (resource === "projects") return "/api/v1/projects";
  if (!project) throw new Error("Project를 선택해 주세요.");
  return `/api/v1/projects/${encodeURIComponent(project)}/${resource}`;
}
/** `?project_slug=...` only for a non-empty string slug; otherwise "" so legacy (shared-root) URLs stay byte-identical. */
export function projectSlugQuery(projectSlug?: string | null): string {
  return typeof projectSlug === "string" && projectSlug !== "" ? queryString({ project_slug: projectSlug }) : "";
}
export function withProjectSlug(url: URL, projectSlug?: string | null): string {
  if (typeof projectSlug === "string" && projectSlug !== "") { validateUnicode(projectSlug, "query.project_slug"); url.searchParams.set("project_slug", projectSlug); }
  return url.href;
}
export function changedPatch(original: Record<string, unknown>, values: Record<string, unknown>, mutable: string[]): Record<string, unknown> {
  return Object.fromEntries(mutable.filter(key => values[key] !== undefined && values[key] !== original[key]).map(key => [key, values[key]]));
}
function parseSafeHttpOrigin(raw: string | undefined): string | null {
  if (!raw || !raw.trim()) return null;
  try {
    const parsed = new URL(raw.trim());
    if ((parsed.protocol !== "http:" && parsed.protocol !== "https:") || parsed.username || parsed.password) return null;
    return parsed.origin;
  } catch {
    return null;
  }
}

export function resolveDefaultApiOrigin(): string {
  const desktopOrigin = parseSafeHttpOrigin(getDesktopBridge()?.apiBaseUrl);
  if (desktopOrigin) return desktopOrigin;
  return new URL(process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8001").origin;
}

/** 모든 도메인 모듈이 확장하는 공통 요청기. */
export class ApiClientBase {
  private readonly explicitOrigin: string | null;
  constructor(origin?: string, private fetcher: typeof fetch = (...args) => fetch(...args)) {
    this.explicitOrigin = origin ? new URL(origin).origin : null;
  }
  get origin(): string {
    return this.explicitOrigin ?? resolveDefaultApiOrigin();
  }
  contentUrl(path: string): string {
    const url = new URL(path, this.origin);
    if (url.origin !== this.origin || !url.pathname.startsWith("/api/v1/projects/")) throw new Error("잘못된 Screenshot content URL입니다.");
    return url.href;
  }
  protected async requestResponse<T>(path: string, options: RequestOptions = {}): Promise<{ data: T; response: Response }> {
    const { method = "GET", body, signal, expectedStatus, binary, timeoutMs = 60000 } = options;
    const multipart = body instanceof FormData;
    if (body !== undefined && !multipart) validateUnicode(body);
    let response: Response;
    try {
      response = await this.fetcher(new URL(path, this.origin), {
        method, credentials: "omit", cache: "no-store", signal: signal ? AbortSignal.any([signal, AbortSignal.timeout(timeoutMs)]) : AbortSignal.timeout(timeoutMs),
        headers: body !== undefined && !multipart ? { "Content-Type": "application/json" } : undefined,
        body: body === undefined ? undefined : multipart ? body : JSON.stringify(body),
      });
    } catch (error) {
      if (signal?.aborted) throw error;
      throw new ApiError(0, "NETWORK_ERROR", "서버 응답을 받지 못했습니다. 연결과 Backend 주소를 확인해 주세요.");
    }
    if (!response.ok) {
      let envelope: ErrorEnvelope | undefined;
      try { envelope = await response.json(); } catch { /* Non-contract proxy errors still have an explicit state. */ }
      const error = envelope?.error;
      throw new ApiError(response.status, error?.code || "CONTRACT_ERROR", error?.message || `HTTP ${response.status}: API 오류 형식이 계약과 다릅니다.`, Array.isArray(error?.details) ? error.details : [], error?.request_id || response.headers.get("X-Request-ID"), response.headers.get("Retry-After"));
    }
    const expectedStatuses = typeof expectedStatus === "number" ? [expectedStatus] : expectedStatus;
    if (expectedStatuses && !expectedStatuses.includes(response.status)) throw new ApiError(response.status, "CONTRACT_ERROR", `예상 HTTP ${expectedStatuses.join(" 또는 ")}, 실제 ${response.status}. 저장 여부를 확인해 주세요.`);
    if (response.status === 204) return { data: undefined as T, response };
    try { return { data: (binary ? await response.blob() : await response.json()) as T, response }; }
    catch { throw new ApiError(response.status, "CONTRACT_ERROR", "응답을 읽을 수 없습니다. 저장 여부를 확인해 주세요."); }
  }
  async request<T>(path: string, options: RequestOptions = {}): Promise<T> { return (await this.requestResponse<T>(path, options)).data; }
}
/** 도메인 믹스인(`withXxxApi`)의 기반 생성자. TypeScript 믹스인 규칙상 `any[]` 인자가 필요합니다. */
export type ApiClientConstructor = new (...args: any[]) => ApiClientBase;
