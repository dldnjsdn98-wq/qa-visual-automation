# FRONTEND-OCR-001 /04 closed-startup M source and recorded results

2026-10-31 KST. READY_FOR_INDEPENDENT_REVIEW of04 source/recorded source tests; complete native/B startup qualification is NOT claimed.
Root C:/Dev/qa-visual-automation.04thread01a070d8-d6fd-7773-bb3b-64813e89e1d8;PM01a06f36-8c18-7e01-8783-34f726415b9b. Requestedgpt-6.1-sol/high,actualunverified;branch/commitnull. PM activation4809/b625293ce3dd6d01d49237b8dea215d1993e32d03776f1d759f0d60c45160645 read; base design a1664f39... plus lifetime delta f485bd78... and accepted review cecf3739... fixed. Current board read, PM sole writer preserved.

## Actual production source connection

All9 assigned destinations were absent at initial named inventory(raw0396c0). Only those9 new paths plus own evidence/report/handoff were authored; no03/PM policy or existing frontend edits.

desktop/package.json main points to dist/main/index.cjs. desktop/scripts/build.mjs contains actual TypeScript emit/main rename/native-copy wiring; main entry calls productionMain in an Electron browser process, checks the fixed policy/runtime/entry/no-override conditions, loads only dist/native/qa_b_startup_peer.node, validates its single openBStartupDelivery export, then invokes the same runClosedStartup body tested below. No CLI/env alternate transport, trust anchor or addon path.

runClosedStartup passes exact agreed --b-pipe/--b-handle locators to03's native factory, installs native-loss handling before frame consumption, compares static B image expectation to native server facts, parses actual prefixed bytes, compares native self process identity, emits the exact STARTUP_ACK, and retains the delivery after ACK. It waits for loss/revoke; native inactive transition precedes binding revoke, then closeAndDrain(10000). Only DRAINED requests app.exit; UNKNOWN retains strong native references and requests no exit/relaunch. The returned status says EXIT_REQUESTED, not actual owned process exit or overall B/A/M success. B alone observes actual M exit and owns child/self/root protection.

The codec enforces total context65536/body65532, uint32LE length, exact one frame, fatal UTF8/BOM rejection, duplicate decoded keys before whole-object parse, depth12, exact18key context/process2key closure, private closed-startup/1 M recipient, lowercase IDs/digests, lossless canonical u63 string and FILETIME bits, and NOT_STARTED/UNAVAILABLE states. ACK is exact8keys,total<=1024. Service/TLS/renderer-asset fields are prohibited. Authenticated B dynamic root/epoch/component facts are not pretended to be independently observed M hashes.

No window/scheme/preload/renderer/service/control dispatch is created in this diagnostic profile. The two preload files are explicit forbidden-entry guards, not a claimed renderer bridge implementation or an all-deny replacement for M startup. The positive M source test path really reads a valid frame, sends ACK, retains state, then drains on revoke; no fake verifier is inserted into production. Real B installed V/native peer bodies remain03's independently reviewable dependency.

## Dependency/build decisions and honest limits

No dependency installation. Local frontend TypeScript5.9.3 is observed; source build uses that existing development compiler to emit CommonJS plus a relative main helper, without introducing esbuild or arbitrary sandbox preload imports. The empty npm dependency closure has a normal v3 lock with no fabricated package hashes. That lock does NOT lock/qualify external runtime/native/toolchain artifacts. Compiler provider and version are explicit in package metadata; this is a repository development-build arrangement, not standalone source-distribution qualification.

Electron45.2.1 exact diagnostic target was observed from public npm metadata and communicated to03 for native header/ABI/verification-lock integration. Electron itself comes only from B's verified installed-current catalog, not npm/PATH. npm tarball integrity is saved as metadata evidence, never treated as an executable signature or native pin. Electron/esbuild are not locally installed; esbuild metadata was observed but it is unused. Native addon input is agreed desktop/native/build/Release/qa_b_startup_peer.node, copied to dist/native. Emitted main helper dist/main/control-request-boundary.js was explicitly communicated to03 for full catalog/keeper protection.

The build script rejects UNCONFIGURED policy before emitting and requires a prebuilt native addon; it has no download/native-build/provision fallback. PM's actual trust-policy.json remains unconfigured and unchanged by04. Real anchors/custodian, signed artifacts,03 verifier/crypto/CPython pins, native headers/ABI/build, compiler closure/protection and packaging qualification remain absent/unqualified. No production build/native load/actual launch was run. This is not a declaration that all build/dependency prerequisites now pass.

03 confirmed factory semantics: reject only before work or after positive partial drain; UNKNOWN yields inactive opaque delivery with retained references, or keeps the Promise pending if even safe delivery construction is uncertain. Reject must never turn unknown opening work into exit permission.04 depends on this native contract; native implementation/qualification is not proved by fake source tests.03 additionally reports mandatory TUF/crypto dependencies absent, its test NOT_RUN and native finalizer/root-last implementation gaps; overall producer/closed-startup completion must remain PARTIAL pending those findings.

## Fixed authored pins

| File | Bytes | SHA256 |
| --- | ---: | --- |
| desktop/package.json |593|b19ab98b7277f01c1ac515580515e8172782d31eef2baa21be0e776101b088c4|
| desktop/package-lock.json |213|ec828c66f4308024f187281a714f58bfa6a884b3f1a890842fdf767fa1924a01|
| desktop/tsconfig.json |354|98a1d80896ba3d45bc40fccdcd12fdebe095a4ac89fc76651559116fb2e3c108|
| desktop/scripts/build.mjs |2468|575a2e22ec73cc5aba6b74c1d1ee7b0aaa281d379d54be6edfef3f4be388327b|
| desktop/main/index.ts |8041|0ac964b4a75330740b628260afa48ce6c5430b91eba44a06a000b693dfef4fa2|
| desktop/main/control-request-boundary.ts |6567|57de90da2dcddaa96f0004ecd11265d0dd0c58cfe5df2ab97197962c52fd918a|
| desktop/preload/index.ts |227|68823b9696d1f8d7e13ee8acab4d1286627c8937cb4e92fc3308198c65178eaf|
| desktop/preload/control-request-bridge.ts |222|370b9f526d98da643f98ec737fe227b11449fcff575ec9b116208378736882b61|
| frontend/tests/desktop-sender-binding.test.ts |13501|104e724f99d381e97aa5fdf5ab3ebb4b216e00da4413f065287ef0689e3a2ce3|

15 protected inputs and9 authored file pins match afterward. Test construction was finalized before its first run; its exact pre-execution pin is separately captured(raw5a7962), replacing the earlier draft measurement in input-before.json. No source/test changes after the recorded PASS/typecheck.

## Actual commands and results

Frontend cwd C:/Dev/qa-visual-automation/frontend; fixed purpose connected closed-startup M source ordering with native API doubles only. Existing installed Vitest/TypeScript available. One necessary invocation per command, maximum2 only for actual correction; first sufficientPASS stopped both at1. Calls sequential, final exit0/no session_id, no known owned running execution remained. No permission failure or workaround.

| Command | UTC2026-10-31 start → end | Result |
| --- | --- | --- |
|npm.cmd test -- tests/desktop-sender-binding.test.ts|02:07:49.8582396Z →02:07:52.3700555Z|53PASS/1file,exit0,raw980675;Vitest5.0.1/1.12s|
|npm.cmd run typecheck -- --incremental false|02:08:02.1608058Z →02:08:05.3184627Z|PASS,exit0,raw8fce00|

Tests import actual production-used entry/codec/installer guards; valid ACK retention, delayed drain, peer/self/path/profile rejection, direct-M factory rejection, late read/ACK suppression, UNKNOWN no exit/relaunch, local handshake/cleanup expiry, immutable revoked binding, prefix/size/view bounds, closed keys/prohibited material, exact u63/handle, duplicate escaped fields, malformedUTF8/BOM/depth/trailing input and production override/preload denial. Fake native callbacks/IO do not prove actual Win32 peer/lease/IO cancellation or B root-last/self protection; those are03/native evidence. ProductionMain's Electron loader, build script and unused preload entry were not executed. Frontend typecheck covers imported TS source, not an emitted/installed native package.

QA_API_BASE_URL empty; inherited NODE_OPTIONS preserved privately with only existing approved trace-r1 require appended; both restored in finally. Sanitized spawn trace only, no historical EPERM resolution claim. Actual danger-full-access/never vs repo workspace-write/never, sandbox_permissions omitted; policy/permission settings unchanged.

Sibling evidence: input-before.json,test-before-execution.json,input-after.json,comparison.json,test-attempt-1.json,typecheck-attempt-1.json,dependency-evidence.json,addon-coordination.json. Complete raw UTC/command/output/exit/no-session metadata retained without truncation. Base/lifetime/review files whole-read; the small initially truncated base section was read separately for exact wire fields, not silently inferred.

## Next / NOT_RUN

PM joins03's actual source/known gaps with this04 submission, then08 independent source/result review; no self-acceptance. Native peer/factory rejection-drain semantics, real V/test crypto/artifact pins, B finalizer/root-last, configured trust, real compile/ABI/load/launch and signed installation remain unresolved or NOT_RUN. No fixture/env trust override or skip-as-PASS. E7/D1/Phase3BLOCKED/actual02NOT_AUTHORIZED/history/consumed rights unchanged. Old suites, DB/HTTP/native/browser/build/provision/install/ACL/delete/commit/push0; no cross-owner writes.04 stops additional runs/edits pending findings.
