# FRONTEND-OCR-001 /04 Desktop IPC preflight implementation

2026-10-30 KST. READY_FOR_INDEPENDENT_REVIEW, not product acceptance.
Requested gpt-6.1-sol/high (security parser/byte-depth boundaries); actual unverified.
Root C:/Dev/qa-visual-automation. Original04 thread 01a070d8-d6fd-7773-bb3b-64813e89e1d8; PM 01a06f36-8c18-7e01-8783-34f726415b9b.

## Functional delta

Only two NEW product/test claims were written:
- frontend/lib/desktop-ipc-preflight.ts: pure inspectDesktopControlRequest(Uint8Array). Literal r3 registry of35 actions; fatal UTF-8, original encoded byte limits (mapping.set256KiB, others64KiB), pre-parse decoded duplicate-key scan at every object level and maximum container depth12, closed four-member root, v===1, nonempty scalar-valid Unicode request identity preserved exactly. Only four settled empty-control actions additionally require {}. Other known actions are outside-this-slice, without domain payload validation.
- frontend/tests/desktop-ipc-preflight.test.ts:129 node-environment cases, full outcomes/identity/pendingChecks asserted. Four controls, other31 actions, root/version/action/type errors, duplicates including escaped/BMP/supplementary equivalents and nested objects, string delimiters, malformed/trailing JSON, fatal UTF-8, root-depth12/13, exact64/256KiB bounds across all actions, multibyte byte-vs-JS-length and subarray confinement, input preservation, opaque-ID preservation and effect tripwires.

All outcomes have dispatchAllowed=false. Non-denied shapes explicitly retain request-id-codec, sender-origin-frame-generation and admission checks; outside-this-slice additionally retains domain-payload-schema. No public error code or response wire envelope was added. Denial does not echo invalid IDs. No production dependencies, callback, fetch/IPC/process/filesystem/storage/environment access in the module. No existing API/pending parser/UI/config/package/06 files modified.

Authority whole-read: ARCH-OCR-001-02-desktop-ipc-preflight-slice-20261030-01.md9426/SHA2430f6bff442434df0c638f9d8483058014cedeec9c668f42a44f6b2d9394e5b; r3 contract84523/2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3, normative table lines90-110 read. Claims absent before creation (raw fb0d79). PM activation supplied exact implementation/test ownership. No API/HTTP implementation task or Postman execution in this dispatch.

## Fixed source pins

| File | Bytes | SHA256 |
| --- | ---: | --- |
| frontend/lib/desktop-ipc-preflight.ts |5506|57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec|
| frontend/tests/desktop-ipc-preflight.test.ts final |10212|a9e42043e11e3aa74ecc8f5f23d3956d406752d4bf1eae07f5f2625967cc2b5a|
| test before fixture correction (preserved evidence copy) |10170|d5f502915d0fb52d5c10ff1878862dd241acbf351b315ea2c28acd0f4ca4a74b|

Pre-execution byte lengths/SHA256 and post-execution measurements are recorded in the sibling evidence directory.13 protected inputs match exactly across execution, including API/types/pending parser/UI/packages/config/setup/trace/architecture/liveAGENTS. Only test parameterization changed after the first failing run; module unchanged throughout. Initial AGENTS33615/fec37aba... changed by PM's policy notification to35926/01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4 before execution. Newly added policy was read and followed; this is an authorized PM delta, not an Owner04 edit or historical input rewrite.

## Actual execution / count / termination

All commands cwd C:/Dev/qa-visual-automation/frontend. QA_API_BASE_URL empty; inherited NODE_OPTIONS preserved privately and only approved trace-r1 require appended: --require=C:/Dev/qa-visual-automation/frontend/scripts/trace-vitest-net-use.cjs. Both environment variables restored in finally; inherited values never logged. No known owned running test/session before execution. All three commands ran sequentially and returned terminal exit codes with no session_id; no overlap or unconfirmed process left by these calls. No permission failure or retry bypass occurred.

| Order / command | UTC start → end | Result / raw |
| --- | --- | --- |
|1 npm.cmd test -- tests/desktop-ipc-preflight.test.ts|12:19:21.8980832Z →12:19:24.8897282Z|exit1;123PASS/6FAIL of129; raw038d03|
|2 npm.cmd run typecheck -- --incremental false|12:19:52.4350131Z →12:19:55.7063299Z|exit0 PASS first invocation; raw841f91|
|3 npm.cmd test -- tests/desktop-ipc-preflight.test.ts|12:20:04.0333232Z →12:20:05.8869451Z|exit0;129PASS/1file; raw55cf48;874ms Vitest5.0.1|

First failure was test fixture construction: it.each expanded each invalid-byte array as separate arguments, so invalid was a number and spreading it threw before invoking the module. Changed those six rows to named {invalid} records, preserving the initial test bytes and failure output. This real test correction justified the second and final invocation in the fixed-purpose cycle. No third test invocation or typecheck repeat. trace-r1 emitted only sanitized NET_USE_TOKEN_PRESENT spawn-attempt records; no claim that historical EPERM root cause/enforcer is resolved.

Evidence directory: .orchestration/reports/FRONTEND-OCR-001-04-desktop-ipc-preflight-20261030-01/ contains initial-baseline.json, input-before.txt (structured tool return with pre-run measurements), input-after.json, protected-comparison.json, test-before-fixture-correction.ts.txt, test-attempt-1.json, typecheck-attempt-1.json, test-attempt-2.json. Raw returned output is complete within4000-token display limits (no truncation reported); exit/session metadata retained. No deletion/ACL/install/Git/push/shared-master write.

## Pending / NOT_RUN

Independent08 review pending; PM must route to current reviewer owner. Helper tests establish only this partial pure boundary. Exact request-ID codec, per-action domain schemas, actual main/preload/renderer wire, sender app://bundle/webContents/frame/navigation/generation gates,32-request/global-memory ledger, lifecycle/status provenance, launch/shutdown, Electron/runtime/CSP/TLS/readiness, native/build/package/export/browser/server/DB/HTTP execution remain unimplemented or NOT_RUN here. No fabricated readiness or dispatch qualification. E7, Phase3, actual02, historic UNKNOWN/failure/consumed grants unchanged. Closed image/preview/child-page/poll/old tests and full build not rerun.
