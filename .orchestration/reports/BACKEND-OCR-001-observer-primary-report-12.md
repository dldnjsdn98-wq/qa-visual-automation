# Primary observer focused validation12

Status: PASS_PRIMARY_HOST_FOCUSED. One invocation, 24 passed, 1 deselected, exit 0. JUnit records 24 tests, 0 failures, 0 errors, 0 skipped. Stdout elapsed 0.13s; JUnit suite time 0.092s. Actual model unverified (requested reused Sol/high).

Authority: PHASE-3-observer-focused-validation-01.md READY and user's sole PRIMARY executor instruction. The historical UNAPPLIED/HOLD comments in the applied test are superseded by this explicit validation authority; no source comments or product files were changed.

## Preflight and boundaries

Read the READY handoff, AGENTS.md, application11 manifest/review, full focused tests and containment test, shared environment helper, production containment import surface and package initializers. Manifest11 raw SHA256 verified ebc8c81d093ea047aac9cdb8a0ea1243e1f83ce0e057f73a541f03af114274f3. Independent applied review SHA256 verified 5a494d1a915d51538bc98060e14e9b54a45199af38ea3c688115267126eedd72. All four applied files matched manifest11 raw and LF hashes before execution and remained identical after execution; exact pairs are in before-hashes.json and after-hashes.json.

The focused module imports stdlib and pytest at module scope; runner import is inside the deselected re-export test. Diagnostics lazily import the containment test and assert runner/DB module absence. Shared helper imports only os. Native work in containment modules is deferred to function bodies; embedded child source strings are not executed at import. Package initializers contain no active application initialization.

Primary environment tests replace os.environ with synthetic mappings. Diagnostic parser tests use finite fake readers or BytesIO. Control-flow tests replace launch, native limit, process identity/membership/events, module os/Path/time, and select. Real diagnostic persistence and the existing finish function operate on fake streams/handles; gate-write attempts fail the test. No real /proc/cgroup/native/DB/model operation is requested by the selected paths. Before-launch persistence failure expects no cleanup handle; post-launch failure cases assert one finish/stop/close and no gate release. This is source inspection plus focused assertions, not an independent OS tracing claim.

## Exact invocation and evidence

Working directory: C:/Dev/qa-visual-automation.

Executable: C:/Dev/qa-visual-automation/.pytest_cache/agent-clean-win/Scripts/python.exe

Executable SHA256: 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14.

Arguments: `-B -m pytest --noconftest -p no:cacheprovider -o addopts= tests/backend/test_ocr_child_environment.py -k "not runner_reexport" --basetemp <evidence>/basetemp --junitxml <evidence>/result.xml`.

Evidence directory: `.orchestration/reports/BACKEND-OCR-001-observer-validation-evidence-12/primary/`. Directory was absent before creation; basetemp and invocation metadata were absent before the run. Exact absolute argv is saved in command.json. stdout.txt, stderr.txt (empty), result.xml, result.json, interpreter-metadata.json, interpreter-sha256.txt, lock-versions.txt, before-hashes.json, after-hashes.json and artifact-hashes.json are preserved. artifact-hashes.json hashes the ten other top-level evidence files and excludes itself and synthetic basetemp contents.

Process-only overrides: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 and PYTHONDONTWRITEBYTECODE=1. Removed QA_OCR_NATIVE_CONTAINMENT_TEST, QA_OCR_NATIVE_PRESSURE_TEST, PYTEST_ADDOPTS and PYTEST_PLUGINS. No ambient values copied to logs. No conftest or external pytest plugin autoload; cache plugin disabled.

Invocation started 2026-09-26T02:16:14.0605348Z and finished 2026-09-26T02:16:14.4606224Z. Tool chunk 60a56b returned exit0. No rerun. JUnit SHA256: 6f01640464cc58640d62dd7b9cdc423dd15837b54b8904d82684c180930dcb64. Stdout SHA256: 3a782713a1026b19b6ad43ae03e7c3fff36ba0e8b6e6a32eed6268b61afea6fd. Command metadata SHA256: 7dc0dc9a61230f70128d4fd53813fb928dfd5c96ec376e0e1fcff25cbb5338d6.

## Scope and remaining review

Actual interpreter metadata: Python 3.12.14, pytest 9.1.1, SQLAlchemy 2.0.54, psycopg 3.3.6. Queried through stdlib importlib.metadata without application imports. backend/requirements.lock pins pytest 9.1.1, SQLAlchemy 2.0.52, psycopg 3.3.5. Dependency parity is not established; nothing installed or normalized.

Only this report and fresh primary evidence/temp namespace were written. No product edits, privilege escalation, ACL/security changes, commits, pushes, deployment, native activation or extra test selections. A read-only rg glob produced an invalid filename syntax error during discovery; it was not a permission denial or test attempt.

Separate runner re-export, pure oracle12 and exact native-node collect-only selections were NOT_RUN by this executor. Parent coordinates their distinct executors and independent Mill evidence review. Native headroom, production/profile qualification, AC and model verification remain outside this result. No correction proposal is needed for this passing primary run.
