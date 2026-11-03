# REVIEW-OCR-001 /08 — OCR31210 pure guard implementation

2026-10-09 Asia/Seoul. Revision `prototype-ocr31210-guard-20261009-01`.
Root `C:/Dev/qa-visual-automation`; reviewer08; next owner PM01.
Difficulty HIGH: hostile nested types, global shape/phase/null precedence, lexical paths and identity continuity. Requested gpt-6.1-sol/high; actual unverified. PM-only Astra/medium exception does not apply. Branch/commit null/null. No additional subagent; completed Epicurus test support was not reopened or duplicated.

## Decision and activation

**ACCEPTED_PREPARATION_IMPLEMENTATION_ONLY**, blocking findings `[]`.

PM's direct delegation activated this existing REVIEW-OCR-001 for the new implementation. Live AGENTS and docs/prompts/08_reviewer.md were read. Current shared4 projections agree: candidate GUARD_READY_FOR_REVIEW_DISPATCHED, OCR-001 READY_FOR_REVIEW, implementation_review READY_DISPATCHED with high/sol/high, live_authorized=false. The older tasks.REVIEW-OCR-001 WAITING_IMPLEMENTATION entry is historical; the specific implementation_review and direct activation establish this review's scope. PM remains sole shared writer and handles acceptance/adoption.

The adopted 30357-byte contract is fixed. Previous ACCEPTED_CONTRACT_PREPARATION_ONLY and R08-ARCH-OCR31210-001 CLOSED remain closed; this is not a contract re-review. Acceptance covers pure source and attributed synthetic evidence only, not actual runtime preparation, execution permission, authenticated observations, native qualification or product acceptance.

## Exact reviewed inputs

Paths are relative to the root above. All nine submission/input pins and all14 manifest evidence pins matched independently in read-only verification (76a049, exit0). Each checked file was regular, with nonreparse ancestors through its volume root, before reading/hash comparison.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| worker/ocr/preparation_guard.py | 20910 | 18bd7a2496a9122dd04e516cdb30dbbe7c2c981262804253949a2931e781a294 |
| tests/ocr/test_preparation_guard.py | 30768 | ab925fb9df7f5affc7072dea9e535d44c4cbf6b2e221ce064f17f9540021f248 |
| tests/ocr/preparation_guard_fixtures.py | 11065 | 533c7457e8c4febe68253839d8aeddd2128ca08e4adfaf8169dd60f1be4cde3f |
| docs/architecture/ocr31210-candidate-preparation-20261009-01.md | 30357 | 3dd2f191eed9288decfee9cf5975afc69bbb9287e998a7d677053ec7f37f1d0f |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| .orchestration/handoffs/PM-ocr31210-guard-implementation-20261009-01.md | 5014 | a4fcd07c33225899f8005cdad864bfa4c17f8974020e5f70b9b1f9515f9421a6 |
| .orchestration/reports/OCR-001-05-prototype-ocr31210-guard-20261009-01.md | 10222 | 5aeefadf5597dc3edb462964680e8b5a7b3333288dde2a669f7fd1fbc224756a |
| .orchestration/handoffs/OCR-001-05-prototype-ocr31210-guard-20261009-01.md | 4916 | 9ce45b44a8a802d0e119f311df393a2b0629e4d1e3eb28027049b3d3c2c64a11 |
| .orchestration/reports/OCR-001-05-prototype-ocr31210-guard-20261009-01/evidence-manifest.json | 3281 | 465a63a6457dc65c3bea71e9ffedda775cf783bd284e3d3433841da95ef047cd |

The sealed manifest lists all14 checked evidence files: source/fixture/contract/policy/activation snapshots, original and corrected test snapshots, both attempt JSONs/logs/XMLs, and verification.json. Original test30492/5d4446355ecdae9218f842cb6f99fb3e8d04f314593ed3417849f68e4ba88de6 remains intact. Corrected snapshot matches the live final test; source, fixtures and fixed inputs match the attempt snapshots. No evidence was overwritten.

## Independent source and oracle inspection — PASS_STATIC_REVIEW

Full production source, final test, fixture, accepted contract, owner pair, attempt records and logs were read. Both XMLs were parsed and their exact39 oracle names compared with contract-01..39. This is independent inspection, not independent evaluation/test execution.

| Contract area | Implementation and test/evidence assessment |
| --- | --- |
| Global structural safety | _keys requires exact builtin dict and str keys; nested predicates reject subclasses/untrusted hooks, nonbuiltin values, extra keys, invalid enums, boolean-as-integer and malformed Fact state/value/source_ref. _nodes_shape rejects duplicate case-insensitive subjects globally, including later supplied records. Finite schema checks do not recursively traverse arbitrary caller structures. Stage/container shape is global. |
| Phase/null precedence | _post_shape allows declared null unions without deriving nullability from result. evaluate_preparation first validates global shape and fixed identity/paths, then pre, created, installed in order. _post_check checks ref/cycle binding and action result before conditional null requirements, then deeper postdata. Failed/unconfirmed/nonobserved result stops postdata checks. Malformed non-null later Fact still yields global INPUT_INVALID. |
| Literal39 oracle | ORACLE has explicit stage/verdict/reasons/next_step, with output constants independent of guard constants. Fixtures use literal contract pins and explicit ancestry, not _expected_nodes. Rows15 ARM64/bits32 and17 count73 variants are included. assert_plan compares full output, actual false booleans, repeat calls, deep input preservation and reversed node order. Rows37/38/39 are exactly DENIED:pre.target / INPUT_INVALID:input / CREATE_FAILED:created.result respectively. |
| Canonical paths/ancestry | _path_valid validates canonical C:/ components, reserved stems, forbidden characters and nonrepair rules; _same only performs validated ASCII case-insensitive equality. Fixed11 roles reject siblings/protected-layout substitution. _expected_nodes includes drive root, project/source/launcher/wheel parents and required files, plus candidate/Scripts/cache and candidate executable post-create. No runtime filesystem resolution. Unexpected subjects yield set errors, not expanded observation scope. |
| Collision, alias and continuity | OBSERVED pre.target yields collision only; DENIED/UNKNOWN are not absence. Required nodes enforce kind, path/resolved binding, nonreparse labels and FILE1/DIRECTORY-null hardlink count. _aliases detects opaque object-id duplication, choosing fixed nodes/layout group subjects. Old observed mandatory nodes, cache parent and leaves must retain presence/identity; former missing cache/leaf may become observed. A missing cache parent with present cache child blocks. Tests cover parent disappearance/change, leaf unchanged/changed/missing/new and cross-node/leaf aliases. |
| Runtime/pins/result binding | Exact CPython3.12.10/Windows/AMD64/64, executable/prefix, false site-packages and shared base-prefix continuity are enforced. Action operation/executable/target/cycle and distinct snapshot/parent refs bind before result acceptance. Both ownership and termination must be confirmed. Lock/wheel summaries and installed74/zero mismatches match fixed constants; these checks authenticate nothing. |
| Determinism and false-action boundary | _plan emits fresh canonical output, sorted/deduplicated reasons and fixed subjects. No hostile caller paths/IDs are returned. No mutation of input is performed; output shares no caller containers. Every branch keeps execute/registered/qualified/available/admission false, cleanup NONE, partial_candidate KEEP_IF_PRESENT and evidence_scope CALLER_SUPPLIED_CONSISTENCY_ONLY. Positive verdicts name separate packets/review, not permission. |
| Purity/integration | Production file has zero imports and no filesystem/environment/platform/process/network/time/random/native/installer/registry access or callback. Tests direct-load only new pure source/fixtures, avoiding worker package imports without changing exports. Static AST and open/import trap tests are present; their execution results below remain Owner evidence. No new registry/profile/admission integration exists in this source. |

## Owner test history — attributed, not reviewer executions

Owner fixed-purpose cycle is exhausted:2/max2. Both invocation records report synchronous completion, separate shell PIDs and nonoverlapping intervals. No additional execution was necessary to complete this source/evidence review; reviewer evaluator/pytest/native/live invocations **0**. No cycle reset, alternate runtime or permission retry.

Saved exact Owner command, NN=01 then02, cwd root:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr/test_preparation_guard.py --junitxml=.orchestration/reports/OCR-001-05-prototype-ocr31210-guard-20261009-01/pytest-NN.xml
```

| Owner attempt | Recorded interval KST / PID | Saved result independently inspected |
| --- | --- | --- |
| 01 | 22:13:52.2182023–22:13:54.0682565 /53928 | 201 PASS,1 FAIL; exit1;202 XML cases;0 errors/skips;all39 oracles without failure |
| 02 | 22:14:52.6806467–22:14:53.8579600 /43956 | 202 PASS;exit0;202 XML cases;0 failures/errors/skips;all39 oracles without failure |

Attempt01 failure `test_evaluation_never_reads_or_writes_files`: the original harness installed builtins.__import__ trap before monkeypatch.setattr(io,"open",...). Pytest's own setattr imported inspect and hit the trap before evaluate_preparation. Log/XML stack and original source agree. The only diff moves io.open trap before import trap, scopes invocation to the traps, and checks full output/input/actual false flags after restoration. Source/fixture/literal expectations are unchanged. This correction does not weaken production semantics; dedicated assert_plan tests still check repetition/reordering. Both failure and successful correction remain primary history, not rewritten as an initial PASS.

## Actual reviewer commands and results

- Get-Location and targeted Get-Content -LiteralPath/-Raw/-Encoding UTF8 for the exact files above, role08 and handoff template: source/evidence inspection completed. Initial directory discovery `rg --files .orchestration -g '*state*' -g '*STATE*'` returned exit1 with access-denied on unrelated historical temp directories; no denied target was retried or explored. Live AGENTS was subsequently read completely in the normal readable project scope.
- Shared4 q0_management_preparation JSON-line projection using Get-Content/ConvertFrom-Json: four matching current implementation activation records confirmed (839aed). Early broad search output was truncated; final narrow projection resolved the needed current facts.
- Exact source/contract reads:05d0a3 and8ba8e9; full tests081b65; full fixture/manifest3d4385. No Python import/evaluation was executed by reviewer.
- `git diff --no-index -- .orchestration/reports/OCR-001-05-prototype-ocr31210-guard-20261009-01/test_preparation_guard.py .orchestration/reports/OCR-001-05-prototype-ocr31210-guard-20261009-01/test_preparation_guard-attempt02.py`: exit1 means the displayed expected harness-only difference, not a failed test (839aed). No Git write/commit/push.
- Read-only 76a049 verification: Get-Item regular/full-ancestor nonreparse, [IO.File]::ReadAllBytes, SHA256.HashData/ToHexString and exact byte/hash comparisons for9+14 pins; PASS. [xml]Get-Content, explicit contract-01..39 name comparison using Compare-Object, suite/actual testcase counts and failure extraction: PASS evidence consistency. New own report/handoff absence confirmed before creation.
- Reviewer behavioral tests, AST execution, guard import, pytest rerun, actual preparation/native/host/model/wheel inventory/DB/Docker checks: **NOT_RUN**, outside this review or unnecessary with source/evidence sufficiency and exhausted Owner cycle. Saved202 PASS is never called independent execution PASS.

## Changes, limits and next action

Only this new reviewer report and matching own handoff are written. No owner source/test/evidence, contract, older reviewer files or shared state is modified. No deletion was needed. No install/download/venv/modelcopy/denied metadata/archive read/native OCR/inference/service/ACL/admin/ExecutionPolicy/account/commit/push/deploy.

Remaining findings `[]`; remaining real preparation/observation/authorization and native/product work remains separate. Old UNKNOWN/denials/consumed grants, remaining live authority0, DBownership UNKNOWN, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN and pause-on-user-action policy are preserved.

PM should intake this exact final pair and adopt ACCEPTED_PREPARATION_IMPLEMENTATION_ONLY in its own state. This review does not activate another role or issue a creation/install/native packet. Final pins will be verified after writing and delivered once under existing human coordination authorization. Delivery success, PM intake/adoption and subsequent execution/completion are separate states; unrelated historical transport diagnostics do not replace this result.
