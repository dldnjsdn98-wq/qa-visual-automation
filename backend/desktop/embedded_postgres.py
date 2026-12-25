"""Docker-free embedded/portable PostgreSQL 17 supervisor (M5 Local All-in-One App).

Fail-closed rules:
  * loopback hosts only (``127.0.0.1`` / ``localhost`` / ``::1``);
  * ``pg_bin_dir``, ``data_dir`` and ``password_file`` must not be symlinks or
    reparse points;
  * the DB password is never placed on a command line: ``initdb`` reads it from
    the restricted password file (``--pwfile``) and client checks get it via the
    ``PGPASSWORD`` child environment only;
  * every child process is started with ``shell=False``;
  * returned connection info / plans never contain the plaintext password.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import stat
import subprocess
import sys
from typing import Any, Callable, Mapping

DEFAULT_DB_HOST = "127.0.0.1"
DEFAULT_DB_PORT = 5433
DEFAULT_DB_NAME = "qa_visual"
DEFAULT_DB_USER = "qa_visual"
ALLOWED_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})

REPO_ROOT = Path(__file__).resolve().parents[2]
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
_MAX_PASSWORD_FILE_BYTES = 4096
_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")
_PG_CTL_NOT_RUNNING_RC = 3
_CONFIG_MARKER = "# --- qa-visual embedded loopback settings ---"


class EmbeddedPostgresError(ValueError):
    """Raised when embedded PostgreSQL configuration or lifecycle fails closed."""


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _exe(name: str) -> str:
    return f"{name}.exe" if os.name == "nt" else name


def _lstat(path: Path) -> os.stat_result | None:
    try:
        return os.lstat(path)
    except (OSError, ValueError):
        return None


def _is_link_st(st: os.stat_result) -> bool:
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & _REPARSE)


def is_link_or_reparse(path: Path) -> bool:
    st = _lstat(Path(path))
    return st is not None and _is_link_st(st)


def _is_regular_file(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and not _is_link_st(st) and stat.S_ISREG(st.st_mode)


def _is_regular_dir(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and not _is_link_st(st) and stat.S_ISDIR(st.st_mode)


def _as_path(value: str | Path, label: str) -> Path:
    if isinstance(value, Path):
        raw = str(value)
    elif isinstance(value, str):
        raw = value
    else:
        raise EmbeddedPostgresError(f"{label} must be a path, got {type(value).__name__}")
    if not raw or "\x00" in raw:
        raise EmbeddedPostgresError(f"{label} must be a non-empty path without NUL bytes")
    return Path(raw)


def _refuse_link(path: Path, label: str) -> None:
    if is_link_or_reparse(path):
        raise EmbeddedPostgresError(f"{label} must not be a symlink/reparse point: {str(path)!r}")


def validate_loopback_host(host: str) -> str:
    if not isinstance(host, str) or host not in ALLOWED_LOOPBACK_HOSTS:
        raise EmbeddedPostgresError(
            f"Embedded PostgreSQL only permits loopback hosts {sorted(ALLOWED_LOOPBACK_HOSTS)}, got {host!r}"
        )
    return host


def validate_db_port(port: int) -> int:
    if type(port) is not int or not (1 <= port <= 65535):
        raise EmbeddedPostgresError(f"Invalid TCP port: {port!r}")
    return port


def validate_identifier(value: str, label: str) -> str:
    if not isinstance(value, str) or not _IDENTIFIER_RE.match(value):
        raise EmbeddedPostgresError(f"{label} must match {_IDENTIFIER_RE.pattern}, got {value!r}")
    return value


def sanitize_text(text: object, secrets_to_hide: tuple[str | None, ...] = ()) -> str:
    """Return ``text`` as str with every known secret replaced by ``***``."""
    result = "" if text is None else str(text)
    for secret in secrets_to_hide:
        if secret:
            result = result.replace(secret, "***")
    return result


def _default_app_data_dir(env: Mapping[str, str]) -> Path:
    try:  # Prefer the runtime_paths SSOT when available.
        from backend.app import runtime_paths

        return runtime_paths.default_app_data_dir(env)
    except ImportError:  # pragma: no cover - clean built-in fallback
        configured = env.get("QA_APP_DATA_DIR")
        if configured and "\x00" not in configured:
            return Path(configured)
        if os.name == "nt":
            base = env.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
            return Path(base) / "QAVisualAutomation"
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "QAVisualAutomation"
        base = env.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")
        return Path(base) / "qa-visual-automation"


# ---------------------------------------------------------------------------
# discovery
# ---------------------------------------------------------------------------

def _valid_pg_bin(directory: Path) -> bool:
    return (
        _is_regular_dir(directory)
        and _is_regular_file(directory / _exe("initdb"))
        and _is_regular_file(directory / _exe("pg_ctl"))
    )


def find_postgres_bin_dir(
    pg_bin_dir: str | Path | None = None,
    env: Mapping[str, str] | None = None,
) -> Path | None:
    """Locate a portable PostgreSQL ``bin`` directory containing ``initdb`` + ``pg_ctl``.

    An explicit ``pg_bin_dir`` is exclusive (no silent fallback) and a
    symlink/reparse point there raises. Auto-detected candidates, in order
    ``QA_PG_BIN_DIR`` -> ``QA_BUNDLE_ROOT/runtime/postgres/bin`` ->
    ``<app data>/runtime/postgres/bin`` -> ``<repo>/desktop/resources/postgres/bin``
    -> ``PATH``, are skipped unless they are regular (non-link) entries.
    """
    e = os.environ if env is None else env
    if pg_bin_dir is not None:
        explicit = _as_path(pg_bin_dir, "pg_bin_dir")
        _refuse_link(explicit, "pg_bin_dir")
        return explicit if _valid_pg_bin(explicit) else None

    candidates: list[Path] = []
    configured = e.get("QA_PG_BIN_DIR")
    if configured and "\x00" not in configured:
        candidates.append(Path(configured))
    bundle = e.get("QA_BUNDLE_ROOT")
    if bundle and "\x00" not in bundle:
        candidates.append(Path(bundle) / "runtime" / "postgres" / "bin")
    try:
        candidates.append(_default_app_data_dir(e) / "runtime" / "postgres" / "bin")
    except ValueError:
        pass
    candidates.append(REPO_ROOT / "desktop" / "resources" / "postgres" / "bin")
    found = shutil.which("initdb", path=e.get("PATH"))
    if found:
        candidates.append(Path(found).parent)
    for candidate in candidates:
        if _valid_pg_bin(candidate):
            return candidate
    return None


# ---------------------------------------------------------------------------
# password file
# ---------------------------------------------------------------------------

def ensure_password_file(path: Path) -> str:
    """Return the secret stored in ``path``, creating a restricted random one if needed."""
    path = _as_path(path, "password_file")
    _refuse_link(path, "password_file")
    parent = path.parent
    _refuse_link(parent, "password_file parent directory")

    st = _lstat(path)
    if st is not None:
        if not stat.S_ISREG(st.st_mode):
            raise EmbeddedPostgresError(f"password_file is not a regular file: {str(path)!r}")
        if st.st_size > _MAX_PASSWORD_FILE_BYTES:
            raise EmbeddedPostgresError("password_file is unexpectedly large")
        try:
            secret = path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError) as exc:
            raise EmbeddedPostgresError(f"password_file is unreadable: {type(exc).__name__}") from exc
        if secret:
            if "\n" in secret or "\r" in secret:
                raise EmbeddedPostgresError("password_file must contain a single-line secret")
            return secret

    parent.mkdir(parents=True, exist_ok=True)
    secret = secrets.token_urlsafe(24)
    tmp_path = parent / f".{path.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    fd = os.open(tmp_path, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(secret.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
        if os.name != "nt":
            os.chmod(tmp_path, 0o600)
        # Re-check right before replacing so a symlink planted meanwhile is not overwritten.
        _refuse_link(path, "password_file")
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)  # our own fresh temp file only
        except OSError:
            pass
        raise
    return secret


# ---------------------------------------------------------------------------
# ports
# ---------------------------------------------------------------------------

def _family(host: str) -> int:
    return socket.AF_INET6 if ":" in host else socket.AF_INET


def is_tcp_port_open(host: str, port: int, timeout_s: float = 0.5) -> bool:
    """Return True when something accepts TCP connections on ``host:port``."""
    validate_loopback_host(host)
    validate_db_port(port)
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return True
    except OSError:
        return False


def _can_bind(host: str, port: int) -> bool:
    resolved = "127.0.0.1" if host == "localhost" else host
    sock = socket.socket(_family(resolved), socket.SOCK_STREAM)
    try:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        sock.bind((resolved, port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def pick_available_port(preferred: int, host: str = DEFAULT_DB_HOST) -> int:
    """Return ``preferred`` if free, else the next free port (up to +50), else an ephemeral one."""
    validate_loopback_host(host)
    validate_db_port(preferred)
    for candidate in range(preferred, min(preferred + 50, 65535) + 1):
        if not is_tcp_port_open(host, candidate, timeout_s=0.2) and _can_bind(host, candidate):
            return candidate
    resolved = "127.0.0.1" if host == "localhost" else host
    with socket.socket(_family(resolved), socket.SOCK_STREAM) as sock:
        sock.bind((resolved, 0))
        return int(sock.getsockname()[1])


# ---------------------------------------------------------------------------
# supervisor
# ---------------------------------------------------------------------------

class EmbeddedPostgresSupervisor:
    """Initialize, start, check and stop a portable local PostgreSQL instance."""

    def __init__(
        self,
        *,
        pg_bin_dir: Path,
        data_dir: Path,
        password_file: Path,
        host: str = DEFAULT_DB_HOST,
        port: int = DEFAULT_DB_PORT,
        database: str = DEFAULT_DB_NAME,
        username: str = DEFAULT_DB_USER,
        log_file: Path | None = None,
        runner: Callable[..., Any] = subprocess.run,
    ) -> None:
        self.host = validate_loopback_host(host)
        self.port = validate_db_port(port)
        self.database = validate_identifier(database, "database")
        self.username = validate_identifier(username, "username")
        self.pg_bin_dir = _as_path(pg_bin_dir, "pg_bin_dir")
        self.data_dir = _as_path(data_dir, "data_dir")
        self.password_file = _as_path(password_file, "password_file")
        _refuse_link(self.pg_bin_dir, "pg_bin_dir")
        _refuse_link(self.data_dir, "data_dir")
        _refuse_link(self.password_file, "password_file")
        if not _valid_pg_bin(self.pg_bin_dir):
            raise EmbeddedPostgresError(
                f"pg_bin_dir does not contain regular {_exe('initdb')} and {_exe('pg_ctl')}: {str(self.pg_bin_dir)!r}"
            )
        self.log_file = (
            _as_path(log_file, "log_file") if log_file is not None else self.data_dir.parent / "logs" / "postgres.log"
        )
        self.runner = runner
        self._password: str | None = None
        self.started = False

    # -- internal -----------------------------------------------------------

    def _bin(self, name: str) -> str:
        return str(self.pg_bin_dir / _exe(name))

    def _secret(self) -> str:
        if self._password is None:
            self._password = ensure_password_file(self.password_file)
        return self._password

    def _child_env(self, *, with_password: bool) -> dict[str, str]:
        env = {k: v for k, v in os.environ.items() if k not in {"PGPASSWORD", "PGPASSFILE"}}
        env["PGCONNECT_TIMEOUT"] = "5"
        if with_password:
            env["PGPASSWORD"] = self._secret()
        return env

    def _run(self, cmd: list[str], *, timeout_s: float, with_password: bool = False, capture: bool = True) -> Any:
        kwargs: dict[str, Any] = {
            "shell": False,
            "env": self._child_env(with_password=with_password),
            "timeout": timeout_s,
            "stdin": subprocess.DEVNULL,
        }
        if capture:
            kwargs.update(capture_output=True, text=True, encoding="utf-8", errors="replace")
        else:
            # pg_ctl start leaves a detached postgres child that may inherit pipe
            # handles on Windows; never capture its output (it goes to log_file).
            kwargs.update(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            return self.runner(cmd, **kwargs)
        except subprocess.TimeoutExpired as exc:
            raise EmbeddedPostgresError(f"{Path(cmd[0]).name} timed out after {timeout_s:.0f}s") from exc
        except OSError as exc:
            raise EmbeddedPostgresError(f"{Path(cmd[0]).name} could not be executed: {type(exc).__name__}") from exc

    def _fail(self, what: str, result: Any) -> EmbeddedPostgresError:
        detail = sanitize_text(
            (getattr(result, "stderr", None) or "") + (getattr(result, "stdout", None) or ""),
            (self._password,),
        ).strip()[-1500:]
        suffix = f": {detail}" if detail else f" (see log {str(self.log_file)!r})"
        return EmbeddedPostgresError(f"{what} failed with exit code {getattr(result, 'returncode', '?')}{suffix}")

    # -- lifecycle ------------------------------------------------------------

    def is_initialized(self) -> bool:
        return _is_regular_file(self.data_dir / "PG_VERSION")

    def initialize_if_needed(self) -> bool:
        _refuse_link(self.data_dir, "data_dir")
        if self.is_initialized():
            return False
        st = _lstat(self.data_dir)
        if st is not None:
            if not stat.S_ISDIR(st.st_mode):
                raise EmbeddedPostgresError(f"data_dir is not a directory: {str(self.data_dir)!r}")
            if any(self.data_dir.iterdir()):
                raise EmbeddedPostgresError(
                    f"data_dir exists, is not empty and has no PG_VERSION; refusing to initialize: {str(self.data_dir)!r}"
                )
        self.data_dir.parent.mkdir(parents=True, exist_ok=True)
        self._secret()  # make sure the restricted password file exists before initdb reads it
        cmd = [
            self._bin("initdb"),
            "-D",
            str(self.data_dir),
            "-U",
            self.username,
            "--encoding=UTF8",
            "--no-locale",
            "--auth=scram-sha-256",
            f"--pwfile={self.password_file}",
        ]
        result = self._run(cmd, timeout_s=180.0)
        if result.returncode != 0:
            raise self._fail("initdb", result)
        self._write_loopback_config()
        return True

    def _write_loopback_config(self) -> None:
        conf = self.data_dir / "postgresql.conf"
        _refuse_link(conf, "postgresql.conf")
        block = (
            f"\n{_CONFIG_MARKER}\n"
            f"listen_addresses = '{self.host}'\n"
            f"port = {self.port}\n"
        )
        with open(conf, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(block)

    def is_running(self) -> bool:
        if not self.is_initialized():
            return False
        result = self._run([self._bin("pg_ctl"), "-D", str(self.data_dir), "status"], timeout_s=30.0)
        return result.returncode == 0

    def _postmaster_port(self) -> int | None:
        """Port recorded by a running postmaster (line 4 of ``postmaster.pid``)."""
        pid_file = self.data_dir / "postmaster.pid"
        if not _is_regular_file(pid_file):
            return None
        try:
            lines = pid_file.read_text(encoding="utf-8", errors="replace").splitlines()
            port = int(lines[3].strip())
        except (OSError, IndexError, ValueError):
            return None
        return port if 1 <= port <= 65535 else None

    def connection_info(self) -> dict[str, Any]:
        return {
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "username": self.username,
            "data_dir": str(self.data_dir),
            "mode": "embedded_pg",
        }

    def start(self, timeout_s: float = 20.0) -> dict[str, Any]:
        self.initialize_if_needed()
        if self.is_running():
            # Adopt an instance left running from a previous (crashed) session of
            # this app-managed data dir, but only if it serves the expected port.
            running_port = self._postmaster_port()
            if running_port is not None:
                self.port = running_port
            if not is_tcp_port_open(self.host, self.port, timeout_s=1.0):
                raise EmbeddedPostgresError(
                    f"embedded PostgreSQL for {str(self.data_dir)!r} is running but not reachable on "
                    f"{self.host}:{self.port}"
                )
            self.started = True
            info = self.connection_info()
            info["adopted"] = True
            return info
        if is_tcp_port_open(self.host, self.port, timeout_s=0.5):
            raise EmbeddedPostgresError(f"EMBEDDED_PG_PORT_IN_USE: {self.host}:{self.port} is already in use")
        _refuse_link(self.log_file, "log_file")
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        wait_s = max(1, int(timeout_s))
        cmd = [
            self._bin("pg_ctl"),
            "-D",
            str(self.data_dir),
            "-l",
            str(self.log_file),
            "-o",
            f"-h {self.host} -p {self.port}",
            "-w",
            "-t",
            str(wait_s),
            "start",
        ]
        result = self._run(cmd, timeout_s=wait_s + 15.0, capture=False)
        if result.returncode != 0:
            raise self._fail("pg_ctl start", result)
        self.started = True
        return self.connection_info()

    def ensure_database_exists(self) -> None:
        psql = self.pg_bin_dir / _exe("psql")
        if _is_regular_file(psql):
            self._ensure_database_psql(str(psql))
            return
        try:
            import psycopg  # noqa: F401
        except ImportError as exc:
            raise EmbeddedPostgresError("neither psql nor psycopg is available to create the database") from exc
        self._ensure_database_psycopg()

    def _psql(self, psql: str, sql: str) -> Any:
        cmd = [
            psql,
            "-h",
            self.host,
            "-p",
            str(self.port),
            "-U",
            self.username,
            "-d",
            "postgres",
            "-v",
            "ON_ERROR_STOP=1",
            "-tAc",
            sql,
        ]
        return self._run(cmd, timeout_s=60.0, with_password=True)

    def _ensure_database_psql(self, psql: str) -> None:
        # database/username are validated identifiers, so literal/identifier quoting is safe.
        result = self._psql(psql, f"SELECT 1 FROM pg_database WHERE datname = '{self.database}'")
        if result.returncode != 0:
            raise self._fail("psql database check", result)
        if (result.stdout or "").strip() == "1":
            return
        result = self._psql(
            psql,
            f'CREATE DATABASE "{self.database}" OWNER "{self.username}" ENCODING \'UTF8\' TEMPLATE template0',
        )
        if result.returncode != 0:
            raise self._fail("psql create database", result)

    def _ensure_database_psycopg(self) -> None:  # pragma: no cover - exercised only without psql
        import psycopg
        from psycopg import sql

        try:
            with psycopg.connect(
                host=self.host,
                port=self.port,
                user=self.username,
                password=self._secret(),
                dbname="postgres",
                connect_timeout=5,
                autocommit=True,
            ) as conn:
                exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (self.database,)).fetchone()
                if exists is None:
                    conn.execute(
                        sql.SQL("CREATE DATABASE {} OWNER {} ENCODING 'UTF8' TEMPLATE template0").format(
                            sql.Identifier(self.database), sql.Identifier(self.username)
                        )
                    )
        except psycopg.Error as exc:
            raise EmbeddedPostgresError(
                "database check/create failed: " + sanitize_text(exc, (self._password,))[-500:]
            ) from exc

    def stop(self, timeout_s: float = 10.0) -> None:
        if not self.is_initialized():
            self.started = False
            return
        if not self.is_running():
            self.started = False
            return
        wait_s = max(1, int(timeout_s))
        cmd = [self._bin("pg_ctl"), "-D", str(self.data_dir), "-m", "fast", "-w", "-t", str(wait_s), "stop"]
        result = self._run(cmd, timeout_s=wait_s + 15.0)
        if result.returncode not in (0, _PG_CTL_NOT_RUNNING_RC):
            stderr = getattr(result, "stderr", "") or ""
            if "no server running" not in stderr.lower() and "pid file" not in stderr.lower():
                raise self._fail("pg_ctl stop", result)
        self.started = False

    def env_vars(self) -> dict[str, str]:
        return {
            "QA_DB_MODE": "embedded",
            "DATABASE_HOST": self.host,
            "DATABASE_PORT": str(self.port),
            "POSTGRES_DB": self.database,
            "POSTGRES_USER": self.username,
            "POSTGRES_PASSWORD": self._secret(),
            "QA_DB_PASSWORD_FILE": str(self.password_file),
        }

    @property
    def secret_for_redaction(self) -> str | None:
        """Already-loaded secret (or None) for callers that redact error text."""
        return self._password
