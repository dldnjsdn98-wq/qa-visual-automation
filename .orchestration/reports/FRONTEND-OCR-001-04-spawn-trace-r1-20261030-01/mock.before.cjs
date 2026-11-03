// Plain Node + VM mocks only: no Vite import, subprocess, shell or connection query.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { EventEmitter } = require("node:events");
const source = fs.readFileSync(require.resolve("./trace-vitest-net-use.cjs"), "utf8");

function harness(implementation, writer) {
  const calls = [], logs = [];
  class MockChild extends EventEmitter {
    spawn() { calls.push({ receiver: this, args: [...arguments] }); return implementation.apply(this, arguments); }
  }
  const originalEmit = MockChild.prototype.emit;
  vm.runInNewContext(source, {
    require(name) { assert.equal(name, "node:child_process"); return { ChildProcess: MockChild }; },
    process: { stderr: { write(text) { logs.push(text); if (writer) return writer(text); } } },
  }, { filename: "trace-vitest-net-use.cjs" });
  assert.equal(MockChild.prototype.emit, originalEmit);
  return { child: new MockChild(), calls, logs };
}
const options = () => ({ file: "C:/Windows/System32/cmd.exe", args: ["cmd.exe", "/d", "/s", "/c", '"net use"'], windowsHide: true });
let passed = 0;
function check(name, action) { action(); passed += 1; console.log(`PASS ${name}`); }

check("same receiver, option identity, extra args and exact return value", () => {
  const result = {}, extra = {}, input = options();
  const h = harness(function () { return result; });
  assert.equal(h.child.spawn(input, extra), result);
  assert.equal(h.calls.length, 1); assert.equal(h.calls[0].receiver, h.child);
  assert.equal(h.calls[0].args[0], input); assert.equal(h.calls[0].args[1], extra);
  assert.deepEqual(input, options()); assert.equal(h.logs.length, 1);
  assert.deepEqual(JSON.parse(h.logs[0].slice("SPAWN_DIAGNOSTIC ".length)), { event: "spawn-attempt", file: input.file, args: input.args });
});
check("identical synchronous error rethrown with code only", () => {
  const failure = Object.assign(new Error("original"), { code: "EPERM" });
  const h = harness(() => { throw failure; });
  assert.throws(() => h.child.spawn(options()), error => error === failure);
  assert.equal(h.calls.length, 1); assert.equal(h.logs.length, 2);
  assert.deepEqual(JSON.parse(h.logs[1].slice("SPAWN_DIAGNOSTIC ".length)), { event: "spawn-throw", code: "EPERM" });
});
check("logging failure cannot prevent spawn or replace its return/error", () => {
  const result = {}, failure = Object.assign(new Error("original"), { code: "EPERM" });
  const success = harness(() => result, () => { throw new Error("logger unavailable"); });
  assert.equal(success.child.spawn(options()), result); assert.equal(success.calls.length, 1);
  const failed = harness(() => { throw failure; }, () => { throw new Error("logger unavailable"); });
  assert.throws(() => failed.child.spawn(options()), error => error === failure);
  assert.equal(failed.calls.length, 1);
});
check("unrelated command passes through without logs", () => {
  const h = harness(() => 7);
  assert.equal(h.child.spawn({ file: "node.exe", args: ["node.exe", "other.js"] }), 7);
  assert.equal(h.logs.length, 0); assert.equal(h.calls.length, 1);
});
check("no environment or connection stream inspected or logged", () => {
  const input = options();
  Object.defineProperty(input, "envPairs", { get() { throw new Error("environment accessed"); } });
  const h = harness(() => 0);
  Object.defineProperty(h.child, "stdout", { get() { throw new Error("connection output accessed"); } });
  Object.defineProperty(h.child, "stderr", { get() { throw new Error("connection output accessed"); } });
  assert.equal(h.child.spawn(input), 0);
  assert.equal(h.logs.length, 1); assert.equal(h.child.listenerCount("error"), 0);
});
check("asynchronous error event retains default throw and adds no listener", () => {
  const h = harness(() => undefined);
  h.child.spawn(options());
  assert.equal(h.child.listenerCount("error"), 0);
  const failure = new Error("synthetic asynchronous error");
  assert.throws(() => h.child.emit("error", failure), error => error === failure);
  assert.equal(h.logs.length, 1);
});
console.log(`MOCK_CHECKS_PASSED=${passed}`);
