// closed-startup/1 private diagnostic protocol. No renderer/control admission.
export class StartupProtocolError extends Error {
  constructor() { super("Invalid closed startup binding"); this.name = "StartupProtocolError"; }
}
export interface ProcessIdentity { readonly pid: number; readonly creation_id: string }
export interface StartupContext {
  readonly v: 1; readonly type: "STARTUP_CONTEXT"; readonly profile: "closed-startup/1";
  readonly context_id: string; readonly recipient: "M"; readonly root_id: string; readonly launch_id: string;
  readonly epoch_u63: string; readonly release_digest: string; readonly component_digest: string;
  readonly process_identity: ProcessIdentity; readonly registration_digest: string;
  readonly root_set_digest: string; readonly active_slot_digest: string;
  readonly ipc_version: 1; readonly pending_schema: 1;
  readonly service_state: "NOT_STARTED"; readonly renderer_state: "UNAVAILABLE";
}
export interface NativeRecipientFacts {
  readonly process_identity: ProcessIdentity;
}
const CONTEXT_KEYS = ["v", "type", "profile", "context_id", "recipient", "root_id", "launch_id", "epoch_u63", "release_digest", "component_digest", "process_identity", "registration_digest", "root_set_digest", "active_slot_digest", "ipc_version", "pending_schema", "service_state", "renderer_state"];
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
const SHA256 = /^[0-9a-f]{64}$/;
const fail = (): never => { throw new StartupProtocolError(); };
function object(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}
function closed(value: Record<string, unknown>, keys: readonly string[]): boolean {
  return Object.keys(value).length === keys.length && keys.every(key => Object.prototype.hasOwnProperty.call(value, key));
}
function token(value: unknown, length: number, pattern: RegExp): value is string {
  return typeof value === "string" && value.length === length && pattern.test(value);
}
function identity(value: unknown): value is ProcessIdentity {
  return object(value) && closed(value, ["pid", "creation_id"]) && typeof value.pid === "number" &&
    Number.isInteger(value.pid) && value.pid > 0 && value.pid <= 0xffffffff &&
    token(value.creation_id, 31, /^win32-filetime:[0-9a-f]{16}$/);
}

// Preserve duplicate decoded keys before JSON.parse loses them. Container depth1=root.
function scan(text: string): void {
  let index = 0;
  const space = () => { while (index < text.length && /[ \t\r\n]/.test(text[index])) index += 1; };
  const string = (): string => {
    const start = index++;
    while (index < text.length) {
      const char = text[index++];
      if (char === '"') return JSON.parse(text.slice(start, index)) as string;
      if (char === "\\") index += 1;
    }
    return fail();
  };
  const primitive = /(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/y;
  const value = (depth: number): void => {
    space();
    const char = text[index];
    if (char === "{" || char === "[") {
      if (depth + 1 > 12) fail();
      const isObject = char === "{"; const end = isObject ? "}" : "]";
      const keys = new Set<string>(); index += 1; space();
      if (text[index] === end) { index += 1; return; }
      for (;;) {
        if (isObject) {
          if (text[index] !== '"') fail();
          const key = string(); if (keys.has(key)) fail(); keys.add(key); space();
          if (text[index++] !== ":") fail();
        }
        value(depth + 1); space();
        if (text[index] === end) { index += 1; return; }
        if (text[index++] !== ",") fail(); space();
      }
    }
    if (char === '"') { string(); return; }
    primitive.lastIndex = index;
    if (!primitive.exec(text)) fail();
    index = primitive.lastIndex;
  };
  value(0); space(); if (index !== text.length) fail();
}

export function decodeStartupContext(frame: Uint8Array): StartupContext {
  try {
    if (!(frame instanceof Uint8Array) || frame.byteLength < 5 || frame.byteLength > 65536) return fail();
    const length = new DataView(frame.buffer, frame.byteOffset, frame.byteLength).getUint32(0, true);
    if (length === 0 || length > 65532 || length + 4 !== frame.byteLength) return fail();
    const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(frame.subarray(4));
    scan(text);
    const raw: unknown = JSON.parse(text);
    if (!object(raw) || !closed(raw, CONTEXT_KEYS) || raw.v !== 1 || raw.type !== "STARTUP_CONTEXT" ||
      raw.profile !== "closed-startup/1" || raw.recipient !== "M" ||
      !token(raw.context_id, 32, /^[0-9a-f]{32}$/) || !token(raw.root_id, 36, UUID) || !token(raw.launch_id, 36, UUID) ||
      typeof raw.epoch_u63 !== "string" || !/^[1-9][0-9]{0,18}$/.test(raw.epoch_u63) ||
      BigInt(raw.epoch_u63).toString() !== raw.epoch_u63 || BigInt(raw.epoch_u63) > BigInt("9223372036854775807") || !identity(raw.process_identity) ||
      raw.ipc_version !== 1 || raw.pending_schema !== 1 || raw.service_state !== "NOT_STARTED" || raw.renderer_state !== "UNAVAILABLE") return fail();
    for (const key of ["release_digest", "component_digest", "registration_digest", "root_set_digest", "active_slot_digest"]) {
      if (!token(raw[key], 64, SHA256)) return fail();
    }
    return Object.freeze({ ...raw, process_identity: Object.freeze({ ...raw.process_identity }) }) as unknown as StartupContext;
  } catch { return fail(); }
}

export function encodeStartupAck(context: StartupContext): Uint8Array {
  const body = new TextEncoder().encode(JSON.stringify({
    v: 1, type: "STARTUP_ACK", profile: "closed-startup/1", context_id: context.context_id,
    recipient: "M", root_id: context.root_id, launch_id: context.launch_id, epoch_u63: context.epoch_u63,
  }));
  if (body.byteLength > 1020) return fail();
  const result = new Uint8Array(body.byteLength + 4);
  new DataView(result.buffer).setUint32(0, body.byteLength, true); result.set(body, 4); return result;
}

export function bindStartupContext(context: StartupContext, observed: NativeRecipientFacts) {
  // observed must come from the native factory, not from this untrusted frame.
  if (!identity(observed.process_identity) || observed.process_identity.pid !== context.process_identity.pid ||
    observed.process_identity.creation_id !== context.process_identity.creation_id) return fail();
  let active = true;
  return Object.freeze({
    context,
    get active() { return active; },
    dispatchAllowed: false as const,
    revoke() { active = false; },
  });
}
