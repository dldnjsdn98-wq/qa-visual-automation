# Realrunner16 static inventory

Status STATIC_PINS_ONLY; execution HOLD. Requested Sol/high, actual model unverified. Author scope: this report and matching inventory16.json only. Parent owns wrapper/lifecycle and final packet; Architect02/PM own disposition.

## Compiler input

JSON shape: schema_version=1, status=STATIC_PINS_ONLY, files=[{path,bytes,sha256,lf_sha256,group,...}]. It contains 117 current repository-relative files: the complete inherited115 plus two required extras. All115 raw hashes match pins13; all117 raw hashes match saved context13. Current files were read/hash-compared only; neither image nor archive was executed/extracted. LF hashes are informational CRLF replacement hashes, including binary files per pins13 convention; raw SHA256 controls exact bytes. Do not normalize PNG bytes.

Old13 pins source: .orchestration/reports/BACKEND-OCR-001-observer-build-inputs-13/source-pins.json; SHA256 3600a69758a30cd2829c74d5e785538562ddf10d6e06ff5fe23fb923da0e5f40.

Saved context13 manifest SHA256 b564f4f43a0a176515d734bb852f33217cab304759baf2c7bfcd096b2a5ae91f. Its141-member metadata supplies the extra-file historical comparison. Other context test modules are not selected/imported by this node and are not added. The inherited115 is deliberately conservative, not a minimal import closure claim.

| Required extra outside115 | Bytes | Raw SHA256 |
| --- | ---: | --- |
| alembic.ini | 97 | 14ea2e462241366748b491afe0f46a0a16452e4e95a3509e5633d54765b4149c |
| tests/backend/test_ocr_runtime_integration.py | 8897 | 98f7737d2db4c8e624b6d6abac0658c4c5295801238412eabd9a2ae68f2a5fbf |

Already included: tests/backend/conftest.py raw5561e5cd0d490b9385075b9d8a34b725752223ffda695c8bf51c6c610e2da79b; config.py rawa2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28; ja.png rawcdda8d4ffc49236518fe64d4e51361b1694a4e32c0c0b0e7f791eb1b826ede5b (15441 bytes).

## Exact node and dependency closure

Only tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results, one unparameterized Linux case. Full conftest is required. Built-in fixtures record_property/monkeypatch/tmp_path and project fixtures client/catalog/database are used. No import of test_ocr_jobs or its separate database fixture occurs in this node. Root conftest.py and tests/conftest.py were absent at inspection.

conftest imports config, main app, API dependencies, local storage, SQLAlchemy, Alembic, FastAPI/TestClient; main imports all API routers, hence their schemas/services/repositories/models. API catalog setup writes project/build/locale/category/situation. Database fixture migrates through backend/migrations/env.py and versions0001..0004 using supplied connection and alembic.ini. These files, all backend source dependencies, pyproject pytest configuration, worker adapters/profiles/schemas, locks and ja fixture are in115. All registered profiles remain relevant because the API iterates the registry, including unavailable-platform entries. Profile/schema resource reads happen during API/runner work. Third-party dependencies are described by locks/profile; installed image bytes and dynamic imports are not verified here.

Suggested inner argv remains a proposal: python -B -m pytest -p no:cacheprovider -o addopts= tests/backend/test_ocr_runtime_integration.py::test_real_runner_atomically_commits_ocr_and_verification_results --basetemp=<fresh-owned-path> --junitxml=<fresh-owned-file>. No --noconftest; no broad tests/backend positional prefix; no other node.

## Known image, profile and model declarations

Documented immutable image sha256:932ae646c7e8873083724512859bfa89ce0e3c3c7ee1093c6260788d76d66d51, linux/amd64, from activation and saved13 image-inspect stdout. No current Docker query and no14 rehash.

Profile ID paddleocr-unified-medium-linux-x86_64-debian13-glibc2.41-cpython312-v1; required canonical digest89d587ee744e52a53593eae177366efe9b72079d6c0eacecad91c0ec916221ed from PM and test literal. Raw profile file hash0fd9b7c1f70af19fcc46d83403594910acd8eb03e60f43ae4215dc321b69cb3d differs from canonical digest by design. No canonicalizer import was performed. Test's Linux expected_digest argument is None; its injected snapshot pins the expected ID/digest for both API and runner. Parent evidence should bind the observed digest explicitly. Snapshot worker_target/release_id are isolated-qualification/test-only, not production authority.

Model declarations: PP-OCRv6_medium_det and PP-OCRv6_medium_rec, each inference.json/inference.pdiparams/inference.yml. All six declared sizes/SHA256 and package/native-package inventories are copied into JSON from the pinned profile, not read from model storage. They are expected identities only. CPU/fp32/thread_count1/network_allowed=false. Actual permitted host model source, access and six-file presence/identity remain UNKNOWN. Existing container target /models/ocr must receive the separately approved read-only model source; source URLs in profile are provenance, not download authorization.

Real child verifies Python packages and three Debian native package identities. paddle_engine._verify_native_packages calls dpkg-query three times with timeout5 and reads corresponding copyright files. These transient helper subprocesses are genuine future child activity and must not be misclassified as unexpected model download or claimed absent. No such command was executed here.

## Environment boundary

JSON lists proposed explicit parent environment: QA_OCR_REAL_RUNTIME_TEST=1; QA_OCR_MODEL_ROOT=/models/ocr; PADDLE_HOME/PADDLE_PDX_CACHE_HOME=/var/cache/paddle; OMP/MKL/OPENBLAS threads1; PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True; pytest autoload disabled; bytecode disabled. The model mount is read-only while Paddle cache and owned scratch/storage/evidence must be writable. Existing image recipe documents separate cache directories.

Parent DB settings must explicitly supply POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, DATABASE_HOST, DATABASE_PORT; STORAGE_ROOT should be explicitly scoped though client overrides storage to tmp_path/storage. Never serialize secret values or copy the ambient environment. OS PATH/locale/HOME/temp values, if required, must be reviewed explicit image/owned values. Omit native-test flags, pytest overrides, Python injection variables and deployment admission variables. Application config reads backend/.env if present and caches settings; inventory/compiler must not include/mount ambient .env, and all DB settings must exist before import. DATABASE_URL is not the application's configuration input.

Actual child environment is rebuilt by ocr_child_environment.child_environment: scratch TEMP/TMP/HOME/USERPROFILE; thread limits and disabled source check; optional absolute model/cache paths; optional SystemRoot/WINDIR. DB credentials, parent pytest flag and PATH are not copied. -I -S standalone source receives selected site-packages via runner arguments. Parent controlled DB network and child network_allowed=false declaration are distinct: this inventory proves no OS network isolation. Parent wrapper review owns actual egress policy.

## Fixture side effects and observability blockers

database() generates qa_backend_test_<uuid>, obtains admin connection, then CREATE DATABASE before entering try/finally. CREATE acknowledgement loss, interruption, or engine-construction failure can therefore leave an unreported created database; a generated name alone is not creation ownership proof. Name is not durably published before CREATE. No nonce label/ownership attestation is present. This is not repaired in this lane.

After try begins, migration/test failure invokes engine.dispose then DROP DATABASE name WITH (FORCE), followed by admin.dispose. Forced removal terminates connections to that named DB. DROP acknowledgement uncertainty is not reconciled; a DROP exception can bypass admin.dispose. Fixture does not produce an independent cleanup attestation. Existing connect_timeout5 bounds connection setup, not all SQL/lock/DDL work. Parent lifecycle must constrain future cleanup to positively identified newly owned disposable resources and cover uncertain setup, not authorize broad name-prefix cleanup or shared DB reset.

client creates LocalStorage under pytest tmp_path, overrides app session/storage providers, then TestClient/catalog/upload write real DB rows and source files. Override clearing occurs after yield rather than an explicit enclosing finally. Test temp contents are not explicitly removed by this fixture and need parent-owned storage lifecycle. No global reset or user data mutation is authorized by preparation.

JUnit isolated_database_name/profile_digest/elapsed are first recorded only after runner.run_once returns. Setup/CREATE/migration/upload/profile selection failures and observer death can leave none of these properties; final child PID/source hashes/cleanup properties are later success-path observations. JUnit success also does not independently attest post-test DROP completion. Parent needs preoperation identity and retained teardown outcomes without fabricating evidence from missing XML. This inventory does not implement that lifecycle.

Runner asserts300s/2GiB constants and uses actual full runner/child. Success verifies nonempty Japanese OCR regions, durable linked results and API reads, UNVERIFIED/NO_EXPECTATIONS; not timeout exhaustion, memory breach, Korean quality, Windows availability, live heartbeat renewal, parent-death lease recovery or production admission. Startup/settlement/cleanup outer deadlines remain parent-owned reviewed inputs. Model/DB access and exact ownership remain unresolved execution prerequisites.

## Work performed

Only scoped source/document reads, JSON parsing and raw/LF hashing; writes limited to inventory16.md/.json. No application imports, tests/collection, probes, Docker/build/native/DB/model operations, source changes or14 revalidation. Two initial source filename guesses (profile without .profile suffix and engine.py) were absent; corrected via explicit pins13 membership, with no denied-path retry. Report and compiler JSON are preparation artifacts, not execution or acceptance evidence.
