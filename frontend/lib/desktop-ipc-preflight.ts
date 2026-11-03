// Pure, partial inspection of desktop-local-contract-r3 section 4.
// Nothing returned here grants permission to send or dispatch an IPC request.
const ACTIONS = [
  "catalog.list", "catalog.create", "catalog.patch", "catalog.remove",
  "mapping.get", "mapping.set", "expected.get",
  "screenshots.list", "screenshots.get", "screenshots.expected",
  "screenshots.content", "screenshots.uploadManual", "profiles.list",
  "runs.list", "runs.get", "runs.create", "runs.expected", "runs.ocrSummary",
  "runs.ocrRegions", "runs.verificationSummary", "runs.verificationItems",
  "expected.snapshotPage", "expected.snapshotRelease", "request.cancel", "result.release",
  "file.selectImage", "image.openInternal", "intent.inspect", "intent.retry",
  "app.status", "update.status", "navigation.initial", "lifecycle.requestExit",
  "update.requestRestart", "update.defer",
] as const;
type Action = typeof ACTIONS[number];
const KNOWN_ACTIONS: ReadonlySet<string> = new Set(ACTIONS);
const EMPTY_CONTROLS: ReadonlySet<string> = new Set([
  "app.status", "update.status", "navigation.initial", "lifecycle.requestExit",
]);
const PENDING = ["sender-origin-frame-generation", "admission"] as const;
type Inspection =
  | { kind: "denied"; dispatchAllowed: false }
  | {
    kind: "outside-this-slice" | "empty-control-shape";
    dispatchAllowed: false;
    requestId: string;
    action: Action;
    pendingChecks: readonly string[];
  };

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

// PM-adopted 2026-10-30 request-ID supplement, not a grammar implied by r3.
export function isDesktopRequestId(value: unknown): value is string {
  return typeof value === "string" && value.length === 36 &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(value);
}

// Scan before parsing the whole object: JSON.parse alone loses duplicate keys.
// Depth counts containers only, with the outer object at depth 1.
function scanJson(text: string): void {
  let position = 0;
  const invalid = (): never => { throw new SyntaxError("Invalid control JSON"); };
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
      const object = char === "{";
      const end = object ? "}" : "]";
      const keys = new Set<string>();
      position += 1;
      whitespace();
      if (text[position] === end) { position += 1; return; }
      for (;;) {
        if (object) {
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
    const token = primitive.exec(text);
    if (!token) invalid();
    position = primitive.lastIndex;
  };
  value(0);
  whitespace();
  if (position !== text.length) invalid();
}

export function inspectDesktopControlRequest(raw: Uint8Array): Inspection {
  const denied: Inspection = { kind: "denied", dispatchAllowed: false };
  if (!(raw instanceof Uint8Array) || raw.byteLength > 256 * 1024) return denied;
  try {
    // Preserve a BOM so JSON syntax rejects it rather than silently removing it.
    const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(raw);
    scanJson(text);
    const request: unknown = JSON.parse(text);
    if (!isObject(request)) return denied;
    const keys = Object.keys(request);
    if (keys.length !== 4 || !["v", "request_id", "action", "payload"].every(key =>
      Object.prototype.hasOwnProperty.call(request, key))) return denied;
    if (request.v !== 1 || !isDesktopRequestId(request.request_id) ||
      typeof request.action !== "string" || !KNOWN_ACTIONS.has(request.action)) return denied;
    const action = request.action as Action;
    if (raw.byteLength > (action === "mapping.set" ? 256 : 64) * 1024) return denied;
    const emptyControl = EMPTY_CONTROLS.has(action);
    if (emptyControl && (!isObject(request.payload) || Object.keys(request.payload).length !== 0)) return denied;
    return {
      kind: emptyControl ? "empty-control-shape" : "outside-this-slice",
      dispatchAllowed: false,
      requestId: request.request_id,
      action,
      pendingChecks: emptyControl ? [...PENDING] : [...PENDING, "domain-payload-schema"],
    };
  } catch {
    // Internal denial only: no response envelope or invalid echoed identity.
    return denied;
  }
}
