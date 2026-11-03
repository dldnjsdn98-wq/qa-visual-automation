// @vitest-environment node
import { describe, expect, it, vi } from "vitest";
import { inspectDesktopControlRequest } from "../lib/desktop-ipc-preflight";

const encoder = new TextEncoder();
const ID = "11111111-1111-4111-8111-111111111111";
const inspect = (text: string) => inspectDesktopControlRequest(encoder.encode(text));
const envelope = (action = "app.status", payload: unknown = {}, requestId: unknown = ID) =>
  ({ v: 1, request_id: requestId, action, payload });
const pending = ["sender-origin-frame-generation", "admission"];
const denied = { kind: "denied", dispatchAllowed: false };
const emptyActions = ["app.status", "update.status", "navigation.initial", "lifecycle.requestExit"];
const otherActions = [
  "catalog.list", "catalog.create", "catalog.patch", "catalog.remove",
  "mapping.get", "mapping.set", "expected.get",
  "screenshots.list", "screenshots.get", "screenshots.expected", "screenshots.content", "screenshots.uploadManual",
  "profiles.list", "runs.list", "runs.get", "runs.create", "runs.expected", "runs.ocrSummary",
  "runs.ocrRegions", "runs.verificationSummary", "runs.verificationItems",
  "expected.snapshotPage", "expected.snapshotRelease", "request.cancel", "result.release",
  "file.selectImage", "image.openInternal", "intent.inspect", "intent.retry", "update.requestRestart", "update.defer",
];
const shape = (action: string, requestId = ID, outside = false) => ({
  kind: outside ? "outside-this-slice" : "empty-control-shape", dispatchAllowed: false,
  requestId, action, pendingChecks: outside ? [...pending, "domain-payload-schema"] : pending,
});

// Padding is original encoded whitespace, not a reserialization size estimate.
function sized(action: string, size: number, requestId = ID, payload: unknown = {}): Uint8Array {
  const base = JSON.stringify(envelope(action, payload, requestId));
  const bytes = encoder.encode(base);
  const raw = encoder.encode(base + " ".repeat(size - bytes.byteLength));
  expect(raw.byteLength).toBe(size);
  return raw;
}

describe("desktop control preflight (never dispatchable)", () => {
  it.each(emptyActions)("recognizes only the empty control shape: %s", action => {
    expect(inspect(JSON.stringify(envelope(action)))).toEqual(shape(action));
  });

  it.each(otherActions)("keeps known domain action outside this slice: %s", action => {
    // This intentionally invalid domain payload must not be mistaken for admission.
    expect(inspect(JSON.stringify(envelope(action, { not_a_domain_schema: true })))).toEqual(shape(action, undefined, true));
  });

  it.each([null, [], "", 1, true, { extra: null }, { ["__proto__"]: {} }])("closes empty-control payload: %j", payload => {
    for (const action of emptyActions) expect(inspect(JSON.stringify(envelope(action, payload)))).toEqual(denied);
    expect(inspect(JSON.stringify(envelope("mapping.set", payload)))).toEqual(shape("mapping.set", undefined, true));
  });

  it.each([null, [], 1, "request", true])("rejects a non-object root: %j", root => {
    expect(inspect(JSON.stringify(root))).toEqual(denied);
  });

  it("requires exactly the four own root members, regardless of member order or escaping", () => {
    for (const key of ["v", "request_id", "action", "payload"]) {
      const value: Record<string, unknown> = envelope();
      delete value[key];
      expect(inspect(JSON.stringify(value))).toEqual(denied);
    }
    for (const key of ["extra", "__proto__", "constructor", "toString"]) {
      expect(inspect(JSON.stringify({ ...envelope(), [key]: null }))).toEqual(denied);
    }
    expect(inspect('{"payload":{},"action":"app.status","request_id":"11111111-1111-4111-8111-111111111111","\\u0076":1}')).toEqual(shape("app.status", "11111111-1111-4111-8111-111111111111"));
  });

  it.each(["1", 0, 2, null, true, {}, []])("requires numeric version 1: %j", version => {
    expect(inspect(JSON.stringify({ ...envelope(), v: version }))).toEqual(denied);
  });

  it.each(["APP.STATUS", "app.status ", "navigation.focus", "intent.prepare", "intent.resolve", "*", "plugin.call", "toString", "constructor", "__proto__", "", null, [], 1])("rejects action outside exact literal registry: %j", action => {
    expect(inspect(JSON.stringify({ ...envelope(), action }))).toEqual(denied);
  });

  it.each([null, false, 1, {}, [], "", "\ud800", "\udfff", "\ude00\ud83d", "x\ud800z"])("desktop request-id binding rejects structurally invalid request identity: %j", id => {
    const outcome = inspect(JSON.stringify(envelope("app.status", {}, id)));
    expect(outcome).toEqual(denied);
    expect(outcome).not.toHaveProperty("requestId");
  });

  it.each(["not-a-uuid", " ", "  MiXeD e\u0301 한글 😀  ", "\0", "{}/\\\"", "x".repeat(2000)])("desktop request-id binding rejects formerly opaque identity: %j", id => {
    expect(inspect(JSON.stringify(envelope("app.status", {}, id)))).toEqual(denied);
    expect(inspect(JSON.stringify(envelope("mapping.get", {}, id)))).toEqual(denied);
  });

  it.each([
    '{"v":1,"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"app.status","payload":{}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","request_\\u0069d":"11111111-1111-4111-8111-111111111111","action":"app.status","payload":{}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"app.status","\\u0061ction":"mapping.set","payload":{}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"mapping.set","payload":{"x":1,"x":2}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"mapping.set","payload":{"x":[{"a":1,"\\u0061":2}]}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"mapping.set","payload":{"😀":1,"\\ud83d\\ude00":2}}',
    '{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"mapping.set","payload":{"__proto__":1,"__proto__":2}}',
  ])("denies raw or escaped-equivalent duplicate members before object parse: %s", text => {
    expect(inspect(text)).toEqual(denied);
  });

  it("handles delimiters/escapes inside strings and independent object key scopes", () => {
    const payload = { a: [{ x: '{[}]:, " \\ \n' }, { x: "second" }], b: { x: true }, "a\\u0062": null, ab: null };
    expect(inspect(JSON.stringify(envelope("mapping.set", payload)))).toEqual(shape("mapping.set", undefined, true));
    expect(inspect(' \t\r\n' + JSON.stringify(envelope()) + '\n\t ')).toEqual(shape("app.status"));
  });

  it.each([
    "", " ", "{", "[] trailing", "{}{}", "null null", "undefined",
    '{"v":1,}', '{"v":01}', '{"v":NaN}', '{"v":Infinity}', '{"v":+1}', '{"v":1.}',
    '{"v":1e}', '{"v":truex}', '{"v":1/*comment*/}', '{"v":1\u00a0}',
    '{"v":"bad\\q"}', '{"v":"bad\\u12"}', '{"v":"raw\nline"}',
    '{"v":"unterminated\\', '{"payload":[1,]}', '{"payload":[,]}', '{"payload":{a:1}}',
  ])("denies malformed, truncated or trailing JSON: %j", text => {
    expect(inspect(text)).toEqual(denied);
  });

  it.each([
    [0xc0, 0xaf], [0xe3, 0x81], [0xed, 0xa0, 0x80], [0xff], [0x80], [0xf4, 0x90, 0x80, 0x80],
  ].map(invalid => ({ invalid })))("desktop request-id binding preserves fatal UTF-8 checks in payload with canonical identity: $invalid", ({ invalid }) => {
    const start = encoder.encode('{"v":1,"request_id":"11111111-1111-4111-8111-111111111111","action":"mapping.get","payload":{"note":"');
    const end = encoder.encode('"}}');
    const raw = new Uint8Array([...start, ...invalid, ...end]);
    expect(inspectDesktopControlRequest(raw)).toEqual(denied);
  });

  it("desktop request-id binding keeps BOM rejection and explicit Unicode U+FFFD in payload", () => {
    expect(inspectDesktopControlRequest(new Uint8Array([0xef, 0xbb, 0xbf, ...encoder.encode(JSON.stringify(envelope()))]))).toEqual(denied);
    expect(inspect(JSON.stringify(envelope("mapping.get", { note: "\ufffd" })))).toEqual(shape("mapping.get", ID, true));
  });

  it.each(["array", "object"])("counts root as container depth 1 with exact 12/13 boundary: %s", container => {
    const nested = (count: number) => {
      let payload: unknown = {};
      for (let i = 0; i < count; i += 1) payload = container === "array" ? [payload] : { child: payload };
      return JSON.stringify(envelope("mapping.set", payload));
    };
    expect(inspect(nested(10))).toEqual(shape("mapping.set", undefined, true));
    expect(inspect(nested(11))).toEqual(denied);
    expect(inspect(nested(500))).toEqual(denied);
  });

  it("uses raw bytes at exact 64KiB and mapping-only 256KiB bounds", () => {
    for (const action of [...emptyActions, ...otherActions]) {
      expect(inspectDesktopControlRequest(sized(action, 64 * 1024))).toEqual(shape(action, "11111111-1111-4111-8111-111111111111", !emptyActions.includes(action)));
      expect(inspectDesktopControlRequest(sized(action, 64 * 1024 + 1))).toEqual(
        action === "mapping.set" ? shape(action, "11111111-1111-4111-8111-111111111111", true) : denied);
    }
    expect(inspectDesktopControlRequest(sized("mapping.set", 256 * 1024))).toEqual(shape("mapping.set", "11111111-1111-4111-8111-111111111111", true));
    expect(inspectDesktopControlRequest(sized("mapping.set", 256 * 1024 + 1))).toEqual(denied);
  });

  it("desktop request-id binding counts multibyte payload bytes with canonical identity and preserves view bounds", () => {
    const payload = { note: "한글😀" };
    const raw = sized("mapping.get", 64 * 1024, ID, payload);
    expect(new TextDecoder().decode(raw).length).toBeLessThan(raw.byteLength);
    const wrapped = new Uint8Array(raw.length + 2);
    wrapped.fill(0xff); wrapped.set(raw, 1);
    const before = wrapped.slice();
    expect(inspectDesktopControlRequest(wrapped.subarray(1, wrapped.length - 1))).toEqual(shape("mapping.get", ID, true));
    expect(wrapped).toEqual(before);
    expect(inspectDesktopControlRequest(sized("mapping.get", 64 * 1024 + 1, ID, payload))).toEqual(denied);
    expect(inspectDesktopControlRequest(sized("mapping.set", 256 * 1024, ID, payload))).toEqual(shape("mapping.set", ID, true));
  });

  it("does not touch fetch, IPC, process or storage for any outcome", () => {
    const effect = vi.fn(() => { throw new Error("Unexpected effect"); });
    const trap = new Proxy({}, { get: effect, set: effect });
    const inputs = [JSON.stringify(envelope()), JSON.stringify(envelope("mapping.set")), "{"];
    const outcomes: ReturnType<typeof inspect>[] = [];
    try {
      vi.stubGlobal("fetch", effect);
      for (const name of ["ipcRenderer", "electron", "desktop", "localStorage", "sessionStorage", "process"]) vi.stubGlobal(name, trap);
      for (const input of inputs) outcomes.push(inspect(input));
    } finally { vi.unstubAllGlobals(); }
    expect(outcomes).toEqual([shape("app.status"), shape("mapping.set", undefined, true), denied]);
    expect(effect).not.toHaveBeenCalled();
  });
});
