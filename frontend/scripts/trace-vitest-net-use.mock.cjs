// Plain Node + VM mocks only; no Vite import or actual child/shell invocation.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { EventEmitter } = require("node:events");
const source = fs.readFileSync(require.resolve("./trace-vitest-net-use.cjs"), "utf8");

function harness(implementation, sink) {
  const calls = [], logs = [];
  class MockChild extends EventEmitter {
    spawn() { calls.push({ receiver: this, args: [...arguments] }); return implementation.apply(this, arguments); }
  }
  const originalEmit = MockChild.prototype.emit;
  const processMock = { pid: 1234 };
  Object.defineProperty(processMock, "stderr", { get() { throw new Error("Async stream must not be accessed"); } });
  vm.runInNewContext(source, {
    require(name) {
      if (name === "node:child_process") return { ChildProcess: MockChild };
      assert.equal(name, "node:fs");
      return { writeSync(fd, text) {
        assert.equal(fd, 2); assert.equal(typeof text, "string");
        assert.ok(Buffer.byteLength(text, "utf8") <= 384);
        logs.push(text); return sink ? sink(fd, text) : text.length;
      } };
    },
    process: processMock,
  }, { filename: "trace-vitest-net-use.cjs" });
  assert.equal(MockChild.prototype.emit, originalEmit);
  return { child: new MockChild(), calls, logs };
}
const options = () => ({ file: "C:/Windows/System32/cmd.exe", args: ["cmd.exe", "/d", "/s", "/c", '"net use"'], windowsHide: true });
const records = h => h.logs.map(text => JSON.parse(text.slice("SPAWN_DIAGNOSTIC ".length)));
let passed = 0;
function check(name, action) { action(); passed += 1; console.log("PASS " + name); }

check("identical receiver, options, extra args and return; bounded safe projection", () => {
  const result = {}, extra = {}, input = options();
  const h = harness(() => result);
  assert.equal(h.child.spawn(input, extra), result);
  assert.equal(h.calls.length, 1); assert.equal(h.calls[0].receiver, h.child);
  assert.equal(h.calls[0].args[0], input); assert.equal(h.calls[0].args[1], extra);
  assert.deepEqual(input, options());
  assert.deepEqual(records(h), [{ event: "spawn-attempt", pid: 1234, call: 1,
    executableClass: "WINDOWS_SYSTEM32_CMD", commandSignature: "NET_USE_TOKEN_PRESENT", argc: 5 }]);
});
check("identical synchronous error object rethrown; only allowlisted error class", () => {
  const failure = Object.assign(new Error("original"), { code: "EPERM" });
  const h = harness(() => { throw failure; });
  assert.throws(() => h.child.spawn(options()), error => error === failure);
  assert.equal(h.calls.length, 1);
  assert.deepEqual(records(h)[1], { event: "spawn-throw", pid: 1234, call: 1, errorClass: "EPERM" });
});
check("synchronous fd sink failure cannot prevent spawn or replace return/error", () => {
  const result = {}, failure = Object.assign(new Error("original"), { code: "EPERM" });
  const sink = () => { throw new Error("Synthetic fd failure"); };
  const good = harness(() => result, sink);
  assert.equal(good.child.spawn(options()), result); assert.equal(good.calls.length, 1);
  const bad = harness(() => { throw failure; }, sink);
  assert.throws(() => bad.child.spawn(options()), error => error === failure);
  assert.equal(bad.calls.length, 1);
});
check("unrelated commands pass through without logging", () => {
  const h = harness(() => 7);
  assert.equal(h.child.spawn({ file: "node.exe", args: ["node.exe", "other.js"] }), 7);
  assert.equal(h.logs.length, 0); assert.equal(h.calls.length, 1);
});
check("adjacent synthetic credentials and secret file/error values never log", () => {
  const secret = "SYNTHETIC_TRACE_SECRET_123";
  const failure = Object.assign(new Error(secret), { code: secret, path: secret, spawnargs: [secret] });
  const input = options(); input.file = "C:/" + secret + "/cmd.exe"; input.args.splice(1, 0, "--token=" + secret);
  const before = structuredClone(input);
  const h = harness(() => { throw failure; });
  assert.throws(() => h.child.spawn(input), error => error === failure);
  assert.deepEqual(input, before);
  assert.equal(h.logs.length, 2); assert.ok(!h.logs.join("").includes(secret));
  assert.equal(records(h)[0].executableClass, "REDACTED");
  assert.equal(records(h)[0].argc, 6); assert.equal(records(h)[1].errorClass, "OTHER");
});
check("unexpected file/error objects never serialize or coerce", () => {
  let inspected = 0;
  const poison = { toJSON() { inspected += 1; return "SYNTHETIC_SECRET"; }, toString() { inspected += 1; return "SYNTHETIC_SECRET"; } };
  const input = options(); input.file = poison; input.args.unshift(poison);
  const failure = { code: poison, message: poison };
  const h = harness(() => { throw failure; });
  assert.throws(() => h.child.spawn(input), error => error === failure);
  assert.equal(inspected, 0); assert.ok(!h.logs.join("").includes("SYNTHETIC_SECRET"));
  assert.equal(records(h)[0].executableClass, "REDACTED"); assert.equal(records(h)[1].errorClass, "OTHER");
});
check("throwing metadata getters do not replace the original result/error", () => {
  const result = {}, failure = {};
  const input = options();
  Object.defineProperty(input, "file", { get() { throw new Error("file getter"); } });
  Object.defineProperty(failure, "code", { get() { throw new Error("code getter"); } });
  const good = harness(() => result); assert.equal(good.child.spawn(input), result);
  const bad = harness(() => { throw failure; });
  assert.throws(() => bad.child.spawn(input), error => error === failure);
  assert.equal(records(bad)[1].errorClass, "OTHER");
});
check("record/call budget bounds output without limiting original calls", () => {
  const failure = Object.assign(new Error("original"), { code: "EACCES" });
  const h = harness(() => { throw failure; });
  for (let index = 0; index < 20; index += 1) assert.throws(() => h.child.spawn(options()), error => error === failure);
  assert.equal(h.calls.length, 20); assert.equal(h.logs.length, 16);
  assert.equal(records(h)[14].call, 8); assert.equal(records(h)[15].call, 8);
});
check("oversized argument vectors pass unchanged with no observation", () => {
  const input = options(); input.args.push(...Array(20).fill("SYNTHETIC_SECRET"));
  const h = harness(() => 3);
  assert.equal(h.child.spawn(input), 3); assert.equal(h.calls[0].args[0], input); assert.equal(h.logs.length, 0);
});
check("no environment, child stream or asynchronous process stream access", () => {
  const input = options();
  Object.defineProperty(input, "envPairs", { get() { throw new Error("environment accessed"); } });
  const h = harness(() => 0);
  for (const key of ["stdout", "stderr"]) Object.defineProperty(h.child, key, { get() { throw new Error("connection output accessed"); } });
  assert.equal(h.child.spawn(input), 0); assert.equal(h.logs.length, 1);
  assert.equal(h.child.listenerCount("error"), 0);
});
check("default asynchronous child error behavior unchanged; no listener or emit patch", () => {
  const h = harness(() => undefined); h.child.spawn(options());
  const failure = new Error("synthetic async error");
  assert.equal(h.child.listenerCount("error"), 0);
  assert.throws(() => h.child.emit("error", failure), error => error === failure);
  assert.equal(h.logs.length, 1);
});
console.log("MOCK_CHECKS_PASSED=" + passed);
