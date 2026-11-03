# FRONTEND-OCR-001-04-poll-delay-20261013-01

Task FRONTEND-OCR-001, owner04, revision poll-delay-20261013-01.
READY_FOR_REVIEW owner submission; PM intake then08 independent review pending, not accepted.
2026-10-13 Asia/Seoul; root C:/Dev/qa-visual-automation. Branch/commit null/null.
MEDIUM/requested gpt-6.1-sol/medium, actual unverified. Parent implementation/tests/execution; no new support.
Activation PM-frontend-poll-delay-activation-20261013-01.md read in full.

## Concrete problem and correction

RunDetail converted nullable result.retryAfter and ApiError.retryAfter using Number. Headers.get returns null when absent; Number(null), Number("") and Number(whitespace) return0. This bypassed normal2s polling and5/10/20/30s error backoff, contrary to current contract line247.

Added frontend/lib/poll-delay.ts and used it in both RunDetail scheduling branches. Missing/null or trim-empty values immediately return the caller fallback; finite nonnegative numeric values retain existing seconds-to-milliseconds conversion, including explicit zero. Negative, NaN or infinite seconds fall back. Success uses2000ms; errors retain existing failure-count progression5000/10000/20000/30000 and reset after success. Non-ApiError also uses backoff.

No new header format, arbitrary cap, API contract or architecture change. Existing Number semantics for supplied numeric values are retained. Extreme server delays beyond timer representability are not qualified by this bounded change/tests; the current contract supplies no explicit maximum and no cap was invented. Existing timer, visibility, abort, terminal and cleanup code unchanged.

Own byte-exact screenshots.before.tsx captured first. Snapshot comparison b7cbab shows only one helper import and replacement of the two delay calculations; entire storage restore/create/retry boundary unchanged. Accepted PRV01 helper and both old tests unchanged by exact hashes; historical85/112 and EPERM/approved invocation records preserved. No112-suite repeat.

## Meaningful new synthetic regression

NEW frontend/tests/poll-delay.test.tsx uses typed synthetic fixtures adapted from existing prototype.test.tsx, jsdom/fake timers, mocked API, real fetch trap, and POST-unused assertion. Cleanup unmounts then restores timers/mocks. No unbounded runAllTimers.

26 cases:
-6 successful-response cases with null/empty/whitespace/invalid/negative/infinite header: no additional GET before1999ms, exactly one at2000ms.
-6 ApiError cases for the same values: no additional GET before4999ms, exactly one at5000ms.
-3 supplied success delays and3 supplied ApiError delays (1.25,3,trimmed4 seconds): deadline-minus1/exact-deadline GET assertions.
-2 pure helper explicit-zero cases distinguish supplied zero from absence; do not run a recurring zero-delay loop.
-1 full5/10/20/30/30s progression plus success reset to2s and next error reset to5s.
-1 ordinary Error fallback case.
-2 terminal states FAILED/SUCCEEDED stop polling over60s.
-1 unmount cancels scheduled timer and aborts signal.
-1 hidden state cancels timer/aborts, no GET over60s, visible resumes and observes2s deadline.

## Actual execution history

Fixed new polling-delay verification purpose only, parent executes installed project tools; cwd C:/Dev/qa-visual-automation/frontend.

Typecheck command npm.cmd run typecheck -- --incremental false:
1. chunk5aaba6 exit1 FAIL: test fixture ApiError passed7 arguments instead of allowed3-6 (TS2554 at test59). Fixed only fixture by removing extra null. This is recorded as actual compiler failure, not permission or model failure.
2. chunka2b7a2 exit0 PASS after substantive fixture correction. No further typecheck.

Focused command npm.cmd test -- tests/poll-delay.test.tsx (after fixed test+typecheck):
1. chunk4e9469 exit1 startup [plugin externalize-deps] Error: spawn EPERM. Test cases NOT_RUN; no assertion failure. Stopped and requested exact fresh authorization, prior one-shot grants not reused.
2. Direct human answer 승인 approved this exact command once after purpose/child-process/cache risk notice. require_escalated chunke00f63 exit0 Vitest5.0.1,1file/26PASS,1.52s. No session/overlap/third call/bypass. Approval consumed by this invocation only.

git diff --check -- frontend/components/screenshots.tsx: chunkacbef7 exit0 PASS, LF/CRLF informational warning. Snapshot comparison is source evidence, not a behavior test.
Full suite/old85or112/new build/live browser/API/native OCR/DB/service/install/host/security/delete/push/deploy NOT_RUN, excluded by activation. No actual Backend requests or run creation.

Own matching evidence directory has before snapshot,4 actual tool-output JSON records (two typecheck, two Vitest), pins.json. Aggregate Vitest count matches static test matrix; no separate per-case XML claimed.

## Exact input/source/evidence pins

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-frontend-poll-delay-activation-20261013-01.md | 3120 | ee72262deeefa33cacdbeb8d99ae25fb0b60ed21fd4a868930487f43d38c6be0 |
| docs/architecture/phase-3-ocr-contract.md | 56878 | 478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 |
| frontend/lib/api.ts | 11838 | d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5 |
| frontend/lib/types.ts | 9859 | 9b2168f035a08edaacb82dd6c47b1127eadac565249b4cbc08735b5bcc052757 |
| frontend/components/screenshots.tsx | 29984 | 5adae026232c386f5bd248cefb59036435239fd3ec595607a2465df150aa04e7 |
| frontend/lib/poll-delay.ts | 346 | ca796c429b1879ca996e315cd2f32edf35925283dd807625676b346b32d96258 |
| frontend/tests/poll-delay.test.tsx | 9305 | 62c51034e2ed95587f771a0fecf07899f56ebb5e65000d2f9bc7bea791d7bc3b |
| frontend/lib/pending-ocr-request.ts | 3473 | 12589295fc1fd19ae6a9473afdbd1f1a0edb71af259cbf4b0c5654e37b9f0975 |
| frontend/tests/pending-ocr-request.test.tsx | 17387 | 9d5263e142820a4e575cf6d294b28377b33a56c39b487325fe212b1ba47ce49a |
| frontend/tests/prototype.test.tsx | 13884 | 8a77e18bf50ffaf12bade08d37f2708b1d314a3e88fac09a632217a7c65cbca9 |
| frontend/vitest.config.mts | 265 | bf3d742a3447fdb1cb11d3864801a52bb0bb1bb95f2257e020ec414d10f8e6b9 |
| frontend/package.json | 793 | d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-delay-20261013-01/screenshots.before.tsx | 30145 | 26e0818ff54c87f5395a7e4ba950cf63aa83bf95d6242f9facaa55ed3c18cd29 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-delay-20261013-01/typecheck-attempt1.json | 295 | 45bea982f11e3f3ecc1e6f8eb2f34b07286a6c9c74f53782d7bb975fd11ff8fa |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-delay-20261013-01/typecheck-attempt2.json | 209 | 41abeab12a9b621f29e44c7668db928e6a521da0c0398754457c1df9288942e2 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-delay-20261013-01/vitest-approved-attempt2.json | 431 | e1681b5a67cc61676d0e61e00fa2f664e65d4704435c116680ef18d142225233 |
| .orchestration/reports/FRONTEND-OCR-001-04-poll-delay-20261013-01/vitest-attempt1.json | 3614 | ef6cdc73814e543693f3a1b766b8e19176446601ab664e7e80bffd0d4977627f |

## Remaining gate

No outstanding implementation/test failure in the assigned missing-header correction. Synthetic timers do not prove real browser/backend/runtime behavior or extreme delay handling. PM intake and08 narrow independent review required before adoption. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 unchanged; accepted PRV01 r1 remains closed. PM sole shared writer, existing ownership, no-retry/bypass and deletion policies preserved.
