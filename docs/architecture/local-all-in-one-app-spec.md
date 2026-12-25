# M5 Local All-in-One App — Architecture & Runbook Spec

Status: M5 source spec (Wave 3). This document describes the implemented structure; it is not a
product-acceptance, native-qualification, or packaging-release record. Verification results live in
the orchestration evidence, not here.

## 1. Goals

- One double-click launch on a developer/QA PC with **no Docker requirement**.
- Electron supervises an embedded PostgreSQL, the FastAPI backend (+ OCR worker), and the Next.js
  standalone web server, all bound to loopback.
- Persistent user data lives in the per-user OS app-data directory; bundled runtimes are read-only.
- Users can see environment health (DB, OCR, paths) and recover (restart backend, migrate OCR cache)
  from the UI.

## 2. Runtime path SSOT — `backend/app/runtime_paths.py`

Single source of truth for all runtime/data paths. Every resolver takes an optional `env` mapping
(defaults to `os.environ`) so tests never mutate process state.

| Mode | Trigger | Data root |
| --- | --- | --- |
| development (default) | none of the managed vars | repo `storage/`, `scenarios/` |
| managed | `QA_APP_DATA_DIR`, `QA_MANAGED_RUNTIME=1`, or `QA_BUNDLE_ROOT` | OS app-data dir (`QAVisualAutomation`; Linux `qa-visual-automation`) |

Key resolvers: `resolve_storage_root`, `resolve_scenarios_root` (`QA_SCENARIOS_ROOT`),
`resolve_qa_runs_root` (`QA_RUNS_ROOT`), `resolve_recordings_root` (`QA_RECORDINGS_ROOT`),
PG data dir (`QA_PG_DATA_DIR`), password file (`QA_DB_PASSWORD_FILE`), `resolve_pg_bin_dir`
(`QA_PG_BIN_DIR`).

OCR resolution order (`resolve_ocr_python_path`, `resolve_ocr_model_root_path`):

1. **env** — `QA_OCR_PYTHON` / `QA_OCR_MODEL_ROOT`. If set but invalid → `missing`, **no fallback**.
2. **bundle** — `$QA_BUNDLE_ROOT/runtime/ocr/{venv,official_models}`.
3. **app_data** — `<app-data>/runtime/ocr/{venv,official_models}`.
4. **legacy_cache** — legacy `.pytest_cache` OCR cache (development auto-detect).

Auto-detected candidates must be regular files/dirs (no symlink / reparse point).

**OCR cache migration** (`migrate_legacy_ocr_cache`) is **copy-only**: it never moves or deletes the
legacy cache. It copies model files into `<app-data>/runtime/ocr/official_models`, refuses
symlink/reparse sources or destination components and overlapping source/destination, skips links
inside the tree, and returns copied/skipped counts and bytes. The legacy Python venv is **not**
copied (venvs are not relocatable); an existing `QA_OCR_PYTHON` is preserved.

## 3. Docker-free embedded PostgreSQL

- `backend/desktop/embedded_postgres.py` — `EmbeddedPostgresSupervisor`:
  `find_postgres_bin_dir` (portable PG under bundle/app-data or `QA_PG_BIN_DIR`),
  `initialize_if_needed` (`initdb` into the app-data PG dir), `ensure_password_file` (generated,
  per-user secret), `start` / `ensure_database_exists` / `stop`. Host must be loopback; port,
  identifiers and link-free paths are validated; `pick_available_port` avoids collisions; output is
  sanitized so secrets are not logged.
- `backend/desktop/all_in_one.py` — `AllInOneOrchestrator` CLI
  (`python -m backend.desktop.all_in_one`):
  `--host` (127.0.0.1) `--port` (8001) `--db-mode auto|embedded|external` `--db-host` `--db-port`
  (5433) `--app-data-dir` `--pg-bin-dir` `--status-file` `--no-worker` `--skip-migrations`
  `--print-plan`. Phases: start DB (embedded or verify external) → `alembic upgrade head` → backend
  + OCR worker. Each phase is written atomically to the JSON `--status-file`.
  `auto` decision order: adopt our own embedded instance if binaries exist and its `postmaster.pid`
  is present → use an already-listening external PostgreSQL on the DB port (unless
  `QA_DB_MODE=embedded`) → start embedded PG if binaries exist → otherwise fail with
  `EMBEDDED_PG_BINARIES_MISSING`. In embedded mode, if a foreign server owns the preferred port the
  embedded instance moves to the next free port. Startup failures surface as
  `EXTERNAL_DB_UNREACHABLE` / `EMBEDDED_PG_START_FAILED`.
- `scripts/prepare-portable-pg.ps1` — stages portable PostgreSQL binaries
  (`-Version` default `17.6-1`, `-ZipPath` or `-Url`, `-ExpectedSha256`; unverified downloads require
  explicit `-AllowUnverifiedDownload`; `-Force`, `-SkipVersionCheck`, `-DryRun`).

## 4. Electron all-in-one supervisor

- `desktop/main/runtime-supervisor.ts` — `DesktopRuntimeSupervisor`. Phases:
  `idle → starting-db → starting-backend → starting-web → ready`, plus `restarting`, `stopping`,
  `error`. Picks loopback ports, spawns:
  - **backend**: bundled Python running `backend.desktop.all_in_one` with `QA_APP_DATA_DIR`,
    `QA_MANAGED_RUNTIME=1`, `PYTHONUNBUFFERED=1` (`ELECTRON_RUN_AS_NODE` removed);
  - **web**: Next.js standalone `server.js` with `NODE_ENV=production`, `HOSTNAME`, `PORT`,
    `NEXT_PUBLIC_API_BASE_URL`, `NEXT_TELEMETRY_DISABLED=1`. When no separate Node is bundled the
    Electron binary runs it with **`ELECTRON_RUN_AS_NODE=1`**.

  Spawns use `shell: false`, `windowsHide: true`, per-child logs in `logsDir`; readiness is HTTP 200
  probes raced against early child exit. `restartBackend()` restarts only the backend (concurrent
  calls coalesce) and keeps the web server.
- `desktop/main/app.ts` — window lifecycle: shows a **splash** (data-URL HTML built from the current
  status) during startup, loads the web URL when ready, shows an **error/recovery** view with
  retry on failure, and stops children on quit. Registers IPC handlers
  **`qa:runtime-status`** and **`qa:restart-backend`**.
- `desktop/preload/app.ts` — sandboxed preload exposing `window.qaDesktop`
  (`apiBaseUrl`, `getStatus`, and with runtime controls `getRuntimeStatus` / `restartBackend` bound
  to the fixed channels; frozen object). `ManagedRuntimeStatus` / `RuntimePhase` are duplicated here
  (preload cannot import local modules) and mirrored by `DesktopRuntimeStatus` /
  `DesktopRuntimePhase` in `frontend/lib/api.ts` — keep all three in sync.

`ManagedRuntimeStatus`: `managed`, `phase`, `frontendUrl`, `apiBaseUrl`, `backendReady`,
`dbMode`, `lastError`, `logsDir`, `updatedAt`.

## 5. System diagnostics API & UI

- `GET /api/v1/system/diagnostics` — `collect_runtime_diagnostics`: runtime mode, resolved paths,
  DB mode (`embedded_pg` / `external_pg`), OCR status and source (`env|bundle|app_data|legacy_cache`
  or missing), whether the legacy cache can be migrated, `checked_at`.
- `POST /api/v1/system/migrate-ocr-cache` — runs the copy-only migration (§2); 404 when no legacy
  cache, 409 for unsafe/overlapping paths. Frontend timeout 120 s.
- Frontend: `frontend/components/system-diagnostics.tsx` — `SystemDiagnosticsView` at
  **`#/diagnostics`** (refresh, retry on error, migrate button with copy summary) and
  `DiagnosticsBanner` on the **Dashboard** linking to `#/diagnostics` when something needs attention.
  Types in `frontend/lib/types.ts` mirror the backend payload.

## 6. Packaging pipeline & launch

- `scripts/build-desktop-bundle.ps1` — stages `build/bundle-stage/{frontend,backend,runtime}`
  (Next.js standalone, backend sources, runtimes; `-IncludePortablePg`, `-SkipFrontendBuild`,
  `-SkipDesktopBuild`, `-StageDir`, `-DryRun`).
- `desktop/electron-builder.json` — `appId com.qavisual.automation`, main `dist/main/app.cjs`,
  `extraResources` frontend/backend/runtime from the stage; Windows `portable` + `nsis` (x64,
  per-user, choosable dir), macOS `dmg` (arm64/x64). Output `desktop/release`.
- `scripts/start-app.ps1` — developer/QA launcher. Default: managed all-in-one desktop
  (`-ManagedDesktop` behaviour). Options: `-WebOnly` (browser), `-ExternalStack` (Docker/dev stack +
  Electron), `-DbMode auto|embedded|external`, `-AppDataDir`, `-ApiPort` 8001, `-WebPort` 3001,
  `-WithDemoGame`, `-DemoPort` 4173, `-SkipBuild`.
- `QA-Visual-Automation.bat` — double-click wrapper forwarding args to `start-app.ps1`; pauses on
  error.

## 7. Runbook

| Task | Command |
| --- | --- |
| Launch app (all-in-one) | `QA-Visual-Automation.bat` |
| Browser-only | `QA-Visual-Automation.bat -WebOnly` |
| Force external DB | `QA-Visual-Automation.bat -DbMode external` |
| Stage portable PG | `scripts\prepare-portable-pg.ps1 -ZipPath <zip> -ExpectedSha256 <sha>` |
| Inspect backend plan | `python -m backend.desktop.all_in_one --print-plan` |
| Build bundle | `scripts\build-desktop-bundle.ps1 -IncludePortablePg` then electron-builder in `desktop/` |

Troubleshooting: open **환경 진단** (`#/diagnostics`); check `logsDir` (`backend.log`, `web.log`);
use “restart backend” from the error view; migrate the legacy OCR cache from diagnostics (copy-only,
legacy data untouched).

## 8. Invariants

- Loopback-only binds; no Docker dependency in managed mode.
- Explicit env always wins; invalid explicit OCR paths never silently fall back.
- No symlink/reparse traversal for auto-detection or migration writes.
- Migration and supervisor never delete user data or the legacy cache.
- DB password stays in the per-user password file and is redacted from logs/status.
