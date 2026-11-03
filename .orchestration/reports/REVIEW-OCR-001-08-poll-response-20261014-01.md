# REVIEW-OCR-001-08 — poll-response-20261014-01

## Verdict and boundary

**ACCEPTED_SOURCE_SYNTHETIC_ONLY. Blocking findings: [].**
Independent existing08 review of the exact FRONTEND-OCR-001 poll-response revision only. Root C:/Dev/qa-visual-automation; date 2026-10-14 Asia/Seoul. Difficulty HIGH: cancellation, response ordering and timer ownership. Requested gpt-6.1-sol/high; actual unverified, not inferred from files or request metadata. Branch/commit null/null; Git NOT_RUN by reviewer.

The submitted two-line guard prevents cancelled/superseded success or failure from changing run/error/loading/failure/done state or scheduling another timer. Saved new-purpose regressions reproduce five baseline assertion failures and pass all eight with the fix. This is acceptance of pinned source and synthetic evidence, not real browser/Backend/native transport, fullQ0, Phase3 or product acceptance.

Original review began under PM delegation/turn 01a135d6-d0d3-7632-ab54-df7b1c329ab3. That turn ended with a separate permission-record diagnostic response before any poll-response verdict pair existed. This completion reuses its source/test inspection, finishes the same unfinished review, and does not reopen the completed diagnostic, poll-delay or PRV01 review. Only the new own report and matching handoff are written. No source, tests, Owner evidence, Backend, contract, dependencies or PM shared4 edits; no new runtime/chat/support or04 activation.

## Activation and evidence integrity

PM activation .orchestration/handoffs/PM-frontend-poll-response-activation-20261014-01.md whole-read; existing08 role and handoff template whole-read (d5b4a5). Earlier inspection68b5a5 read live AGENTS/activation/Owner pair/intake and319ebb read the full new205-line test, current RunDetail and fixed/typecheck/diff/inventory. These readings are reused, not new behavioral execution.

Four bounded shared projections78cfb5 agree at prototype_first_cut_20261009.integration_preparation.poll_response_ui: IMPLEMENTATION_UNDER_REVIEW, review IN_PROGRESS, existing08, requested sol/high, actual unverified, ACTIVE_TURN_OBSERVED with original turn above, live_authorized=false, Owner READY_FOR_REVIEW/acceptance PENDING and SUBMISSION_RECEIVED_PINS_VERIFIED. A stale original-turn status is not a new activation or completion claim. PM alone owns intake/adoption/shared updates.

Read-only audit157653 exit0 independently verifies PM receipt's21 pins (Owner pair+19 input/source/evidence), Owner19-row table and pins.json19 records agree with actual bytes/SHA256. These overlap and are not59 files or tests. Exact paths stay in root; regular files and every ancestor are nonreparse, strict UTF8 decode succeeds and two raw reads are identical. Ancillary receipt/pins.json/source-diff.json/08 prompt/template are bound below. Both own targets were absent before writing. Whole before/current source line comparison independently confirms only119/123 differ. Raw hash differences and informational saved LF/CRLF warnings are retained; comparison normalizes line endings only, not source tokens.

Full baseline24748-byte JSON and intake receipt read without truncation eeba02 exit0. Fixed/typecheck/diff/inventory whole-read2039ef exit0.78cfb5 exit0 rereads current205-line tests and reads bounded shared lane projections;1973c0 exit0 assembles26 named bindings below. No authentication, other-chat collection or permission-setting inspection belongs to this review.

## Independent source analysis

frontend/components/screenshots.tsx106–134:

- load115 aborts its predecessor, creates a request-local AbortController and assigns controller=current before awaiting verificationRunResult117.
- Success119 now returns when stopped || current.signal.aborted || controller !== current, before any setRun/setError/setLoading, failures reset, done update or scheduling121. An old completion resolving despite abort cannot replace the latest run or its error, reset backoff, clear terminal ownership or create a competing timer.
- Error123 uses the same guard before setError/setLoading/failures increment and scheduling125. The aborted/stopped checks already protected the demonstrated late failure; identity ownership is an additional static safeguard, not a newly reproduced failure.
- Hidden129 cancels the timer and aborts the request; visible130 starts a replacement only when there is no timer and !done. Cleanup133 stops the effect, cancels its timer, aborts and removes the visibility listener. An old effect completion is rejected by stopped; an old request within this effect is rejected by abort/identity.
- Current valid completion still updates normally, terminal status stops further polling and hidden state suppresses scheduling. Guard statements execute synchronously before mutation; there is no intervening await in that critical segment.
- Initial GET132, effect dependencies134, pollDelay success fallback2000 and failure fallbacks5000/10000/20000/30000, terminalStates, visibility/cleanup and the entire storage/create/retry boundary remain unchanged in the whole-source comparison. API/types/contract/poll-delay/pending-request/prototype files retain recorded hashes. No arbitrary delay cap, API/schema/header/dependency change or hidden live wiring.

This addresses the concrete candidate from activation without expanding to general transport correctness or changing accepted delay/storage policies.

## New regression evidence

frontend/tests/poll-response.test.tsx205 lines: fake timers; deferred promises109–114 intentionally remain settleable after signal abort. Replacement122–135 starts two genuinely pending requests, verifies old aborted and fresh not aborted, then resolves/rejects them explicitly. Current successful fixture uses5s delay, stale success1s. Helpers99–106 assert call count immediately before/at deadlines; no runAllTimers.

| Completion criterion / test lines | Independent inspection and saved result |
| --- | --- |
| Latest response,139–146 | Fresh success visible, then stale success absent/latest remains. Baseline FAIL144 (latest text missing, DOM shows stale profile); fixed aggregate PASS. |
| Current timer,147–153 | Before/at4999/5000ms and next interval counts rule out stale1s/parallel timer. Baseline FAIL151 via deadline104, expected2 GETs observed3; fixed aggregate PASS. |
| Terminal ownership,154–163 | Fresh FAILED survives old success, no GET60s and no hidden-visible restart. Baseline FAIL158 (FAILED missing); fixed aggregate PASS. |
| Late failure,164–171 | Current success retained, stale error absent, current5s timer retained. Baseline PASS by remaining-three attribution; fixed aggregate PASS. |
| Current error/backoff,172–179 | Fresh error retained after old success, stale run absent,5s fallback deadline unchanged. Baseline FAIL176 (current error missing); fixed aggregate PASS. |
| Hidden cancellation,180–191 | Old terminal success while hidden ignored, no GET60s, visible initiates request2. Baseline FAIL186 (stale profile adopted); fixed aggregate PASS. |
| Unmount,192–204 (two cases) | Signal aborted; late success/failure after unmount cannot add GET60s. Baseline remaining-two PASS; fixed aggregate PASS. |

Six named individual tests plus two it.each variants = eight, not eight separate invocations. Baseline log explicitly lists five failing cases1/2/3/5/6 and aggregate5FAIL/3PASS; pass attribution for other cases follows source matrix and aggregate, not per-case XML. Fixed log reports one file/eight PASS, not individual assertion telemetry.

No real network: fetch rejection stub62 and afterEach86 unused assertion; API methods mocked68–79 and createVerificationRun rejection trap75 with unused assertion87. Tests do not initiate an OCR job. cleanup84/restoration89 protects cross-case state. Pending-request Storage.getItem is mocked67; this is not a real storage/persistence qualification.

## Actual Owner history, not reviewer execution

Saved records are read/pinned independently; Owner commands and their require_escalated request attribution come from submitted report/handoff. Outcome logs do not establish the direct human approval path or current PM/reviewer settings.

- Command npm.cmd test -- tests/poll-response.test.tsx, cwd frontend.
  Invocation1 saved070fa5 exit1: Vitest5.0.1,1file failed,8cases5FAIL/3PASS, start00:12:48,1.28s. Actual assertions fail; not startup EPERM, permission denial or tests NOT_RUN. Baseline exact before29984/5adae026232c386f5bd248cefb59036435239fd3ec595607a2465df150aa04e7.
  Substantive two-guard fix; Owner attests the same test source. Baseline assertion stack lines match the inspected current tests; the three logs do not independently capture a test-source hash at each invocation.
  Invocation2 saved9bafd3 exit0:1file/eightPASS, start00:13:27,1.27s.
  New fixed-purpose cycle2/max2 consumed. No third run, renamed reset or reuse of prior poll-delay/PRV01 grants.
- npm.cmd run typecheck -- --incremental false: one saved aad5c5 exit0; output tsc --noEmit --incremental false. Owner PASS; reviewer typecheck NOT_RUN.
- Saved source-diff579532 exit0 contains exactly the two guards and informational line-ending warnings. Owner report attributes snapshot comparison/git diff --check; reviewer independently compares whole text without executing Git.
- Owner reports both escalated requests accepted/no denial and no old one-shot grant reuse. No direct human approval is claimed by this reviewer. No inference from another role's configuration or historical never error. Completed permission diagnosis is separate and supplies no product execution evidence.

Reviewer behavioral/tests/typecheck/import/compile/AST/Node/Python/browser/native/API/DB/build/install/host/process/security/ACL/settings/Git/deletion0/NOT_RUN. Read-only PowerShell/file/hash/JSON/text operations above exit0. Old26/112/85/full suites not rerun; historical counts/approvals unchanged.

## Nonblocking limits and remaining gate

Blocking findings [] for this exact assigned delta.

Retain inherited NB-PD01: extreme numeric-delay representability/timer platform limits are unchanged and are not solved by this guard. No cap/new runtime is introduced; completed poll-delay acceptance remains closed. Prior NB-PD02's concrete late-success race now has this narrow source/deferred-regression evidence; that does not retrospectively qualify all in-flight schedules or reopen the prior review.

Replacement cases abort oldSignal, so they exercise the combined guard, not controller!==current independently while un-aborted. Identity ownership is supported statically. Finite schedules use mostly fresh completion before stale completion, one pending-hidden case and unmount cases; no exhaustive event interleavings, repeated-tab stress, signal implementation fault injection, real fetch cancellation/browser visibility throttling, live API/OCR/native, per-case XML or authenticated host telemetry. These are coverage limits, not invented current defects.

PM next action: whole-read/pin-check this new own pair and adopt scoped result through PM-only shared writing. No ACK, new chat/support, additional behavior cycle, direct04 resume or later-phase activation is requested. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 preserved. Source/synthetic acceptance, delivery, PM adoption and actual later work remain distinct.

At this report write, final own-pair readback/seal and PM delivery are not yet performed. They will be recorded by actual subsequent tool results in the calling conversation, not asserted prospectively here; no self/circular hashes.

## Exact named bindings

All paths below are relative to C:/Dev/qa-visual-automation. E is not used. Twenty-six unique input/evidence paths, excluding own output pair and mutable shared projections.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01.md | 8369 | 523f3d68b9d2dfc3f3fd08c5ab8fcdd3fbca8e51f44222300fd6643bc295d5ca |
| .orchestration/handoffs/FRONTEND-OCR-001-04-poll-response-20261014-01.md | 2276 | e2736acc5b24ac721d8de1bd18420a70ffe9f94ffbd329a9bf7df75d64c790f4 |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| docs/prompts/04_frontend.md | 2626 | ded28c327a9901e3f3d2f4bc27ec8c6fc94ae5c7cc440f6b2469d0c0ab327a08 |
| .orchestration/handoffs/PM-frontend-poll-response-activation-20261014-01.md | 3323 | 3eb32e9c85f81ef8f9d7815c450bd96e0cb3024f31cfa489101674f590f0ffed |
| docs/architecture/phase-3-ocr-contract.md | 56878 | 478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 |
| frontend/components/screenshots.tsx | 30062 | 2e60f2acf3fec9278296435f606f1befcf0ab9113c818217f75f0126f9a7d079 |
| frontend/lib/api.ts | 11838 | d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5 |
| frontend/lib/types.ts | 9859 | 9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757 |
| frontend/lib/poll-delay.ts | 346 | ca796c429b1879ca996e315cd2f32edf35925283dd807625676b346b32d96258 |
| frontend/tests/poll-delay.test.tsx | 9305 | 62c51034e2ed95587f771a0fecf07899f56ebb5e65000d2f9bc7bea791d7bc3b |
| frontend/lib/pending-ocr-request.ts | 3473 | 12589295fc1fd19ae6a9473afdbd1f1a0edb71af259cbf4b0c5654e37b9f0975 |
| frontend/tests/pending-ocr-request.test.tsx | 17387 | 9d5263e142820a4e575cf6d294b28377b33a56c39b487325fe212b1ba47ce49a |
| frontend/tests/prototype.test.tsx | 13884 | 8a77e18bf50ffaf12bade08d37f2708b1d314a3e88fac09a632217a7c65cbca9 |
| frontend/tests/poll-response.test.tsx | 11062 | 2f66aa0207ab9a3058110d1d1f743bb5bff20954e9251e4949ce831dfa077218 |
| frontend/vitest.config.mts | 265 | bf3d742a3447fdb1cb11d3864801a52bb0bb1bb95f2257e020ec414d10f8e6b9 |
| frontend/package.json | 793 | d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/screenshots.before.tsx | 29984 | 5adae026232c386f5bd248cefb59036435239fd3ec595607a2465df150aa04e7 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/typecheck-attempt1.json | 209 | caff7f735c345e3d19e7873841c7f7337d385b251a234c0c3e83b8c7ebf47c52 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/vitest-baseline-attempt1.json | 24748 | 948d412eb77c914b97df6608c1f101cf2e8969e28f2b820f3e801fed486e983f |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/vitest-fixed-attempt2.json | 432 | c8daeffcf9506f72e50033090e87421614818941f0dc64871aa751adfae39487 |
| .orchestration/reports/PM-first-execution-route-20261009-01/prototype-poll-response-intake-20261014-01-receipt.json | 3536 | 2fbf20ea64f43d1244e0627cde5e85c776ad15ff43674fc4d6a9a979172a7040 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/pins.json | 3867 | 0e0e6bb2960b0149b4019ee53096ffe7c31dbc7739c261c1dbeec19f6c002399 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-response-20261014-01/source-diff.json | 2165 | c210b093aa0cd2492b98dd4aac249d6bc6d244cf59ce547222a9aa554d88a158 |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
