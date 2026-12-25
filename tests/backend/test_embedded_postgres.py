"""Unit tests for backend.desktop.embedded_postgres and backend.desktop.all_in_one.

No real PostgreSQL, Docker or network service is required: subprocess runners,
port probes, the embedded PG supervisor and LocalStackSupervisor are faked.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import stat
import subprocess
from types import SimpleNamespace

import pytest

from backend.desktop import all_in_one
from backend.desktop import embedded_postgres as ep
from backend.desktop.all_in_one import AllInOneConfigError, AllInOneError, AllInOneOrchestrator
from backend.desktop.embedded_postgres import (
    EmbeddedPostgresError,
    EmbeddedPostgresSupervisor,
    ensure_password_file,
    find_postgres_bin_dir,
    is_tcp_port_open,
    pick_available_port,
)

SECRET = "s3cr3t-PASSWORD-value"


def _exe(name: str) -> str:
    return f"{name}.exe" if os.name == "nt" else name


def make_bin_dir(root: Path, *, with_psql: bool = True) -> Path:
    bin_dir = root / "pg" / "bin"
    bin_dir.mkdir(parents=True)
    names = ["initdb", "pg_ctl", "postgres"] + (["psql"] if with_psql else [])
    for name in names:
        exe = bin_dir / _exe(name)
        exe.write_bytes(b"fake")
        if os.name != "nt":
            exe.chmod(0o755)
    return bin_dir


class FakePgRunner:
    """Simulates initdb / pg_ctl / psql enough for lifecycle tests."""

    def __init__(self, *, db_exists: bool = False) -> None:
        self.calls: list[tuple[list[str], dict]] = []
        self.running = False
        self.db_exists = db_exists

    def __call__(self, cmd, **kwargs):
        self.calls.append((list(cmd), kwargs))
        tool = Path(cmd[0]).name.lower().removesuffix(".exe")
        if tool == "initdb":
            data_dir = Path(cmd[cmd.index("-D") + 1])
            data_dir.mkdir(parents=True, exist_ok=True)
            (data_dir / "PG_VERSION").write_text("17\n", encoding="utf-8")
            (data_dir / "postgresql.conf").write_text("# default\n", encoding="utf-8")
            return SimpleNamespace(returncode=0, stdout="ok", stderr="")
        if tool == "pg_ctl":
            action = cmd[-1]
            if action == "status":
                return SimpleNamespace(returncode=0 if self.running else 3, stdout="", stderr="")
            if action == "start":
                self.running = True
                return SimpleNamespace(returncode=0, stdout=None, stderr=None)
            if action == "stop":
                self.running = False
                return SimpleNamespace(returncode=0, stdout="", stderr="")
        if tool == "psql":
            sql = cmd[-1]
            if sql.startswith("SELECT"):
                return SimpleNamespace(returncode=0, stdout="1\n" if self.db_exists else "\n", stderr="")
            if sql.startswith("CREATE DATABASE"):
                self.db_exists = True
                return SimpleNamespace(returncode=0, stdout="CREATE DATABASE", stderr="")
        raise AssertionError(f"unexpected command {cmd!r}")

    def commands(self, tool: str) -> list[list[str]]:
        return [c for c, _ in self.calls if Path(c[0]).name.lower().removesuffix(".exe") == tool]


@pytest.fixture
def pg_layout(tmp_path):
    bin_dir = make_bin_dir(tmp_path)
    pw = tmp_path / "secrets" / "pg_password"
    pw.parent.mkdir()
    pw.write_text(SECRET + "\n", encoding="utf-8")
    return SimpleNamespace(bin_dir=bin_dir, data_dir=tmp_path / "pgdata", password_file=pw, root=tmp_path)


def make_supervisor(layout, runner, **kwargs):
    return EmbeddedPostgresSupervisor(
        pg_bin_dir=layout.bin_dir,
        data_dir=layout.data_dir,
        password_file=layout.password_file,
        log_file=layout.root / "logs" / "pg.log",
        runner=runner,
        **kwargs,
    )


# ---------------------------------------------------------------------------
# validation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("host", ["0.0.0.0", "192.168.0.10", "example.com", "", None])
def test_supervisor_rejects_non_loopback_host(pg_layout, host):
    with pytest.raises(EmbeddedPostgresError):
        make_supervisor(pg_layout, FakePgRunner(), host=host)


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "::1"])
def test_supervisor_accepts_loopback_hosts(pg_layout, host):
    assert make_supervisor(pg_layout, FakePgRunner(), host=host).host == host


@pytest.mark.parametrize("port", [0, 70000, "5433", True])
def test_supervisor_rejects_invalid_port(pg_layout, port):
    with pytest.raises(EmbeddedPostgresError):
        make_supervisor(pg_layout, FakePgRunner(), port=port)


@pytest.mark.parametrize("name", ["bad-name", "x; DROP", "1abc", "a" * 64])
def test_supervisor_rejects_unsafe_identifiers(pg_layout, name):
    with pytest.raises(EmbeddedPostgresError):
        make_supervisor(pg_layout, FakePgRunner(), database=name)
    with pytest.raises(EmbeddedPostgresError):
        make_supervisor(pg_layout, FakePgRunner(), username=name)


def test_embedded_error_is_value_error():
    assert issubclass(EmbeddedPostgresError, ValueError)


@pytest.mark.parametrize("target", ["pg_bin_dir", "data_dir", "password_file"])
def test_supervisor_refuses_link_paths(pg_layout, monkeypatch, target):
    flagged = {"pg_bin_dir": pg_layout.bin_dir, "data_dir": pg_layout.data_dir, "password_file": pg_layout.password_file}[target]
    monkeypatch.setattr(ep, "is_link_or_reparse", lambda p: Path(p) == flagged)
    with pytest.raises(EmbeddedPostgresError, match="symlink"):
        make_supervisor(pg_layout, FakePgRunner())


def test_supervisor_refuses_real_junction_data_dir(pg_layout):
    real = pg_layout.root / "real-data"
    real.mkdir()
    link = pg_layout.root / "linked-data"
    try:
        if os.name == "nt":
            import _winapi

            _winapi.CreateJunction(str(real), str(link))
        else:
            os.symlink(real, link, target_is_directory=True)
    except (OSError, AttributeError) as exc:
        pytest.skip(f"cannot create link: {exc}")
    with pytest.raises(EmbeddedPostgresError, match="symlink"):
        EmbeddedPostgresSupervisor(
            pg_bin_dir=pg_layout.bin_dir, data_dir=link, password_file=pg_layout.password_file, runner=FakePgRunner()
        )


def test_supervisor_requires_regular_binaries(tmp_path, pg_layout):
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    with pytest.raises(EmbeddedPostgresError, match="initdb"):
        EmbeddedPostgresSupervisor(pg_bin_dir=empty, data_dir=pg_layout.data_dir, password_file=pg_layout.password_file)


# ---------------------------------------------------------------------------
# discovery
# ---------------------------------------------------------------------------

def test_find_bin_dir_explicit_and_exclusive(tmp_path, monkeypatch):
    bin_dir = make_bin_dir(tmp_path)
    monkeypatch.setattr(ep, "REPO_ROOT", tmp_path / "repo")
    assert find_postgres_bin_dir(bin_dir, env={"PATH": ""}) == bin_dir
    # Explicit invalid dir does not silently fall back to QA_PG_BIN_DIR.
    assert find_postgres_bin_dir(tmp_path / "missing", env={"QA_PG_BIN_DIR": str(bin_dir), "PATH": ""}) is None


def test_find_bin_dir_explicit_link_raises(tmp_path, monkeypatch):
    bin_dir = make_bin_dir(tmp_path)
    monkeypatch.setattr(ep, "is_link_or_reparse", lambda p: Path(p) == bin_dir)
    with pytest.raises(EmbeddedPostgresError):
        find_postgres_bin_dir(bin_dir, env={"PATH": ""})


def test_find_bin_dir_precedence(tmp_path, monkeypatch):
    monkeypatch.setattr(ep, "REPO_ROOT", tmp_path / "repo")
    empty_path = tmp_path / "empty-path"
    empty_path.mkdir()
    base = {"PATH": str(empty_path), "QA_APP_DATA_DIR": str(tmp_path / "appdata")}
    assert find_postgres_bin_dir(env=base) is None

    path_bin = make_bin_dir(tmp_path / "onpath")
    assert find_postgres_bin_dir(env={**base, "PATH": str(path_bin)}) == path_bin

    repo_bin = tmp_path / "repo" / "desktop" / "resources" / "postgres" / "bin"
    repo_bin.mkdir(parents=True)
    for n in ("initdb", "pg_ctl"):
        (repo_bin / _exe(n)).write_bytes(b"x")
    assert find_postgres_bin_dir(env={**base, "PATH": str(path_bin)}) == repo_bin

    app_bin = tmp_path / "appdata" / "runtime" / "postgres" / "bin"
    app_bin.mkdir(parents=True)
    for n in ("initdb", "pg_ctl"):
        (app_bin / _exe(n)).write_bytes(b"x")
    assert find_postgres_bin_dir(env=base) == app_bin

    bundle_bin = tmp_path / "bundle" / "runtime" / "postgres" / "bin"
    bundle_bin.mkdir(parents=True)
    for n in ("initdb", "pg_ctl"):
        (bundle_bin / _exe(n)).write_bytes(b"x")
    assert find_postgres_bin_dir(env={**base, "QA_BUNDLE_ROOT": str(tmp_path / "bundle")}) == bundle_bin

    env_bin = make_bin_dir(tmp_path / "envbin")
    assert (
        find_postgres_bin_dir(env={**base, "QA_BUNDLE_ROOT": str(tmp_path / "bundle"), "QA_PG_BIN_DIR": str(env_bin)})
        == env_bin
    )


def test_find_bin_dir_requires_both_initdb_and_pg_ctl(tmp_path, monkeypatch):
    monkeypatch.setattr(ep, "REPO_ROOT", tmp_path / "repo")
    half = tmp_path / "half"
    half.mkdir()
    (half / _exe("initdb")).write_bytes(b"x")
    assert find_postgres_bin_dir(half, env={"PATH": ""}) is None


# ---------------------------------------------------------------------------
# password file
# ---------------------------------------------------------------------------

def test_ensure_password_file_creates_and_reuses(tmp_path):
    path = tmp_path / "secrets" / "pg_password"
    secret = ensure_password_file(path)
    assert len(secret) >= 24 and path.read_text(encoding="utf-8") == secret
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert ensure_password_file(path) == secret
    assert not [p for p in path.parent.iterdir() if p.name.endswith(".tmp")]


def test_ensure_password_file_reads_existing_stripped(tmp_path):
    path = tmp_path / "pw"
    path.write_text("  existing-secret \n", encoding="utf-8")
    assert ensure_password_file(path) == "existing-secret"


def test_ensure_password_file_regenerates_empty(tmp_path):
    path = tmp_path / "pw"
    path.write_text("   \n", encoding="utf-8")
    secret = ensure_password_file(path)
    assert secret and path.read_text(encoding="utf-8") == secret


def test_ensure_password_file_refuses_symlink(tmp_path, monkeypatch):
    path = tmp_path / "pw"
    monkeypatch.setattr(ep, "is_link_or_reparse", lambda p: Path(p) == path)
    with pytest.raises(EmbeddedPostgresError, match="symlink"):
        ensure_password_file(path)
    assert not path.exists()


def test_ensure_password_file_refuses_real_symlink(tmp_path):
    target = tmp_path / "target"
    target.write_text("victim", encoding="utf-8")
    link = tmp_path / "pw-link"
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"symlinks unavailable: {exc}")
    with pytest.raises(EmbeddedPostgresError):
        ensure_password_file(link)
    assert target.read_text(encoding="utf-8") == "victim"


def test_ensure_password_file_refuses_directory(tmp_path):
    path = tmp_path / "pwdir"
    path.mkdir()
    with pytest.raises(EmbeddedPostgresError, match="regular"):
        ensure_password_file(path)


# ---------------------------------------------------------------------------
# ports
# ---------------------------------------------------------------------------

def test_port_helpers_detect_listener_and_pick_another():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        busy = server.getsockname()[1]
        assert is_tcp_port_open("127.0.0.1", busy) is True
        picked = pick_available_port(busy)
        assert picked != busy and 1 <= picked <= 65535


def test_port_helpers_reject_non_loopback():
    with pytest.raises(EmbeddedPostgresError):
        is_tcp_port_open("10.0.0.1", 5433)
    with pytest.raises(EmbeddedPostgresError):
        pick_available_port(5433, host="0.0.0.0")


# ---------------------------------------------------------------------------
# supervisor lifecycle
# ---------------------------------------------------------------------------

def _assert_safe_calls(runner: FakePgRunner) -> None:
    for cmd, kwargs in runner.calls:
        assert kwargs.get("shell") is False
        assert all(SECRET not in part for part in cmd), cmd


def test_initdb_start_stop_commands(pg_layout, monkeypatch):
    monkeypatch.setattr(ep, "is_tcp_port_open", lambda *a, **k: False)
    runner = FakePgRunner()
    sup = make_supervisor(pg_layout, runner)
    info = sup.start(timeout_s=20.0)

    initdb = runner.commands("initdb")[0]
    assert initdb[1:5] == ["-D", str(pg_layout.data_dir), "-U", "qa_visual"]
    assert "--encoding=UTF8" in initdb and "--auth=scram-sha-256" in initdb
    assert f"--pwfile={pg_layout.password_file}" in initdb
    conf = (pg_layout.data_dir / "postgresql.conf").read_text(encoding="utf-8")
    assert "listen_addresses = '127.0.0.1'" in conf and "port = 5433" in conf

    start = [c for c in runner.commands("pg_ctl") if c[-1] == "start"][0]
    assert start[1:] == [
        "-D", str(pg_layout.data_dir), "-l", str(pg_layout.root / "logs" / "pg.log"),
        "-o", "-h 127.0.0.1 -p 5433", "-w", "-t", "20", "start",
    ]
    start_kwargs = [k for c, k in runner.calls if c == start][0]
    assert start_kwargs["stdout"] is subprocess.DEVNULL and "PGPASSWORD" not in start_kwargs["env"]

    assert info == {
        "host": "127.0.0.1", "port": 5433, "database": "qa_visual", "username": "qa_visual",
        "data_dir": str(pg_layout.data_dir), "mode": "embedded_pg",
    }
    assert SECRET not in json.dumps(info)

    sup.stop(timeout_s=10.0)
    stop = [c for c in runner.commands("pg_ctl") if c[-1] == "stop"][0]
    assert stop[1:] == ["-D", str(pg_layout.data_dir), "-m", "fast", "-w", "-t", "10", "stop"]
    assert sup.started is False
    _assert_safe_calls(runner)


def test_initialize_skipped_when_pg_version_exists(pg_layout):
    pg_layout.data_dir.mkdir()
    (pg_layout.data_dir / "PG_VERSION").write_text("17\n", encoding="utf-8")
    runner = FakePgRunner()
    assert make_supervisor(pg_layout, runner).initialize_if_needed() is False
    assert runner.commands("initdb") == []


def test_initialize_refuses_non_empty_foreign_dir(pg_layout):
    pg_layout.data_dir.mkdir()
    (pg_layout.data_dir / "user-file.txt").write_text("keep me", encoding="utf-8")
    runner = FakePgRunner()
    with pytest.raises(EmbeddedPostgresError, match="not empty"):
        make_supervisor(pg_layout, runner).initialize_if_needed()
    assert runner.commands("initdb") == []
    assert (pg_layout.data_dir / "user-file.txt").read_text(encoding="utf-8") == "keep me"


def test_initdb_creates_password_file_when_missing(tmp_path, monkeypatch):
    runner = FakePgRunner()
    pw = tmp_path / "secrets" / "new_pw"
    sup = EmbeddedPostgresSupervisor(
        pg_bin_dir=make_bin_dir(tmp_path), data_dir=tmp_path / "data", password_file=pw, runner=runner
    )
    assert sup.initialize_if_needed() is True
    assert pw.is_file() and pw.read_text(encoding="utf-8").strip()


def test_start_failure_message_is_sanitized(pg_layout, monkeypatch):
    monkeypatch.setattr(ep, "is_tcp_port_open", lambda *a, **k: False)

    def runner(cmd, **kwargs):
        if Path(cmd[0]).name.startswith("initdb"):
            return SimpleNamespace(returncode=1, stdout="", stderr=f"boom password={SECRET}")
        raise AssertionError(cmd)

    with pytest.raises(EmbeddedPostgresError) as excinfo:
        make_supervisor(pg_layout, runner).start()
    assert SECRET not in str(excinfo.value) and "***" in str(excinfo.value)


def test_start_refuses_port_owned_by_someone_else(pg_layout, monkeypatch):
    monkeypatch.setattr(ep, "is_tcp_port_open", lambda *a, **k: True)
    runner = FakePgRunner()
    with pytest.raises(EmbeddedPostgresError, match="EMBEDDED_PG_PORT_IN_USE"):
        make_supervisor(pg_layout, runner).start()
    assert [c for c in runner.commands("pg_ctl") if c[-1] == "start"] == []


def test_start_adopts_running_instance_port_from_postmaster_pid(pg_layout, monkeypatch):
    monkeypatch.setattr(ep, "is_tcp_port_open", lambda host, port, **k: port == 5544)
    pg_layout.data_dir.mkdir()
    (pg_layout.data_dir / "PG_VERSION").write_text("17\n", encoding="utf-8")
    (pg_layout.data_dir / "postmaster.pid").write_text("1234\nC:/x\n0\n5544\n\n127.0.0.1\n", encoding="utf-8")
    runner = FakePgRunner()
    runner.running = True
    sup = make_supervisor(pg_layout, runner)
    info = sup.start()
    assert info["adopted"] is True and info["port"] == 5544 and sup.started is True
    assert [c for c in runner.commands("pg_ctl") if c[-1] == "start"] == []


def test_stop_is_idempotent(pg_layout):
    runner = FakePgRunner()
    sup = make_supervisor(pg_layout, runner)
    sup.stop()  # not initialized: no commands
    assert runner.calls == []
    pg_layout.data_dir.mkdir()
    (pg_layout.data_dir / "PG_VERSION").write_text("17\n", encoding="utf-8")
    sup.stop()  # initialized but not running: only a status probe
    assert [c[-1] for c in runner.commands("pg_ctl")] == ["status"]


def test_ensure_database_exists_creates_with_pgpassword_env(pg_layout):
    runner = FakePgRunner(db_exists=False)
    sup = make_supervisor(pg_layout, runner)
    sup.ensure_database_exists()
    psql_calls = [(c, k) for c, k in runner.calls if "psql" in Path(c[0]).name]
    assert len(psql_calls) == 2
    assert psql_calls[1][0][-1] == 'CREATE DATABASE "qa_visual" OWNER "qa_visual" ENCODING \'UTF8\' TEMPLATE template0'
    for cmd, kwargs in psql_calls:
        assert kwargs["env"]["PGPASSWORD"] == SECRET
        assert kwargs["shell"] is False
        assert "-h" in cmd and cmd[cmd.index("-h") + 1] == "127.0.0.1"
    _assert_safe_calls(runner)


def test_ensure_database_exists_noop_when_present(pg_layout):
    runner = FakePgRunner(db_exists=True)
    make_supervisor(pg_layout, runner).ensure_database_exists()
    assert len(runner.calls) == 1


def test_env_vars_contract(pg_layout):
    env = make_supervisor(pg_layout, FakePgRunner(), port=5555).env_vars()
    assert env == {
        "QA_DB_MODE": "embedded", "DATABASE_HOST": "127.0.0.1", "DATABASE_PORT": "5555",
        "POSTGRES_DB": "qa_visual", "POSTGRES_USER": "qa_visual", "POSTGRES_PASSWORD": SECRET,
        "QA_DB_PASSWORD_FILE": str(pg_layout.password_file),
    }


# ---------------------------------------------------------------------------
# all-in-one orchestrator
# ---------------------------------------------------------------------------

class FakeProcess:
    def __init__(self) -> None:
        self.rc = None

    def poll(self):
        return self.rc


class FakeStack:
    def __init__(self, events, *, fail_start=False, **kwargs):
        self.events = events
        self.kwargs = kwargs
        self.fail_start = fail_start
        self.api_process = None
        self.worker_process = None

    def start(self):
        self.events.append("stack.start")
        if self.fail_start:
            raise RuntimeError(f"cannot start api password={SECRET}")
        self.api_process = FakeProcess()

    def stop(self):
        self.events.append("stack.stop")


class FakePg:
    def __init__(self, events, *, running=False, fail_start=False, **kwargs):
        self.events = events
        self.kwargs = kwargs
        self.port = kwargs["port"]
        self.running = running
        self.fail_start = fail_start
        self.started = False
        self.secret_for_redaction = SECRET

    def is_running(self):
        return self.running

    def start(self, timeout_s=20.0):
        self.events.append("pg.start")
        if self.fail_start:
            raise EmbeddedPostgresError("pg_ctl start failed with exit code 1")
        self.started = True
        return {"host": "127.0.0.1", "port": self.port, "mode": "embedded_pg"}

    def ensure_database_exists(self):
        self.events.append("pg.ensure_db")

    def stop(self, timeout_s=10.0):
        self.events.append("pg.stop")
        self.started = False

    def env_vars(self):
        return {
            "QA_DB_MODE": "embedded", "DATABASE_HOST": "127.0.0.1", "DATABASE_PORT": str(self.port),
            "POSTGRES_DB": "qa_visual", "POSTGRES_USER": "qa_visual", "POSTGRES_PASSWORD": SECRET,
            "QA_DB_PASSWORD_FILE": "pw",
        }


class Harness:
    def __init__(self, tmp_path, monkeypatch, *, port_open=False, bins=True, migration_rc=0,
                 stack_fail=False, pg_fail=False, pg_running=False, http_ok=True, env=None, **kwargs):
        self.events: list[str] = []
        self.statuses: list[dict] = []
        self.runner_calls: list[tuple[list[str], dict]] = []
        self.stacks: list[FakeStack] = []
        self.pgs: list[FakePg] = []
        self.status_file = tmp_path / "status" / "backend-status.json"
        self.bin_dir = tmp_path / "pgbin"
        real_write = all_in_one.write_status_file

        def recording_write(path, payload):
            self.statuses.append(dict(payload))
            real_write(path, payload)

        monkeypatch.setattr(all_in_one, "write_status_file", recording_write)

        def runner(cmd, **kw):
            self.runner_calls.append((list(cmd), kw))
            self.events.append("migrate")
            return SimpleNamespace(returncode=migration_rc, stdout="",
                                   stderr="" if migration_rc == 0 else f"FATAL: password {SECRET} rejected")

        def stack_factory(**kw):
            stack = FakeStack(self.events, fail_start=stack_fail, **kw)
            self.stacks.append(stack)
            return stack

        def pg_factory(**kw):
            pg = FakePg(self.events, running=pg_running, fail_start=pg_fail, **kw)
            self.pgs.append(pg)
            return pg

        def http_check(url):
            self.events.append("http_check")
            if not http_ok and self.stacks and self.stacks[-1].api_process is not None:
                self.stacks[-1].api_process.rc = 3
            return http_ok

        self.orch = AllInOneOrchestrator(
            status_file=self.status_file,
            app_data_dir=tmp_path / "appdata",
            base_env=env if env is not None else {},
            runner=runner,
            port_probe=lambda host, port: port_open(port) if callable(port_open) else port_open,
            find_bins=lambda explicit, env=None: self.bin_dir if bins else None,
            pg_supervisor_factory=pg_factory,
            stack_factory=stack_factory,
            http_check=http_check,
            port_picker=lambda preferred, host: 6100,
            ready_timeout_s=1.0,
            poll_interval_s=0.01,
            **kwargs,
        )

    @property
    def phases(self) -> list[str]:
        return [s["phase"] for s in self.statuses]


def test_auto_uses_external_when_port_open(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True, bins=True)
    status = h.orch.start()
    assert h.orch.db_mode == "external" and status["db_mode"] == "external"
    assert h.pgs == []
    assert h.stacks[0].kwargs["base_env"]["DATABASE_PORT"] == "5433"
    assert h.stacks[0].kwargs["base_env"]["QA_DB_MODE"] == "external"


def test_auto_embedded_when_qa_db_mode_forces_embedded(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=lambda p: False, bins=True, env={"QA_DB_MODE": "embedded"})
    h.orch.start()
    assert h.orch.db_mode == "embedded"


def test_auto_embedded_moves_off_occupied_port_when_qa_db_mode_embedded(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True, bins=True, env={"QA_DB_MODE": "embedded"})
    status = h.orch.start()
    assert h.orch.db_mode == "embedded"
    assert h.pgs[0].port == 6100 and status["db_port"] == 6100
    assert h.stacks[0].kwargs["base_env"]["DATABASE_PORT"] == "6100"


def test_auto_falls_back_to_embedded_when_external_closed(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True)
    status = h.orch.start()
    assert h.orch.db_mode == "embedded" and status["db_mode"] == "embedded"
    pg = h.pgs[0]
    assert pg.kwargs["pg_bin_dir"] == h.bin_dir
    assert pg.kwargs["data_dir"] == tmp_path / "appdata" / "pgdata"
    assert pg.kwargs["password_file"] == tmp_path / "appdata" / "secrets" / "pg_password"
    assert h.events[:3] == ["pg.start", "pg.ensure_db", "migrate"]
    child_env = h.stacks[0].kwargs["base_env"]
    assert child_env["QA_APP_DATA_DIR"] == str(tmp_path / "appdata")
    assert child_env["POSTGRES_PASSWORD"] == SECRET  # child env only
    assert h.runner_calls[0][1]["env"]["DATABASE_HOST"] == "127.0.0.1"


def test_auto_without_external_or_binaries_fails_with_clear_code(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=False)
    with pytest.raises(AllInOneConfigError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "EMBEDDED_PG_BINARIES_MISSING"
    assert "prepare-portable-pg.ps1" in str(excinfo.value)
    final = json.loads(h.status_file.read_text(encoding="utf-8"))
    assert final["phase"] == "error" and final["error_code"] == "EMBEDDED_PG_BINARIES_MISSING"
    assert h.stacks == []


def test_external_mode_unreachable_fails_fast(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, db_mode="external")
    with pytest.raises(AllInOneError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "EXTERNAL_DB_UNREACHABLE"
    assert h.phases == ["starting_db", "error"]


def test_embedded_mode_requires_binaries_even_if_port_open(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True, bins=False, db_mode="embedded")
    with pytest.raises(AllInOneConfigError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "EMBEDDED_PG_BINARIES_MISSING"


def test_status_phase_transitions_and_atomic_file(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True)
    orch = h.orch
    original_http = orch.http_check

    def http_then_stop(url):
        orch.request_stop()
        return original_http(url)

    orch.http_check = http_then_stop
    assert orch.run() == 0
    assert h.phases == ["starting_db", "migrating_db", "starting_backend", "ready", "stopping", "stopped"]
    ready = h.statuses[3]
    assert ready["api_url"] == "http://127.0.0.1:8001"
    assert ready["db_mode"] == "embedded" and ready["db_port"] == 5433
    assert ready["app_data_dir"] == str(tmp_path / "appdata") and ready["updated_at"]
    # backend stops before embedded PG
    assert h.events[-2:] == ["stack.stop", "pg.stop"]
    final = json.loads(h.status_file.read_text(encoding="utf-8"))
    assert final["phase"] == "stopped"
    assert not [p for p in h.status_file.parent.iterdir() if p.name.endswith(".tmp")]
    for s in h.statuses:
        assert SECRET not in json.dumps(s)


def test_skip_migrations(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True, skip_migrations=True)
    h.orch.start()
    assert h.runner_calls == [] and "migrating_db" in h.phases


def test_migration_command_and_env(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True, python_executable="py-exe")
    h.orch.start()
    cmd, kwargs = h.runner_calls[0]
    assert cmd == ["py-exe", "-m", "alembic", "upgrade", "head"]
    assert kwargs["shell"] is False and kwargs["env"]["DATABASE_PORT"] == "5433"


def test_migration_failure_cleans_up_and_redacts(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True, migration_rc=1)
    with pytest.raises(AllInOneError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "MIGRATION_FAILED"
    assert h.phases == ["starting_db", "migrating_db", "error"]
    assert h.events[-1] == "pg.stop" and "stack.start" not in h.events
    error = h.statuses[-1]
    assert error["error_code"] == "MIGRATION_FAILED"
    assert SECRET not in error["error_message"] and "***" in error["error_message"]
    assert SECRET not in h.status_file.read_text(encoding="utf-8")


def test_backend_exit_before_ready_stops_backend_then_pg(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True, http_ok=False)
    with pytest.raises(AllInOneError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "BACKEND_START_FAILED"
    assert h.phases == ["starting_db", "migrating_db", "starting_backend", "error"]
    stops = [e for e in h.events if e.endswith(".stop")]
    assert stops == ["stack.stop", "pg.stop"]


def test_backend_start_exception_is_redacted(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True, stack_fail=True)
    with pytest.raises(AllInOneError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "BACKEND_START_FAILED"
    assert SECRET not in h.statuses[-1]["error_message"]
    assert [e for e in h.events if e.endswith(".stop")] == ["stack.stop", "pg.stop"]


def test_embedded_start_failure_reports_code(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True, pg_fail=True)
    with pytest.raises(AllInOneError) as excinfo:
        h.orch.start()
    assert excinfo.value.code == "EMBEDDED_PG_START_FAILED"
    assert h.statuses[-1]["error_code"] == "EMBEDDED_PG_START_FAILED"
    assert "pg.stop" not in h.events  # never started -> nothing to stop


def test_external_db_is_never_stopped(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=True)
    h.orch.start()
    h.orch.shutdown()
    assert h.events.count("stack.stop") == 1 and "pg.stop" not in h.events
    h.orch.shutdown()  # idempotent
    assert h.events.count("stack.stop") == 1


@pytest.mark.parametrize("field,value", [("host", "0.0.0.0"), ("db_host", "10.0.0.2"), ("db_mode", "docker")])
def test_orchestrator_rejects_invalid_config(tmp_path, field, value):
    with pytest.raises(AllInOneConfigError):
        AllInOneOrchestrator(app_data_dir=tmp_path, base_env={}, **{field: value})


def test_status_file_refuses_symlink(tmp_path, monkeypatch):
    target = tmp_path / "status.json"
    monkeypatch.setattr(all_in_one, "is_link_or_reparse", lambda p: Path(p) == target)
    with pytest.raises(AllInOneConfigError):
        all_in_one.write_status_file(target, {"phase": "starting_db"})


def test_describe_plan_has_no_password_and_no_side_effects(tmp_path, monkeypatch):
    h = Harness(tmp_path, monkeypatch, port_open=False, bins=True,
                env={"POSTGRES_PASSWORD": SECRET})
    plan = h.orch.describe_plan()
    assert plan["db_mode_resolved"] == "embedded" and plan["pg_bin_dir"] == str(h.bin_dir)
    assert SECRET not in json.dumps(plan)
    assert h.pgs == [] and h.statuses == [] and not (tmp_path / "appdata").exists()


def test_main_print_plan_external(tmp_path, capsys):
    rc = all_in_one.main(["--print-plan", "--db-mode", "external", "--app-data-dir", str(tmp_path / "ad"),
                          "--port", "8123", "--no-worker", "--skip-migrations"])
    assert rc == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["db_mode_resolved"] == "external" and plan["api_url"] == "http://127.0.0.1:8123"
    assert plan["worker_enabled"] is False and plan["migrations"] is None


def test_main_rejects_non_loopback(capsys):
    assert all_in_one.main(["--print-plan", "--host", "0.0.0.0"]) == 2
    assert "INVALID_CONFIG" in capsys.readouterr().err


def test_managed_runtime_injects_app_data_dir_into_child_env(tmp_path):
    orch = AllInOneOrchestrator(
        base_env={"QA_MANAGED_RUNTIME": "1", "LOCALAPPDATA": str(tmp_path / "localapp")},
    )
    env = orch.child_env()
    assert env["QA_APP_DATA_DIR"] == str(orch.app_data_dir)
