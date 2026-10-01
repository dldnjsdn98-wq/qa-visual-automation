# Observer secondary focused validation 12

Frozen results: re-export **1 PASS**, one JUnit compatibility warning, 0.98s pytest / 1.422s outer elapsed; pure oracle **12 PASS**, 0.08s pytest / 0.313s outer elapsed. Both exit 0, no failures/errors/skips. Executed 2026-09-26 UTC, once each in fresh subprocesses. Requested Sol/high; actual model unverified.

Authority: PHASE-3-observer-focused-validation-01.md plus executor2 explicit selection. No primary selection, collection-only run, native workload, Docker/build, DB query, model access, product/test edits, or repeat execution. Earlier source denial was not retried; parent application11 is now the actual pinned baseline.

## Preflight and safety boundary

Read exact applied four files and application11 manifest before execution. Re-export test imports config definitions (Settings construction is lazy), installs psycopg.connect denial and synthetic get_settings before importing runner. DB module constructs a lazy SQLAlchemy engine/sessionmaker using synthetic credentials; it does not connect. Runner is imported but never instantiated. Service/repository/model imports define classes/functions; storage import defines ROOT and PIL image limit but creates no storage instance. OCR adapter/provider work is lazy; registry resource reads are inside functions. No native launcher is called by either selected body.

Observed JUnit property **db_connect_calls=0**. This is the test's guarded psycopg.connect counter, not a general system network audit. Oracle selection calls only _l1_oracle with twelve synthetic input cases. Its module imports containment definitions and the os-only environment helper; no conftest or external pytest plugins are loaded under the selected invocation flags. No additional runtime module-inventory plugin was used in this slice.

Each invocation uses approved interpreter -B -m pytest --noconftest -p no:cacheprovider -o addopts= followed by its exact node, unique --basetemp and --junitxml. Exact argv, timestamps, executable/hash/version, environment controls and source pairs are in each command.json/result.json. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 and PYTHONDONTWRITEBYTECODE=1. Removed QA_OCR_NATIVE_CONTAINMENT_TEST, QA_OCR_NATIVE_PRESSURE_TEST, PYTEST_ADDOPTS and PYTEST_PLUGINS from child environment; TEMP/TMP are lane-owned. No ambient environment values logged.

## Evidence

Root: .orchestration/reports/BACKEND-OCR-001-observer-validation-evidence-12/

- reexport/{command.json,stdout.log,stderr.log,junit.xml,result.json,temp/,pytest-temp/}; node tests/backend/test_ocr_child_environment.py::test_runner_reexport_separate_process.
- oracle/{command.json,stdout.log,stderr.log,junit.xml,result.json,temp/,pytest-temp/}; node tests/backend/test_ocr_containment.py::test_l1_shortpeak_oracle.
- secondary-summary.json SHA256 f598f2add1c54f4af3ed1f80a16a06e50b6876ca67fa2ee85994628b75d4a146.
- reexport JUnit SHA256 935c3f45b6244791480d1f0af5bbed06c36b39946154945c7226352cf92ea5e6.
- oracle JUnit SHA256 16c7aefe7a248c2ba92ef82da36496f99e49d42faf6a5d65daf03edde180d03c.

Raw source SHA256 before and after both subprocesses, matching application11:

| Source | SHA256 |
| --- | --- |
| backend/app/workers/ocr.py | b2fed1ebec25069821e3ddcd3f7c7368375dbf810575c232dad005b55a4fd314 |
| backend/app/workers/ocr_child_environment.py | 4329d761e0885c40635abe4eba7c1f99114b7dd5ccfc6bb2a52492cad4d757eb |
| tests/backend/test_ocr_containment.py | 06a18c444f3013e3f0779c7281a0479f9648a158d562dc14c30bdbb021777a09 |
| tests/backend/test_ocr_child_environment.py | 9af76bb156d689ce2b10361f7d689ce08bfcd50a63028e15b9a62f3b55a87068 |

## Environment and limitations

Interpreter .pytest_cache/agent-clean-win/Scripts/python.exe, Python 3.12.14, SHA256 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14; pytest 9.1.1. Metadata read without application imports by capture script. Installed SQLAlchemy2.0.54 vs lock2.0.52; psycopg3.3.6 vs lock3.3.5. Lock SHA25630c023d97b69a0d4e82a449bb88bc0fb542e95bf5c07674215821bd769661352. No lock parity claim.

Pytest warned record_property is incompatible with xunit2; property is nevertheless present in actual saved XML and preserved unchanged. No rerun to silence warning. Results establish focused non-native behavior only, not headroom, shortpeak timing, production/native or AC acceptance. Independent Mill review remains separate.

Read-only discovery encountered access denials in unrelated historical report temporary directories; no retry/access bypass. Two initial read searches used nonexistent lock/glob paths, then explicit known backend lock path was read; no execution failure or test retry occurred.
