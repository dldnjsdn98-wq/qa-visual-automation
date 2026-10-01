# Independent realrunner16 preparation review

Disposition: **PASS_STATIC_PREPARATION_ONLY / NOT_EXECUTABLE**. The packet is safe and sufficiently concrete for PM/Architect to decide the lifecycle/instrumentation scope. It is not a runnable qualification wrapper. Execution remains **BLOCKED_LIFECYCLE_OWNERSHIP** and blocked by the other prerequisites below. Filling null inputs or supplying approval-looking hashes cannot remove the renderer's permanent block.

Authority: `.orchestration/handoffs/PHASE-3-realrunner-packet-prep-01.md`. Reviewer read full conftest and relevant configuration/app/DB/test source, all listed preparation documents and the wrapper, and performed stdlib-only AST/JSON/hash comparisons. No wrapper/product/test import or invocation, tests, collection, Docker, runtime, DB/model probe, ACL operation or product write. Only this new review is authored. Requested Mill Sol/high configuration is unverified.

## Exact reviewed files

All paths are `.orchestration/reports/BACKEND-OCR-001-realrunner-` plus the basename below. SHA256 refers to raw bytes.

| Basename | Bytes | SHA256 |
|---|---:|---|
| wrapper-16.py | 10394 | 3206c18ca8bf0a6657552518f5fb257d7178b742294be2ba5d73c4ef81fe72ad |
| input-schema-16.json | 1728 | 70e514a1e9a9c1ad8f5c0e6eb32c16a59d1747dcc7329223777a9cc5e61df699 |
| inputs-16.json | 406 | e811e28a4904fb52730fb01767762bcafec8c38660110348b212009664cc6198 |
| lifecycle-16.md | 11540 | fb1abe66fea3ac0f0715409f522ec82d84ace6dd313c18c2e9cdd0957656f13a |
| inventory-16.json | 94169 | 13410499bea87b77f6a21afdbe4377519641a49dd7e2a143f9f103eac840dc6d |
| inventory-16.md | 10196 | bad9a4ecb4ab4690287fb340d99b88792017c0bf3c8cf896b79bc2cd41f144a4 |
| static-cases-16.json | 20615 | 1e600ebc856237abe663e42f34656700d4584294cc7f1fc9d24158241efe3b45 |

Additional frozen parent artifacts read in full before this review was finalized:

| Basename | SHA256 |
|---|---|
| packet-16.md | 8b5c113066cd620c1f19c20b968ad0f418bf932417f01ae66c1375d7b57f2091 |
| parent-static-checks-16.json | 3799f357adbaa140e6b67dc870324d2656735da7adb7879b047eb4d7d8ebb53f |

The packet says PREPARATION_COMPLETE_PENDING_INDEPENDENT_REVIEW and NOT_EXECUTABLE, explicitly retains the unchanged-fixture blocker, and labels commands/deadlines as proposals. No false runtime READY or successful execution claim was found. Its statement that no unlimited wait is proposed describes policy; the renderer does not enforce it. Parent checks state STATIC_SYNTAX_AND_BINDINGS_PASS_ONLY, zero tests and no renderer execution/import; their input hashes agree with this review. These checks do not demonstrate lifecycle enforcement or schema-validator behavior.

## Renderer and exact scope

AST parsing succeeded without importing or evaluating wrapper functions. Imports are argparse/hashlib/json/pathlib/re/sys only. Static reading finds no subprocess, shell, socket, Docker API, DB API, model access or runtime branch. Source checking reads pinned permitted files; model/evidence input paths are syntactically checked, not probed. The renderer prints JSON and returns2 after a valid render; handled input/source failures also exit2. Argparse help can exit0, which is CLI help only and never a preparation/runtime PASS. No behavior was dynamically tested.

The fixed image is `sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51`. The sole proposed node is `tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results`. Full conftest remains enabled. The argv is an array, not a shell string; it includes disabled cacheprovider, empty addopts, legacy JUnit and --tb=no, with no broad suite or fallback node. Docker templates retain exact image,2GiB memory and memory+swap (no extra swap), read-only model bind, owned-container scratch/storage and a separately approved network. These are templates, not an enforced lifecycle or executable recommendation.

Profile ID is `paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1`; expected canonical digest is `89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed`. This literal is not independently recomputed through a product canonicalizer. Raw profile-file hash is a different identity by design. A future result must bind the observed profile explicitly; the Linux test's expected_digest argument is None, while its synthetic admission provider pins the profile for API/runner admission. `isolated-qualification/test-only` is not production authority.

## Source closure

Independent checks matched all117 inventory file sizes/raw/LF hashes to current source and raw context13 identities. The115 inherited pairs match pins13; extras are exactly alembic.ini and test_ocr_runtime_integration.py. Wrapper INVENTORY16 matches the frozen JSON hash. Schema required/property keys, input keys and wrapper KEYS agree. No source normalization occurred.

The conservative closure contains full backend source/migrations, worker adapters/profiles/schemas/locks, conftest, runtime Japanese fixture, package initializers and pyproject. Full conftest imports app/config/DB and constructs a global engine before fixtures; client/catalog then create real storage and database records. The extra integration test and Alembic root configuration are required and covered. The inventory is source evidence, not image-internal117 verification, third-party runtime inventory or actual model access. Wrapper verifies raw bytes for all117 and LF directly for inherited115; exact raw matching of the two extra files fixes their bytes, and this independent review additionally checked their LF hashes.

## Ownership and deadline proposal

The unchanged fixture independently chooses its UUID, dispatches CREATE before its try/finally and drops WITH FORCE without external ownership attestation. The renderer explicitly marks its proposed DB name as not enforced by that fixture. There is no hidden monkeypatch, fixture substitution or claim that an outer command repairs this gap.

Lifecycle proposal correctly requires intent publication before dispatch, server identity/exclusive lease, acknowledged CREATE plus OID/owner/nonce-marker readback before migrations, and quarantine for reply loss or marker/journal uncertainty. Existing-name failure cannot become owned. Before DROP it requires the same server/name/OID/owner/nonce, retained exclusivity across check/drop and terminal/disposed owned writers. It separates DROP acknowledgement/absence/uncertainty, retains original and cleanup errors, forbids blind retries and prefix cleanup, and preserves evidence before exact container removal. An independently owned watchdog/lease-holder is explicitly missing; a finally block is not presented as surviving supervisor death.

The optional qualification fixture branch and journal helper are a minimal design proposal, not an applied patch or reviewed implementation. Choosing them requires separate PM/Architect scope approval, exact proposed code, focused validation and new source/image or explicitly approved overlay provenance. Exact unchanged932/full-current-conftest therefore remains HOLD.

Proposed setup120 + productive300 + teardown60 + evidence30 + recovery90 equals outer600 seconds, with one monotonic budget, control calls at most15 seconds and stop grace10 within recovery. Setup allowance is an explicit unmeasured policy, not a startup guarantee. Phase transitions, long wait supervision, SQL/lock deadlines and watchdog enforcement are not implemented. The template named wait_bounded is not itself bounded. These remain declared execution blockers rather than preparation defects.

## Credentials, inputs and evidence

The closed input set has no password field. Fixed argv provides POSTGRES_PASSWORD by environment-variable name only; renderer neither reads nor prints its value, reads an env file, nor inspects Config.Env. Supplied DB endpoint/role/model/evidence paths are intentionally rendered nonsecret configuration and must not contain credentials. Database settings must be explicit before imports; DATABASE_URL is not the application's setting. Missing runtime credentials cannot fall back to empty/default settings. Inherited image PATH/locale and child runtime package checks remain future attestation responsibilities.

All non-version values in frozen inputs are null. Approval/model/server digest strings would be syntax-checked claims only, not verified authority. Model access, DB server/role/lease, DB-only egress, fresh mount separation, approved restricted evidence sink and secret provisioning remain unresolved. Docker network attachment and profile network_allowed=false do not prove network isolation. Lifecycle accurately warns that --tb=no cannot prevent secrets in raw output; retention/publication policy must be concretely reviewed before execution.

The preparation parser is not a hardened arbitrary-input runtime boundary: load_json has no file-size bound, schema JSON is not invoked by the wrapper, and path/schema semantics are supplemented by handwritten validation. Such properties must be addressed or explicitly bounded before any successor runtime implementation. They cannot produce execution here and are not blockers to this frozen trusted-input preparation review.

## Static cases and documentary caveats

All29 cases are authored PROPOSED_NOT_RUN, not passing tests. Their malformed-input, scope, publication, reply-loss, cleanup, redaction and verdict requirements are useful acceptance proposals, not implemented behavior. The sidecar's statements that wrapper/ancillary deadlines were unavailable describe its earlier authoring context; the current parent packet supplies proposed deadlines and templates, but not enforcement. Its redact-before-persistence proposals and lifecycle's restricted-raw-sink option need one explicit future retention policy; neither is implemented or approved by this review.

The sidecar records a historical14 manifest-reference discrepancy (plan15's5c66f009 prefix versus review14's ec8262ae prefix). This review does not infer drift or re-audit historical14. No such manifest binds the renderer's source gates. Parent must reconcile any exact historical reference it reuses in final packaging; this preparation PASS does not certify the unreviewed final manifest or resolve that caveat.

## Decision and remaining gates

No author correction is required for preparation-only safety. The packet supports the concrete PM/Architect choice: retain unchanged-fixture HOLD, or separately authorize ownership instrumentation and its implementation review. It cannot become executable by signatures/credentials alone. Model/DB/network/evidence prerequisites, inner source/runtime attestation, lifecycle implementation and final Architect/PM runtime authorization remain mandatory blockers.

Actual tests, fake cases, renderer invocation and runtime checks: **NOT_RUN by reviewer**. Historical279/14/service/fencing/parentOOM evidence is neither repeated nor promoted. UNVERIFIED/NO_EXPECTATIONS is not Korean/Windows/Web/allAC or production admission;300s/2GiB settings are not timeout-exhaustion or stress proof. Windows3/historical cleanup2/04/08/admission/allAC holds remain unchanged. Actual model use is unverified.
