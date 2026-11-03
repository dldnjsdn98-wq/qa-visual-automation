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

// Inspect raw members before JSON.parse can discard duplicate keys. Syntax stays
// JSON.parse's responsibility; strings are skipped as whole tokens, not structure.
function rejectDuplicateKeys(raw: string): void {
  const scopes: (Set<string> | null)[] = [];
  for (let index = 0; index < raw.length; index += 1) {
    const character = raw[index];
    if (character === "{") scopes.push(new Set());
    else if (character === "[") scopes.push(null);
    else if (character === "}" || character === "]") scopes.pop();
    else if (character === '"') {
      const start = index;
      for (index += 1; index < raw.length && raw[index] !== '"'; index += 1) {
        if (raw[index] === "\\") index += 1;
      }
      if (index >= raw.length) throw new SyntaxError("Unterminated JSON string");
      let next = index + 1;
      while (next < raw.length && /[\t\n\r ]/.test(raw[next])) next += 1;
      const keys = scopes[scopes.length - 1];
      if (raw[next] === ":" && keys) {
        const key: string = JSON.parse(raw.slice(start, index + 1));
        if (keys.has(key)) throw new Error("저장된 OCR 요청에 중복된 JSON 키가 있습니다. 원본 요청은 보존됐으며 실행과 재시도가 차단됩니다.");
        keys.add(key);
      }
    }
  }
}

// Validate recovery data without defaults, coercion or rewriting its request identity.
export function parsePendingOcrRequest(raw: string): CreateVerificationRun {
  rejectDuplicateKeys(raw);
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
