// Observation-only preload. Raw paths/argv/errors and connection output never log.
const childProcess = require("node:child_process");
const fs = require("node:fs");
const originalSpawn = childProcess.ChildProcess.prototype.spawn;
const MAX_CALLS = 8, MAX_ARGS = 16, MAX_RECORD = 384;
const ERROR_CLASSES = new Set(["EPERM", "EACCES", "ENOENT", "EINVAL", "EAGAIN"]);
let callCount = 0;

function executableClass(options) {
  try {
    const file = options.file;
    if (typeof file !== "string" || file.length > 128) return "REDACTED";
    switch (file.replace(/\\/g, "/").toLowerCase()) {
      case "c:/windows/system32/cmd.exe": return "WINDOWS_SYSTEM32_CMD";
      case "c:/windows/syswow64/cmd.exe": return "WINDOWS_SYSWOW64_CMD";
      case "cmd.exe": return "UNQUALIFIED_CMD";
      default: return "REDACTED";
    }
  } catch { return "REDACTED"; }
}
function errorClass(error) {
  try {
    const code = error?.code;
    return typeof code === "string" && code.length <= 12 && ERROR_CLASSES.has(code) ? code : "OTHER";
  } catch { return "OTHER"; }
}
function log(event, call, safeFields) {
  try {
    const pid = Number.isSafeInteger(process.pid) && process.pid > 0 && process.pid <= 2147483647 ? process.pid : 0;
    const record = "SPAWN_DIAGNOSTIC " + JSON.stringify({ event, pid, call, ...safeFields }) + "\n";
    if (record.length <= MAX_RECORD) fs.writeSync(2, record);
  } catch { /* Synchronous sink/serialization failures never replace spawn's outcome. */ }
}
childProcess.ChildProcess.prototype.spawn = function () {
  const options = arguments[0];
  let matches = false, argc = 0;
  try {
    const args = options.args;
    if (Array.isArray(args) && args.length <= MAX_ARGS) {
      argc = args.length;
      for (let index = 0; index < argc; index += 1) {
        const argument = args[index];
        if (typeof argument === "string" && argument.length <= 9 && /^"?net use"?$/i.test(argument)) { matches = true; break; }
      }
    }
  } catch { /* Unexpected option shapes remain the original implementation's responsibility. */ }
  if (!matches || callCount >= MAX_CALLS) return originalSpawn.apply(this, arguments);
  const call = ++callCount;
  log("spawn-attempt", call, { executableClass: executableClass(options), commandSignature: "NET_USE_TOKEN_PRESENT", argc });
  try { return originalSpawn.apply(this, arguments); }
  catch (error) {
    log("spawn-throw", call, { errorClass: errorClass(error) });
    throw error;
  }
};
