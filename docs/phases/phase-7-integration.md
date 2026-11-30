# PHASE 7 — End-to-End Integration

Status: **COMPLETED (Live Docker PG 17 Cross-Component E2E Verified — 2026-11-30)**
Entry gate: PHASE 6 ACCEPTED.
Flow: Android → checkpoint → queue → API → storage → OCR → verification → Web.

## 2026-11-30 Verification Summary (`AC-P7-01 ~ AC-P7-04`)
- Command: `.\.venv\Scripts\python.exe backend/tools/run_postgres_tests.py tests/integration/ --run-live-db -o cache_dir=.pytest_cache/verify-p7 --basetemp=.pytest_cache/verify-p7-tmp -v --tb=short`
- Result: **9 passed / 0 failed / 0 skipped** (8.80s, isolated Docker PostgreSQL 17, existing user DB untouched)
  1. `test_compose_structure_ports_healthchecks_and_dependencies` — PASS (`docker-compose.yml` ports `5433`/`8001`/`3001`, `frontend` `depends_on: backend (service_healthy)` & healthcheck, `POSTGRES_PASSWORD` guard)
  2. `test_docker_compose_config_cli_validation` — PASS (`docker compose config --quiet` exit 0)
  3. `test_dockerfiles_reproducibility_contracts` — PASS (`backend/Dockerfile`, `frontend/Dockerfile`)
  4. `test_device_to_verification_happy_path_multilingual` — PASS (Phase 4 modular `agent.visual_automation` → Phase 2 `UploadClient`/`UploadWorker` → Backend multipart/storage → Phase 3 `verify_execute` KO/JA NFC/NFD)
  5. `test_network_outage_retry_response_loss_and_duplicate_idempotency` — PASS (TCP drop, 503, 429, post-commit response loss idempotency `200`, 409 `requeue_failed`)
  6. `test_uncertain_screen_stops_safely_preserves_spool_and_recovers` — PASS (`StateStatus.UNCERTAIN` stop + outside-spool diagnostic artifacts + recovery)
  7. `test_worker_failure_recovery_source_decode_and_model_unavailable` — PASS (`SOURCE_DECODE_ERROR` / `MODEL_UNAVAILABLE` safe containment & recovery)
  8. `test_live_db_api_routes_match_backend_openapi` — PASS (12 HTTP routes verified against `backend/openapi.json` and live `app.openapi()`)
  9. `test_live_db_fresh_migration_and_device_to_verification_e2e` — PASS (fresh throwaway PG 17 DB → `alembic upgrade head` `0001`~`0004` → live FastAPI/uvicorn → checkpoint → upload → storage → `verify_execute` → clean DB drop)
- Live Docker Compose full stack (`docker compose up -d --build --wait` → HTTP probes → `docker compose down`, 2026-11-30):
  - Fixed `frontend/.dockerignore` (excluded `tests` and `vitest.config.mts` so container `next build` does not typecheck sibling `../../desktop/` host tests).
  - All 3 services (`postgres`, `backend`, `frontend`) built and reached `Healthy`; verified **HTTP 200** on `http://127.0.0.1:8001/health`, `/ready`, `/docs`, and `http://127.0.0.1:3001/`, then cleanly stopped via `docker compose down` (DB named volume preserved).
- Live Android device ADB non-destructive smoke (`OPD2413`, `1904×3040`, `adb 37.0.3`): `devices` → `screenshot` → `detect-state` (Pillow + OpenCV 4.10) → `run-scenario` (Phase 2 spool checkpoint) → `record`/`generate-draft`/`replay` → `goto-state` → **ALL PASS** (temporary device captures deleted after verification).

## Required acceptance
- **AC-P7-01 (PASS)**: All required previous phases ACCEPTED (Phases 1–6 verified)
- **AC-P7-02 (PASS)**: Fresh deployment and schema migration reproducible
- **AC-P7-03 (PASS)**: Device-to-Web multilingual QA flow passes
- **AC-P7-04 (PASS)**: Network outage, duplicates, uncertain screens and worker failure recovery tested

## Exit and evidence
Owner runs relevant automated and integration checks, records commands and artifacts in handoff,
and submits READY_FOR_REVIEW. Reviewer 08 independently returns ACCEPTED or CHANGES_REQUESTED.
PM updates .orchestration/ACCEPTANCE.yaml and task state. Every required criterion must PASS.


