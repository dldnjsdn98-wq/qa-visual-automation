# OCR-001 / role05 / prototype-first-cut-20261009-01

Date: 2026-10-09 Asia/Seoul. Status: **READY_FOR_REVIEW (prototype source only)**. Branch / commit: null / null.
Difficulty: high (input identity and truthful dependency/error classification). Requested parent: gpt-6.1-sol/high; actual: unverified.

## Authority and scope

The existing OCR-001 task was explicitly activated by PM01 for a small Windows prototype adapter change. Activation handoff `.orchestration/handoffs/PM-prototype-first-cut-activation-20261009-01.md`: 9664 bytes, SHA256 `e39683b64443cdb67a8ad4dc75e57377c380fd80882b5576940d35b1683dd9e8`. Direct-human authority `.orchestration/reports/PM-prototype-first-cut-20261009-01/user-authority.json`: 2532 bytes, SHA256 `47343729a0edef0a3ea1f8cc2088c2f7caaa524f393c680bef35006b2a62a51a`. Live AGENTS: 14547 bytes, SHA256 `db3867d32248101141797b16c1a37a9b8c907e73a1d1e1c06109d8d94ef9e8eb`. All three hashes were read and matched before implementation. `Get-Location` confirmed `C:/Dev/qa-visual-automation`.

Read role05 prompt, prior OCR-001-05 submission, current registry/schemas/adapters and focused TASKS/ACCEPTANCE/PROJECT_STATE/DECISIONS entries. Existing Phase2 acceptance and explicit prototype activation permit this source work. Full Phase3, native containment/admission and product acceptance remain separate gates.

Claims: `worker/ocr/adapter.py`, `worker/ocr/paddle_engine.py`, new `tests/ocr/test_prototype_adapter.py`, this own report and same-named own handoff. Test evidence is isolated under existing `.pytest_cache/phase3-ocr-05/`. No Backend, frontend, shared pyproject, PM state or other owner's files were edited. Verification source already implements the required interface and matching rules, so it required no change.

## Implemented delta

1. `ocr_execute` validates existing source-facts v1 after byte-size/SHA256 checks and validates existing profile-manifest v1 before canonicalization/engine dispatch. Unsupported language families now fail `ENGINE_OUTPUT_INVALID/OCR`; malformed closed profile structures fail `PROFILE_DIGEST_MISMATCH/OCR` before native execution. Existing hash-first checks and valid fixture `MODEL_UNAVAILABLE` behavior are retained.
2. `_decode` separates numpy/Pillow imports from image decoding. A missing import previously could encounter an unbound `UnidentifiedImageError` while resolving the exception handler, escaping as an internal error. Missing dependencies now return `ENGINE_UNAVAILABLE/OCR`; corrupt images retain `SOURCE_DECODE_ERROR/OCR`, and raster-dimension disagreement retains `INPUT_HASH_MISMATCH/OCR`.
3. Rawls `01a11f7e-4919-7201-ae05-1cc259d5dc9a` completed the disjoint new test file with 14 synthetic regression cases and was closed after parent review. Requested gpt-6.1-sol/medium, actual unverified. Difficulty medium: finite stubbed import/dispatch and input-validation cases. It executed no tests; parent executed the combined cycle. Import guards and dispatch stubs prevent native decoding/inference in the new cases. This support is not independent Reviewer08 acceptance.

No signature, error-code set, schema bytes, registered profile identity/digest, lock, model, image, license or matching threshold was changed. Adapter/profile changes are internal enforcement of existing closed v1 schemas, not a new API contract.

## Backend consumption contract

`from worker.ocr import ocr_execute, AdapterError, load_profile_document`; `from worker.verification import verify_execute`. Current `backend/app/workers/ocr_source.py` already invokes these callables in its isolated, DB-free child.

- `ocr_execute(source_bytes: bytes, source_facts, profile_manifest) -> dict`: source_facts contains `source_sha256,size,width,height,mime_type,locale_code,ocr_language`; use `source-facts` v1 and frozen `profile-manifest` v1. Successful output conforms to `ocr-adapter-output` v1; canonical regions are in `output['regions']`.
- `verify_execute(expected_snapshot, canonical_regions, verification_config) -> dict`: use `expected-snapshot`, `canonical-regions`, `verification-config`, and `verification-adapter-output` v1. Configuration includes `configuration_sha256`, `pass_threshold=95`, `review_threshold=85`, `normalization_version='norm-v1'`, `matching_version='one-to-one-levenshtein-v1'`. Matching uses exact/normalized/fuzzy rational thresholds and one-to-one assignments. Empty/missing translations remain UNVERIFIED; no observed match remains FAIL.
- `AdapterError.code`, `.stage` and `.diagnostic_id` / `.as_dict()` remain the safe error interface. Backend retains its existing wire, persistence and admission validation.

| Windows profile ID | RFC8785 canonical SHA256 |
| --- | --- |
| paddleocr-unified-medium-windows-amd64-cpython312-v1 | 39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916 |
| paddleocr-korean-medium-windows-amd64-cpython312-v1 | 00300d2aebd8097cba3879f8f35cae888c3e7a6b0abd3f426b654e5d7201c679 |

Registry AVAILABLE reflects historical qualified manifest plus OS matching; it is not proof of the current installed native environment, containment or deployment admission. Backend must keep its qualified-release admission gate and unavailable responses. `QA_OCR_ADMISSION_PATH`, `QA_OCR_ADMISSION_SHA256`, `QA_OCR_WORKER_TARGET`, `QA_OCR_RELEASE_ID` are existing Backend-owned admission keys; role05 did not create or modify an assertion.

## Current environment and necessary setup

Only the project's explicit `.venv/pyvenv.cfg`, targeted distribution metadata directory names and presence of relevant environment keys were inspected. No general host/Hyper-V/VM investigation was performed; environment values and user-specific system Python path are omitted.

| Item | Current evidence | Necessary method / risk |
| --- | --- | --- |
| Project Python | pyvenv.cfg says 3.12.10; historical qualified tuple used CPython 3.12.14 | Native validation needs the exact reviewed target environment. Changing/creating a runtime is outside this source task; native packages execute platform code. |
| Test/JCS/image metadata | pytest9.1.1, rfc8785 0.1.4, Pillow12.3.0 dist-info found | Existing project interpreter is used for synthetic tests; metadata alone is not native health proof. |
| OCR distributions | numpy, RapidFuzz, PaddleOCR, PaddlePaddle, PaddleX, opencv-contrib-python dist-info not found in project .venv | Later authorized setup should use reviewed offline payloads with `worker/ocr/requirements-windows.lock`, preserving all exact package hashes/versions. No installs/downloads were attempted. |
| Model root | QA_OCR_MODEL_ROOT is unset; actual model location/integrity for this interpreter UNKNOWN | Later owner configures the approved immutable root containing the three selected model directories; six selected files per profile must pass recorded size/SHA256. Do not acquire/fallback to new models. |
| Cache | PADDLE_HOME unset; current writable isolated Paddle cache UNKNOWN | Later owner chooses an isolated approved cache with normal permissions. No ACL/security changes. |
| Native admission/containment | Current proof not generated; historical fullQ0/native NO_GO/NOT_RUN retained | Requires its own exact authorized runtime evidence and independent review; do not mint admission to make a prototype look ready. |

Direct pins remain PaddleOCR3.7.0/PaddlePaddleCPU3.3.1/PaddleX[ocr-core]3.7.2/OpenCV-contrib4.10.0.84/RapidFuzz3.14.6/RFC8785 0.1.4. The Windows lock is SHA256 `b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6`; Linux lock is `8136db6b61b6d4c25e9d433a701ff8397d620cda89b3f18516ab08839fb1b9d3`. Both OS obligations and prior evidence are preserved.

## Actual validation and execution cycle

Cycle `prototype-first-cut-20261009-01-adapter-matching`: attempt **1 of maximum 2**, completed normally with **exit 0**, no retry or source-counter reset. Exact command from project root:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
& '.\.venv\Scripts\python.exe' -B -m pytest -q -rs -p no:cacheprovider tests/ocr --junitxml=.pytest_cache/phase3-ocr-05/prototype-first-cut-20261009-01/pytest-01.xml
```

Result: **36 passed, 1 skipped in 0.72s**; JUnit: 37 tests, 0 failures, 0 errors, 1 skipped. The skipped `test_pinned_rapidfuzz_matches_integer_distance_contract` explicitly reports RapidFuzz missing in this interpreter; it is not recorded as a PASS. Existing pure-Python matching fallback was tested, not a newly installed/replacement runtime. New 14 cases cover missing numpy/PIL, three corrupt-image exception classes, missing/extra root/nested profile fields, empty MIME/unsupported `fr`, source-hash precedence, all four registered manifests accepted by the existing schema, valid Windows profile reaching stub dispatch, and test-only production exclusion.

Test process was the synchronous project-interpreter pytest command owned by role05; owning shell PID26372, UTC start `2026-10-09T07:13:35.4360792Z`, completion `2026-10-09T07:13:36.9470402Z` (KST16:13). No model/runner child was launched and no residual test session remained. No past CLOSED command/grant was replayed. The tool returned a completed exit code, not a running session.

The fixed source manifest covers 39 `.py/.json/.lock/.png` files under worker/ocr, worker/verification and tests/ocr, including the unmodified registered profiles, schemas, locks and synthetic image fixtures. Post-run byte-count/SHA256 comparison against that same manifest found **0 mismatches**; this was file-integrity inspection, not a second test run.

| Current changed source | Bytes | SHA256 |
| --- | ---: | --- |
| worker/ocr/adapter.py | 3856 | 5b837dca3e39a170de2db32af37f52638f6285ba08aa4252123a05fb8b378e0d |
| worker/ocr/paddle_engine.py | 18609 | 382a16bfbb22a6422a108fe75755c0b428347ad4003582cc0bbf6ddedd1ed543 |
| tests/ocr/test_prototype_adapter.py | 7635 | 79ca0a90b17950c268eabd42c253c74912342defc99e8d0c3763b564a9fd5dd6 |

Saved evidence root: `.pytest_cache/phase3-ocr-05/prototype-first-cut-20261009-01/`.

| Evidence file | Bytes | SHA256 |
| --- | ---: | --- |
| source-manifest.json | 6782 | ac779faec122cc40855cc07988ad09952680614c32c50a4c413eee7978930fff |
| cycle-01.json | 1083 | 1570ea1a8a929866328c1a7c6122ec80a2edd674cabc86585f34c6ec2f7035f3 |
| pytest-01.log | 298 | bd3e2b50b096d01f33b0c86b5e72d5fd125e4736fcb5385a6ba15e80121e15d9 |
| pytest-01.xml | 5681 | ed64a1149f594248e99298184841a6388281b14f50c4bab8f2c7f6afa074d822 |

Actual read/inspection commands included `Get-Location`, `Get-Content -LiteralPath`, targeted `rg` searches, `Get-FileHash -Algorithm SHA256`, `Test-Path`, `Get-ChildItem .venv/Lib/site-packages -Directory -Filter '<distribution>-*.dist-info'`, `ConvertFrom-Json` and XML parsing. The evidence was generated with project-local PowerShell `New-Item`, `Set-Content`, and the pytest stdout capture `Tee-Object`; no installation or inference command was issued.

Native imports/model inference, Backend/DB/browser end-to-end, benchmark, fullQ0/native qualification, operational copy/build/sign/update/rollback and product acceptance: NOT_RUN. Native prerequisites above are unmet; other scopes remain with their owners and review gates. AC-P3-01..04 and AC-DESKTOP-01..08 remain NOT_RUN. Prior owner qualification is historical evidence, not today's PASS.

## Read limitations and coordination

A broad read-only inventory command `rg --files .orchestration/handoffs .orchestration/reports` encountered `액세스가 거부되었습니다. (os error 5)` on existing other-owner temporary directories (native-diagnostic windows-identity-03-mokoyye2; observer primary/basetemp; backend-review-rework-03 *-tmp; REVIEW-UPLOAD-001 rereview *-tmp; R08-WEB-002 review tmp). No repeated read, ACL change, escalation or alternate-runtime bypass occurred. These unrelated directories were unnecessary for the current implementation; specified role05 artifacts remained readable. Missing `backend/app/workers/ocr_runner.py` was a path lookup error, not a permission denial; the actual child source and Backend admission module were read directly.

Backend03 received the current callable/profile/environment information successfully during implementation. Delivery means message delivery only; it does not assert downstream integration, independent review or native execution. Final exact report/handoff hashes are submitted to PM01 and Backend03; Frontend04 receives current truthful readiness for existing API states. Same-named own handoff contains the final report hash. Message delivery is checked separately and does not alter product AC or PM state.

Next owner: PM01 coordinates minimal changed-scope independent Reviewer08 review and Backend03 consumes these exact adapters. Review pending. No commit/push/deploy, install, model acquisition, security/account/ACL change, deletion, DB reset, new chat/automation or later-phase activation was performed.
