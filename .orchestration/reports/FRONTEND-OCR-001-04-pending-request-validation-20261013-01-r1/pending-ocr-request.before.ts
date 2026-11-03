import { validateUnicode } from "./api";
import type { CreateVerificationRun } from "./types";

function object(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}
function onlyKeys(value: Record<string, unknown>, keys: string[]) {
  return Object.keys(value).every(key => keys.includes(key));
}
function threshold(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 && value <= 100 && /^\d+(?:\.\d{1,2})?$/.test(String(value));
}

// Validate recovery data without defaults, coercion or rewriting its request identity.
export function parsePendingOcrRequest(raw: string): CreateVerificationRun {
  const value: unknown = JSON.parse(raw);
  const invalid = () => { throw new Error("저장된 OCR 요청 형식이 올바르지 않습니다. 원본 요청은 보존됐으며 실행과 재시도가 차단됩니다. 저장소를 확인한 뒤 다시 불러오세요."); };
  if (!object(value) || !onlyKeys(value, ["protocol_version", "client_run_id", "profile_id", "verification"])) return invalid();
  if (value.protocol_version !== 1 || typeof value.client_run_id !== "string" || value.client_run_id.length !== 36 || !/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(value.client_run_id)) return invalid();
  if (typeof value.profile_id !== "string" || value.profile_id.length > 128 || value.profile_id.match(/^[A-Za-z0-9][A-Za-z0-9_.-]*$/)?.[0] !== value.profile_id) return invalid();
  if ("verification" in value) {
    const verification = value.verification;
    if (!object(verification) || !onlyKeys(verification, ["pass_threshold", "review_threshold"])) return invalid();
    if ("pass_threshold" in verification && !threshold(verification.pass_threshold)) return invalid();
    if ("review_threshold" in verification && !threshold(verification.review_threshold)) return invalid();
    if (((verification.review_threshold ?? 85) as number) >= ((verification.pass_threshold ?? 95) as number)) return invalid();
  }
  validateUnicode(value);
  return value as unknown as CreateVerificationRun;
}
