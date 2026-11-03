# REVIEW-PROGRESS-11 / r1 — two findings and proposed smoke

2026-10-30 Asia/Seoul. **ACCEPTED — MATCHING_SOURCE_AND_RECORDED_LOCK_CONTRACT_DOUBLES_ONLY**.

PROGRESS-JSON-01 and PROGRESS-STORAGE-01 are CLOSED within that scope. The source now rejects coercible status values and serializes participating writers under the same exclusive lock, with honest unsupported/external-change handling. The recorded six focused tests corroborate the new paths. Native browser Web Locks/form integration remains NOT_RUN; the proposed one-tab smoke is appropriate for a separate exact PM activation, not executed or authorized by this review.

Current separate11 matching-review assignment; reviewer08. High/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Root C:/Dev/qa-visual-automation, branch/commit null/null. No02/03 work or previous r2/11 full-review replay. Only this NEW own report/handoff are written; role11 files and PM shared4 remain untouched.

## Fixed inputs and preservation

Manifest C:/Dev/qa-visual-automation/docs/progress-tracker-11/submission-pins-r1.json:4180 bytes/SHA256eb327547e0a0b1a37ec4e335467edfca0bee899c3d9643ddc5ebc9eb057d9d25,17 entries. Index48273/cd756f218793446d6df5ce868c840b0437f26bdfaa062b75891c77c7af94046d. Reviewer d636a4 completed0 with all17 current pins and all12 original files in history/submission-01 matching their original manifest by basename, including regular-file/full-ancestor nonreparse checks (29 bindings total). Own destinations were absent.

Original manifest2829/9f8424507c9e53e7536c7b265c41d2880d5232e36eded99d60c3c8d832fe1920 and old index46537/42e49f4e99e03fa85885f5c8abb7ae6f8a22cb33da3fea8af86f30a1c73e35d1 remain history, not r1 acceptance inputs. Old14PASS/14PASS and screenshots are not new tests/captures. No broad inventory or historical denied-path access was used.

Read current manifest, verification-r1.md, r1-test-dispatch.json, results, focused harness, changed HTML functions/UI/MD text, current HANDOFF precedence/checkpoint, history README and unchanged preview source. Live operating/08/template rules are retained, including MD-first safe-boundary continuation. Bounded shared4 reads did not contain the literal r1 manifest path; the direct current PM assignment governs this scoped review.

## PROGRESS-JSON-01 — CLOSED

index.html:72 now checks typeof r.status==='string' before Object.hasOwn. The returned record therefore has the string type consumed by strict filters and MD status grouping. The original ["done"] counterexample no longer reaches merge/persist. Full incoming-list validation still completes before assignment to notes, preserving ordinary rejection atomicity.

verify-r1.cjs's focused status case includes ["done"], ["progress"], empty array, object/numeric-key object, null, number and bool. It compares both original in-memory records and stored bytes after rejection. A valid done string control is persisted and checked in the exact filter and MD completion section. This addresses the old coercion/consumer mismatch; no additional status-related blocker was found in the matching delta.

## PROGRESS-STORAGE-01 — CLOSED for participating writers/API-contract scope

index.html:78–80,84,88,105–106 provide the required changes:

- Every persistent write occurs in the same KEY+'-writer' Web Locks request with mode exclusive. The callback is synchronous: writable-state/current-byte comparison, candidate serialization/size check, the sole setItem and lastStored/dirty updates happen inside its granted interval. No participating writer can pass the previous-value check outside that interval and then overwrite another participant.
- Per-tab writePending is set synchronously before awaiting the grant and cleared in finally. Form save and import reject additional in-memory mutations while a write is pending; import rechecks after asynchronous file reading. Both callers await persist and report durable versus memory-only status accordingly.
- Unsupported locks still permit reading original data but disable writes. Request denial/failure, stale bytes, quota and corrupt storage retain original stored bytes and memory/backup availability. Failures do not silently restore writable state.
- External storage invalidation sets storageWritable=false and dirty=true, updates backup/unload warnings and blocks later writes. Events for another storage area or an unchanged known value are excluded. This addresses the former saved-then-invalidated dirty=false gap.
- UI35 and MD91 explicitly limit serialization to same-origin pages participating in this version's lock protocol. External tools/older writers are excluded; unsupported/denied locks use memory-only fallback. No unconditional guarantee for all browser writers remains.

The controlled two-context test starts from the same prior bytes, queues both save requests, confirms no storage operations before grant, then observes A read/write followed by B read under one active owner/name. B retains its unsaved candidate and backup/unload warning rather than replacing A's saved bytes. Other focused cases cover successful-save external invalidation, unsupported/rejected API, async form edit and quota/corruption. The lock double supplies mutual exclusion as a contract assumption; these cases demonstrate how the page uses that contract, not native scheduler correctness or a real two-tab experiment.

Closure is limited accordingly. Nonparticipants cannot be forced to acquire this lock; browser storage can be cleared externally; unload prompts are browser requests. These limits are now disclosed and do not reopen the source finding. A browser smoke should observe native request/await/UI integration before any broader browser claim.

## Original focused execution trace

Only connected owner11 thread01a189f4-f527-7280-b1c6-ced6e8798be1, turn01a189f4-f64d-7761-92ff-7577cbddf722 was retrieved. Direct record exec-ae638291-da35-48e6-8c61-47110b517335 runs `node docs/progress-tracker-11/verify-r1.cjs` from the project workflow; terminal outer0, untruncated, duration383ms. Its complete stdout exactly equals verification-r1-results.json. Result time2026-10-29T23:44:26.694Z (10/30 08:44:26.694KST), source hash matches submitted r1, attempt1/max2,6PASS/0FAIL.

Pre-execution metadata record exec-307733b7-c4e6-400e-bc3e-c7c9d7ca6ab5 completed0 and precedes that test in the connected turn. Dispatch timestamp23:44:14.1561501Z binds the fixed source/harness, command/cwd, existing Node v24.19.0/built-ins, one owned Node process/no subprocess/server, terminal-result requirement and old-test reuse. No second r1 test invocation was identified in this connected correction trace; sufficient first PASS was retained. This is not a whole-host audit.

Key new artifact pins:

| File under docs/progress-tracker-11/ | Bytes | SHA256 |
| --- | ---: | --- |
| verify-r1.cjs |11890|eda32630be7373775055886bd258170c01bd79cb20ad145c9af2b754f57e5940|
| verification-r1-results.json |1370|f24c2e44482bb2b942cc2c3fc2d7dbdb213edcc4f37ffd7861fb40786f4f9e77|
| r1-test-dispatch.json |1118|6a61898597330d9b4ec4cc43a9e725413aaf6fa0f047c6e71ecec30e1457bda2|
| verification-r1.md |4748|e5f09ab91db152883423aff261c8c7de5aa780ab763619a0b144fc20d880a265|
| HANDOFF.md |15043|1cb64c1f248431f45a3c1d5325b81b61d8f32ca3d89e2fa3d1b7c3c1237e2526|

Current HANDOFF explicitly says its r1 checkpoint takes precedence over historical sections and identifies submission-pins-r1.json. The owner does not self-close findings or relabel earlier captures/14PASS as r1 browser proof. Its08:24 project snapshot remains historical/no-auto-sync; later02 events are not part of these two corrections.

## Proposed native-browser smoke — appropriate, pending PM activation

The PM proposal addresses a real remaining integration gap: the form/import save path became asynchronous and now depends on a native browser lock API that the Node doubles do not implement. A single owned-tab save can verify native request/await completion or the intentionally supported memory-only fallback. It cannot establish two-tab race prevention, durability across browsers or native scheduling coverage.

The proposed bounds are suitable: unchanged r1 index hash above; preview.cjs736/SHA256266cc6db3e1dc7c2f6a6b832e881fb738865e17c07ea186d715947f64f02672e; one `node docs/progress-tracker-11/preview.cjs` start at C:/Dev/qa-visual-automation; only127.0.0.1:8761; one reload of the existing owner CUA HTTP tab; one edit/save of the existing verification note; new capture; Ctrl+C to that exact owned session with terminal confirmation. The static server exposes only GET / and /index.html with no-store; no arbitrary file/product API routes exist.

Carry these concrete observation/stop conditions into the separate activation:

1. Pin-check the exact source/preview and bind the existing owner tab/session. If server start, tab/origin, source or verification-note identity differs, stop without another start, alternate browser/URL or process/port inspection. Do not create a missing note, import/reset data or modify unrelated user records to make the smoke proceed.
2. Identify the previously created11 verification note from the preserved fixture (note-fbfc4cfa-3553-4290-8a70-c33985604434 / its known verification title). Make one bounded test-only edit/save, preserving other notes and original stored data on fallback. Do not perform a second submit while pending or on failure.
3. Declare a finite UI-observation wait cap before execution. Wait for the one asynchronous action to settle; capture supported/native saved state or unsupported/denied memory-only warning, unchanged note count and page errors. If it remains pending, record UNKNOWN/failure and stop rather than release another context's lock, retry or reset storage. Source evidence alone is not a native result.
4. Report native supported/request-completed, expected unsupported fallback and pending/error as distinct outcomes. If unsupported, claim only fallback smoke; native lock integration remains NOT_RUN. A one-tab success does not promote native two-tab coverage. New capture must be identified as r1; retain old captures/results as history.
5. Send Ctrl+C only to the recorded owned Node session and confirm its terminal result. If termination is unconfirmed, report UNKNOWN/no-overlap and do not restart or search/kill other processes. Do not close/reset the browser or discard unsaved memory as cleanup. No file: retry, new tab/other browser, two-tab test or failed-action retry.

These bounds make the proposal concrete without enlarging its purpose. No new browser smoke is run here. PM must issue exact activation/counts/ownership/termination/evidence locations; this design assessment and source acceptance are not that dispatch.

## Actual checks, NOT_RUN and next owner

Actual08 PASS: named new source/harness/data/instruction reads;17 current/12 original-history pin checks; direct original Node stdout/result equality and pre-dispatch order; scoped storage/schema/claim review; own destination absence. Evidence JSON is data only; no page/harness script was evaluated. Own final whole-read/UTF8/size/hash accompany PM submission.

NOT_RUN by08: Node/verify-r1.cjs/old14 suite, supplied JS/HTML execution, browser/native locks/two tabs/HTTP, preview start/reload/storage/edit/capture/Ctrl+C, file: retry/workaround, DB/product runtime/host/process probes, install/ACL/security/deletion/commit/push/deploy. No role11/shared4/02/03 changes. No additional test is needed to decide these source findings; the separate smoke addresses the explicitly remaining native integration gap.

PM may adopt both scoped closures and then separately activate the bounded owner11 smoke. No further source fix for these two findings is required by this review. After native evidence arrives, assess only its actual observed scope. actual01CONSUMED/readinessFAIL/closureUNKNOWN/check49/actual02NOT_AUTHORIZED/finalPhase3BLOCKED remain unchanged.

Original reviewer thread01a06d9e-1f60-74e0-b8f2-c5af626c0f32; next owner PM01a06f36-8c18-7e01-8783-34f726415b9b/11. Current MD is the safe completed review checkpoint; no running command/new chat/helper/concurrent writer. Later successor only after owned-MD update/whole-read, safe original-writer stop and PM registry coordination. Delivery, PM adoption and actual browser activation remain separate.
