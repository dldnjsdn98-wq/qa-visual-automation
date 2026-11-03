// Shape/correlation inspection only, not sender authentication or message redaction.
// This negative-response path never grants retry, dispatch or admission authority.
import { isDesktopRequestId } from "./desktop-ipc-preflight";

const CONTROL_CODES = [
  "INSTANCE_BUSY", "ROOT_INVALID", "SERVICE_IDENTITY_INVALID", "AUTH_UNAVAILABLE",
  "INVALID_REQUEST", "INVALID_TRANSITION", "UPDATE_UNAVAILABLE", "TRUST_REJECTED",
  "TARGET_MISMATCH", "COMPATIBILITY_BLOCKED", "DISK_INSUFFICIENT", "ACTIVATION_DEFERRED",
  "DRAIN_TIMEOUT", "OWNED_PROCESS_UNCONFIRMED", "PROBATION_FAILED",
  "EXISTING_HTTP_ORIGIN_HOLD", "RECOVERY_REQUIRED",
] as const;
type ControlCode = typeof CONTROL_CODES[number];
const KNOWN_CODES: ReadonlySet<string> = new Set(CONTROL_CODES);
type Outcome = "NOT_SENT" | "REJECTED" | "UNKNOWN";
type ControlError = Readonly<{
  v: 1;
  request_id: string;
  ok: false;
  error: Readonly<{ code: ControlCode; retryable: boolean; outcome: Outcome; safe_message: string }>;
}>;
type Inspection =
  | Readonly<{ kind: "validated-control-error"; response: ControlError }>
  | Readonly<{ kind: "unusable-control-error" }>;
const UNUSABLE: Inspection = Object.freeze({ kind: "unusable-control-error" });

function object(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function closed(value: Record<string, unknown>, keys: readonly string[]): boolean {
  return Object.keys(value).length === keys.length && keys.every(key =>
    Object.prototype.hasOwnProperty.call(value, key));
}

function validUnicode(value: string): boolean {
  for (let index = 0; index < value.length; index += 1) {
    const unit = value.charCodeAt(index);
    if (unit >= 0xd800 && unit <= 0xdbff) {
      const next = value.charCodeAt(++index);
      if (!(next >= 0xdc00 && next <= 0xdfff)) return false;
    } else if (unit >= 0xdc00 && unit <= 0xdfff) return false;
  }
  return true;
}

// Private to this bounded response parser; accepted request-preflight stays untouched.
// Decode each member token before whole-object parsing can discard duplicate keys.
function scanJson(text: string): void {
  let position = 0;
  const invalid = (): never => { throw new SyntaxError("Invalid control error JSON"); };
  const whitespace = () => {
    while (position < text.length && /[\x20\t\r\n]/.test(text[position])) position += 1;
  };
  const string = (): string => {
    const start = position++;
    while (position < text.length) {
      const char = text[position++];
      if (char === '"') return JSON.parse(text.slice(start, position)) as string;
      if (char === "\\") position += 1;
    }
    return invalid();
  };
  const primitive = /(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/y;
  const value = (depth: number): void => {
    whitespace();
    const char = text[position];
    if (char === "{" || char === "[") {
      if (depth + 1 > 12) invalid();
      const isObject = char === "{";
      const end = isObject ? "}" : "]";
      const keys = new Set<string>();
      position += 1;
      whitespace();
      if (text[position] === end) { position += 1; return; }
      for (;;) {
        if (isObject) {
          if (text[position] !== '"') invalid();
          const key = string();
          if (keys.has(key)) invalid();
          keys.add(key);
          whitespace();
          if (text[position++] !== ":") invalid();
        }
        value(depth + 1);
        whitespace();
        if (text[position] === end) { position += 1; return; }
        if (text[position++] !== ",") invalid();
        whitespace();
      }
    }
    if (char === '"') { string(); return; }
    primitive.lastIndex = position;
    if (!primitive.exec(text)) invalid();
    position = primitive.lastIndex;
  };
  value(0);
  whitespace();
  if (position !== text.length) invalid();
}

export function inspectDesktopControlError(raw: Uint8Array, expectedRequestId: string): Inspection {
  if (!(raw instanceof Uint8Array) || raw.byteLength > 8192) return UNUSABLE;
  if (!isDesktopRequestId(expectedRequestId)) return UNUSABLE;
  try {
    // Keep a BOM visible to JSON syntax validation instead of stripping it.
    const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(raw);
    scanJson(text);
    const response: unknown = JSON.parse(text);
    if (!object(response) || !closed(response, ["v", "request_id", "ok", "error"]) ||
      response.v !== 1 || response.ok !== false || response.request_id !== expectedRequestId ||
      !object(response.error) || !closed(response.error, ["code", "retryable", "outcome", "safe_message"])) return UNUSABLE;
    const error = response.error;
    if (typeof error.code !== "string" || !KNOWN_CODES.has(error.code) || typeof error.retryable !== "boolean" ||
      (error.outcome !== "NOT_SENT" && error.outcome !== "REJECTED" && error.outcome !== "UNKNOWN") ||
      typeof error.safe_message !== "string" || !validUnicode(error.safe_message) ||
      new TextEncoder().encode(error.safe_message).byteLength > 1024) return UNUSABLE;
    // Fresh scalar-only copies, frozen at every object level. No raw/parsed alias escapes.
    const detached: ControlError = Object.freeze({
      v: 1,
      request_id: expectedRequestId,
      ok: false,
      error: Object.freeze({
        code: error.code as ControlCode,
        retryable: error.retryable,
        outcome: error.outcome,
        safe_message: error.safe_message,
      }),
    });
    return Object.freeze({ kind: "validated-control-error", response: detached });
  } catch {
    // Unusable after-send data proves neither noncommit nor permission for a new ID.
    return UNUSABLE;
  }
}
