"""M5-1: runtime path SSOT precedence, managed/dev defaults, copy-only legacy OCR
migration, and /api/v1/system diagnostics + migration endpoints (no DB, no adb)."""
from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
import stat
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.app import runtime_paths as rp
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import device_manager, qa_runner
from backend.desktop import local_launcher

client = TestClient(app)  # no lifespan -> no DB

MANAGED_KEYS = (
    "QA_APP_DATA_DIR", "QA_MANAGED_RUNTIME", "QA_BUNDLE_ROOT", "QA_PG_BIN_DIR", "QA_PG_DATA_DIR",
    "QA_DB_PASSWORD_FILE", "QA_OCR_PYTHON", "QA_OCR_MODEL_ROOT", "STORAGE_ROOT", "QA_SCENARIOS_ROOT",
    "QA_RUNS_ROOT", "QA_RECORDINGS_ROOT", "QA_DB_MODE",
    "QA_SCRCPY_SERVER_PATH", "QA_SCRCPY_SERVER_VERSION",
)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """Isolate REPO_ROOT (legacy cache) and process env from the real machine."""
    fake_repo = tmp_path / "repo"
    fake_repo.mkdir()
    monkeypatch.setattr(rp, "REPO_ROOT", fake_repo)
    for key in MANAGED_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(rp.shutil, "which", lambda name: None)
    return fake_repo


def _venv_python(venv: Path) -> Path:
    exe = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    exe.parent.mkdir(parents=True, exist_ok=True)
    exe.write_bytes(b"fake-python")
    return exe


def _legacy(repo: Path) -> tuple[Path, Path]:
    py = repo / ".pytest_cache/phase3-ocr-05/windows-venv/Scripts/python.exe"
    py.parent.mkdir(parents=True)
    py.write_bytes(b"legacy-python")
    models = repo / ".pytest_cache/phase3-ocr-05/model-cache/official_models"
    (models / "PP-OCRv5_server_det").mkdir(parents=True)
    (models / "PP-OCRv5_server_det" / "inference.pdiparams").write_bytes(b"x" * 1000)
    (models / "PP-OCRv5_server_det" / "inference.yml").write_text("model: det\n", encoding="utf-8")
    (models / "README.txt").write_text("legacy", encoding="utf-8")
    return py, models


def _fake_reparse_lstat(monkeypatch, target: Path):
    real_lstat = os.lstat

    def fake(path):
        st = real_lstat(path)
        if Path(path) == target:
            return SimpleNamespace(
                st_mode=(st.st_mode & ~stat.S_IFMT(st.st_mode)) | stat.S_IFLNK,
                st_file_attributes=getattr(st, "st_file_attributes", 0) | 0x400,
                st_size=st.st_size,
            )
        return st

    monkeypatch.setattr(os, "lstat", fake)


# ---------------------------------------------------------------------------
# mode & data roots
# ---------------------------------------------------------------------------

def test_default_app_data_dir_platform_and_override(tmp_path):
    assert rp.default_app_data_dir({"QA_APP_DATA_DIR": str(tmp_path / "x")}) == tmp_path / "x"
    with pytest.raises(ValueError):
        rp.default_app_data_dir({"QA_APP_DATA_DIR": "bad\x00path"})
    if os.name == "nt":
        assert rp.default_app_data_dir({"LOCALAPPDATA": str(tmp_path)}) == tmp_path / "QAVisualAutomation"
        assert rp.default_app_data_dir({}) == Path.home() / "AppData" / "Local" / "QAVisualAutomation"


def test_managed_mode_detection():
    assert rp.is_managed_app_mode({}) is False
    assert rp.is_managed_app_mode({"QA_MANAGED_RUNTIME": "0"}) is False
    assert rp.is_managed_app_mode({"QA_MANAGED_RUNTIME": "1"}) is True
    assert rp.is_managed_app_mode({"QA_APP_DATA_DIR": "C:/x"}) is True
    assert rp.is_managed_app_mode({"QA_BUNDLE_ROOT": "C:/b"}) is True
    assert rp.bundle_root({}) is None and rp.bundle_root({"QA_BUNDLE_ROOT": ""}) is None


def test_data_roots_dev_vs_managed_vs_explicit(repo, tmp_path):
    dev = {}
    assert rp.resolve_storage_root(dev) == repo / "storage" / "local"
    assert rp.resolve_scenarios_root(dev) == repo / "scenarios"
    assert rp.resolve_qa_runs_root(dev) == repo / "storage" / "qa_runs"
    assert rp.resolve_recordings_root(dev) == repo / "storage" / "recordings"

    app_data = tmp_path / "appdata"
    managed = {"QA_APP_DATA_DIR": str(app_data)}
    assert rp.resolve_storage_root(managed) == app_data / "storage" / "local"
    assert rp.resolve_scenarios_root(managed) == app_data / "scenarios"
    assert rp.resolve_qa_runs_root(managed) == app_data / "storage" / "qa_runs"
    assert rp.resolve_recordings_root(managed) == app_data / "storage" / "recordings"
    assert rp.pg_data_dir(managed) == app_data / "pgdata"
    assert rp.pg_password_file(managed) == app_data / "secrets" / "pg_password"

    explicit = {**managed, "STORAGE_ROOT": "S", "QA_SCENARIOS_ROOT": "C", "QA_RUNS_ROOT": "R",
                "QA_RECORDINGS_ROOT": "V", "QA_PG_DATA_DIR": "P", "QA_DB_PASSWORD_FILE": "F"}
    assert rp.resolve_storage_root(explicit) == Path("S")
    assert rp.resolve_scenarios_root(explicit) == Path("C")
    assert rp.resolve_qa_runs_root(explicit) == Path("R")
    assert rp.resolve_recordings_root(explicit) == Path("V")
    assert rp.pg_data_dir(explicit) == Path("P")
    assert rp.pg_password_file(explicit) == Path("F")


def test_qa_runner_roots_delegate_and_preserve_env(repo, tmp_path, monkeypatch):
    assert qa_runner.default_runs_root() == repo / "storage" / "qa_runs"
    assert qa_runner.default_scenarios_root() == repo / "scenarios"
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "ad"))
    assert qa_runner.default_runs_root() == tmp_path / "ad" / "storage" / "qa_runs"
    monkeypatch.setenv("QA_RUNS_ROOT", str(tmp_path / "runs"))
    monkeypatch.setenv("QA_SCENARIOS_ROOT", str(tmp_path / "scen"))
    assert qa_runner.default_runs_root() == tmp_path / "runs"
    assert qa_runner.default_scenarios_root() == tmp_path / "scen"


# ---------------------------------------------------------------------------
# OCR / PostgreSQL precedence
# ---------------------------------------------------------------------------

def test_ocr_python_and_model_precedence(repo, tmp_path):
    legacy_py, legacy_models = _legacy(repo)
    app_data = tmp_path / "appdata"
    bundle = tmp_path / "bundle"
    env = {"QA_APP_DATA_DIR": str(app_data), "QA_BUNDLE_ROOT": str(bundle)}

    assert rp.resolve_ocr_python_path(env) == (legacy_py, "legacy_cache")
    assert rp.resolve_ocr_model_root_path(env) == (legacy_models, "legacy_cache")
    assert rp.resolve_ocr_python_path(env, auto_detect=False) == (None, "missing")
    assert rp.resolve_ocr_model_root_path(env, auto_detect=False) == (None, "missing")

    app_py = _venv_python(app_data / "runtime/ocr/venv")
    (app_data / "runtime/ocr/official_models").mkdir(parents=True)
    assert rp.resolve_ocr_python_path(env) == (app_py, "app_data")
    assert rp.resolve_ocr_model_root_path(env)[1] == "app_data"

    bundle_py = _venv_python(bundle / "runtime/ocr/venv")
    (bundle / "runtime/ocr/official_models").mkdir(parents=True)
    assert rp.resolve_ocr_python_path(env) == (bundle_py, "bundle")
    assert rp.resolve_ocr_model_root_path(env)[1] == "bundle"

    explicit_py = tmp_path / "explicit.exe"
    explicit_py.write_bytes(b"p")
    explicit_models = tmp_path / "explicit-models"
    explicit_models.mkdir()
    env2 = {**env, "QA_OCR_PYTHON": str(explicit_py), "QA_OCR_MODEL_ROOT": str(explicit_models)}
    assert rp.resolve_ocr_python_path(env2) == (explicit_py, "env")
    assert rp.resolve_ocr_model_root_path(env2) == (explicit_models, "env")

    # Explicit-but-invalid env never silently falls back to another candidate.
    env3 = {**env, "QA_OCR_PYTHON": str(tmp_path / "nope.exe"), "QA_OCR_MODEL_ROOT": str(tmp_path / "nope")}
    assert rp.resolve_ocr_python_path(env3) == (None, "missing")
    assert rp.resolve_ocr_model_root_path(env3) == (None, "missing")


def test_ocr_candidates_reject_symlink_or_reparse(repo, tmp_path, monkeypatch):
    legacy_py, legacy_models = _legacy(repo)
    _fake_reparse_lstat(monkeypatch, legacy_models)
    assert rp.resolve_ocr_model_root_path({"QA_APP_DATA_DIR": str(tmp_path / "ad")}) == (None, "missing")
    _fake_reparse_lstat(monkeypatch, legacy_py)
    assert rp.resolve_ocr_python_path({"QA_APP_DATA_DIR": str(tmp_path / "ad")}) == (None, "missing")


def test_qa_runner_ocr_paths_preserve_explicit_env_and_use_ssot(repo, tmp_path, monkeypatch):
    legacy_py, legacy_models = _legacy(repo)
    assert qa_runner._ocr_python() == legacy_py
    assert qa_runner._ocr_model_root() == legacy_models
    app_data = tmp_path / "ad"
    monkeypatch.setenv("QA_APP_DATA_DIR", str(app_data))
    app_py = _venv_python(app_data / "runtime/ocr/venv")
    assert qa_runner._ocr_python() == app_py
    monkeypatch.setenv("QA_OCR_PYTHON", str(tmp_path / "missing.exe"))
    monkeypatch.setenv("QA_OCR_MODEL_ROOT", str(tmp_path / "missing-models"))
    assert qa_runner._ocr_python() == tmp_path / "missing.exe"
    assert qa_runner._ocr_model_root() == tmp_path / "missing-models"


def test_launcher_auto_detect_delegates_to_runtime_paths(repo, tmp_path, monkeypatch):
    app_data = tmp_path / "ad"
    models = app_data / "runtime/ocr/official_models"
    models.mkdir(parents=True)
    _, mr = local_launcher.resolve_optional_local_paths(base_env={"QA_APP_DATA_DIR": str(app_data)}, auto_detect=True)
    assert mr == str(models.resolve())
    # auto_detect=False keeps the launcher fully explicit.
    assert local_launcher.resolve_optional_local_paths(
        base_env={"QA_APP_DATA_DIR": str(app_data)}, auto_detect=False
    ) == (None, None)
    # Auto-detected but broken venv (pyvenv.cfg without home) still fails closed.
    if os.name != "nt":
        return
    venv = app_data / "runtime/ocr/venv"
    _venv_python(venv)
    (venv / "Lib" / "site-packages").mkdir(parents=True)
    (venv / "pyvenv.cfg").write_text("include-system-site-packages = false\nversion = 3.12.14\n", encoding="utf-8")
    with pytest.raises(local_launcher.LauncherConfigError):
        local_launcher.resolve_optional_local_paths(base_env={"QA_APP_DATA_DIR": str(app_data)}, auto_detect=True)


def test_resolve_pg_bin_dir_order_and_validation(repo, tmp_path, monkeypatch):
    def make_bin(path: Path) -> Path:
        path.mkdir(parents=True)
        for name in ("initdb", "pg_ctl"):
            (path / (f"{name}.exe" if os.name == "nt" else name)).write_bytes(b"x")
        return path

    app_data = tmp_path / "ad"
    env = {"QA_APP_DATA_DIR": str(app_data), "QA_BUNDLE_ROOT": str(tmp_path / "bundle")}
    assert rp.resolve_pg_bin_dir(env) is None

    which_bin = make_bin(tmp_path / "which-bin")
    monkeypatch.setattr(rp.shutil, "which", lambda name: str(which_bin / "initdb.exe"))
    assert rp.resolve_pg_bin_dir(env) == which_bin
    repo_bin = make_bin(repo / "desktop/resources/postgres/bin")
    assert rp.resolve_pg_bin_dir(env) == repo_bin
    app_bin = make_bin(app_data / "runtime/postgres/bin")
    assert rp.resolve_pg_bin_dir(env) == app_bin
    bundle_bin = make_bin(tmp_path / "bundle/runtime/postgres/bin")
    assert rp.resolve_pg_bin_dir(env) == bundle_bin

    incomplete = tmp_path / "incomplete"
    incomplete.mkdir()
    (incomplete / ("initdb.exe" if os.name == "nt" else "initdb")).write_bytes(b"x")
    assert rp.resolve_pg_bin_dir({**env, "QA_PG_BIN_DIR": str(incomplete)}) == bundle_bin
    explicit = make_bin(tmp_path / "explicit")
    assert rp.resolve_pg_bin_dir({**env, "QA_PG_BIN_DIR": str(explicit)}) == explicit
    _fake_reparse_lstat(monkeypatch, explicit)
    assert rp.resolve_pg_bin_dir({**env, "QA_PG_BIN_DIR": str(explicit)}) == bundle_bin


# ---------------------------------------------------------------------------
# config.py
# ---------------------------------------------------------------------------

def test_settings_password_file_and_managed_storage(repo, tmp_path, monkeypatch):
    from backend.app.config import Settings

    pw = tmp_path / "pg_password"
    pw.write_text("  s3cret\n", encoding="utf-8")
    monkeypatch.setenv("QA_DB_PASSWORD_FILE", str(pw))
    s = Settings(_env_file=None, postgres_password="")
    assert s.postgres_password == "s3cret"
    assert Settings(_env_file=None, postgres_password="given").postgres_password == "given"
    _fake_reparse_lstat(monkeypatch, pw)
    assert Settings(_env_file=None, postgres_password="").postgres_password == ""
    monkeypatch.undo()

    for key in MANAGED_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(rp, "REPO_ROOT", repo)
    assert Settings(_env_file=None).storage_root == "storage/local"
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "ad"))
    assert Settings(_env_file=None).storage_root == str(tmp_path / "ad" / "storage" / "local")
    assert Settings(_env_file=None, storage_root="explicit").storage_root == "explicit"
    monkeypatch.setenv("STORAGE_ROOT", "from-env")
    assert Settings(_env_file=None).storage_root == "from-env"


# ---------------------------------------------------------------------------
# copy-only legacy migration
# ---------------------------------------------------------------------------

def _snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_migrate_legacy_ocr_cache_is_copy_only_and_idempotent(repo, tmp_path):
    _, legacy_models = _legacy(repo)
    before = _snapshot(legacy_models)
    env = {"QA_APP_DATA_DIR": str(tmp_path / "ad")}
    result = rp.migrate_legacy_ocr_cache(env)
    dest = tmp_path / "ad/runtime/ocr/official_models"
    assert result["copied_files"] == 3
    assert result["total_bytes"] == sum(len(v) for v in before.values())
    assert result["destination"] == str(dest)
    assert result["source"] == str(legacy_models)
    assert result["skipped_existing"] == 0
    assert "not relocatable" in result["python_venv_note"]
    assert _snapshot(dest) == before
    assert _snapshot(legacy_models) == before  # source intact

    again = rp.migrate_legacy_ocr_cache(env)
    assert again["copied_files"] == 0 and again["skipped_existing"] == 3
    assert _snapshot(legacy_models) == before
    assert rp.resolve_ocr_model_root_path(env) == (dest, "app_data")


def test_migrate_legacy_ocr_cache_missing_or_unsafe(repo, tmp_path, monkeypatch):
    with pytest.raises(DomainError) as info:
        rp.migrate_legacy_ocr_cache({"QA_APP_DATA_DIR": str(tmp_path / "ad")})
    assert info.value.status == 404 and info.value.code == "LEGACY_OCR_CACHE_NOT_FOUND"

    _, legacy_models = _legacy(repo)
    _fake_reparse_lstat(monkeypatch, legacy_models)
    with pytest.raises(DomainError) as info2:
        rp.migrate_legacy_ocr_cache({"QA_APP_DATA_DIR": str(tmp_path / "ad")})
    assert info2.value.code == "LEGACY_OCR_CACHE_UNSAFE"
    assert not (tmp_path / "ad").exists()


def test_migrate_skips_nested_links_and_rejects_overlap(repo, tmp_path, monkeypatch):
    _, legacy_models = _legacy(repo)
    nested = legacy_models / "README.txt"
    _fake_reparse_lstat(monkeypatch, nested)
    result = rp.migrate_legacy_ocr_cache({"QA_APP_DATA_DIR": str(tmp_path / "ad")})
    assert result["copied_files"] == 2 and result["skipped_links"] == 1
    assert not (tmp_path / "ad/runtime/ocr/official_models/README.txt").exists()
    assert nested.is_file()

    with pytest.raises(DomainError) as info:
        rp.migrate_legacy_ocr_cache({"QA_APP_DATA_DIR": str(legacy_models / "inner")})
    assert info.value.code == "OCR_CACHE_DESTINATION_INVALID"


# ---------------------------------------------------------------------------
# diagnostics & API
# ---------------------------------------------------------------------------

def test_collect_runtime_diagnostics_shape_and_statuses(repo, tmp_path):
    _legacy(repo)
    env = {"QA_APP_DATA_DIR": str(tmp_path / "ad"), "QA_DB_MODE": "embedded"}
    diag = rp.collect_runtime_diagnostics(
        env,
        check_db=lambda: (False, "OperationalError: down"),
        check_adb=lambda: {"adb_available": True, "adb_path": "C:/adb.exe", "devices": [{"serial": "A"}, {"serial": "B"}]},
    )
    assert set(diag) == {"app_mode", "app_data_dir", "bundle_root", "database", "ocr", "adb", "paths", "checked_at"}
    assert diag["app_mode"] == "managed" and diag["bundle_root"] is None
    assert diag["database"]["status"] == "error" and diag["database"]["mode"] == "embedded_pg"
    assert diag["database"]["error"] == "OperationalError: down"
    assert diag["database"]["pg_bin_available"] is False and diag["database"]["pg_bin_dir"] is None
    assert isinstance(diag["database"]["port"], int)
    assert diag["ocr"]["status"] == "legacy_cache"
    assert diag["ocr"]["model_source"] == "legacy_cache" and diag["ocr"]["can_migrate_legacy_cache"] is True
    assert diag["adb"] == {"status": "ok", "available": True, "adb_path": "C:/adb.exe", "device_count": 2}
    assert diag["paths"]["qa_runs_root"] == str(tmp_path / "ad" / "storage" / "qa_runs")
    assert datetime.fromisoformat(diag["checked_at"]).utcoffset().total_seconds() == 0

    rp.migrate_legacy_ocr_cache(env)
    _venv_python(tmp_path / "ad/runtime/ocr/venv")
    diag2 = rp.collect_runtime_diagnostics(env, check_db=lambda: (True, None), check_adb=lambda: {"adb_available": False})
    assert diag2["ocr"]["status"] == "ok" and diag2["ocr"]["can_migrate_legacy_cache"] is False
    assert diag2["database"]["status"] == "ok" and diag2["database"]["error"] is None
    assert diag2["adb"]["status"] == "missing" and diag2["adb"]["device_count"] == 0

    diag3 = rp.collect_runtime_diagnostics({}, check_db=lambda: 1 / 0, check_adb=lambda: 1 / 0)
    assert diag3["app_mode"] == "development" and diag3["database"]["mode"] == "external_pg"
    assert diag3["database"]["status"] == "error" and "ZeroDivisionError" in diag3["database"]["error"]
    assert diag3["adb"]["status"] == "missing"


def test_default_db_check_never_raises(monkeypatch):
    import backend.app.db as db

    class BrokenEngine:
        def connect(self):
            raise RuntimeError("connection refused")

    monkeypatch.setattr(db, "engine", BrokenEngine())
    ok, err = rp._default_check_db()
    assert ok is False and err.startswith("RuntimeError")


@pytest.mark.parametrize("db_ok", [True, False])
@pytest.mark.parametrize("adb_ok", [True, False])
def test_diagnostics_endpoint(repo, tmp_path, monkeypatch, db_ok, adb_ok):
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "ad"))
    monkeypatch.setattr(rp, "_default_check_db", lambda: (True, None) if db_ok else (False, "OperationalError: refused"))
    devices = {"adb_available": True, "adb_path": "adb", "devices": [{"serial": "X"}]} if adb_ok else {"adb_available": False, "adb_path": None, "devices": []}
    monkeypatch.setattr(device_manager, "list_devices", lambda: devices)
    resp = client.get("/api/v1/system/diagnostics")
    assert resp.status_code == 200
    body = resp.json()
    assert body["app_mode"] == "managed"
    assert body["database"]["status"] == ("ok" if db_ok else "error")
    assert body["adb"]["status"] == ("ok" if adb_ok else "missing")
    assert body["adb"]["device_count"] == (1 if adb_ok else 0)
    assert body["ocr"]["status"] == "missing"
    assert body["scrcpy_server"] == {
        "available": False,
        "path": None,
        "version": rp.DEFAULT_SCRCPY_SERVER_VERSION,
        "setup_command": rp.SCRCPY_SETUP_COMMAND,
    }


def test_collect_runtime_diagnostics_scrcpy_opt_in_and_endpoint(repo, tmp_path, monkeypatch):
    env = {"QA_APP_DATA_DIR": str(tmp_path / "ad"), "QA_SCRCPY_SERVER_VERSION": "3.2"}

    # Missing scrcpy-server
    diag_missing = rp.collect_runtime_diagnostics(
        env,
        check_db=lambda: (True, None),
        check_adb=lambda: {"adb_available": True, "adb_path": "adb", "devices": []},
        include_scrcpy=True,
    )
    assert diag_missing["scrcpy_server"] == {
        "available": False,
        "path": None,
        "version": "3.2",
        "setup_command": rp.SCRCPY_SETUP_COMMAND,
    }

    # Fail-safe when probe raises or returns whitespace
    diag_err = rp.collect_runtime_diagnostics(
        env,
        check_db=lambda: (True, None),
        check_adb=lambda: {"adb_available": True, "adb_path": "adb", "devices": []},
        include_scrcpy=True,
        check_scrcpy=lambda: (_ for _ in ()).throw(RuntimeError("boom")),
    )
    assert diag_err["scrcpy_server"]["available"] is False
    assert diag_err["scrcpy_server"]["path"] is None

    diag_blank = rp.collect_runtime_diagnostics(
        env,
        check_db=lambda: (True, None),
        check_adb=lambda: {"adb_available": True, "adb_path": "adb", "devices": []},
        include_scrcpy=True,
        check_scrcpy=lambda: "   ",
    )
    assert diag_blank["scrcpy_server"]["available"] is False
    assert diag_blank["scrcpy_server"]["path"] is None

    # Installed in repo desktop/resources/scrcpy/scrcpy-server -> detected by endpoint too
    jar = repo / "desktop" / "resources" / "scrcpy" / "scrcpy-server"
    jar.parent.mkdir(parents=True, exist_ok=True)
    jar.write_bytes(b"fake-scrcpy-jar")
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "ad"))
    monkeypatch.setattr(rp, "_default_check_db", lambda: (True, None))
    monkeypatch.setattr(device_manager, "list_devices", lambda: {"adb_available": True, "adb_path": "adb", "devices": []})

    resp = client.get("/api/v1/system/diagnostics")
    assert resp.status_code == 200
    assert resp.json()["scrcpy_server"] == {
        "available": True,
        "path": str(jar),
        "version": rp.DEFAULT_SCRCPY_SERVER_VERSION,
        "setup_command": rp.SCRCPY_SETUP_COMMAND,
    }


def test_migrate_endpoint_200_and_404(repo, tmp_path, monkeypatch):
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "ad"))
    # Existing API middleware requires application/json on every POST body.
    resp = client.post("/api/v1/system/migrate-ocr-cache", json={})
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "LEGACY_OCR_CACHE_NOT_FOUND"

    _, legacy_models = _legacy(repo)
    before = _snapshot(legacy_models)
    resp = client.post("/api/v1/system/migrate-ocr-cache", json={})
    assert resp.status_code == 200
    assert resp.json()["copied_files"] == 3
    assert _snapshot(legacy_models) == before


def test_managed_runtime_without_explicit_app_data_dir_resolves_to_app_data(repo, tmp_path, monkeypatch):
    from backend.app.api.v1 import scenarios as scenarios_api
    from backend.app.config import Settings
    from backend.app.services import recorder

    expected_ad = rp.default_app_data_dir({})
    for env in ({"QA_MANAGED_RUNTIME": "1"}, {"QA_BUNDLE_ROOT": str(tmp_path / "bundle")}):
        assert rp.resolve_storage_root(env) == expected_ad / "storage" / "local"
        assert rp.resolve_scenarios_root(env) == expected_ad / "scenarios"
        assert rp.resolve_qa_runs_root(env) == expected_ad / "storage" / "qa_runs"
        assert rp.resolve_recordings_root(env) == expected_ad / "storage" / "recordings"

    monkeypatch.setenv("QA_MANAGED_RUNTIME", "1")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "localapp"))
    ad = tmp_path / "localapp" / "QAVisualAutomation" if os.name == "nt" else rp.default_app_data_dir()
    assert Settings(_env_file=None).storage_root == str(ad / "storage" / "local")
    assert scenarios_api.scenarios_root() == ad / "scenarios"
    assert recorder.default_recordings_root() == ad / "storage" / "recordings"
    assert recorder.default_scenarios_root() == ad / "scenarios"


def test_can_migrate_stays_true_when_destination_is_partial(repo, tmp_path):
    _, legacy_models = _legacy(repo)
    ad = tmp_path / "ad"
    env = {"QA_APP_DATA_DIR": str(ad)}
    partial_dest = ad / "runtime" / "ocr" / "official_models" / "PP-OCRv5_server_det"
    partial_dest.mkdir(parents=True)
    (partial_dest / "inference.yml").write_text("model: det\n", encoding="utf-8")

    diag = rp.collect_runtime_diagnostics(env, check_db=lambda: (True, None), check_adb=lambda: {"adb_available": False})
    assert diag["ocr"]["can_migrate_legacy_cache"] is True

    rp.migrate_legacy_ocr_cache(env)
    diag_after = rp.collect_runtime_diagnostics(env, check_db=lambda: (True, None), check_adb=lambda: {"adb_available": False})
    assert diag_after["ocr"]["can_migrate_legacy_cache"] is False


def test_resolve_adb_path_precedence_and_explicit_fail_closed(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(rp.shutil, "which", lambda _name: None)
    ad = tmp_path / "ad"
    bundle = tmp_path / "bundle"
    exe_name = "adb.exe" if os.name == "nt" else "adb"
    env = {"QA_APP_DATA_DIR": str(ad), "QA_BUNDLE_ROOT": str(bundle), "LOCALAPPDATA": str(tmp_path / "no-sdk")}

    assert rp.resolve_adb_path(env) is None

    path_adb = tmp_path / "path" / exe_name
    path_adb.parent.mkdir(parents=True)
    path_adb.write_bytes(b"adb")
    monkeypatch.setattr(rp.shutil, "which", lambda _name: str(path_adb))
    assert rp.resolve_adb_path(env) == path_adb

    app_adb = ad / "runtime" / "adb" / exe_name
    app_adb.parent.mkdir(parents=True)
    app_adb.write_bytes(b"adb")
    assert rp.resolve_adb_path(env) == app_adb

    bundle_adb = bundle / "runtime" / "adb" / exe_name
    bundle_adb.parent.mkdir(parents=True)
    bundle_adb.write_bytes(b"adb")
    assert rp.resolve_adb_path(env) == bundle_adb

    # Explicit invalid QA_ADB_PATH fails closed without silent fallback.
    assert rp.resolve_adb_path({**env, "QA_ADB_PATH": str(tmp_path / "missing-adb.exe")}) is None

    explicit_adb = tmp_path / "explicit" / exe_name
    explicit_adb.parent.mkdir(parents=True)
    explicit_adb.write_bytes(b"adb")
    assert rp.resolve_adb_path({**env, "QA_ADB_PATH": str(explicit_adb)}) == explicit_adb


def test_cors_allows_dynamic_loopback_ports_and_exposes_screen_headers():
    for origin in ("http://127.0.0.1:45678", "http://localhost:51234", "http://[::1]:9999"):
        resp = client.options(
            "/api/v1/devices",
            headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
        )
        assert resp.status_code == 200
        assert resp.headers.get("access-control-allow-origin") == origin

    bad = client.options(
        "/api/v1/devices",
        headers={"Origin": "http://example.com:3001", "Access-Control-Request-Method": "GET"},
    )
    assert "access-control-allow-origin" not in bad.headers

    get_resp = client.get("/health", headers={"Origin": "http://127.0.0.1:45678"})
    expose = get_resp.headers.get("access-control-expose-headers", "")
    assert "X-Screen-Width" in expose
    assert "X-Screen-Height" in expose


# ---------------------------------------------------------------------------
# M1-2a: project namespaces
# ---------------------------------------------------------------------------

# "a\\b" is a real backslash; "a\b" (backspace control char) is kept as a separate case.
INVALID_SLUGS = ["../escape", "a/b", "a\\b", "a\b", "..\\escape", "Game", "-bad", "_bad", "a\x00b", "..", ".", "a b", "a" * 65, "é"]


def test_validate_project_slug_accepts_and_rejects():
    assert rp.validate_project_slug(None) is None
    assert rp.validate_project_slug("") is None
    for ok in ("game-a", "a", "0", "game_a-1", "a" * 64):
        assert rp.validate_project_slug(ok) == ok
    for bad in INVALID_SLUGS:
        with pytest.raises(ValueError):
            rp.validate_project_slug(bad)


def test_resolve_project_namespace_none_or_empty_returns_base(tmp_path):
    base = tmp_path / "base"
    assert rp.resolve_project_namespace(base, None) == base
    assert rp.resolve_project_namespace(base, "") == base
    assert rp.resolve_project_namespace(base, None, create=True) == base
    assert not base.exists()  # shared namespace is never created here


def test_resolve_project_namespace_valid_slug_and_create(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    target = base / "projects" / "game-a"
    assert rp.resolve_project_namespace(base, "game-a") == target
    assert not (base / "projects").exists()  # create=False never touches disk
    assert rp.resolve_project_namespace(base, "game-a", create=True) == target
    assert target.is_dir()
    assert rp.resolve_project_namespace(base, "game-a", create=True) == target  # idempotent
    assert sorted(p.name for p in (base / "projects").iterdir()) == ["game-a"]


@pytest.mark.parametrize("slug", INVALID_SLUGS)
def test_resolve_project_namespace_invalid_slug_raises_without_side_effects(tmp_path, slug):
    base = tmp_path / "base"
    base.mkdir()
    with pytest.raises(ValueError):
        rp.resolve_project_namespace(base, slug, create=True)
    assert list(base.iterdir()) == []
    assert sorted(p.name for p in tmp_path.iterdir()) == ["base"]


def test_root_resolvers_isolate_project_slug(repo, tmp_path):
    env = {"QA_SCENARIOS_ROOT": str(tmp_path / "sc"), "QA_RUNS_ROOT": str(tmp_path / "runs"),
           "QA_RECORDINGS_ROOT": str(tmp_path / "rec")}
    pairs = (
        (rp.resolve_scenarios_root, tmp_path / "sc"),
        (rp.resolve_qa_runs_root, tmp_path / "runs"),
        (rp.resolve_recordings_root, tmp_path / "rec"),
    )
    for resolver, base in pairs:
        assert resolver(env) == base
        assert resolver(env, project_slug=None) == base
        assert resolver(env, project_slug="") == base
        a = resolver(env, project_slug="game-a")
        b = resolver(env, project_slug="game-b")
        assert a == base / "projects" / "game-a" and b == base / "projects" / "game-b"
        assert a != b and base in a.parents
        with pytest.raises(ValueError):
            resolver(env, project_slug="../escape")
    # dev-mode defaults are namespaced the same way
    assert rp.resolve_scenarios_root({}, project_slug="game-a") == repo / "scenarios" / "projects" / "game-a"
    assert rp.resolve_qa_runs_root({}, project_slug="game-a") == repo / "storage" / "qa_runs" / "projects" / "game-a"
    assert rp.resolve_recordings_root({}, project_slug="game-a") == repo / "storage" / "recordings" / "projects" / "game-a"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["repo"]  # resolvers never create directories
    assert list(repo.iterdir()) == []


def _make_dir_link(link: Path, target: Path) -> None:
    """Create a directory symlink, falling back to an NTFS junction on Windows; skip if impossible."""
    try:
        os.symlink(target, link, target_is_directory=True)
        return
    except (OSError, NotImplementedError) as exc:
        symlink_error = exc
    if os.name == "nt":
        try:
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
            return
        except (ImportError, AttributeError, OSError):
            pass
    pytest.skip(f"host disallows symlink/junction creation: {symlink_error}")


@pytest.mark.parametrize("which", ["projects", "slug"])
def test_resolve_project_namespace_rejects_real_link(tmp_path, which):
    base = tmp_path / "base"
    base.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    if which == "projects":
        _make_dir_link(base / "projects", outside)
    else:
        (base / "projects").mkdir()
        _make_dir_link(base / "projects" / "game-a", outside)
    for create in (False, True):
        with pytest.raises(ValueError):
            rp.resolve_project_namespace(base, "game-a", create=create)
    with pytest.raises(ValueError):
        rp.resolve_scenarios_root({"QA_SCENARIOS_ROOT": str(base)}, project_slug="game-a")
    assert list(outside.iterdir()) == []  # nothing created through the link


@pytest.mark.parametrize("which", ["base", "projects", "slug"])
def test_resolve_project_namespace_rejects_reparse_point(tmp_path, monkeypatch, which):
    """Deterministic (host-independent) reparse-point rejection via a faked lstat."""
    base = tmp_path / "base"
    (base / "projects" / "game-a").mkdir(parents=True)
    target = {"base": base, "projects": base / "projects", "slug": base / "projects" / "game-a"}[which]
    _fake_reparse_lstat(monkeypatch, target)
    for create in (False, True):
        with pytest.raises(ValueError, match="symlink/reparse"):
            rp.resolve_project_namespace(base, "game-a", create=create)
