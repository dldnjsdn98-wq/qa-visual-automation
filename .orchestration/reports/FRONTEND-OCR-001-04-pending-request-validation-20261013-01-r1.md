# FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1

FRONTEND-OCR-001 /04; PRV-01 correction; READY_FOR_REVIEW owner submission.
2026-10-13 Asia/Seoul; root C:/Dev/qa-visual-automation. PM intake and08 focused re-review pending; existing verdict CHANGES_REQUESTED remains until reviewer changes it.
MEDIUM/requested gpt-6.1-sol/medium; actual unverified. Parent implemented tests and executed checks; no new support or task. Branch/commit null/null.

## Finding and minimum correction

P2/PRV-01: JSON.parse discards duplicate decoded keys before shape validation; valid final values could silently select a different request identity. PM-pending-request-PRV01-correction-20261013-01.md was read in full.

frontend/lib/pending-ocr-request.ts now checks raw member names before adopting JSON.parse output. An iterative scope stack holds a separate Set for each object and an array marker for arrays. Whole string tokens skip escaped characters; only a string followed by JSON whitespace and a colon is considered a member name. JSON.parse decodes each key token so Unicode-escaped aliases compare equal. Duplicate decoded names always reject, even identical values. Braces, brackets and escaped quotes inside strings do not alter scopes. Ordinary JSON syntax validation remains JSON.parse's responsibility, followed by unchanged contract checks.

Only helper and its existing focused test file changed. No new dependency, coercion, first/last selection, storage rewriting/deletion, backend contract relaxation or UI-source change. screenshots.tsx and prototype.test.tsx remain exactly pinned. Original report/handoff/logs and85PASS/EPERM/approved second invocation remain historical, untouched.

## PRV-01 to regression mapping

Raw literals are used, never JSON.stringify of objects containing duplicates:
-13 raw parser duplicate cases: distinct/identical UUIDs; distinct/identical profiles; escaped UUID/profile names; distinct pass/identical review thresholds; escaped nested threshold; duplicate verification object; object inside nested arrays; quote/backslash escape-equivalent keys. Each asserts the duplicate-specific error so schema rejection cannot stand in for detection.
-2 positive raw cases: unique Unicode-escaped key and value, exact parsed request.
-2 scope/string cases: sibling objects with repeated names, and quoted structural text/backslash in strings. Assert subsequent shape error rather than duplicate detection.
-10 additional UI recovery cases (all request-shaped duplicate fixtures) assert visible restore error, repeated form submissions blocked, create disabled/retry absent, API/UUID/write/remove0 and exact raw storage preserved.
- Existing79 focused cases and6 prototype regressions retained, including valid available/retired-profile exact retry and503 original-byte preservation.
Total current targeted112 cases:106 focused+6 prototype. Unexpected fetch trapped and asserted unused; API mocked. UI mocks are not live browser/API/OCR qualification.

## Actual corrected-source verification

New substantive PRV-01 source+fixture purpose, not renamed/reset original cycle; fixed code/tests completed before execution. cwd C:/Dev/qa-visual-automation/frontend.

1. npm.cmd test -- tests/pending-ocr-request.test.tsx tests/prototype.test.tsx: invocation1 chunk247a5d exit1 config startup [plugin externalize-deps] Error: spawn EPERM. Tests NOT_RUN, no product assertion failure. Recorded and stopped. Prior escalation approval not reused.
2. Human explicitly approved this exact PRV-01 command once after denial notice explaining purpose and local child-process/cache effects. Invocation2 require_escalated chunka3e5fd exit0: Vitest5.0.1,2 files/112PASS,2.77s. No ongoing session, third invocation or bypass.
3. npm.cmd run typecheck -- --incremental false: one invocation chunk233322 exit0 PASS.
4. git diff --check -- frontend/lib/pending-ocr-request.ts frontend/tests/pending-ocr-request.test.tsx: exita86f46 exit0; current helper/tests also read back. This check is not a behavioral test.
Full suite/build/native/API/DB/browser/service/install/deletion/push/deploy NOT_RUN, excluded by correction activation.

Own evidence directory includes byte-exact before helper/tests and original actual tool-result JSON records for the three executions. pins.json records source/input/log hashes. Logs establish actual results; test count attribution is aggregate output plus static fixture matrix, not a separate reporter XML.

## Exact pins

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-pending-request-PRV01-correction-20261013-01.md | 3170 | 6308a016422a25b3b37d1c41a42e1920e80c6f0f8c91f837553aa9ba6eb6bd51 |
| .orchestration/reports/REVIEW-OCR-001-08-pending-request-validation-20261013-01.md | 15520 | 7ab1522a6c4b1098439c75e305f7d3a49e0627d5dc6cdc53d7a47b588b121284 |
| frontend/components/screenshots.tsx | 30145 | 26e0818ff54c87f5395a7e4ba950cf63aa83bf95d6242f9facaa55ed3c18cd29 |
| frontend/lib/pending-ocr-request.ts | 3473 | 12589295fc1fd19ae6a9473afdbd1f1a0edb71af259cbf4b0c5654e37b9f0975 |
| frontend/tests/pending-ocr-request.test.tsx | 17387 | 9d5263e142820a4e575cf6d294b28377b33a56c39b487325fe212b1ba47ce49a |
| frontend/tests/prototype.test.tsx | 13884 | 8a77e18bf50ffaf12bade08d37f2708b1d314a3e88fac09a632217a7c65cbca9 |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1/pending-ocr-request.before.test.tsx | 13936 | 376d0a87363be61f4d8d9b2c3c097ab2d850424739c6e5f3e16729db1079b375 |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1/pending-ocr-request.before.ts | 2170 | dd1171237c4e77143ffa14abd4a418df71aac40bdf80d154a4e5cc21fe80f175 |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1/typecheck-attempt1.json | 208 | 4efb2b86224dffc46bfa154755203e7d43e277c82a11869d8de9d32e1426c3c0 |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1/vitest-approved-attempt2.json | 467 | 643e6bc5b35232c140d635ee2df85473cfe0e07275b495d4a69498131ce2c482 |
| .orchestration/reports/FRONTEND-OCR-001-04-pending-request-validation-20261013-01-r1/vitest-attempt1.json | 3649 | 0fcb39392eb0ad0628de2184bdcd803fea609f3ffe42bff8185ab19dc83f6fca |

## Remaining gate and limits

No outstanding implementation/test blocker. PM intake then08 focused independent review required; source-only owner READY_FOR_REVIEW does not close PRV-01. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 unchanged. PM sole shared writer and existing ownership/permission/deletion policies preserved.
