# Desktop IPC preflight — independent source and recorded-result review

2026-10-30 / Reviewer08 / **ACCEPTED_PARTIAL_PURE_PREFLIGHT_AND_RECORDED_RESULTS / required corrections0**.
상/requested gpt-6.1-sol/high; actual unverified; branch/commit null/null.
Root C:/Dev/qa-visual-automation; original08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Accepted scope

Accept only NEW frontend/lib/desktop-ipc-preflight.ts5506/57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec and final frontend/tests/desktop-ipc-preflight.test.ts10212/a9e42043e11e3aa74ecc8f5f23d3956d406752d4bf1eae07f5f2625967cc2b5a, the final129 node-environment cases PASS and separate nonincremental typecheck PASS. Initial123PASS/6FAIL remains preserved and understood as fixture-construction failure, not module PASS for those six at that time.

Owner handoff/report, complete source/test,02 mapping handoff9426/2430f6bff442434df0c638f9d8483058014cedeec9c668f42a44f6b2d9394e5b and relevant r3 normative sections63–65/90–110 were read. Evidence files and preserved original test were read/compared. No new required defect found.

This is a partial preflight inspection seam. Every outcome is non-dispatchable. No actual Electron input codec, sender identity, runtime authority or product acceptance is established.

## Security boundary assessment

- **Closed registry and root.** Literal finite35 action identifiers match the r3 normative table, rather than explanatory family labels. Set membership avoids inherited names such as constructor/toString. Root must be a non-null non-array object with exactly four own members v/request_id/action/payload. Version is numeric1 by strict comparison. Unknown action/version/root keys are denied without a public response or invalid echoed ID.
- **Raw byte envelope bound.** Uint8Array byteLength is bounded at256KiB before decoding, with fatal UTF-8 and BOM preserved for syntax rejection. After recognizing action, mapping.set alone retains256KiB while every other action is limited to64KiB. Size is original encoded bytes including whitespace, not stringify size or JavaScript string length; subarray confinement is preserved.
- **Duplicate/depth scan before whole-object parse.** Raw JSON is scanned before JSON.parse discards duplicate members. Each object's own decoded key Set detects raw/escaped-equivalent duplicates, including BMP/supplementary keys; separate nested object scopes remain independent. JSON.parse of string tokens validates escapes/control syntax; escape skipping keeps string delimiters from becoming containers. Containers count root as1 and reject depth13 before recursing further; trailing or malformed tokens fail closed. Bounded primitive tokenization and punctuation/end checks prevent partial-token/trailing acceptance.
- **Four empty controls only.** app.status/update.status/navigation.initial/lifecycle.requestExit require a closed empty object. Other31 recognized actions return outside-this-slice even with a domain-invalid payload, explicitly retaining domain-payload-schema pending. This does not manufacture admission or a domain validator.
- **Opaque ID preservation.** Nonempty string plus valid surrogate pairing is only structural Unicode validation. No trim/casefold/normalization/regeneration, invented UUID rule or arbitrary ID length limit was added. Whitespace/NUL/non-UUID opaque strings can remain pending the actual codec. All non-denied results preserve the exact decoded string and include request-id-codec, sender-origin-frame-generation and admission checks. Structural recognition is never accepted dispatch.
- **No effects/capability output.** Source has no imports/effectful dependency, fetch/IPC/storage/process/filesystem/environment access or logging. It returns dispatchAllowed=false in every discriminant, denied outcomes do not echo untrusted identity, and no public wire/error schema is added. It does not expose payload as a capability or call any callback.

These conclusions apply to the declared pure Uint8Array interface. They do not select raw UTF-8 as the production Electron structured-clone transport or qualify a real main/preload/renderer bridge. Max container depth/input size is a per-call parser bound, not32 pending-request/global memory/copy enforcement.

## Test effectiveness and fixture correction

129 cases contain concrete complete-outcome assertions, not only no-throw:
four control shapes/all31 outside-slice actions; null/array/nonempty closed payloads; strict own root/version/action types; invalid/opaque ID handling; root/nested/raw/escaped/supplementary duplicates; escaped string delimiters; malformed/trailing JSON; six fatal invalid UTF-8 byte sequences inside an otherwise valid envelope; BOM vs explicitly encoded U+FFFD; array/object depth12/13 and deep500; exact64KiB/64KiB+1 across all35 actions and mapping256KiB/256KiB+1; multibyte byte count and view/input preservation. Effect tripwires cover shape/outside/denied outcomes and are restored in finally before expectations.

The test starts with node environment, and no effect is qualified as actual IPC. These tests meaningfully constrain this boundary without claiming arbitrary fuzz coverage or Electron runtime safety.

Preserved first test10170/SHA256d5f502915d0fb52d5c10ff1878862dd241acbf351b315ea2c28acd0f4ca4a74b differs from final by exactly one parameterization line: byte arrays are mapped to named {invalid} records and destructured, instead of it.each spreading each row's elements into positional arguments. The same six byte sequences, constructed Uint8Array and denied expectation remain. Initial output shows invalid is not iterable on spreading invalid, before the helper call. This is a real fixture fix; no expected denial or production validation was weakened. Module SHA remained identical before/after. The correction justified the second final invocation under the fixed-purpose cycle; it did not erase/reset the failed first attempt.

## Original three command records

Original04 thread01a070d8-d6fd-7773-bb3b-64813e89e1d8, turn01a18cbd-8736-76b2-ae25-9de1f47a44ae. Each saved raw output exactly matches its direct read_thread command output, truncated=false, returned terminal exit and no session. Checks are separate and sequential:

| Operation | UTC start → end | Chunk / original item | Result |
| --- | --- | --- | --- |
| npm.cmd test -- tests/desktop-ipc-preflight.test.ts attempt1 | 2026-10-30T12:19:21.8980832Z →12:19:24.8897282Z | 038d03 / exec-952781b9-6ed3-4a03-859f-dd5c9214c2f0 | exit1;123PASS/6fixtureFAIL;129 total |
| npm.cmd run typecheck -- --incremental false | 2026-10-30T12:19:52.4350131Z →12:19:55.7063299Z | 841f91 / exec-5d12f917-8e24-48e3-9b1f-a16cd3515e47 | exit0;separate firstPASS |
| npm.cmd test -- tests/desktop-ipc-preflight.test.ts attempt2 | 2026-10-30T12:20:04.0333232Z →12:20:05.8869451Z | 55cf48 / exec-396d823a-def9-488e-99aa-44a4b1e0c7c0 | exit0;129PASS/1file;Vitest5.0.1/874ms |

All cwd C:/Dev/qa-visual-automation/frontend. Original wrappers privately preserve NODE_OPTIONS, append only approved trace-r1 require and set QA_API_BASE_URL empty; both restored in finally. No inherited values printed. Tool walls3.111129s/3.4202626s/2.0014869s are distinct from UTC intervals and runner durations. Test cycle2of2 consumed/stopped; typecheck not repeated; reviewer rerun0.
Sanitized spawn-attempt class/constant token records do not identify the executed binary/net-use outcome/enforcer or prove a permanent historical EPERM resolution.

## Pins and preservation

13 protected inputs match pre/post/current; module matches pre/post/current; final test matches post/current and intentionally differs from preserved pre-fixture input. Thus14of15 total before/after are identical and the one changed test is exactly accounted for. No all15-before/after-identical claim. AGENTS initial33615/fec37aba... was changed by PM policy notice to35926/01209977... before execution; protected execution binding uses the latter. Initial baseline remains preserved.

All eight evidence files and checked ancestors are nonreparse. Evidence root:
C:/Dev/qa-visual-automation/.orchestration/reports/FRONTEND-OCR-001-04-desktop-ipc-preflight-20261030-01

| Evidence | Bytes | SHA256 |
| --- | ---: | --- |
| initial-baseline.json | 2364 | 81e430e8f1ad760006964eaa10b5d9d97f2cb28dc611ba925b42c60b7e814761 |
| input-before.txt | 5219 | 1e1d74e536824b7ce72952640cd9731c1d29af518a1af42fb7c3fe7f0fa67bac |
| input-after.json | 2874 | 4e35b3e3dc4f59be4330a7b5fe180a294379f8c83afc2aef063572582735a677 |
| protected-comparison.json | 1020 | 9d12cd56ddfeb332c72b0e0e9f565304d0f31fe0992c77de0066fbae170bc30c |
| test-before-fixture-correction.ts.txt | 10170 | d5f502915d0fb52d5c10ff1878862dd241acbf351b315ea2c28acd0f4ca4a74b |
| test-attempt-1.json | 2910 | 34da766cca8ed225e54104170aa11df24492573b75ce33a2318123384b3123d7 |
| typecheck-attempt-1.json | 440 | 462ea9c508fddf275724ebd87579c6ec19fe665f0c82cf02de87e74ad0c4d5dd |
| test-attempt-2.json | 852 | 90830dcda4ddc5124baad32796b29d13b3cc428d3e5d629a5611f2c852e4bd32 |

Module/test/architecture/current execution inputs are captured in input-before.txt and input-after.json; protected-comparison.json records13 identical protected rows. Reviewer independently confirmed the current file sizes/hashes and accounted for fixture-only difference.

## Limits and next PM action

Request-ID exact codec, per-action domain runtime schemas, main/preload/renderer wiring, app asset origin/webContents/frame/navigation generation, sender ownership/admission,32-request/global-byte/copy ledger, authenticated private IPC, status/lifecycle provenance, launch/shutdown, fixed Electron/runtime/CSP/TLS/readiness, build/export/package/native/OS/browser/server/DB/HTTP execution remain unimplemented or NOT_RUN in this scope. No helper result can substitute for those gates. No replay identity or product admission grant follows.

Own NEW reviewer report/handoff only. Reviewer source/test/package/config/shared4/master/06/ACL/install/delete/push changes0; new tests/typecheck/browser/runtime/native/DB execution0. Read-only fixture diff exit1 means differences found, not a failed test. Existing06 review was completed/submitted before this separate review; no ownership overlap. Completed DB policy, page review and transmission audit not reopened.

PM may adopt this exact partial source/result scope and connect the next concrete existing feature under its separate ownership/gates. No new task/chat or execution authorization is issued here. E7/Phase3BLOCKED/actual02 NOT_AUTHORIZED and historical UNKNOWN/failure/consumed rights remain preserved. Delivery, PM adoption and actual future start remain separate.

