# BACKEND-OCR-001 /03 — binding source revision r1

2026-10-30 Asia/Seoul. THREE_REVIEW_FIXES_IMPLEMENTED / REVISED_FAKE_CANDIDATE_PREPARED / INDEPENDENT_REVIEW_PENDING. Imports, compilation, collection, pytest, product parsers and harness execution all NOT_RUN; actual validation starts0. This is a source resubmission, not a finding closure, fake PASS or runtime qualification. Difficulty high; requested gpt-6.1-sol/high, actual unverified. PM Astra/medium unchanged. Branch/commit null/null.

PM's existing-thread instruction activates only the three narrow changes from whole-read REVIEW-OCR-001-08-api-ready-binding-source-20261030-01. Report15251/SHA256 3732a14b2d23f7de7ec40a7b1326ca9e55855654554217246dbf19468d114bfb; handoff4490/c23d756585e7bb8eedae5a8a46e82e48068f95a077b95de762bb6bddccc0c7d6, both MATCH. Accepted02r1 BIND-CALLBACK-01/BIND-FINISH-01 remain CLOSED_DESIGN; no new design round or accepted r1/r2/legacy change.

## Preservation before editing

Before modifying source, seven files were copied byte-for-byte with CreateNew to C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/history/: runtime-binding.py, caller-binding.ps1, validate-binding-fake.ps1, test_prototype_ready_runtime_binding_delta.py, candidate-pins.json, report.md and handoff.md. Source/snapshot SHA256 matched individually. Original candidate/report/handoff also remain at their existing paths; no history was rewritten or deleted.

History manifest: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/history-pins.json,1632 bytes/SHA256 9dfddf332e1196c553c69815dcd1312c9264a469a1aff286058e621b5580d3a2. It records all seven original byte lengths/hashes. Old candidate6972/8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1 remains HELD_CHANGES_REQUESTED and must not be activated against revised live source.

## Three requested changes

R08-BIND-SOURCE-FINISH-001: the post-storage observation writes are now inside a BindingRejected boundary. If either _set cannot record its result, the existing control-owned _terminal publishes null UNKNOWN with reason STORAGE_OBSERVATION_UNKNOWN and finish_state TERMINAL. It does not acquire the gate again, repair the shared record or repeat consumed cleanup/dispose/listener work. Terminal returns remain detached JSON copies. The focused prepared regression lets the second valid storage probe succeed and makes the gate unavailable immediately before recording; it checks first/repeated UNKNOWN, diagnostics TERMINAL, exactly one failed gate attempt at that boundary, no further gate attempts even after availability returns, immutable repeated results after caller mutation and one already-consumed dispose/listener with no explicit close.

R08-BIND-FAKE-IMPORT-001: the test module explicitly imports inert stdlib asyncio and ssl before the fixture replaces socket.socket. SSLSocket class initialization therefore uses the original socket class. No event loop, socket creation, connection, warm-up, app/driver import or product run() was added. Existing socket/process/thread, application/driver, credential-open and file-mutation tripwires remain unchanged. Cold-child setup reaching callback assertions is still an execution check for the future activation, not a claimed observation.

R08-BIND-FAKE-COVERAGE-001: two focused test functions exercise the actual registered do_connect callback. Connector-before-handle raise checks dbapi_calls1, physical0, DBAPI_RAISED, NO_HANDLE_UNKNOWN, explicit close0 and no dispose/listener cleanup. Returned-handle cases cover identity-proof rejection and handoff raise, each with owner close observed closed or raising: four finite cases. They check first IDENTITY_REJECTED/HANDOFF_RAISED diagnosis, physical1, identity query1, close_attempts1/explicit close1, CLOSED_OBSERVED/OWNED_HANDLE_CLOSED versus RAISED/UNKNOWN and cleanup_failed, plus repeated finish with no second close/dispose. Uncorrelated handle_error is injected during connector/proof/handoff/owner-close and after settlement; sql_finished remains unused and the gate busy state is not released by that event. Preserved gate logic owns all DB counters, first diagnosis and owner-close decisions; no gate implementation or old matrix was changed/replayed.

The harness changes only its revision evidence/candidate directory and PM activation path to the r1 names below. This prevents the held old candidate from being used as the new binding. caller-binding.ps1 is unchanged.

## Current four-file pins

| File | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py | 28091 | fe19949231fe7c15c60cb4db77fb1b1d70445ec3113b2cc638142a8a58ceb112 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1 | 2336 | 31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1 | 8404 | fdf206891fbc567a791a09353fa1ad009dd2b23abc7278275cda73c61d191112 |
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py | 28977 | 43fb73a359ef907a5345158592d87022f25261f25dbe03c9a900b7a7a6aaf881 |

New candidate: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1/candidate-pins.json,7780 bytes/SHA256 b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb. It retains the original26 input paths, updates only the three changed source/test pins, and adds the two review documents:28 public inputs. Unchanged23 original pins MATCH; all28 are regular files with full-ancestor nonreparse checks. The environment hash is retained, not freshly observed: 2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99. Actual execution must recheck it and STOP on drift. No environment helper ran during this revision.

Text-only count:26 test functions; five finite parameter groups expand to planned37 pytest cases (old31 plus storage1, connector1, returned-handle4). Parent PS assertions remain planned25. Counts are not collection results.

## Exact future execution — NOT_RUN

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1' -PinsSha256 'b840ff1017cc0e7a6eb9cbe3970bcdd6713ac974d9e606863e218b64c126a6eb' -ActivationSha256 '<PM_EXACT_R1_FAKE_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

Executor C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe; loginfalse; cwd C:/Dev/qa-visual-automation. Planned outer PS1 and fixed project Python child1; extra PS0, old matrix/exit-fixture0, actual runtime0. Python argv: C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short.

Child environment is cleared then receives pinned SystemRoot/WINDIR/PATH/TEMP/TMP/USERPROFILE/LOCALAPPDATA/APPDATA/PROGRAMDATA plus PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1 and empty PYTEST_ADDOPTS/PYTEST_PLUGINS. Preserved owned-child monitor:20s+3s owned-exit allowance,512-character reads,4096 retained characters/stream,10ms polling, one owned-handle kill at most. Unknown exit/drain STOP/no overlap/no retry; no hard process-tree guarantee. Actual outer exit/output and final receipt need independent comparison after authorized execution.

Future PM-owned activation: C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-fake-activation-20261030-01-r1.json. It requires externally supplied activation hash, scope BINDING_FOCUSED_FAKE_ONE, execution_authorized boolean true, exact pins_sha256, maximum_this_dispatch=1, attempt=1 and32 lowerhex grant_id. Own evidence will be the new r1 directory's fake-01.claim and fake-01.result.json. CreateNew claim still precedes bridge import/parent assertions/pytest. No activation/claim/result was created by03, no allowance consumed/reset. Sufficient first PASS stops; a claimed/preflight failure is not a free retry. No routine user approval question is introduced.

## Actual work and remaining scope

Performed: whole-read reviewer pair and hash matching, named source/retained-gate reads, exact-byte history preservation, three-file edits in the four-file ownership boundary, focused source inspection/rg function and parameter listing, public metadata pins/nonreparse checks, and new candidate/history manifest publication. Metadata script9b5c9d exited1 before writing candidate due PowerShell array-expression construction incorrectly treating an intended changed file as unchanged; explicit literal paths corrected that metadata script and publication9cf3b0 exited0. This was neither product execution nor a rights failure, no fake claim existed and no test retry occurred. No other failure was hidden.

NOT_RUN: imports, syntax compilation, pytest collection/all37 planned cases, all25 parent assertions, product parsers and harness. No new helpers/chats or duplicate design/review assignments were started; existing support is reused and independent Reviewer08/PM owns subsequent review/activation. No DB/HTTP/credential/host/nativeOCR operations, old blocked search retry, install/ACL/security/deletion/commit/push/deploy or shared4/other-role edits. Live AGENTS hash remains d3e029a6eb589fd91cdf8e90f0e87471d6bd1f7c69e741b640f1e201072d0e73. No deletion was needed; exact internal/recycle and external explicit-permission policy remains.

actual01 CONSUMED/readiness FAIL/DBclosure UNKNOWN, original check49 unchanged, actual02 NOT_AUTHORIZED and Phase3 BLOCKED. Fake source changes cannot resolve historical DB termination or qualify the real caller/app/driver.

Next: PM receives this revision pair and candidate; minimum independent re-review of the three deltas, then PM exact fake activation, designated bounded execution and independent result review. Source completion is not acceptance. Original thread01a06f50-21ad-7d41-9c55-676bf7d3d4fd; PM01a06f36-8c18-7e01-8783-34f726415b9b. MD-first safe boundary: no process or product-approval wait to transfer; writer stops at revision submission. Any necessary successor must whole-read current pair/pins and preserve single writer, consumed rights/history/NOT_RUN under PM registry coordination. No successor was created. Delivery, actual review start and completion are separate states.
