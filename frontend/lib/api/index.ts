/** API 배럴: 도메인 믹스인을 하나의 ApiClient로 조립합니다. 새 도메인은 `withXxxApi`를 만들어 아래 체인에 추가하세요. */
import { withCatalogApi } from "./catalog";
import { ApiClientBase } from "./client";
import { withDevicesApi } from "./devices";
import { withDiagnosticsApi } from "./diagnostics";
import { withQaApi } from "./qa";

export class ApiClient extends withDiagnosticsApi(withQaApi(withDevicesApi(withCatalogApi(ApiClientBase)))) {
  constructor(origin?: string, fetcher?: typeof fetch) { super(origin, fetcher); }
}
export const api = new ApiClient();

export { ApiError, changedPatch, projectSlugQuery, queryString, resolveDefaultApiOrigin, resourcePath, scalarLength, validateUnicode } from "./client";
export { INSTALL_APK_TIMEOUT_MS } from "./devices";
export { QA_RUN_TIMEOUT_MS } from "./qa";
export { getDesktopBridge } from "./desktop-bridge";
export type { DesktopAppStatus, DesktopOpenPathResult, DesktopOpenPathTarget, DesktopRuntimePhase, DesktopRuntimeStatus, QaDesktopBridge } from "./desktop-bridge";
