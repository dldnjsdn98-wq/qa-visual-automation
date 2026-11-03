// @vitest-environment node
import { describe, expect, it, vi } from "vitest";
import { inspectDesktopControlError } from "../lib/desktop-control-error";

const encoder = new TextEncoder();
const ID = "11111111-1111-4111-8111-111111111111";
const unusable = { kind: "unusable-control-error" };
const codes = [
  "INSTANCE_BUSY", "ROOT_INVALID", "SERVICE_IDENTITY_INVALID", "AUTH_UNAVAILABLE", "INVALID_REQUEST",
  "INVALID_TRANSITION", "UPDATE_UNAVAILABLE", "TRUST_REJECTED", "TARGET_MISMATCH", "COMPATIBILITY_BLOCKED",
  "DISK_INSUFFICIENT", "ACTIVATION_DEFERRED", "DRAIN_TIMEOUT", "OWNED_PROCESS_UNCONFIRMED",
  "PROBATION_FAILED", "EXISTING_HTTP_ORIGIN_HOLD", "RECOVERY_REQUIRED",
];
const response = (message = "알 수 없음 😀", id = ID) => ({
  v: 1, request_id: id, ok: false,
  error: { code: "RECOVERY_REQUIRED", retryable: true, outcome: "UNKNOWN", safe_message: message },
});
const inspect = (value: unknown, expected = ID) => inspectDesktopControlError(encoder.encode(JSON.stringify(value)), expected);
const inspectText = (text: string, expected = ID) => inspectDesktopControlError(encoder.encode(text), expected);
const validated = (value: ReturnType<typeof response>) => ({ kind: "validated-control-error", response: value });

describe("closed Desktop CONTROL error inspection", () => {
  it.each(codes)("preserves %s across all outcomes/booleans without interpretation", code => {
    for (const outcome of ["NOT_SENT", "REJECTED", "UNKNOWN"]) {
      for (const retryable of [false, true]) {
        const value = response();
        value.error = { ...value.error, code, outcome, retryable };
        expect(inspect(value)).toEqual(validated(value));
      }
    }
  });

  it.each([null, [], true, 0, "error"])("requires an object root: %j", value => {
    expect(inspect(value)).toEqual(unusable);
  });

  it("closes root and error fields exactly with no inherited-name shortcuts", () => {
    for (const key of ["v", "request_id", "ok", "error"]) {
      const value: Record<string, unknown> = response();
      delete value[key];
      expect(inspect(value)).toEqual(unusable);
    }
    for (const key of ["code", "retryable", "outcome", "safe_message"]) {
      const value = response();
      const error: Record<string, unknown> = { ...value.error };
      delete error[key];
      expect(inspect({ ...value, error })).toEqual(unusable);
    }
    for (const key of ["extra", "result", "message", "details", "__proto__", "constructor", "toString"]) {
      expect(inspect({ ...response(), [key]: null })).toEqual(unusable);
      expect(inspect({ ...response(), error: { ...response().error, [key]: null } })).toEqual(unusable);
    }
  });

  it.each(["1", 0, 2, true, null, {}, []])("requires numeric v1: %j", v => {
    expect(inspect({ ...response(), v })).toEqual(unusable);
  });

  it.each([true, "false", 0, 1, null, {}, []])("requires literal ok=false: %j", ok => {
    expect(inspect({ ...response(), ok })).toEqual(unusable);
  });

  it.each([null, [], "error", 0, true])("requires closed error object: %j", error => {
    expect(inspect({ ...response(), error })).toEqual(unusable);
  });

  it.each(["VALIDATION_ERROR", "NETWORK_ERROR", "CONTRACT_ERROR", "ALREADY_RUNNING", "ROOT_MISMATCH", "UNKNOWN", "recovery_required", "RECOVERY_REQUIRED ", "__proto__", "toString", "", 1, null, []])("rejects unknown/domain/internal code: %j", code => {
    expect(inspect({ ...response(), error: { ...response().error, code } })).toEqual(unusable);
  });

  it.each(["true", "false", 1, 0, null, {}, []])("does not coerce retryable: %j", retryable => {
    expect(inspect({ ...response(), error: { ...response().error, retryable } })).toEqual(unusable);
  });

  it.each(["unknown", "UNKNOWN ", "SUCCESS", "", 1, false, null, {}, []])("does not coerce or infer outcome: %j", outcome => {
    expect(inspect({ ...response(), error: { ...response().error, outcome } })).toEqual(unusable);
  });

  it.each([null, false, 1, [], {}, "\ud800", "\udfff", "x\ud800y", "\ude00\ud83d"])("requires scalar-valid Unicode message: %j", safe_message => {
    expect(inspect({ ...response(), error: { ...response().error, safe_message } })).toEqual(unusable);
  });

  it.each(["", "\ud800", "\udfff", "x\ud800y", "\ude00\ud83d"])("desktop request-id binding rejects invalid expected identity even when echoed: %j", id => {
    expect(inspect(response("message", id), id)).toEqual(unusable);
  });

  it.each([null, 1, false, [], {}])("desktop request-id binding rejects nonstring echoed or supplied identity: %j", id => {
    expect(inspect({ ...response(), request_id: id })).toEqual(unusable);
    expect(inspectDesktopControlError(encoder.encode(JSON.stringify({ ...response(), request_id: id })), id as unknown as string)).toEqual(unusable);
  });

  it("desktop request-id binding correlates canonical identity without normalizing formerly opaque values", () => {
    for (const id of [" ", "not-a-uuid", ID, "\0", "x".repeat(1500)]) {
      const value = response("message", id);
      expect(inspect(value, id)).toEqual(id === ID ? validated(value) : unusable);
    }
    for (const other of [" " + ID, ID + "\n", "22222222-2222-4222-8222-222222222222", "different", "", "\ud800"]) {
      expect(inspect(response(), other)).toEqual(unusable);
      expect(inspect(response("message", other))).toEqual(unusable);
    }
    expect(inspectText('{"v":1,"request_id":"\\u00311111111-1111-4111-8111-111111111111","ok":false,"error":{"code":"INVALID_REQUEST","retryable":false,"outcome":"NOT_SENT","safe_message":""}}', "11111111-1111-4111-8111-111111111111"))
      .toEqual(validated({ v: 1, request_id: "11111111-1111-4111-8111-111111111111", ok: false, error: { code: "INVALID_REQUEST", retryable: false, outcome: "NOT_SENT", safe_message: "" } }));
  });

  it.each([
    { label: "ASCII", message: "a".repeat(1024), extra: "a" },
    { label: "Korean", message: "한".repeat(341) + "a", extra: "a" },
    { label: "supplementary", message: "😀".repeat(256), extra: "a" },
    { label: "combining", message: "e\u0301".repeat(341) + "a", extra: "a" },
  ])("uses exact 1024/1025 UTF-8 message byte limits: $label", ({ message, extra }) => {
    expect(encoder.encode(message).byteLength).toBe(1024);
    const value = response(message);
    expect(inspect(value)).toEqual(validated(value));
    expect(encoder.encode(message + extra).byteLength).toBe(1025);
    expect(inspect(response(message + extra))).toEqual(unusable);
  });

  it("measures decoded message bytes, preserving empty text, delimiters and escaped characters", () => {
    for (const message of ["", "\0", ' { [ } ] : , " \\ \n\t\r ', "\ufffd"]) {
      expect(inspect(response(message))).toEqual(validated(response(message)));
    }
    const escaped = JSON.stringify(response("a".repeat(1024))).replace("a".repeat(1024), "\\u0061".repeat(1024));
    expect(inspectText(escaped)).toEqual(validated(response("a".repeat(1024))));
    const reordered = '{"error":{"safe_message":"text","outcome":"UNKNOWN","retryable":true,"\\u0063ode":"RECOVERY_REQUIRED"},"ok":false,"request_id":"11111111-1111-4111-8111-111111111111","v":1}';
    expect(inspectText(reordered, "11111111-1111-4111-8111-111111111111")).toEqual(validated(response("text", "11111111-1111-4111-8111-111111111111")));
  });

  it("checks original raw envelope bytes at8192/8193 including multibyte text", () => {
    const value = response("한글😀");
    const text = JSON.stringify(value);
    const raw = encoder.encode(text + " ".repeat(8192 - encoder.encode(text).byteLength));
    expect(raw.byteLength).toBe(8192);
    expect(new TextDecoder().decode(raw).length).toBeLessThan(raw.byteLength);
    expect(inspectDesktopControlError(raw, ID)).toEqual(validated(value));
    expect(inspectDesktopControlError(new Uint8Array([...raw, 32]), ID)).toEqual(unusable);
    const wrapped = new Uint8Array(raw.length + 2).fill(0xff);
    wrapped.set(raw, 1);
    const before = wrapped.slice();
    expect(inspectDesktopControlError(wrapped.subarray(1, wrapped.length - 1), ID)).toEqual(validated(value));
    expect(wrapped).toEqual(before);
  });

  it("rejects over8192 before constructing a decoder", () => {
    const decodeAttempt = vi.fn(() => { throw new Error("must not decode"); });
    try {
      vi.stubGlobal("TextDecoder", class { constructor() { decodeAttempt(); } });
      expect(inspectDesktopControlError(new Uint8Array(8193), ID)).toEqual(unusable);
    } finally { vi.unstubAllGlobals(); }
    expect(decodeAttempt).not.toHaveBeenCalled();
  });

  it.each([
    '"v":1,"v":1', '"v":1,"\\u0076":1',
  ])("denies duplicate root keys before whole-object parsing: %s", version => {
    const text = '{' + version + ',"request_id":"11111111-1111-4111-8111-111111111111","ok":false,"error":{"code":"RECOVERY_REQUIRED","retryable":true,"outcome":"UNKNOWN","safe_message":"message"}}';
    const parse = vi.spyOn(JSON, "parse");
    try {
      expect(inspectText(text, "11111111-1111-4111-8111-111111111111")).toEqual(unusable);
      expect(parse.mock.calls.some(([input]) => input === text)).toBe(false);
    } finally { parse.mockRestore(); }
  });

  it.each([
    '"code":"RECOVERY_REQUIRED","code":"RECOVERY_REQUIRED"',
    '"code":"RECOVERY_REQUIRED","\\u0063ode":"INVALID_REQUEST"',
    '"code":"RECOVERY_REQUIRED","retryable":true,"\\u0072etryable":false',
    '"code":"RECOVERY_REQUIRED","outcome":"UNKNOWN","outcome":"NOT_SENT"',
    '"code":"RECOVERY_REQUIRED","safe_message":"x","safe_\\u006dessage":"y"',
    '"code":{"a":[{"b":1,"\\u0062":2}]}',
    '"code":{"😀":1,"\\ud83d\\ude00":2}',
    '"code":{"__proto__":1,"__proto__":2}',
  ])("rejects duplicate decoded keys at any nested level: %s", members => {
    const text = '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","ok":false,"error":{' + members + '}}';
    const parse = vi.spyOn(JSON, "parse");
    try {
      expect(inspectText(text, "11111111-1111-4111-8111-111111111111")).toEqual(unusable);
      expect(parse.mock.calls.some(([input]) => input === text)).toBe(false);
    } finally { parse.mockRestore(); }
  });

  it.each(["array", "object"])("bounds containers at depth12 before whole parse: %s", container => {
    const nested = (count: number) => {
      let probe: unknown = {};
      for (let i = 0; i < count; i += 1) probe = container === "array" ? [probe] : { child: probe };
      return JSON.stringify({ ...response(), probe });
    };
    for (const [count, reachesWholeParse] of [[10, true], [11, false], [300, false]] as const) {
      // Closed response shape rejects the extra probe even when depth12 is valid.
      const text = nested(count);
      const parse = vi.spyOn(JSON, "parse");
      try {
        expect(inspectText(text)).toEqual(unusable);
        expect(parse.mock.calls.some(([input]) => input === text)).toBe(reachesWholeParse);
      } finally { parse.mockRestore(); }
    }
  });

  it.each([
    "", " ", "{", "{}{}", "null null", "[] trailing", "undefined",
    '{"v":1,}', '{"v":01}', '{"v":NaN}', '{"v":Infinity}', '{"v":+1}', '{"v":1.}', '{"v":1e}',
    '{"v":truex}', '{"v":1/*comment*/}', '{"v":1\u00a0}', '{"v":"bad\\q"}', '{"v":"bad\\u12"}',
    '{"v":"raw\nline"}', '{"v":"unfinished\\', '{"error":[1,]}', '{"error":[,]}', '{"error":{code:1}}',
  ])("rejects malformed or partial JSON: %j", text => {
    expect(inspectText(text)).toEqual(unusable);
  });

  it.each([[0xc0, 0xaf], [0xe3, 0x81], [0xed, 0xa0, 0x80], [0xff], [0x80], [0xf4, 0x90, 0x80, 0x80]].map(bytes => ({ bytes })))
    ("rejects malformed UTF-8 bytes: $bytes", ({ bytes }) => {
      const start = encoder.encode('{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","ok":false,"error":{"code":"RECOVERY_REQUIRED","retryable":true,"outcome":"UNKNOWN","safe_message":"');
      expect(inspectDesktopControlError(new Uint8Array([...start, ...bytes, ...encoder.encode('"}}')]), "11111111-1111-4111-8111-111111111111")).toEqual(unusable);
    });

  it("rejects BOM, truncation and any trailing JSON beyond whitespace", () => {
    const text = JSON.stringify(response());
    expect(inspectText(' \t\r\n' + text + '\n\t ')).toEqual(validated(response()));
    for (const invalid of ["\ufeff" + text, text.slice(0, -1), text + "null", text + "{}", text + "\0"]) {
      expect(inspectText(invalid)).toEqual(unusable);
    }
  });

  it("returns a detached deeply frozen DTO and freezes unusable results", () => {
    const value = response();
    const raw = encoder.encode(JSON.stringify(value));
    const result = inspectDesktopControlError(raw, ID);
    expect(result).toEqual(validated(value));
    if (result.kind !== "validated-control-error") throw new Error("expected validated shape");
    expect(Object.isFrozen(result)).toBe(true);
    expect(Object.isFrozen(result.response)).toBe(true);
    expect(Object.isFrozen(result.response.error)).toBe(true);
    expect(Reflect.set(result.response.error, "outcome", "NOT_SENT")).toBe(false);
    expect(Reflect.set(result.response, "request_id", "new-id")).toBe(false);
    expect(Reflect.set(result, "kind", "unusable-control-error")).toBe(false);
    raw.fill(0);
    value.error.outcome = "NOT_SENT";
    expect(result.response.error.outcome).toBe("UNKNOWN");
    expect(result.response.request_id).toBe(ID);
    const other = inspect(response());
    if (other.kind !== "validated-control-error") throw new Error("expected validated shape");
    expect(other.response).not.toBe(result.response);
    expect(other.response.error).not.toBe(result.response.error);
    const failure = inspectText("{");
    expect(Object.isFrozen(failure)).toBe(true);
    expect(failure).toEqual(unusable);
    expect(failure).not.toHaveProperty("response");
    expect(failure).not.toHaveProperty("outcome");
  });

  it("preserves uncertainty without IO/log/retry, even with sensitive-looking message text", () => {
    const effect = vi.fn(() => { throw new Error("Unexpected effect"); });
    const trap = new Proxy({}, { get: effect, set: effect });
    // Shape validation cannot certify message secrecy or sender authenticity.
    const value = response("opaque-token C:/private/file");
    const raw = encoder.encode(JSON.stringify(value));
    let unknown: ReturnType<typeof inspect> | undefined;
    let bad: ReturnType<typeof inspect> | undefined;
    try {
      vi.stubGlobal("fetch", effect);
      for (const name of ["console", "ipcRenderer", "electron", "desktop", "process", "localStorage", "sessionStorage"]) vi.stubGlobal(name, trap);
      unknown = inspectDesktopControlError(raw, ID);
      bad = inspectDesktopControlError(raw, "mismatched");
    } finally { vi.unstubAllGlobals(); }
    expect(unknown).toEqual(validated(value));
    expect(bad).toEqual(unusable);
    expect(effect).not.toHaveBeenCalled();
  });
});
