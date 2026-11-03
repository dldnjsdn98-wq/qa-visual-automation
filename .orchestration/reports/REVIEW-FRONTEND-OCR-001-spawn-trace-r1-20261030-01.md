# FRONTEND spawn trace r1: F1/F2 independent delta review

2026-10-30 / root C:/Dev/qa-visual-automation / existing Reviewer08.
**F1 CLOSED; F2 CLOSED. ACCEPTED_SPAWN_TRACE_R1_SOURCE_AND_RECORDED_VM11_ONLY; required corrections0.**
Actual npm diagnostic remains **NOT_ACTIVATED/NOT_RUN** pending separate PM activation; product behavior and enforcement cause are not established.

Requested gpt-6.1-sol/high; actual unverified; branch/commit null/null. Live AGENTS pin31192/15ddc765… unchanged. Current root matched. Owner handoff/report, changed preload/mock and linked evidence were read; this review reuses the prior criteria and examines only the correction delta. No source/mock/npm/Vite/child spawn execution by reviewer.

## Targeted closure

**F1 [prior P1] closed — bounded projection replaces raw serialization.** The log contains only fixed event, safe bounded numeric pid/call/argc, an executable class from exact known strings or REDACTED, constant NET_USE_TOKEN_PRESENT and error class from EPERM/EACCES/ENOENT/EINVAL/EAGAIN or OTHER. No raw file/argv/error object, message/path/spawnargs, envPairs or child connection streams is serialized. File classification checks primitive string/length<=128 before normalization; code classification checks primitive known string/length<=12. Unexpected file/error objects are not coerced or toJSON-ed; metadata getter exceptions are contained. Command signature explicitly says TOKEN_PRESENT, not that the whole command or arguments are safe/identical to a net-use query.

The scan is limited to an ordinary Node-normalized argv array of at most16 entries. An oversized vector is passed to the original call without observation. At most8 matching calls produce16 record attempts per participating Node process; each record<=384 characters. All constructed field values are ASCII/fixed classes or bounded numbers, so that is also<=384 UTF-8 bytes, at most6144 generated diagnostic bytes per process. Dropped observations never suppress original calls. The new budget case invokes20 original fake calls while logging16 records, directly asserting that distinction.

**F2 [prior P2] closed — caught synchronous descriptor write.** The source now calls node:fs.writeSync(2, record) inside try/catch and does not access process.stderr or create an asynchronous writable-stream error path. No child error listener, emit patch or process-wide error swallowing is installed. A failing sink can lose a log but cannot replace the original return or thrown object; no retry is added. This is an outcome-preservation claim for the reviewed synchronous path, not zero timing overhead or a native wall-latency guarantee.

**Original behavior retained.** The same saved originalSpawn.apply(this, arguments) receives the identical this/options/full arguments/extra arguments. Successful return and synchronous thrown object identity are preserved. Nonmatches and exhausted observation budgets still call the original once. Default asynchronous child error behavior remains untouched. New secret-adjacent argv, secret file/error, poisoned toJSON/toString, throwing getters, sink failure and oversized vector cases address the requested correction rather than substitute a fake product result.

No required source delta remains for F1/F2. This does not qualify arbitrary hostile in-process instrumentation or a real spawned Windows process; the mock's normalized value/port boundary remains explicit.

## Recorded new11 and pins

The sole new VM mock command was node scripts/trace-vitest-net-use.mock.cjs, cwd C:/Dev/qa-visual-automation/frontend, wrapped with UTC/exit markers. Raw chunk9098c9 exit0/no session, wall0.6211416s, UTC2026-10-30T09:29:45.6266187Z to09:29:46.0454131Z. Receipt start/end raw strings match tool output, which has exactly11 PASS lines and MOCK_CHECKS_PASSED=11. Receipt records one attempt/first PASS stopped. Approximately0.419s timestamp interval and outer tool wall0.621s are different measurements. No reviewer rerun.

The11 named cases cover receiver/return/projection; same thrown error/known code; synchronous fd failure; unrelated pass-through; adjacent synthetic secrets; unexpected objects/no coercion; throwing metadata getters; call/record budgets; oversized argv; no env/child/process-stream access; default async child error/no listener. VM substitutes both child_process and the fs sink: no real child/shell/Vite/net-use/connection query is exercised. The6 old PASS remain separate historical evidence, not current r1 results.

All15 before/after/current input rows match sizes/full SHA256. Old source.before1135/620bd438… and mock.before4146/82117d42… exactly match the previous reviewed originals, and the old6 raw mock-tool-result retains73fd88f2…. Current source2463 and mock7318 match the delegated hashes. Source/config/tests/package/lock/installed dependency changes were not introduced into the existing13 pins. Full examined ancestry is nonreparse and text strict UTF-8.

Paths relative to C:/Dev/qa-visual-automation/:

| Submission/evidence | Bytes | SHA256 |
| --- | ---: | --- |
| frontend/scripts/trace-vitest-net-use.cjs | 2463 | `01c84964e9d5269e4d61e692b3b692a8e37f0ea98384fb294e86e287b11e79ec` |
| frontend/scripts/trace-vitest-net-use.mock.cjs | 7318 | `653d14cfd764a401cbc84f17f9ebb646390f3b2835bdf4b382a85ec74fdab4ad` |
| .orchestration/handoffs/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01.md | 1484 | `61964c42dbba1dd11ae3e23a1b47fc09b90cb98b0da76ba58d4357c27dc98f40` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01.md | 3570 | `e9860a5da460e77a6db91a8c711ed609081660d7f0029669bb39281ed298fb51` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/inputs-before.json | 3012 | `e9fdb607c3adf7e4ca8233a8d2fd350fcd21d0109ea56f321a7d7a10c3f24c16` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/inputs-after.json | 3050 | `3865891ce04ab274dae947b566c7375b489ddbb0ddb31235ab7498a0ed3d8a66` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/receipt.json | 923 | `2cd1ccdac8867b29d3d95ee072815add3268a71a0d35fc0ac638ed250d12da4c` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/mock-tool-result.json | 1048 | `2a49eaccac493f879eeb57640d8b78f56754e6b146b3f59a22e162261ebc0eaf` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/source.before.cjs | 1135 | `620bd438c977a63e3cfee003f23b77c5068d23e92061059ebcbda9023b54b08b` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-r1-20261030-01/mock.before.cjs | 4146 | `82117d42728e861db74290f9793ec1e0f51186a9fc5b50f3fa9fd605d9de5140` |

## Exact future observation boundary and output interpretation

For a separate PM activation, the reviewed purpose remains **one** existing npm.cmd test -- tests/image-recovery.test.tsx invocation, cwdfrontend, QA_API_BASE_URL empty as before. Preserve inherited NODE_OPTIONS and append only the reviewed require path for this command/descendants; do not print or dump its previous value. Freeze these two r1 scripts plus the existing13 input/runtime pins. No config/pool/shell/runtime/loader substitution, Vite patch, permissions/ACL/install/lock refresh or standalone net use probe.

NODE_OPTIONS can load this hook into npm/config/Vitest and further inheriting Node descendants; it is not one test/function scope. Safe pid/call metadata can correlate records within a participating process. UNQUALIFIED_CMD/REDACTED classify supplied strings only, not binary identity or enforcing-layer proof. A missing record may mean noninheritance, nonmatch, argv>16, budget exhaustion, sink failure or partial write/capture; it is not proof of no spawn. Failed/truncated/partial records are incomplete observations, never a reason to repeat an unchanged blocked attempt. An observed known error class still does not identify the security/enforcement origin.

**Capture limit:**6144 bytes is a per-Node-process diagnostic-generation bound, not a global combined-descendant/stdout/stderr/disk cap. Descendant count and normal test output are not bounded by the preload. A practical supported caller response budget such as exec_command max_output_tokens4000 can bound the returned display, with truncation explicitly recorded and treated as PARTIAL; it is not a hard process-output capture/redirect bound. This review does not claim a global cap exists. No new unbounded file redirect or output stream tap is authorized here. If a later exact execution requires a hard aggregate storage/capture limit, PM must bind a concrete collector/owner policy rather than reinterpret this per-process cap as one.

Record exact command/nonsecret env delta/call or actual returned session lineage/UTC/exit/pre-post pins and capture completeness. Poll the actual session if running rather than launch another command; stop after terminal outcome or actual tool refusal. Keep diagnostic logs to the sanitized metadata and preserve original test/error handling. No connection-listing collection, env/credential disclosure, child-stream read, alternative runtime, elevated route or actual denial bypass is included.

The changed observation source is sufficient for a precise permitted diagnostic proposal. Source acceptance does not activate the command, infer EPERM resolved, establish a root cause or turn behavior NOT_RUN into PASS.

## Scope and next owner

Own new report/handoff only; no04 source/shared4/master/history edits. No mock/npm/Vite/child spawn/product/native/DB/browser/host/install/ACL/security/delete/push/alternate-runtime execution. Saved evidence and pure result were checked as records. Read-only helper date formatting and a path-array construction were corrected before successful metadata readback; neither correction executed a mock/test or altered inputs.

Historical6PASS, mkdir/apply_patch AccessDenied and prior EPERM/consumed attempts are preserved. Existing completed OCR/product reviews were not reopened. Next PM01a06f36-8c18-7e01-8783-34f726415b9b sole shared writer records F1/F2 closure and11-result limited acceptance, then separately decides the exact one diagnostic invocation. Current diagnostic NOT_ACTIVATED, product behavior NOT_RUN and cause/enforcer UNKNOWN remain.

