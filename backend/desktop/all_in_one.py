"""Unified local backend entrypoint: DB (external or embedded PG) + migrations + API/worker.

Run with ``python -m backend.desktop.all_in_one``. Lifecycle phases are written
atomically to ``--status-file`` (JSON) so the desktop shell can follow progress:

    starting_db -> migrating_db -> starting_backend -> ready -> stopping -> stopped
    (any startup failure)                                    -> error

The plaintext DB password never appears in the status file, the printed plan or
error messages.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
import threading
import time
from typing import Any, Callable, Mapping, Sequence
from urllib.error import URLError
from urllib.request import urlopen

from backend.app.runtime_paths import is_managed_app_mode
from backend.desktop.embedded_postgres import (
    DEFAULT_DB_HOST,
    DEFAULT_DB_PORT,
    EmbeddedPostgresError,
    EmbeddedPostgresSupervisor,
    _default_app_data_dir,
    find_postgres_bin_dir,
    is_link_or_reparse,
    is_tcp_port_open,
    pick_available_port,
    sanitize_text,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_API_HOST = "127.0.0.1"
DEFAULT_API_PORT = 8001
DB_MODES = ("auto", "embedded", "external")
PREPARE_SCRIPT = "scripts/prepare-portable-pg.ps1"
_MAX_ERROR_CHARS = 2000


class AllInOneError(RuntimeError):
    """Startup/lifecycle failure carrying a stable ``code`` for the desktop shell."""

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        if code is None:
            head = message.split(":", 1)[0].strip()
            code = head if head and head.replace("_", "").isalnum() and head.isupper() else "STARTUP_FAILED"
        self.code = code


class AllInOneConfigError(AllInOneError, ValueError):
    """Invalid configuration or missing prerequisites (e.g. portable PG binaries)."""


def _validate_host(host: str, label: str) -> str:
    from backend.desktop.local_launcher import LauncherConfigError, validate_local_host

    try:
        return validate_local_host(host)
    except LauncherConfigError as exc:
        raise AllInOneConfigError(f"INVALID_CONFIG: {label}: {exc}") from exc


def _validate_port(port: int, label: str) -> int:
    from backend.desktop.local_launcher import LauncherConfigError, validate_port

    try:
        return validate_port(port)
    except LauncherConfigError as exc:
        raise AllInOneConfigError(f"INVALID_CONFIG: {label}: {exc}") from exc


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_status_file(path: Path, payload: Mapping[str, Any]) -> None:
    """Atomically replace ``path`` with JSON ``payload`` (refusing symlink targets)."""
    if is_link_or_reparse(path):
        raise AllInOneConfigError(f"INVALID_CONFIG: status file must not be a symlink: {str(path)!r}")
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(dict(payload), ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    tmp = path.parent / f".{path.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp"
    with open(tmp, "xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def default_http_check(url: str) -> bool:
    try:
        with urlopen(url, timeout=1.0) as response:
            return response.status == 200
    except (URLError, OSError, ValueError):
        return False


class AllInOneOrchestrator:
    """Resolve DB mode, migrate, start API/worker and supervise the whole local stack."""

    def __init__(
        self,
        *,
        host: str = DEFAULT_API_HOST,
        port: int = DEFAULT_API_PORT,
        db_mode: str = "auto",
        db_host: str = DEFAULT_DB_HOST,
        db_port: int = DEFAULT_DB_PORT,
        app_data_dir: str | Path | None = None,
        pg_bin_dir: str | Path | None = None,
        status_file: str | Path | None = None,
        with_worker: bool = True,
        skip_migrations: bool = False,
        python_executable: str | None = None,
        base_env: Mapping[str, str] | None = None,
        runner: Callable[..., Any] = subprocess.run,
        port_probe: Callable[[str, int], bool] | None = None,
        find_bins: Callable[..., Path | None] = find_postgres_bin_dir,
        pg_supervisor_factory: Callable[..., Any] = EmbeddedPostgresSupervisor,
        stack_factory: Callable[..., Any] | None = None,
        http_check: Callable[[str], bool] = default_http_check,
        port_picker: Callable[[int, str], int] = pick_available_port,
        ready_timeout_s: float = 60.0,
        db_start_timeout_s: float = 30.0,
        migration_timeout_s: float = 300.0,
        poll_interval_s: float = 0.25,
    ) -> None:
        self.host = _validate_host(host, "--host")
        self.port = _validate_port(port, "--port")
        self.db_host = _validate_host(db_host, "--db-host")
        self.db_port = _validate_port(db_port, "--db-port")
        if db_mode not in DB_MODES:
            raise AllInOneConfigError(f"INVALID_CONFIG: --db-mode must be one of {DB_MODES}, got {db_mode!r}")
        self.db_mode_requested = db_mode
        self.base_env: dict[str, str] = dict(os.environ if base_env is None else base_env)
        self.explicit_app_data_dir = app_data_dir is not None or bool(self.base_env.get("QA_APP_DATA_DIR"))
        try:
            # Absolute paths: children (alembic/uvicorn) run with cwd=ROOT.
            self.app_data_dir = Path(os.path.abspath(
                app_data_dir if app_data_dir is not None else _default_app_data_dir(self.base_env)
            ))
        except ValueError as exc:
            raise AllInOneConfigError(f"INVALID_CONFIG: {exc}") from exc
        self.pg_bin_dir_arg = pg_bin_dir
        self.status_file = Path(os.path.abspath(status_file)) if status_file is not None else None
        self.with_worker = with_worker
        self.skip_migrations = skip_migrations
        self.python_executable = python_executable or sys.executable
        self.runner = runner
        self.port_probe = port_probe or (lambda h, p: is_tcp_port_open(h, p, timeout_s=0.5))
        self.find_bins = find_bins
        self.pg_supervisor_factory = pg_supervisor_factory
        self.stack_factory = stack_factory
        self.http_check = http_check
        self.port_picker = port_picker
        self.ready_timeout_s = ready_timeout_s
        self.db_start_timeout_s = db_start_timeout_s
        self.migration_timeout_s = migration_timeout_s
        self.poll_interval_s = poll_interval_s

        self.db_mode: str | None = None
        self.db_env: dict[str, str] = {}
        self.pg_supervisor: Any = None
        self.stack: Any = None
        self.phase: str | None = None
        self._stop_event = threading.Event()
        self._shutdown_done = False

    # -- paths ----------------------------------------------------------------

    @property
    def api_url(self) -> str:
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"http://{host}:{self.port}"

    def pg_data_dir(self) -> Path:
        configured = self.base_env.get("QA_PG_DATA_DIR")
        return Path(os.path.abspath(configured)) if configured else self.app_data_dir / "pgdata"

    def pg_password_file(self) -> Path:
        configured = self.base_env.get("QA_DB_PASSWORD_FILE")
        return Path(os.path.abspath(configured)) if configured else self.app_data_dir / "secrets" / "pg_password"

    def pg_log_file(self) -> Path:
        return self.app_data_dir / "logs" / "postgres.log"

    def _resolve_bins(self) -> Path | None:
        try:
            return self.find_bins(self.pg_bin_dir_arg, env=self.base_env)
        except EmbeddedPostgresError as exc:
            raise AllInOneConfigError(f"INVALID_CONFIG: {exc}") from exc

    # -- status -----------------------------------------------------------------

    def _secrets(self) -> tuple[str | None, ...]:
        values: list[str | None] = [self.base_env.get("POSTGRES_PASSWORD"), self.db_env.get("POSTGRES_PASSWORD")]
        if self.pg_supervisor is not None:
            values.append(getattr(self.pg_supervisor, "secret_for_redaction", None))
        return tuple(values)

    def sanitize(self, text: object) -> str:
        return sanitize_text(text, self._secrets())[:_MAX_ERROR_CHARS]

    def status_payload(self, phase: str, **extra: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "phase": phase,
            "pid": os.getpid(),
            "api_url": self.api_url,
            "db_mode": self.db_mode,
            "db_mode_requested": self.db_mode_requested,
            "db_host": self.db_host,
            "db_port": self.db_port,
            "app_data_dir": str(self.app_data_dir),
            "updated_at": _utc_now(),
        }
        payload.update(extra)
        return payload

    def write_status(self, phase: str, **extra: Any) -> dict[str, Any]:
        self.phase = phase
        payload = self.status_payload(phase, **extra)
        if self.status_file is not None:
            write_status_file(self.status_file, payload)
        return payload

    # -- DB -----------------------------------------------------------------------

    def decide_db_mode(self) -> tuple[str, Path | None]:
        """Return ``(mode, pg_bin_dir)`` without starting anything."""
        if self.db_mode_requested == "external":
            return "external", None
        if self.db_mode_requested == "embedded":
            bins = self._resolve_bins()
            if bins is None:
                raise self._missing_bins_error()
            return "embedded", bins
        # auto
        bins = self._resolve_bins()
        if bins is not None and (self.pg_data_dir() / "postmaster.pid").is_file():
            return "embedded", bins  # our own instance may still be running: adopt it
        if self.base_env.get("QA_DB_MODE") != "embedded" and self.port_probe(self.db_host, self.db_port):
            return "external", None
        if bins is not None:
            return "embedded", bins
        raise self._missing_bins_error()

    def _missing_bins_error(self) -> AllInOneConfigError:
        return AllInOneConfigError(
            "EMBEDDED_PG_BINARIES_MISSING: no portable PostgreSQL 17 binaries (initdb + pg_ctl) were found "
            f"and no external DB is reachable on {self.db_host}:{self.db_port}. Run "
            f"`powershell -ExecutionPolicy Bypass -File {PREPARE_SCRIPT}` (or pass --pg-bin-dir / set "
            "QA_PG_BIN_DIR), or start an external PostgreSQL and use --db-mode external."
        )

    def start_db(self) -> None:
        mode, bins = self.decide_db_mode()
        if mode == "external":
            if not self.port_probe(self.db_host, self.db_port):
                raise AllInOneError(
                    f"EXTERNAL_DB_UNREACHABLE: no PostgreSQL is listening on {self.db_host}:{self.db_port}",
                    "EXTERNAL_DB_UNREACHABLE",
                )
            self.db_mode = "external"
            self.db_env = {
                "QA_DB_MODE": "external",
                "DATABASE_HOST": self.db_host,
                "DATABASE_PORT": str(self.db_port),
            }
            return

        assert bins is not None
        try:
            supervisor = self.pg_supervisor_factory(
                pg_bin_dir=bins,
                data_dir=self.pg_data_dir(),
                password_file=self.pg_password_file(),
                host=self.db_host,
                port=self.db_port,
                log_file=self.pg_log_file(),
                runner=self.runner,
            )
            self.pg_supervisor = supervisor
            if not supervisor.is_running() and self.port_probe(self.db_host, self.db_port):
                # Something else (e.g. Docker PG) owns the preferred port: move aside.
                new_port = self.port_picker(self.db_port + 1, self.db_host)
                supervisor.port = new_port
                self.db_port = new_port
            self.db_mode = "embedded"
            supervisor.start(timeout_s=self.db_start_timeout_s)
            self.db_port = int(supervisor.port)  # adopted instance may run on another port
            supervisor.ensure_database_exists()
            self.db_env = dict(supervisor.env_vars())
        except EmbeddedPostgresError as exc:
            raise AllInOneError(f"EMBEDDED_PG_START_FAILED: {exc}", "EMBEDDED_PG_START_FAILED") from exc

    def child_env(self) -> dict[str, str]:
        env = dict(self.base_env)
        env.update(self.db_env)
        if self.explicit_app_data_dir or is_managed_app_mode(self.base_env):
            env["QA_APP_DATA_DIR"] = str(self.app_data_dir)
        return env

    # -- migrations / backend -------------------------------------------------------

    def migration_command(self) -> list[str]:
        return [self.python_executable, "-m", "alembic", "upgrade", "head"]

    def run_migrations(self) -> None:
        try:
            result = self.runner(
                self.migration_command(),
                cwd=str(ROOT),
                env=self.child_env(),
                shell=False,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.migration_timeout_s,
            )
        except subprocess.TimeoutExpired as exc:
            raise AllInOneError("MIGRATION_FAILED: alembic upgrade timed out", "MIGRATION_FAILED") from exc
        except OSError as exc:
            raise AllInOneError(f"MIGRATION_FAILED: {type(exc).__name__}", "MIGRATION_FAILED") from exc
        if result.returncode != 0:
            detail = ((result.stderr or "") + (result.stdout or "")).strip()[-1500:]
            raise AllInOneError(
                f"MIGRATION_FAILED: alembic exit code {result.returncode}: {detail}", "MIGRATION_FAILED"
            )

    def _make_stack(self) -> Any:
        factory = self.stack_factory
        if factory is None:
            from backend.desktop.local_launcher import LocalStackSupervisor

            factory = LocalStackSupervisor
        return factory(
            host=self.host,
            port=self.port,
            python_executable=self.python_executable,
            with_worker=self.with_worker,
            base_env=self.child_env(),
        )

    def start_backend(self) -> None:
        try:
            self.stack = self._make_stack()
            self.stack.start()
        except AllInOneError:
            raise
        except Exception as exc:
            raise AllInOneError(f"BACKEND_START_FAILED: {exc}", "BACKEND_START_FAILED") from exc

    def _child_exit_code(self) -> int | None:
        stack = self.stack
        if stack is None:
            return None
        for name in ("api_process", "worker_process"):
            proc = getattr(stack, name, None)
            if proc is not None:
                rc = proc.poll()
                if rc is not None:
                    return rc
        return None

    def wait_until_ready(self) -> None:
        url = f"{self.api_url}/ready"
        deadline = time.monotonic() + max(0.0, self.ready_timeout_s)
        while True:
            if self.http_check(url):
                return
            rc = self._child_exit_code()
            if rc is not None:
                raise AllInOneError(
                    f"BACKEND_START_FAILED: backend process exited with code {rc} before {url} was ready",
                    "BACKEND_START_FAILED",
                )
            if self._stop_event.is_set():
                raise AllInOneError("STARTUP_CANCELLED: stop requested during startup", "STARTUP_CANCELLED")
            if time.monotonic() >= deadline:
                raise AllInOneError(
                    f"BACKEND_READY_TIMEOUT: {url} not ready after {self.ready_timeout_s:.0f}s",
                    "BACKEND_READY_TIMEOUT",
                )
            time.sleep(self.poll_interval_s)

    # -- lifecycle ------------------------------------------------------------------

    def start(self) -> dict[str, Any]:
        """Bring the full stack up; on failure clean up and write ``phase=error``."""
        try:
            self.write_status("starting_db")
            self.start_db()
            self.write_status("migrating_db", skipped=self.skip_migrations)
            if not self.skip_migrations:
                self.run_migrations()
            self.write_status("starting_backend")
            self.start_backend()
            self.wait_until_ready()
            return self.write_status("ready")
        except BaseException as exc:
            code = exc.code if isinstance(exc, AllInOneError) else (
                "STARTUP_CANCELLED" if isinstance(exc, KeyboardInterrupt) else "UNEXPECTED_ERROR"
            )
            message = self.sanitize(exc if str(exc) else type(exc).__name__)
            cleanup_errors = self._cleanup()
            try:
                self.write_status(
                    "error",
                    error_code=code,
                    error_message=message,
                    cleanup_errors=[self.sanitize(e) for e in cleanup_errors] or None,
                )
            except Exception:
                pass
            raise

    def _cleanup(self) -> list[str]:
        """Stop the backend first, then embedded PG we started. Returns error strings."""
        errors: list[str] = []
        stack, self.stack = self.stack, None
        if stack is not None:
            try:
                stack.stop()
            except Exception as exc:  # keep going so PG is still stopped
                errors.append(f"backend stop: {exc}")
        pg = self.pg_supervisor
        if pg is not None and getattr(pg, "started", False):
            try:
                pg.stop()
            except Exception as exc:
                errors.append(f"embedded pg stop: {exc}")
        return errors

    def request_stop(self) -> None:
        self._stop_event.set()

    def monitor(self) -> int:
        """Block until a child exits or a stop is requested; return the exit code."""
        while not self._stop_event.is_set():
            rc = self._child_exit_code()
            if rc is not None:
                return rc
            self._stop_event.wait(self.poll_interval_s)
        return 0

    def shutdown(self) -> None:
        if self._shutdown_done:
            return
        self._shutdown_done = True
        try:
            self.write_status("stopping")
        except Exception:
            pass
        errors = self._cleanup()
        try:
            if errors:
                self.write_status("stopped", cleanup_errors=[self.sanitize(e) for e in errors])
            else:
                self.write_status("stopped")
        except Exception:
            pass

    def run(self) -> int:
        self.start()
        rc = 0
        try:
            rc = self.monitor()
        except KeyboardInterrupt:
            rc = 0
        finally:
            self.shutdown()
        return rc

    def describe_plan(self) -> dict[str, Any]:
        """Resolved plan without side effects (no DB start, no password read)."""
        plan: dict[str, Any] = {
            "api_url": self.api_url,
            "host": self.host,
            "port": self.port,
            "db_mode_requested": self.db_mode_requested,
            "db_host": self.db_host,
            "db_port": self.db_port,
            "app_data_dir": str(self.app_data_dir),
            "status_file": str(self.status_file) if self.status_file is not None else None,
            "worker_enabled": self.with_worker,
            "migrations": None if self.skip_migrations else self.migration_command(),
            "pg_data_dir": str(self.pg_data_dir()),
            "pg_password_file": str(self.pg_password_file()),
        }
        try:
            mode, bins = self.decide_db_mode()
            plan["db_mode_resolved"] = mode
            plan["pg_bin_dir"] = str(bins) if bins is not None else None
        except AllInOneError as exc:
            plan["db_mode_resolved"] = None
            plan["error_code"] = exc.code
            plan["error_message"] = self.sanitize(exc)
        return plan


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the local all-in-one backend: PostgreSQL (external or embedded) + migrations + API/worker.",
    )
    parser.add_argument("--host", default=DEFAULT_API_HOST, help="API loopback bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_API_PORT, help="API TCP port (default: 8001)")
    parser.add_argument("--db-mode", choices=DB_MODES, default="auto", help="DB mode (default: auto)")
    parser.add_argument("--db-host", default=DEFAULT_DB_HOST, help="DB loopback host (default: 127.0.0.1)")
    parser.add_argument("--db-port", type=int, default=DEFAULT_DB_PORT, help="DB TCP port (default: 5433)")
    parser.add_argument("--app-data-dir", default=None, help="Managed app data directory (QA_APP_DATA_DIR)")
    parser.add_argument("--pg-bin-dir", default=None, help="Portable PostgreSQL bin directory")
    parser.add_argument("--status-file", default=None, help="JSON status file updated atomically per phase")
    parser.add_argument("--no-worker", action="store_true", help="Do not start the OCR worker")
    parser.add_argument("--skip-migrations", action="store_true", help="Skip `alembic upgrade head`")
    parser.add_argument("--print-plan", action="store_true", help="Print resolved plan JSON and exit")
    return parser.parse_args(argv)


def build_orchestrator(args: argparse.Namespace, **overrides: Any) -> AllInOneOrchestrator:
    return AllInOneOrchestrator(
        host=args.host,
        port=args.port,
        db_mode=args.db_mode,
        db_host=args.db_host,
        db_port=args.db_port,
        app_data_dir=args.app_data_dir,
        pg_bin_dir=args.pg_bin_dir,
        status_file=args.status_file,
        with_worker=not args.no_worker,
        skip_migrations=args.skip_migrations,
        **overrides,
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        orchestrator = build_orchestrator(args)
    except AllInOneError as exc:
        print(f"[all-in-one] {exc.code}: {exc}", file=sys.stderr)
        return 2
    if args.print_plan:
        print(json.dumps(orchestrator.describe_plan(), ensure_ascii=False, indent=2))
        return 0

    def _handle_signal(_signum, _frame):
        orchestrator.request_stop()
        if orchestrator.phase != "ready":
            raise KeyboardInterrupt()

    for name in ("SIGINT", "SIGTERM", "SIGBREAK"):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, _handle_signal)
            except (OSError, ValueError):
                pass
    try:
        return orchestrator.run()
    except KeyboardInterrupt:
        return 130
    except AllInOneError as exc:
        print(f"[all-in-one] {exc.code}: {orchestrator.sanitize(exc)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
