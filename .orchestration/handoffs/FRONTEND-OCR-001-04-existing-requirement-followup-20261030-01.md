# Existing requirement follow-up — child page error recovery

2026-10-30 FRONTEND-OCR-001/04. READ_ONLY_PLAN_ONLY; MEDIUM sol/medium requested, actual unverified. No frontend/test/shared edits, behavior commands0. PM intake/activation pending, not product acceptance. Branch/commit null/null.

**One existing requirement with a narrow unverified boundary:** docs/architecture/phase-3-ocr-contract.md:245 explicitly says "Preserve current screenshot view when a child page errors." Section7:138–139 also requires distinct current catalog/run snapshot and paged loading/error behavior. This supports one new synthetic child-page recovery case; no new UI feature is needed or defect established.

Current code: screenshots.tsx106 PagedResult owns offset/useRequest/ErrorBox retry;111 SuccessfulRunResults contains paged Run Expected Snapshot;209 ScreenshotDetail owns current screenshot/expectations separately. common.tsx6–22 reload advances request identity. Source therefore already offers the behavior, but the inspected cases do not directly qualify this transition.

Named evidence excluded from repetition:
- PM-pending-request-validation-closure-20261013-01: PRV01 CLOSED,112PASS+type historical; focused pending test restores malformed/duplicate/replay state, not child-page errors.
- PM-poll-delay-closure-20261014-01:26PASS/source-synthetic accepted; PM-poll-response-closure-20261014-01:8PASS/source-synthetic accepted. Timer/cancel ownership already completed.
- prototype/components/api43 historical owner execution in prototype-first-cut-r1-ui-validation handoff; not asserted to be a fresh full-current-suite PASS. Current components.test.tsx127–146 renders one successful result page and empty/unknown/zero fields; page2 child error/retry is not exercised. Its storage failure and unknown run tests are different boundaries.
- Current image recovery owner1PASS and upload preview owner5PASS receipts exist; preview5 result review is pending in PM's parallel workflow. Neither is this child-result-page transition; do not reopen them.
- Direct named tests/read-only root file listing found no separate child-page recovery test. No broad reports search or known denied-directory access used.

**Minimum proposed case/file:** NEW frontend/tests/run-child-page-recovery.test.tsx only, owner04. No product edit pre-authorized by this plan.
1. Mock terminal SUCCEEDED selected run with explicit run ID, original Blob/image/current expectations and all needed read APIs; empty history/no auto selection. Trap unexpected fetch/create/upload. Settle initial separate all/succeeded query baselines.
2. Run Expected Snapshot page0 has50 unique synthetic entries,total51,limit50. Scope the next button via its heading's section, click once; offset50 request rejects a typed synthetic error.
3. Assert error in that child section while original image/current expectations/selected-run metadata/hash remain visible and unchanged. No automatic POST/extra child retry/other read refresh.
4. Scope manual 다시 불러오기 to that child's alert; one click returns offset50 final entry. Assert exact same project/screenshot/run/query50/50, page range51–51/51, child error gone and screenshot/current expectations persist. Baseline unaffected read counts and real fetch/create/upload0. Cleanup before globals restoration.

Admission: PM exact new case activation, owner04 single writer, fixed typed fixtures/source/test hashes and current allowed trace environment. Pure mocked UI needs no DB/backend/native readiness; therefore this is not a case where all remaining candidates are external-gated.
Planned cwdfrontend, QA_API_BASE_URLempty/inherited NODE_OPTIONS privately preserved+approved trace-r1 require; npm.cmd test -- tests/run-child-page-recovery.test.tsx, necessary1/max2 after meaningful correction only/firstPASSstop. One relevant nonincremental typecheck if new test authored. All NOT_RUN/NOT_STARTED now. Failure must identify a concrete new delta before any proposed product correction; no automatic old-suite rerun or grant reset.

Pixel dimensions distinction:04 prompt minimum ScreenshotDetail and contract138 concern stored screenshot/result context; named accepted upload-preview scope does not require pre-upload width/height. No direct requirement for that new visible field was found in these authoritative inputs. It remains a proposed UX enhancement requiring PM scope confirmation, not a missing existing requirement or automatically justified small implementation choice. No pixel feature/test authored.

Key current pins: contract56878/478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44; screenshots31601/852687d077235444b61d00d7596eee2026b83fc701484907a43e700c71462684; common6098/c92d73a68150297da8e74b10358f6887eb00bc839a44178d911d3aa1c4de4d16; components21077/6ff19229ebf3c8ee0b036afeca4a1b8fbd3ce78ec30e606cf0b6906268a727db. Named prototype/pending/poll hashes checked e47cbe match historical accepted pins. Required bounded source/evidence slices read fd1194/67cabd/a2a7f1/3e98e9; some combined output truncated, conclusions use direct named follow-ups and exact requirement matches e47cbe, not omitted data.

Only this new own handoff written; actual tests/build/import/runtime/browser/API/DB/native/host/install/ACL/delete/push0. Source/type/result acceptance and old UNKNOWN/consumed rights unchanged. Next PM select/activate this ONE requirement-backed validation;08 preview review continues independently.
