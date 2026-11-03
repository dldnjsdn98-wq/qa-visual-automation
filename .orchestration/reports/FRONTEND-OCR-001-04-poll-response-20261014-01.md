# FRONTEND-OCR-001-04-poll-response-20261014-01

Task FRONTEND-OCR-001 /04; new poll-response delta.
READY_FOR_REVIEW owner submission; PM intake then08 independent source/new-synthetic review pending, no self-acceptance.
2026-10-14 Asia/Seoul; root C:/Dev/qa-visual-automation. Branch/commit null/null.
Difficulty HIGH: asynchronous cancellation, response order and timer ownership; requested gpt-6.1-sol/high, actual unverified. Parent alone implemented/executed; no support needed for the localized guard.
PM activation, live AGENTS and04 prompt read in full (580786). Accepted poll-delay/PRV01 remain closed and are not reopened.

## Actual reproduction and smallest correction

Baseline RunDetail success guarded only stopped. Hidden aborts an in-flight controller; visible can start a fresh request before the old promise settles. If the transport resolves its old promise despite abort, old success mutates state, clears a newer error, updates done and schedules another timer.

NEW deferred-response regressions ran against exact current before snapshot BEFORE production correction:
8 cases,5FAIL/3PASS (070fa5). Failure evidence includes old profile replacing synthetic-current-response, an extra GET before the replacement5000ms deadline (expected2 calls, observed3), terminal FAILED overwritten, replacement error cleared, and aborted hidden response adopted. Late failure/unmount cases already passed. These are real synthetic assertion failures, not only static reasoning or permission failures.

Changed only two guard lines in frontend/components/screenshots.tsx RunDetail:
- Success returns before any state/failure/done/timer mutation if stopped, current.signal.aborted or controller !== current.
- Error uses the same stopped/aborted/current-controller ownership guard before mutation.

Current controller remains authoritative. Initial load, timer scheduling/delay values, failure counter/reset, terminal, visibility, abort and cleanup code otherwise unchanged. No API/schema/header policy change or arbitrary timer cap. Own snapshot comparison579532 confirms only these two lines changed; accepted pollDelay and entire storage/create/retry boundary preserved. Helpers and prior tests retain exact hashes.

## Deferred regression mapping

NEW frontend/tests/poll-response.test.tsx: fake timers/deferred mocked API promises intentionally resolve after their signal is aborted, modeling completion races rather than assuming abort rejects the transport. Typed synthetic fixtures adapted from the prior poll-delay test; completed tests were not run. Unexpected fetch rejects and is asserted unused; create POST also asserted unused. Cleanup unmounts/restores timers and mocks. No runAllTimers.

8 cases, same test source for baseline/fixed runs:
1. Latest successful response remains visible after old cancelled success; stale profile absent.
2. Old success cannot add an earlier/parallel timer: no third GET before4999ms, one at5000ms; same check next interval.
3. Terminal replacement FAILED stays authoritative, no poll over60s and no hidden-visible restart.
4. Old failure cannot overwrite current success or current5000ms timer.
5. Old success cannot clear current error or reset its5000ms backoff.
6. Aborted success arriving while hidden is ignored; visible still initiates fresh GET.
7–8. Late success and failure after unmount cannot restart polling; signal aborted, no extra GET over60s.

The first five failures correspond to cases1/2/3/5/6. Corrected source passes all8. No real browser/Backend/native/runtime qualification is claimed.

## Actual verification and cycle history

New fixed purpose: reject cancelled/superseded poll completions. No old consumed cycle/grant reset. Parent-only installed tooling, cwd C:/Dev/qa-visual-automation/frontend.

Command npm.cmd test -- tests/poll-response.test.tsx:
- Invocation1 require_escalated,070fa5 exit1: Vitest5.0.1,8 tests,5FAIL/3PASS,1.28s. Baseline screenshot source29984 bytes SHA2565adae026232c386f5bd248cefb59036435239fd3ec595607a2465df150aa04e7.
- Substantive guard correction applied; test source unchanged.
- Invocation2 require_escalated,9bafd3 exit0:1file/8PASS,1.27s. Second/last invocation of this new cycle; no third run or overlapping process.
Both current permission-path tool requests were accepted without denial. First request referenced historical default-path EPERM as environment evidence; neither reused the previous human one-shot approval. No new permission failure, direct-human-approval claim, alternate runtime or bypass.

npm.cmd run typecheck -- --incremental false: one invocation after correction,aad5c5 exit0 PASS.
Snapshot diff and git diff --check -- frontend/components/screenshots.tsx:579532 exit0; only two guard lines differ, informational LF/CRLF warnings. This is source evidence, not a behavioral test.

Full suite/accepted26or112or85 suites/build/live browser/API/nativeOCR/DB/service/host/install/settings/security/ACL/delete/push/deploy NOT_RUN, excluded by activation. No other files/dependencies/contracts/shared4 modified.

Evidence directory: exact screenshots.before.tsx, baseline/fixed Vitest and typecheck JSON actual tool-result records, source-diff.json and pins.json. Baseline output retained in full24748-byte tool-result JSON, not replaced by a later PASS. Aggregate test count plus static test matrix is recorded; no independent host telemetry or per-case XML claim.

## Exact inputs/source/evidence

| Path | Bytes | SHA256 |
| --- | ---: | --- |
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

source-diff.json is the actual579532 tool result; pins.json reproduces the above named input/source/log inventory (neither self-referential).

## Remaining gate

No implementation/test blocker in assigned scope. PM intake and08 independent review required before adoption. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 unchanged. PM alone remains shared writer; accepted poll-delay/PRV01 and historical evidence preserved. Source+synthetic acceptance does not qualify live async transport/runtime behavior.
