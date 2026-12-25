"""Unit tests for QA_OCR_PYTHON resolution and backend.desktop.local_launcher."""
from __future__ import annotations

import json
import os
from pathlib import Path
import stat
import subprocess
import sys
from types import SimpleNamespace

import pytest

from backend.app.workers import ocr as ocr_worker
from backend.app.workers.ocr import OCRRunner, resolve_ocr_python
from backend.app.workers.ocr_admission import load_admission_snapshot
from backend.desktop import local_launcher
from backend.desktop.local_launcher import (
    DEFAULT_CACHED_WINDOWS_VENV,
    LauncherConfigError,
    LocalStackSupervisor,
    build_api_command,
    build_local_admission_payload,
    build_runtime_env,
    build_worker_command,
    main as launcher_main,
    resolve_optional_local_paths,
    validate_local_host,
    validate_port,
    write_local_admission_file,
)


def _make_fake_venv(tmp_path: Path, *, include_site_packages: bool = True, include_home: bool = True):
    base_dir = tmp_path / "base-python"
    base_dir.mkdir(parents=True)
    exe_name = "python.exe" if os.name == "nt" else "python"
    base_exe = base_dir / exe_name
    base_exe.write_bytes(b"fake-base-python")
    if os.name != "nt":
        base_exe.chmod(0o755)

    venv_dir = tmp_path / "ocr-venv"
    scripts_dir = venv_dir / ("Scripts" if os.name == "nt" else "bin")
    scripts_dir.mkdir(parents=True)
    venv_exe = scripts_dir / exe_name
    venv_exe.write_bytes(b"fake-venv-python")
    if os.name != "nt":
        venv_exe.chmod(0o755)

    site_dir = (
        venv_dir / "Lib" / "site-packages"
        if os.name == "nt"
        else venv_dir / "lib" / "python3.12" / "site-packages"
    )
    if include_site_packages:
        site_dir.mkdir(parents=True)

    cfg_lines = ["include-system-site-packages = false", "version = 3.12.14"]
    if include_home:
        cfg_lines.insert(0, f"home = {base_dir}")
    (venv_dir / "pyvenv.cfg").write_text("\n".join(cfg_lines) + "\n", encoding="utf-8")
    return venv_exe, base_exe, site_dir


# ---------------------------------------------------------------------------
# QA_OCR_PYTHON resolution tests
# ---------------------------------------------------------------------------


def test_resolve_ocr_python_defaults_when_env_absent():
    interpreter, site_packages = resolve_ocr_python(env={})
    expected_interp = getattr(sys, "_base_executable", sys.executable) if os.name == "nt" else sys.executable
    assert interpreter == expected_interp
    assert isinstance(site_packages, tuple)
    assert all(os.path.isabs(p) for p in site_packages)


def test_resolve_ocr_python_resolves_venv_base_and_site_packages(tmp_path):
    venv_exe, base_exe, site_dir = _make_fake_venv(tmp_path)
    interpreter, site_packages = resolve_ocr_python(env={"QA_OCR_PYTHON": str(venv_exe)})
    if os.name == "nt":
        assert interpreter == str(base_exe)
    else:
        assert interpreter == str(venv_exe)
    assert site_packages == (str(site_dir),)


def test_resolve_ocr_python_standalone_executable(tmp_path):
    standalone_dir = tmp_path / "standalone"
    standalone_dir.mkdir()
    exe = standalone_dir / ("python.exe" if os.name == "nt" else "python")
    exe.write_bytes(b"fake-standalone")
    if os.name != "nt":
        exe.chmod(0o755)

    interpreter, site_packages = resolve_ocr_python(env={"QA_OCR_PYTHON": str(exe)})
    assert interpreter == str(exe)
    assert site_packages == ()

    if os.name == "nt":
        sp = standalone_dir / "Lib" / "site-packages"
        sp.mkdir(parents=True)
        interpreter2, site_packages2 = resolve_ocr_python(env={"QA_OCR_PYTHON": str(exe)})
        assert interpreter2 == str(exe)
        assert site_packages2 == (str(sp),)


@pytest.mark.parametrize(
    "bad_value",
    [
        "",
        "python.exe",
        "./.venv/Scripts/python.exe",
        "C:\\temp\\..\\python.exe" if os.name == "nt" else "/tmp/../python",
        "\\\\server\\share\\python.exe",
        "//server/share/python",
        "C:\\bad\x00\\python.exe" if os.name == "nt" else "/tmp/bad\x00/python",
    ],
)
def test_resolve_ocr_python_rejects_invalid_values_fail_closed(bad_value):
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        resolve_ocr_python(env={"QA_OCR_PYTHON": bad_value})


def test_resolve_ocr_python_rejects_missing_or_directory(tmp_path):
    missing = tmp_path / "does-not-exist.exe"
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        resolve_ocr_python(env={"QA_OCR_PYTHON": str(missing)})
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        resolve_ocr_python(env={"QA_OCR_PYTHON": str(tmp_path)})


def test_resolve_ocr_python_rejects_venv_missing_site_packages_or_home(tmp_path):
    venv_exe, _, _ = _make_fake_venv(tmp_path / "no-sp", include_site_packages=False)
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        resolve_ocr_python(env={"QA_OCR_PYTHON": str(venv_exe)})

    if os.name == "nt":
        venv_exe2, _, _ = _make_fake_venv(tmp_path / "no-home", include_home=False)
        with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
            resolve_ocr_python(env={"QA_OCR_PYTHON": str(venv_exe2)})


def test_resolve_ocr_python_rejects_reparse_or_symlink(tmp_path, monkeypatch):
    venv_exe, _, _ = _make_fake_venv(tmp_path)
    real_lstat = os.lstat

    def fake_lstat(path):
        st = real_lstat(path)
        if Path(path) == venv_exe:
            attrs = getattr(st, "st_file_attributes", 0) | getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
            mode = st.st_mode | stat.S_IFLNK if not hasattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT") else st.st_mode
            return SimpleNamespace(st_mode=mode, st_file_attributes=attrs)
        return st

    monkeypatch.setattr(os, "lstat", fake_lstat)
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        resolve_ocr_python(env={"QA_OCR_PYTHON": str(venv_exe)})


def test_ocr_runner_launch_uses_resolved_qa_ocr_python_and_does_not_leak_to_child_env(tmp_path, monkeypatch):
    venv_exe, base_exe, site_dir = _make_fake_venv(tmp_path)
    monkeypatch.setenv("QA_OCR_PYTHON", str(venv_exe))
    captured = {}

    class FakeHandle:
        def stop(self, _deadline):
            return True

        def close(self):
            pass

    def fake_launch_contained(argv, *, env, cwd, memory_limit_bytes):
        captured["argv"] = list(argv)
        captured["env"] = dict(env)
        captured["cwd"] = cwd
        return FakeHandle()

    import backend.app.workers.ocr_containment as containment

    monkeypatch.setattr(containment, "launch_contained", fake_launch_contained)
    runner = OCRRunner(session_factory=lambda: None)
    handle = runner._launch(deadline=ocr_worker.time.monotonic() + 30.0)
    try:
        expected_interp = str(base_exe) if os.name == "nt" else str(venv_exe)
        assert captured["argv"][0] == expected_interp
        assert captured["argv"][1:3] == ["-I", "-S"]
        assert "--site-packages" in captured["argv"]
        assert str(site_dir) in captured["argv"]
        assert "QA_OCR_PYTHON" not in captured["env"]
    finally:
        runner.child_stopped = True
        runner._release_child()
        assert handle is not None


def test_ocr_runner_launch_invalid_qa_ocr_python_fails_without_quarantine(monkeypatch):
    monkeypatch.setenv("QA_OCR_PYTHON", "relative/not-allowed/python.exe")
    runner = OCRRunner(session_factory=lambda: None)
    with pytest.raises(RuntimeError, match="ENGINE_UNAVAILABLE"):
        runner._launch(deadline=ocr_worker.time.monotonic() + 30.0)
    assert not runner.quarantined
    assert runner.last_process is None
    assert runner._scratch is None


def test_resolve_ocr_python_with_existing_cached_windows_venv_if_present():
    if not DEFAULT_CACHED_WINDOWS_VENV.is_file():
        pytest.skip("local cached windows-venv not present")
    interpreter, site_packages = resolve_ocr_python(
        env={"QA_OCR_PYTHON": str(DEFAULT_CACHED_WINDOWS_VENV)}
    )
    assert os.path.isfile(interpreter)
    assert len(site_packages) == 1
    assert Path(site_packages[0]).name == "site-packages"


# ---------------------------------------------------------------------------
# backend.desktop.local_launcher tests
# ---------------------------------------------------------------------------


def test_validate_host_and_port_enforces_loopback():
    assert validate_local_host("127.0.0.1") == "127.0.0.1"
    assert validate_local_host("localhost") == "localhost"
    assert validate_local_host("::1") == "::1"
    assert validate_port(8001) == 8001

    for bad_host in ("0.0.0.0", "192.168.1.10", "", "example.com"):
        with pytest.raises(LauncherConfigError):
            validate_local_host(bad_host)
    for bad_port in (0, -1, 65536, True):
        with pytest.raises(LauncherConfigError):
            validate_port(bad_port)


def test_write_local_admission_file_passes_fail_closed_verification(tmp_path):
    admission = write_local_admission_file(tmp_path, platform_system="Windows")
    assert admission.path.is_file()
    assert len(admission.sha256) == 64
    assert len(admission.profile_ids) >= 1
    assert all("windows" in pid for pid in admission.profile_ids)

    snapshot = load_admission_snapshot(admission.env_vars())
    assert snapshot is not None
    assert snapshot.worker_target == admission.worker_target
    assert snapshot.release_id == admission.release_id
    payload = json.loads(admission.path.read_text(encoding="utf-8"))
    for entry in payload["profiles"]:
        assert snapshot.admitted(entry["profile_id"], entry["profile_digest"])


def test_write_local_admission_rejects_invalid_release_token_or_missing_profiles(tmp_path):
    with pytest.raises(LauncherConfigError):
        build_local_admission_payload(platform_system="NonExistentOS")
    with pytest.raises(LauncherConfigError):
        write_local_admission_file(tmp_path, platform_system="Windows", release_id="bad token with spaces")


def test_resolve_optional_local_paths_and_runtime_env(tmp_path):
    venv_exe, _, _ = _make_fake_venv(tmp_path)
    model_root = tmp_path / "models"
    model_root.mkdir()

    py_path, mr_path = resolve_optional_local_paths(
        ocr_python=str(venv_exe),
        ocr_model_root=str(model_root),
        base_env={},
        auto_detect=False,
    )
    assert py_path == str(venv_exe)
    assert mr_path == str(model_root.resolve())

    admission = write_local_admission_file(tmp_path / "adm", platform_system="Windows")
    env = build_runtime_env(
        admission,
        ocr_python=py_path,
        ocr_model_root=mr_path,
        base_env={"EXISTING_VAR": "keep"},
    )
    assert env["EXISTING_VAR"] == "keep"
    assert env["QA_OCR_PYTHON"] == str(venv_exe)
    assert env["QA_OCR_MODEL_ROOT"] == str(model_root.resolve())
    assert env["QA_OCR_ADMISSION_SHA256"] == admission.sha256
    assert load_admission_snapshot(env) is not None

    with pytest.raises(LauncherConfigError):
        resolve_optional_local_paths(
            ocr_python="relative/python.exe",
            base_env={},
            auto_detect=False,
        )
    with pytest.raises(LauncherConfigError):
        resolve_optional_local_paths(
            ocr_model_root=str(tmp_path / "missing-models"),
            base_env={},
            auto_detect=False,
        )


def test_local_stack_supervisor_lifecycle_and_temp_cleanup(tmp_path):
    venv_exe, _, _ = _make_fake_venv(tmp_path)
    model_root = tmp_path / "models"
    model_root.mkdir()
    spawned = []

    class FakePopen:
        def __init__(self, cmd, *, cwd, env):
            self.cmd = list(cmd)
            self.cwd = cwd
            self.env = dict(env)
            self.terminated = False
            self.killed = False
            self._rc = None
            spawned.append(self)

        def poll(self):
            return self._rc

        def terminate(self):
            self.terminated = True
            self._rc = 0

        def kill(self):
            self.killed = True
            self._rc = -9

        def wait(self, timeout=None):
            return self._rc

    sup = LocalStackSupervisor(
        host="127.0.0.1",
        port=8011,
        python_executable=sys.executable,
        ocr_python=str(venv_exe),
        ocr_model_root=str(model_root),
        with_worker=True,
        auto_detect=False,
        base_env={},
        popen_factory=FakePopen,
        temp_root=tmp_path / "scratch",
    )
    sup.start()
    assert len(spawned) == 2
    assert spawned[0].cmd == build_api_command(sys.executable, "127.0.0.1", 8011)
    assert spawned[1].cmd == build_worker_command(sys.executable)
    admission_path = Path(spawned[0].env["QA_OCR_ADMISSION_PATH"])
    assert admission_path.is_file()
    assert spawned[0].env["QA_OCR_ADMISSION_SHA256"] == spawned[1].env["QA_OCR_ADMISSION_SHA256"]
    assert spawned[1].env["QA_OCR_PYTHON"] == str(venv_exe)
    assert spawned[1].env["QA_OCR_MODEL_ROOT"] == str(model_root.resolve())

    sup.stop()
    assert all(p.terminated for p in spawned)
    assert not admission_path.exists()
    assert sup.admission is None


def test_local_stack_supervisor_cleans_up_api_if_worker_spawn_fails(tmp_path):
    spawned = []

    class FakePopen:
        def __init__(self, cmd, *, cwd, env):
            self.cmd = list(cmd)
            self.terminated = False
            self._rc = None
            spawned.append(self)

        def poll(self):
            return self._rc

        def terminate(self):
            self.terminated = True
            self._rc = 0

        def wait(self, timeout=None):
            return self._rc

    def flaky_popen(cmd, *, cwd, env):
        if len(spawned) == 1:
            raise OSError("worker spawn failed")
        return FakePopen(cmd, cwd=cwd, env=env)

    sup = LocalStackSupervisor(
        with_worker=True,
        auto_detect=False,
        base_env={},
        popen_factory=flaky_popen,
        temp_root=tmp_path / "scratch",
    )
    with pytest.raises(OSError, match="worker spawn failed"):
        sup.start()
    assert len(spawned) == 1
    assert spawned[0].terminated
    assert list((tmp_path / "scratch").iterdir()) == []


def test_launcher_cli_print_plan(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(local_launcher, "DEFAULT_CACHED_WINDOWS_VENV", tmp_path / "none.exe")
    monkeypatch.setattr(local_launcher, "DEFAULT_CACHED_MODEL_ROOT", tmp_path / "none-models")
    rc = launcher_main(["--print-plan", "--no-worker", "--port", "8022", "--no-auto-detect"])
    assert rc == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["api_url"] == "http://127.0.0.1:8022"
    assert plan["worker_enabled"] is False
    assert plan["worker_command"] is None
    assert len(plan["admission"]["profile_ids"]) >= 1
    assert len(plan["admission"]["sha256"]) == 64


def test_local_stack_supervisor_degrades_gracefully_when_no_platform_profiles(tmp_path, monkeypatch):
    spawned = []

    class FakePopen:
        def __init__(self, cmd, *, cwd, env):
            self.cmd = list(cmd)
            self.cwd = cwd
            self.env = dict(env)
            self.terminated = False
            self._rc = None
            spawned.append(self)

        def poll(self):
            return self._rc

        def terminate(self):
            self.terminated = True
            self._rc = 0

        def wait(self, timeout=None):
            return self._rc

    def fake_write(*_args, **_kwargs):
        raise LauncherConfigError("No qualified registered OCR profiles found for platform='Darwin'")

    monkeypatch.setattr(local_launcher, "write_local_admission_file", fake_write)
    sup = LocalStackSupervisor(
        host="127.0.0.1",
        port=8012,
        python_executable=sys.executable,
        with_worker=False,
        auto_detect=False,
        base_env={},
        popen_factory=FakePopen,
        temp_root=tmp_path / "scratch",
    )
    plan = sup.describe_plan()
    assert plan["admission"] is None
    assert plan["worker_enabled"] is False
    assert "No qualified registered OCR profiles" in str(plan["ocr_degraded_reason"])

    sup.start()
    assert len(spawned) == 1
    assert spawned[0].cmd == build_api_command(sys.executable, "127.0.0.1", 8012)
    sup.stop()
    assert spawned[0].terminated


def test_qa_runner_resolve_ocr_profile_id_selects_platform_profile():
    from backend.app.services import qa_runner

    ko_win = qa_runner.resolve_ocr_profile_id("ko", platform_system="Windows")
    assert "korean" in ko_win and "windows" in ko_win
    en_win = qa_runner.resolve_ocr_profile_id("en", platform_system="Windows")
    assert "unified" in en_win and "windows" in en_win
    ko_lin = qa_runner.resolve_ocr_profile_id("ko", platform_system="Linux")
    assert "linux" in ko_lin
    fallback_mac = qa_runner.resolve_ocr_profile_id("ko", platform_system="Darwin")
    assert isinstance(fallback_mac, str) and fallback_mac
