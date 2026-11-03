// Observation-only preload. Do not change the shell/options, consume output,
// add error listeners, swallow original failures, or substitute a return value.
const childProcess = require("node:child_process");
const originalSpawn = childProcess.ChildProcess.prototype.spawn;

function log(buildRecord) {
  try { process.stderr.write(`SPAWN_DIAGNOSTIC ${JSON.stringify(buildRecord())}\n`); }
  catch { /* Logging must never change the original operation's outcome. */ }
}

childProcess.ChildProcess.prototype.spawn = function () {
  const options = arguments[0];
  let matches = false;
  try {
    matches = Array.isArray(options.args) && options.args.some(argument =>
      typeof argument === "string" && /^"?net use"?$/i.test(argument));
  } catch { /* Leave unexpected option shapes to the original implementation. */ }
  if (!matches) return originalSpawn.apply(this, arguments);
  log(() => ({ event: "spawn-attempt", file: options.file, args: options.args }));
  try { return originalSpawn.apply(this, arguments); }
  catch (error) {
    log(() => ({ event: "spawn-throw", code: error?.code ?? null }));
    throw error;
  }
};
