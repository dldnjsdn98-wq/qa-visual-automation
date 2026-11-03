// @vitest-environment node
import { describe, expect, it, vi } from "vitest";
import { inspectDesktopControlRequest, isDesktopRequestId } from "../lib/desktop-ipc-preflight";
import { inspectDesktopControlError } from "../lib/desktop-control-error";

// Fixed synthetic identities, no generator or business identity mutation.
const ID = "abcdef01-2345-4abc-8def-0123456789ab";
const OTHER = "fedcba98-7654-4fed-bcba-9876543210ab";
const encoder = new TextEncoder();
const encode = (value: unknown) => encoder.encode(JSON.stringify(value));
const request = (id: unknown, action = "app.status") => ({ v: 1, request_id: id, action, payload: {} });
const response = (id: unknown, message = "한글 😀") => ({
  v: 1, request_id: id, ok: false,
  error: { code: "RECOVERY_REQUIRED", retryable: true, outcome: "UNKNOWN", safe_message: message },
});
const denied = { kind: "denied", dispatchAllowed: false };
const unusable = { kind: "unusable-control-error" };
const invalid = [
  { label: "undefined", value: undefined }, { label: "null", value: null },
  { label: "boolean", value: false }, { label: "number", value: 1 },
  { label: "array", value: [ID] }, { label: "object", value: { id: ID } },
  { label: "boxed string", value: new String(ID) },
  { label: "empty", value: "" }, { label: "opaque", value: "opaque-ID 한글" },
  { label: "uppercase", value: ID.toUpperCase() },
  { label: "braces", value: "{" + ID + "}" },
  { label: "leading space", value: " " + ID }, { label: "trailing space", value: ID + " " },
  { label: "trailing newline length37", value: ID + "\n" },
  { label: "trailing CR", value: ID + "\r" }, { label: "trailing CRLF", value: ID + "\r\n" },
  { label: "embedded newline length36", value: ID.slice(0, 35) + "\n" },
  { label: "short", value: ID.slice(0, -1) }, { label: "extra hex", value: ID + "0" },
  { label: "unhyphenated", value: ID.replaceAll("-", "") },
  { label: "nil", value: "00000000-0000-0000-0000-000000000000" },
  { label: "version1", value: "abcdef01-2345-1abc-8def-0123456789ab" },
  { label: "version3", value: "abcdef01-2345-3abc-8def-0123456789ab" },
  { label: "version5", value: "abcdef01-2345-5abc-8def-0123456789ab" },
  { label: "version7", value: "abcdef01-2345-7abc-8def-0123456789ab" },
  { label: "variant0", value: "abcdef01-2345-4abc-0def-0123456789ab" },
  { label: "variant7", value: "abcdef01-2345-4abc-7def-0123456789ab" },
  { label: "variantc", value: "abcdef01-2345-4abc-cdef-0123456789ab" },
  { label: "variantf", value: "abcdef01-2345-4abc-fdef-0123456789ab" },
  { label: "fullwidth lookalike", value: "ａ" + ID.slice(1) },
  { label: "Unicode hyphen", value: ID.replace("-", "‐") },
  { label: "combining mark", value: ID.slice(0, -1) + "a\u0301" },
  { label: "lone surrogate", value: ID.slice(0, -1) + "\ud800" },
  { label: "NUL", value: ID.slice(0, -1) + "\0" },
  { label: "nonhex ASCII", value: "g" + ID.slice(1) },
];

describe("desktop request-id binding", () => {
  it.each(["8", "9", "a", "b"])("accepts exactly lowercase ASCII UUIDv4 variant %s on both actual paths", variant => {
    const id = "abcdef01-2345-4abc-" + variant + "def-0123456789ab";
    expect(isDesktopRequestId(id)).toBe(true);
    const inspected = inspectDesktopControlRequest(encode(request(id)));
    expect(inspected).toEqual({
      kind: "empty-control-shape", dispatchAllowed: false, requestId: id, action: "app.status",
      pendingChecks: ["sender-origin-frame-generation", "admission"],
    });
    if (inspected.kind === "denied") throw new Error("expected canonical request shape");
    expect(inspectDesktopControlError(encode(response(inspected.requestId)), inspected.requestId))
      .toEqual({ kind: "validated-control-error", response: response(id) });
  });

  it.each(invalid)("rejects $label in predicate, actual request, expected and echoed error IDs", ({ value }) => {
    expect(isDesktopRequestId(value)).toBe(false);
    // Boxed strings serialize as canonical strings; the raw JSON contains that string,
    // while the predicate/expected-ID boundary must still reject the boxed value.
    if (!(value instanceof String)) expect(inspectDesktopControlRequest(encode(request(value)))).toEqual(denied);
    expect(inspectDesktopControlError(encode(response(ID)), value as string)).toEqual(unusable);
    if (!(value instanceof String)) expect(inspectDesktopControlError(encode(response(value)), ID)).toEqual(unusable);
  });

  it("requires the exact same valid ID for the active request and negative response", () => {
    const inspected = inspectDesktopControlRequest(encode(request(ID)));
    if (inspected.kind === "denied") throw new Error("expected canonical request shape");
    const value = response(ID);
    const result = inspectDesktopControlError(encode(value), inspected.requestId);
    expect(result).toEqual({ kind: "validated-control-error", response: value });
    expect(isDesktopRequestId(OTHER)).toBe(true);
    expect(inspectDesktopControlError(encode(response(OTHER)), inspected.requestId)).toEqual(unusable);
    expect(inspectDesktopControlError(encode(response(ID)), OTHER)).toEqual(unusable);
    expect(Object.isFrozen(result)).toBe(true);
    if (result.kind !== "validated-control-error") throw new Error("expected negative response");
    expect(Object.isFrozen(result.response)).toBe(true);
    expect(Object.isFrozen(result.response.error)).toBe(true);
    expect(result.response.error.outcome).toBe("UNKNOWN");
    expect(result.response.error.retryable).toBe(true);
    expect(Reflect.set(result.response.error, "outcome", "NOT_SENT")).toBe(false);
  });

  it("correlates escaped spellings by decoded canonical identity on both actual paths", () => {
    const escaped = "\\u0061" + ID.slice(1);
    const rawRequest = JSON.stringify(request(ID)).replace(ID, escaped);
    const rawError = JSON.stringify(response(ID)).replace(ID, escaped);
    expect(rawRequest).not.toContain(ID);
    const inspected = inspectDesktopControlRequest(encoder.encode(rawRequest));
    if (inspected.kind === "denied") throw new Error("expected decoded canonical shape");
    expect(inspected.requestId).toBe(ID);
    expect(inspectDesktopControlError(encoder.encode(rawError), inspected.requestId))
      .toEqual({ kind: "validated-control-error", response: response(ID) });
    expect(inspectDesktopControlError(encoder.encode(rawError), escaped)).toEqual(unusable);
  });

  it.each(["app.status", "update.status", "navigation.initial", "lifecycle.requestExit", "mapping.get"])
    ("removes only codec pending, retains dispatch denial and unresolved gates: %s", action => {
      const outside = action === "mapping.get";
      expect(inspectDesktopControlRequest(encode(request(ID, action)))).toEqual({
        kind: outside ? "outside-this-slice" : "empty-control-shape", dispatchAllowed: false,
        requestId: ID, action,
        pendingChecks: ["sender-origin-frame-generation", "admission", ...(outside ? ["domain-payload-schema"] : [])],
      });
    });

  it("retains independent safe-message Unicode validation and UNKNOWN semantics", () => {
    expect(inspectDesktopControlError(encode(response(ID, "e\u0301 한글 😀")), ID))
      .toEqual({ kind: "validated-control-error", response: response(ID, "e\u0301 한글 😀") });
    for (const message of ["\ud800", "\udfff", "x\ud800z"]) {
      expect(inspectDesktopControlError(encode(response(ID, message)), ID)).toEqual(unusable);
    }
    const missing = inspectDesktopControlError(encoder.encode("{"), ID);
    expect(missing).toEqual(unusable);
    expect(missing).not.toHaveProperty("response");
    expect(missing).not.toHaveProperty("outcome");
  });

  it("does not normalize, generate, retry, dispatch, log or access IO on either path", () => {
    const effect = vi.fn(() => { throw new Error("Unexpected effect"); });
    const trap = new Proxy({}, { get: effect, set: effect });
    const rawRequest = encode(request(ID));
    const rawResponse = encode(response(ID));
    let inspected: ReturnType<typeof inspectDesktopControlRequest> | undefined;
    let result: ReturnType<typeof inspectDesktopControlError> | undefined;
    let bad: ReturnType<typeof inspectDesktopControlError> | undefined;
    try {
      vi.stubGlobal("fetch", effect);
      for (const name of ["crypto", "console", "process", "electron", "ipcRenderer", "desktop", "localStorage", "sessionStorage"]) vi.stubGlobal(name, trap);
      inspected = inspectDesktopControlRequest(rawRequest);
      result = inspectDesktopControlError(rawResponse, ID);
      bad = inspectDesktopControlError(rawResponse, ID + "\n");
    } finally { vi.unstubAllGlobals(); }
    expect(inspected).toEqual({ kind: "empty-control-shape", dispatchAllowed: false, requestId: ID, action: "app.status", pendingChecks: ["sender-origin-frame-generation", "admission"] });
    expect(result).toEqual({ kind: "validated-control-error", response: response(ID) });
    expect(bad).toEqual(unusable);
    expect(effect).not.toHaveBeenCalled();
  });
});
