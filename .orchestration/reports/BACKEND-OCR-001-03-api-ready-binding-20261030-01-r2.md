# BACKEND-OCR-001 /03 — residual coverage correction r2

2026-10-30 Asia/Seoul. RESIDUAL_TEST_ORDER_CORRECTED / REVISED_CANDIDATE_PREPARED / MATCHING_REVIEW_PENDING. Imports, compilation, collection, pytest, product parser and harness NOT_RUN; actual validation starts0. Difficulty medium: one explicit test observation-order correction. Requested gpt-6.1-sol/medium, actual unverified; prior design/implementation requested/actual records remain unchanged. PM Astra/medium unchanged. Branch/commit null/null.

Authority: PM's existing-thread instruction for residual R08-BIND-FAKE-COVERAGE-001 only. Whole-read matching review report C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-OCR-001-08-api-ready-binding-source-20261030-01-r1.md11700/SHA256 0e26cf68a7f6030d9f9b87eee31c26eacc100f944e4291bf27a42c0e57ffe33a and matching handoff4011/f9a368ed0afbc557a99f0367746489ba33692c80385e5b6d0174e12324a93e60 both MATCH. FINISH-001 and IMPORT-001 are CLOSED_SOURCE_ONLY and were not reopened. Accepted design stays CLOSED_DESIGN. This source submission does not close the remaining review item or claim execution success.

## Exact preservation and narrow change

Before editing, r1's four live source/test files, candidate and owner report/handoff were copied byte-for-byte with CreateNew to C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r2/history/. All seven source/snapshot hashes matched. New history-pins.json in that parent is2483 bytes/SHA256 678ae182166ce6c9349632fe39cf528af210ff75673de6531c5aac35f1297242. Original r1 candidate7780/b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb and r1 pair remain at their original paths; r1's earlier history and initial candidate are preserved. Old candidates remain held, not activated.

Only the returned-handle coverage test's public observation order/expectations changed. While the request remains active, its first public snapshot now requires db_completion UNKNOWN and connection_closed false. Its closed case requires DEFERRED_BUSY; its raised-close case retains RAISED. Both retain original first diagnosis, physical/identity counters, close_attempts1, explicit close1 and cleanup_failed meaning. An uncorrelated error event cannot change that first snapshot or call sql_finished.

Next the existing _RequestState(binding).active=False adapter reports observed request completion. A NEW gate.snapshot() is compared against the first snapshot with only the three closure observations changed: closed case CLOSED_OBSERVED/OWNED_HANDLE_CLOSED/connection_closed true; raised-close case RAISED/UNKNOWN/false. Full dict equality preserves first diagnosis and every other field/counter. Another uncorrelated error must leave this settled public snapshot unchanged with sql_finished0. Repeated finish still adds no explicit close/dispose/listener. No private _r is read for these final public expectations and success assertions are not weakened to UNKNOWN. The accepted gate, runtime bridge, caller, FINISH/IMPORT regression and stdlib import ordering are byte-unchanged.

Harness edits are only the r1->r2 evidence/candidate directory and PM activation filename bindings. No runner logic or execution gate changed.

| Current owned file | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py | 28091 | fe19949231fe7c15c60cb4db77fb1b1d70445ec3113b2cc638142a8a58ceb112 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1 | 2336 | 31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1 | 8404 | 71bed6e187ac6a17d5a8cd3e92edb04af45472909b91fe4ca90c5f2b604f9bf5 |
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py | 29397 | 69bba503abd7e87a48e126d1c1b8749ef57b2c3114c11ce656b9c4632d903b33 |

## Fixed candidate and future command — NOT_RUN

Candidate C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r2/candidate-pins.json8305/SHA256 696e593348c197d9daf807d23f1689e681d9ef94bf751b41371449b7c219d8fb. Retains r1's28 input paths with only test/harness pins changed,26 unchanged MATCH; adds the latest review pair2, total30 public regular/full-ancestor nonreparse input pins. Metadata publication d6ef99 exited0. Text-only function/finite parameter listing confirms planned26 functions, five lists,37 pytest cases; parent assertions25 unchanged. These are NOT collection/execution results.

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1' -PinsSha256 '696e593348c197d9daf807d23f1689e681d9ef94bf751b41371449b7c219d8fb' -ActivationSha256 '<PM_EXACT_R2_FAKE_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

Fixed executor C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe, loginfalse, cwd C:/Dev/qa-visual-automation. Planned PS1 and project Python child1, additional PS0/old matrix0/exit fixtures0/actual runtime0. Child argv C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short.

Environment hash2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99 is retained, not newly observed. No environment helper executed. Child env is cleared then only pinned Windows9 plus disable-autoload/no-bytecode/empty pytest options/plugins; execution must recheck hash, drift STOP. Unchanged monitor20s+3s/512-character reads/4096 retained chars per stream/10ms/owned-handle kill<=1; unknown exit/drain STOP/no overlap/no retry. No hard OS/tree guarantee; actual outer exit/output/receipt require independent result comparison.

Future PM-owned activation C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-fake-activation-20261030-01-r2.json requires externally supplied hash, scope BINDING_FOCUSED_FAKE_ONE, execution_authorized boolean true, exact candidate hash, maximum_this_dispatch=1, attempt=1 and32 lowercasehex grant_id. Future fake-01.claim/result are in the r2 evidence directory; CreateNew claim precedes bridge import/parent assertions/pytest. None was authored by03; no validation allowance consumed/reset. Sufficient first PASS stops; claim/preflight failure is not a free retry. No user reapproval question is needed for subsequent internal exact activation.

## Actual work, limits and handoff

Actual checks were whole-text review/hash reads, seven exact-byte snapshots, narrow source text edit/readback against retained snapshot semantics, rg function/parameter listing and public metadata/nonreparse pinning. All planned37 pytest and25 PS assertions remain NOT_RUN, including no imports/compile/collection/product parser/runner. No accepted source/other-role/shared4 edits, new agents/chats, old blocked searches, DB/HTTP/host/credential/nativeOCR, install/ACL/security/deletion/commit/push/deploy. Deletion unnecessary; exact internal/recycle and external explicit-permission policy retained.

actual01 CONSUMED/readiness FAIL/DBclosure UNKNOWN, original check49 unchanged, actual02 NOT_AUTHORIZED, Phase3 BLOCKED. No historical closure, actual caller/app/driver or concurrency qualification is inferred from this test correction.

Next PM: Reviewer08 matching review of COVERAGE-001 observation order and exact new pins only, then PM exact fake activation, designated bounded execution and independent result review. FINISH/IMPORT and accepted design stay closed at their existing source/design levels. Original owner01a06f50-21ad-7d41-9c55-676bf7d3d4fd, PM01a06f36-8c18-7e01-8783-34f726415b9b. MD-first safe checkpoint at submission: no running process/product approval wait transferred; writer stops until next activation. Whole-read this pair/pins before a necessary successor and preserve single writer/history/consumed rights/NOT_RUN via PM registry coordination. No successor created; delivery, actual review start and completion remain separate.
