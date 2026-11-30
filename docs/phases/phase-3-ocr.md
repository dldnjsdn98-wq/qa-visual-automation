# PHASE 3 — OCR / Verification

Status: **COMPLETED (Windows Real Runtime & Isolated PG/Web Verified — 2026-11-30)**
Entry gate: PHASE 2 ACCEPTED.
Flow: Screenshot → OCR text / bounding box / confidence → Expected Strings → exact / normalized / fuzzy → result.

## Required acceptance
- **AC-P3-01 (PASS)**: Multilingual OCR preserves text, bounding boxes and confidence
- **AC-P3-02 (PASS)**: Exact, normalized and fuzzy matching tested on multilingual fixtures
- **AC-P3-03 (PASS)**: Config thresholds: >=95 PASS, >=85 and <95 REVIEW, <85 FAIL
- **AC-P3-04 (PASS)**: Verification results visible in Web with repeatable evidence

## 2026-11-30 Real Execution Verification Summary (Windows + Docker PG 17)

### 1. Multilingual Real OCR & Verification (`AC-P3-01 ~ AC-P3-03`)
- Runtime: `.pytest_cache/phase3-ocr-05/windows-venv/Scripts/python.exe` (`PaddleOCR 3.7.0`, `PaddlePaddle 3.3.1`, `RapidFuzz 3.14.6`, `OpenCV 4.10.0`) + `QA_OCR_MODEL_ROOT=.pytest_cache/phase3-ocr-05/model-cache/official_models`
- Command: `windows-venv/Scripts/python.exe -m unittest tests/ocr/test_real_runtime_ac_p3.py tests/ocr/test_normalization_matching.py tests/ocr/test_geometry_profiles.py -v` → **21 passed / 0 failed / 0 skipped** (48.20s)
- Regression (`.venv`): `pytest tests/ocr/` → **1,189 passed / 0 failed / 4 skipped** (13.39s)
- Verified locales (`1280x320` valid bbox/polygon, confidence in `[0,1]`, v1 schema valid, 2-run byte-exact determinism):
  - `en` (`unified`): `'HELLO SETTINGS 123'` (conf `0.9999`)
  - `ko` (`korean`): `'안녕하세요 설정 123'` (conf `0.9958`)
  - `ja` (`unified`): `'こんにちは設定123'` (conf `0.9999`)
  - `zh-Hans` (`unified`): `'你好 设置 123'` (conf `0.9597`)
  - `zh-Hant` (`unified`): `'你好 設定 123'` (conf `0.9372`)
- Verified matching & thresholds: `EXACT` / `NORMALIZED` (NFC/NFD, fullwidth space, NBSP, CRLF) / `FUZZY` across all 5 locales; exact boundary `>=95.0` PASS (`95.0%`), `85.0~<95.0` REVIEW (`94.74%`, `94.44%`, `85.0%`), `<85.0` FAIL (`84.21%`, `NO_MATCH`), custom thresholds, and `UNVERIFIED` (`MISSING_TRANSLATION`).

### 2. Backend DB, Real OCR Runner & Containment
- Isolated PostgreSQL 17 suite (`backend/tools/run_postgres_tests.py` across `test_ocr_api`, `test_ocr_constraints`, `test_ocr_jobs`, `test_ocr_migrations`, `test_ocr_runtime_db`, `test_ocr_admission`): **83 passed / 0 failed / 0 skipped** (8.36s, Alembic `0001`~`0004`, user DB untouched).
- Real Windows OCR runner integration (`QA_OCR_REAL_RUNTIME_TEST=1` + `QA_OCR_PYTHON` + `QA_OCR_MODEL_ROOT` on `tests/backend/test_ocr_runtime_integration.py`): **1 passed / 0 failed / 1 skipped (Linux-only)** (8.25s).
  - Real Windows `JobObject` containment (`ActiveProcessLimit=1`, `HARDWS_MAX <= 2GiB`, `JobMemoryLimit <= 2GiB`, peak ~687 MiB, `runner_quarantined=False`, `child_stopped=True`, `receiver_alive_after_cleanup=False`) verified without `containment_unavailable` skip.
- Fixed defects & regressions:
  - `backend/app/workers/ocr.py`: added validated optional `QA_OCR_PYTHON` resolution (non-symlink/non-reparse, venv `Lib/site-packages`, fail-closed).
  - `backend/app/workers/ocr_source.py`: added Windows-only (`os.name == "nt"`) best-effort child subprocess probe guard (`_ChildSubprocessDisabledError`, mapped to `ENGINE_INTERNAL_ERROR` before generic `OSError`) so PaddlePaddle 3.3.1's `where ccache`/`where nvcc` import probes do not trip `ActiveProcessLimit=1` while preserving kernel `JobObject` (`ocr_containment.py`) and Linux `dpkg-query` verification. Verified by `tests/backend/test_ocr_source_read.py` (**26 passed**).
  - `backend/tools/run_postgres_tests.py` & `tests/backend/test_ocr_runtime_integration.py`: fixed duplicate pytest args and OS-specific `native_packages` expectation.

### 3. Web UI Live Integration & Repeatable Evidence (`AC-P3-04`)
- Real OCR + Web production verification: `tests/frontend/run_integration.py --verify-ocr-web --isolated-postgres` → **PASS**, evidence saved at `.orchestration/reports/FRONTEND-OCR-VERIFY-001-04-evidence.json` (`2026-11-30T12:40:42Z`, profile `paddleocr-korean-medium-windows-amd64-cpython312-v1`, digest `00300d2a...c679`).
  - Verified 4 real OCR runs: ① idempotent replay (`202`/`200`) + `PARTIAL_UNVERIFIED` (`recognized` PASS / `empty` EMPTY_EXPECTED / `missing` MISSING_TRANSLATION), ② rerun after catalog mutation (`SUCCEEDED`/`FAIL`, old `/expected` snapshot byte-exact immutable), ③ persisted processing failure (`FAILED`/`verification_status=None`/`INPUT_HASH_MISMATCH`, source restored), ④ `NO_EXPECTATIONS` (`UNVERIFIED`), plus Phase 2 source byte/hash/metadata round-trip and clean teardown (`web`, `api`, `database: dropped`, `postgres_container: removed`).
- Live browser visual verification (`http://127.0.0.1:3001`, 2026-11-30): **PASS** across all 4 live URLs (`list_url`, `detail_url`, `rerun_url`, `failed_run_url`) with **0 console errors, 0 failed network requests, visible screenshot PNG (`1280×320`), OCR region (`안녕하세요 설정 123`), `PASS`/`UNVERIFIED`/`FAIL` item distinctions, mutated rerun snapshot, and `FAILED` + `INPUT_HASH_MISMATCH` alert clearly separated from quality `FAIL`**, followed by clean server/DB/Docker teardown.
- Live TypeScript API contract integration: `tests/frontend/run_integration.py --isolated-postgres` → **2/2 PASS** (exit 0, isolated DB & container removed).
- Frontend quality checks (`frontend/`): `npm.cmd run typecheck` **PASS**, `npm.cmd test` **584 passed / 0 failed** (17 files), `npm.cmd run build` **PASS**.

### Scope Notes / Remaining Environment Items
- Linux real-runtime test (`test_real_runner_atomically_commits_ocr_and_verification_results`) is `NOT_RUN` on this Windows host.
- `run_integration.py` starts `next start` with `output: "standalone"` (emits a Next.js standalone warning in `.web.log` while serving HTTP 200); minor narrow-table word-wrap cosmetic items at 1280×800 are non-blocking.
- Phase 4 (`agent/visual_automation/`) remained untouched during Phase 3 completion.

---

## Historical Exit & Assignment Log (Pre-2026-11-30)

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.



## Current assignments

See `.orchestration/handoffs/PHASE-3-activation-01.md` for scope, dependency, completion and verification requirements. Existing02/05/03/04/08 role tasks received instructions; delivery is not completion.

| Task | Owner | State | Requested model |
| --- | --- | --- | --- |
| ARCH-OCR-001 |02|DONE / ACCEPTED|gpt-6-astra / medium|
| PREP-OCR-001 |05|DONE|gpt-5.6-sol / high|
| PREP-BACKEND-OCR-001 |03|DONE|gpt-5.6-sol / medium|
| PREP-FRONTEND-OCR-001 |04|DONE|gpt-5.6-sol / medium|
| REVIEW-OCR-PREP-001 |08|DONE|gpt-5.6-sol / medium|
| REVIEW-ARCH-OCR-001 |08|DONE / ACCEPTED|gpt-5.6-sol / high|
| OCR-001 / BACKEND-OCR-001 |05 /03|READY: qualification/integration gates apply|gpt-5.6-sol / high|
| FRONTEND-OCR-001 |04|READY: live integration after03/05|gpt-5.6-sol / medium|
| REVIEW-OCR-001 |08|BLOCKED: final matching submissions|gpt-5.6-sol / high|

AC-P3-01..04 remain NOT_RUN. Actual model unverified. Phase2 acceptance and all historical evidence preserved; Phase4 not activated.

## Latest checkpoint: revision2 runtime resume

Revision2 exact478fafdcf7d3876f9437137e382d41872f100dad40206a280da7551283e8dd44 independently ACCEPTED. PM verified Reviewer report/handoff and latest Backend owner submission.03/05 runtime qualification/integration resumed; both new execution turns observed. Frontend implementation READY_FOR_REVIEW; FRONTEND-OCR-VERIFY-001 remains BLOCKED pending matching qualified Backend/OCR. Final REVIEW-OCR-001 remains BLOCKED. All Phase3 AC NOT_RUN. Owner Backend167/default189/focused41 are owner evidence, not PM reruns. See `.orchestration/handoffs/PHASE-3-runtime-resume-01.md`.
