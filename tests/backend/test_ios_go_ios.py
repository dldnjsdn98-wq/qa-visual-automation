"""M3-1b-qa: mock unit tests for the go-ios client and go-ios runtime path resolution.

No real go-ios binary, iOS device, tunnel agent or elevation is used. Every
subprocess runner / Popen / probe is injected. The only real network use is a
loopback (127.0.0.1, ephemeral port) HTTP server exercising the default probe.
"""
from __future__ import annotations

import http.server
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import threading
from types import SimpleNamespace
from typing import Any

import pytest

from backend.app import runtime_paths as rp
from backend.app.errors import DomainError
from backend.app.services.device_providers import ios_go_ios as gi
from backend.app.services.device_providers.ios_go_ios import GoIosClient

UDID = "00008030-001A2B3C4D5E6F70"
UDID2 = "abcdef0123456789abcdef0123456789abcdef01"
BUNDLE = "com.example.demo"
WDA_BUNDLE = "com.facebook.WebDriverAgentRunner.xctrunner"

ENV_KEYS = (
    "QA_GO_IOS_PATH", "QA_APP_DATA_DIR", "QA_MANAGED_RUNTIME", "QA_BUNDLE_ROOT", "STORAGE_ROOT",
    "QA_SCENARIOS_ROOT", "QA_RUNS_ROOT", "QA_RECORDINGS_ROOT", "QA_PG_BIN_DIR", "QA_OCR_PYTHON",
    "QA_OCR_MODEL_ROOT", "QA_DB_MODE",
)


# --------------------------------------------------------------------------- helpers


def _touch(path: Path, data: bytes = b"x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _ios_name() -> str:
    return rp._exe("ios")


def _fake_reparse_lstat(monkeypatch, targets: set[Path]) -> None:
    """Make os.lstat report a symlink/reparse point for the given paths."""
    real_lstat = os.lstat
    norm = {os.path.normcase(os.path.abspath(t)) for t in targets}

    def fake(path, *args, **kwargs):
        st = real_lstat(path, *args, **kwargs)
        if os.path.normcase(os.path.abspath(path)) in norm:
            return SimpleNamespace(
                st_mode=(st.st_mode & ~stat.S_IFMT(st.st_mode)) | stat.S_IFLNK,
                st_file_attributes=getattr(st, "st_file_attributes", 0) | 0x400,
                st_size=st.st_size,
            )
        return st

    monkeypatch.setattr(os, "lstat", fake)


def _try_symlink(link: Path, target: Path) -> None:
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError) as exc:  # Windows without symlink privilege
        pytest.skip(f"real symlink unavailable: {type(exc).__name__}")


@pytest.fixture
def iso(tmp_path, monkeypatch):
    """Isolate REPO_ROOT, PATH lookup and process env from the real machine."""
    fake_repo = tmp_path / "repo"
    fake_repo.mkdir()
    monkeypatch.setattr(rp, "REPO_ROOT", fake_repo)
    monkeypatch.setattr(rp.shutil, "which", lambda name: None)
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    app_data = tmp_path / "appdata"
    system_root = tmp_path / "Windows"
    (system_root / "System32").mkdir(parents=True)
    env = {"QA_APP_DATA_DIR": str(app_data), "SystemRoot": str(system_root)}
    return SimpleNamespace(repo=fake_repo, app_data=app_data, system_root=system_root, env=env, tmp=tmp_path)


class Runner:
    """Records subprocess.run-style calls and returns queued CompletedProcess results."""

    def __init__(self, *results: Any) -> None:
        self.results = list(results)
        self.calls: list[tuple[list[str], dict[str, Any]]] = []

    def __call__(self, argv, **kwargs):
        self.calls.append((list(argv), kwargs))
        result = self.results.pop(0) if self.results else ok(b"")
        if isinstance(result, BaseException):
            raise result
        return result


def ok(stdout: bytes | str = b"", stderr: bytes = b"", code: int = 0) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(args=["ios"], returncode=code, stdout=stdout, stderr=stderr)


class FakeProc:
    _next_pid = 4000

    def __init__(self, argv, *, exit_code: int | None = None, wait_hangs: bool = False, raise_on_terminate=False):
        FakeProc._next_pid += 1
        self.pid = FakeProc._next_pid
        self.argv = list(argv)
        self.returncode = exit_code
        self.wait_hangs = wait_hangs
        self.raise_on_terminate = raise_on_terminate
        self.terminated = 0
        self.killed = 0
        self.wait_calls: list[float | None] = []

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self.wait_calls.append(timeout)
        if self.returncode is None:
            raise subprocess.TimeoutExpired(self.argv, timeout)
        return self.returncode

    def terminate(self):
        if self.raise_on_terminate:
            raise PermissionError("access denied")
        self.terminated += 1
        if not self.wait_hangs:
            self.returncode = -15

    def kill(self):
        self.killed += 1
        self.returncode = -9


class PopenFactory:
    def __init__(self, **proc_kwargs) -> None:
        self.proc_kwargs = proc_kwargs
        self.calls: list[tuple[list[str], dict[str, Any]]] = []
        self.procs: list[FakeProc] = []
        self.fail_on: str | None = None

    def __call__(self, argv, **kwargs):
        self.calls.append((list(argv), kwargs))
        if self.fail_on is not None and self.fail_on in argv:
            raise FileNotFoundError("missing")
        proc = FakeProc(argv, **self.proc_kwargs)
        self.procs.append(proc)
        return proc


EXE = "C:/fake/go-ios/ios.exe"


def make_client(**overrides) -> GoIosClient:
    kwargs: dict[str, Any] = {
        "path_resolver": lambda: EXE,
        "runner": Runner(),
        "popen_factory": PopenFactory(),
        "http_probe": lambda *a: None,
        "tcp_probe": lambda *a: False,
        "os_name": "Windows",
        "startup_grace_s": 0.0,
    }
    kwargs.update(overrides)
    return GoIosClient(**kwargs)


def assert_safe_proc_kwargs(kwargs: dict[str, Any]) -> None:
    assert kwargs["shell"] is False
    assert kwargs["stdin"] is subprocess.DEVNULL
    if os.name == "nt":
        assert kwargs["creationflags"] == 0x08000000


def assert_domain(exc: pytest.ExceptionInfo, status: int, code: str, field: str | None = None) -> None:
    err = exc.value
    assert isinstance(err, DomainError)
    assert (err.status, err.code) == (status, code)
    if field is not None:
        assert err.details and err.details[0]["field"] == field


# =========================================================================== 1. resolve_go_ios_path


def test_explicit_go_ios_path_regular_file_wins_over_all_candidates(iso, monkeypatch):
    explicit = _touch(iso.tmp / "custom" / "my-ios.exe")
    bundle = iso.tmp / "bundle"
    _touch(bundle / "runtime" / "go-ios" / _ios_name())
    _touch(iso.app_data / "runtime" / "go-ios" / _ios_name())
    env = {**iso.env, "QA_GO_IOS_PATH": str(explicit), "QA_BUNDLE_ROOT": str(bundle)}
    assert rp.resolve_go_ios_path(env) == explicit


def test_explicit_go_ios_path_missing_fails_closed_without_fallback(iso, monkeypatch):
    bundle = iso.tmp / "bundle"
    _touch(bundle / "runtime" / "go-ios" / _ios_name())
    path_ios = _touch(iso.tmp / "path" / _ios_name())
    monkeypatch.setattr(rp.shutil, "which", lambda name: str(path_ios))
    env = {**iso.env, "QA_GO_IOS_PATH": str(iso.tmp / "nope" / "ios.exe"), "QA_BUNDLE_ROOT": str(bundle)}
    assert rp.resolve_go_ios_path(env) is None


def test_explicit_go_ios_path_directory_is_rejected(iso):
    folder = iso.tmp / "dir-ios"
    folder.mkdir()
    assert rp.resolve_go_ios_path({**iso.env, "QA_GO_IOS_PATH": str(folder)}) is None


def test_explicit_go_ios_path_reparse_point_is_rejected(iso, monkeypatch):
    explicit = _touch(iso.tmp / "custom" / "ios.exe")
    _touch(iso.app_data / "runtime" / "go-ios" / _ios_name())
    _fake_reparse_lstat(monkeypatch, {explicit})
    assert rp.resolve_go_ios_path({**iso.env, "QA_GO_IOS_PATH": str(explicit)}) is None


def test_explicit_go_ios_path_real_symlink_is_rejected(iso):
    target = _touch(iso.tmp / "real" / "ios.exe")
    link = iso.tmp / "link-ios.exe"
    _try_symlink(link, target)
    assert rp.resolve_go_ios_path({**iso.env, "QA_GO_IOS_PATH": str(link)}) is None


def test_explicit_go_ios_path_with_nul_raises_value_error(iso):
    with pytest.raises(ValueError):
        rp.resolve_go_ios_path({**iso.env, "QA_GO_IOS_PATH": "C:/x\x00/ios.exe"})


def test_bundle_root_candidate_precedes_app_data(iso):
    bundle = iso.tmp / "bundle"
    bundled = _touch(bundle / "runtime" / "go-ios" / _ios_name())
    _touch(iso.app_data / "runtime" / "go-ios" / _ios_name())
    assert rp.resolve_go_ios_path({**iso.env, "QA_BUNDLE_ROOT": str(bundle)}) == bundled


def test_reparse_bundle_candidate_falls_through_to_app_data(iso, monkeypatch):
    bundle = iso.tmp / "bundle"
    bundled = _touch(bundle / "runtime" / "go-ios" / _ios_name())
    app_ios = _touch(iso.app_data / "runtime" / "go-ios" / _ios_name())
    _fake_reparse_lstat(monkeypatch, {bundled})
    assert rp.resolve_go_ios_path({**iso.env, "QA_BUNDLE_ROOT": str(bundle)}) == app_ios


def test_app_data_candidate_used_without_bundle(iso):
    app_ios = _touch(iso.app_data / "runtime" / "go-ios" / _ios_name())
    assert rp.resolve_go_ios_path(iso.env) == app_ios


def test_repo_resources_candidate(iso):
    repo_ios = _touch(iso.repo / "desktop" / "resources" / "go-ios" / _ios_name())
    assert rp.resolve_go_ios_path(iso.env) == repo_ios


def test_path_fallback_prefers_ios_then_go_ios(iso, monkeypatch):
    ios = _touch(iso.tmp / "bin1" / _ios_name())
    go_ios = _touch(iso.tmp / "bin2" / rp._exe("go-ios"))
    looked_up: list[str] = []

    def which(name):
        looked_up.append(name)
        return {"ios": str(ios), "go-ios": str(go_ios)}.get(name)

    monkeypatch.setattr(rp.shutil, "which", which)
    assert rp.resolve_go_ios_path(iso.env) == ios
    assert looked_up == ["ios", "go-ios"]

    monkeypatch.setattr(rp.shutil, "which", lambda name: str(go_ios) if name == "go-ios" else None)
    assert rp.resolve_go_ios_path(iso.env) == go_ios


def test_path_fallback_rejects_reparse_and_returns_none_when_nothing_found(iso, monkeypatch):
    ios = _touch(iso.tmp / "bin" / _ios_name())
    monkeypatch.setattr(rp.shutil, "which", lambda name: str(ios) if name == "ios" else None)
    _fake_reparse_lstat(monkeypatch, {ios})
    assert rp.resolve_go_ios_path(iso.env) is None


def test_nothing_installed_returns_none(iso):
    assert rp.resolve_go_ios_path(iso.env) is None


def test_client_default_resolver_uses_runtime_paths_with_injected_env(iso):
    explicit = _touch(iso.tmp / "custom" / "ios.exe")
    client = GoIosClient(env={**iso.env, "QA_GO_IOS_PATH": str(explicit)}, os_name="Windows")
    assert client.resolve_path() == str(explicit)


def test_client_resolver_errors_mean_unavailable(iso):
    client = GoIosClient(env={**iso.env, "QA_GO_IOS_PATH": "bad\x00path"}, os_name="Windows")
    assert client.resolve_path() is None

    def boom():
        raise RuntimeError("resolver crashed")

    assert make_client(path_resolver=boom).resolve_path() is None


# ---------------------------------------------------------------- collect_runtime_diagnostics(include_go_ios)


def _diag(env, **kwargs):
    return rp.collect_runtime_diagnostics(
        env, check_db=lambda: (True, None), check_adb=lambda: {"adb_available": False, "devices": []}, **kwargs
    )


def test_diagnostics_omit_go_ios_block_by_default(iso):
    assert "go_ios" not in _diag(iso.env)


def test_diagnostics_include_go_ios_from_injected_check(iso):
    result = _diag(iso.env, include_go_ios=True, check_go_ios=lambda: Path("C:/tools/ios.exe"))
    assert result["go_ios"] == {"available": True, "path": str(Path("C:/tools/ios.exe"))}
    assert _diag(iso.env, include_go_ios=True, check_go_ios=lambda: None)["go_ios"] == {
        "available": False,
        "path": None,
    }


def test_diagnostics_include_go_ios_never_raises(iso):
    def boom():
        raise PermissionError("denied")

    assert _diag(iso.env, include_go_ios=True, check_go_ios=boom)["go_ios"] == {"available": False, "path": None}


def test_diagnostics_include_go_ios_default_resolver_uses_env(iso):
    explicit = _touch(iso.tmp / "custom" / "ios.exe")
    result = _diag({**iso.env, "QA_GO_IOS_PATH": str(explicit)}, include_go_ios=True)
    assert result["go_ios"] == {"available": True, "path": str(explicit)}
    # NUL in env is swallowed by diagnostics (never raises)
    result = _diag({**iso.env, "QA_GO_IOS_PATH": "x\x00y"}, include_go_ios=True)
    assert result["go_ios"]["available"] is False


# =========================================================================== 2. validation


@pytest.mark.parametrize("udid", [UDID, UDID2, "abcdef01", "A" * 64, "0000-1111-2222"])
def test_valid_udids(udid):
    assert gi.validate_udid(udid) == udid


@pytest.mark.parametrize(
    "udid",
    [
        "",
        "abc123",  # too short
        "A" * 65,  # too long
        "../../etc/passwd",
        "..",
        "00008030;rm -rf /",
        "00008030|calc",
        "00008030&&whoami",
        "$(whoami)00008030",
        "`id`00008030abcd",
        "00008030 001A2B3C",
        "00008030\n001A2B3C",
        "zzzzzzzzzzzz",  # non-hex
        None,
        12345678,
        b"00008030001A2B3C",
    ],
)
def test_invalid_udids_rejected(udid):
    with pytest.raises(DomainError) as exc:
        gi.validate_udid(udid)
    assert_domain(exc, 400, "INVALID_REQUEST", "udid")


@pytest.mark.parametrize("bundle", [BUNDLE, WDA_BUNDLE, "a.b", "com.my-company.App2"])
def test_valid_bundle_ids(bundle):
    assert gi.validate_bundle_id(bundle) == bundle


@pytest.mark.parametrize(
    "bundle",
    ["", "noperiod", ".leading", "trailing.", "com..double", "com.example;rm", "com.ex ample", "../com.x",
     "com.example/app", "a." + "b" * 300, None, 1],
)
def test_invalid_bundle_ids_rejected(bundle):
    with pytest.raises(DomainError) as exc:
        gi.validate_bundle_id(bundle)
    assert_domain(exc, 400, "INVALID_REQUEST", "bundle_id")


@pytest.mark.parametrize("port", [1, 8100, 60105, 65535])
def test_valid_ports(port):
    assert gi.validate_port(port, "port") == port


@pytest.mark.parametrize("port", [0, -1, 65536, 100000, True, False, "8100", 8100.0, None])
def test_invalid_ports_rejected(port):
    with pytest.raises(DomainError) as exc:
        gi.validate_port(port, "host_port")
    assert_domain(exc, 400, "INVALID_REQUEST", "host_port")


@pytest.mark.parametrize(
    "config", ["", "WebDriverAgentRunner", "../x.xctest", "a b.xctest", "x;rm.xctest", "a/b.xctest", None,
               "a" * 129 + ".xctest"],
)
def test_start_wda_rejects_invalid_xctest_config_before_spawn(config):
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    with pytest.raises(DomainError) as exc:
        client.start_wda(UDID, WDA_BUNDLE, xctest_config=config)
    assert_domain(exc, 400, "INVALID_REQUEST", "xctest_config")
    assert popen.calls == []


def test_start_wda_rejects_invalid_ports_and_runner_bundle_before_spawn():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    for kwargs, field in (
        ({"port": 0}, "port"),
        ({"device_port": 65536}, "device_port"),
        ({"test_runner_bundle_id": "bad id"}, "test_runner_bundle_id"),
    ):
        with pytest.raises(DomainError) as exc:
            client.start_wda(UDID, WDA_BUNDLE, **kwargs)
        assert_domain(exc, 400, "INVALID_REQUEST", field)
    with pytest.raises(DomainError):
        client.start_wda("bad;udid", WDA_BUNDLE)
    assert popen.calls == []


@pytest.mark.parametrize("timeout", [0, -1, 601, True, "20", None])
def test_client_rejects_invalid_default_timeout(timeout):
    with pytest.raises(DomainError) as exc:
        make_client(default_timeout_s=timeout)
    assert_domain(exc, 400, "INVALID_REQUEST", "timeout_s")


# =========================================================================== 3. list_devices


def test_list_devices_parses_device_list_object_and_uses_safe_argv():
    payload = {
        "deviceList": [
            {
                "Udid": UDID,
                "ProductName": "iPhone OS",
                "ConnectionType": "USB",
                "Properties": {"DeviceName": "QA iPhone", "ProductType": "iPhone14,2", "ProductVersion": "17.4.1"},
            },
            {"Properties": {"SerialNumber": UDID2}},
            {"Udid": UDID},  # duplicate dropped
            {"Udid": "bad;udid"},  # invalid dropped
            42,  # non-dict/non-str dropped
        ]
    }
    runner = Runner(ok(json.dumps(payload).encode()))
    client = make_client(runner=runner)
    devices = client.list_devices()
    assert [d.udid for d in devices] == [UDID, UDID2]
    first = devices[0].to_dict()
    assert first == {
        "udid": UDID,
        "name": "QA iPhone",
        "product_type": "iPhone14,2",
        "product_version": "17.4.1",
        "connection_type": "USB",
    }
    assert devices[1].name is None
    argv, kwargs = runner.calls[0]
    assert argv == [EXE, "list", "--details"]
    assert kwargs["capture_output"] is True and kwargs["check"] is False
    assert kwargs["timeout"] == pytest.approx(20.0)
    assert_safe_proc_kwargs(kwargs)


def test_list_devices_parses_bare_list_and_log_prefixed_output():
    stdout = (
        '{"level":"info","msg":"starting"}\nnot json\n' + json.dumps([UDID, {"UDID": UDID2, "DeviceName": "Pad"}])
    ).encode()
    devices = make_client(runner=Runner(ok(stdout))).list_devices()
    assert [(d.udid, d.name) for d in devices] == [(UDID, None), (UDID2, "Pad")]


def test_list_devices_str_stdout_and_unknown_shape_returns_empty():
    assert make_client(runner=Runner(ok(json.dumps({"deviceList": []})))).list_devices() == []
    assert make_client(runner=Runner(ok(b'{"something": "else"}'))).list_devices() == []
    assert make_client(runner=Runner(ok(b'"just a string"'))).list_devices() == []


def test_list_devices_missing_binary_raises_structured_503_without_running():
    runner = Runner()
    client = make_client(path_resolver=lambda: None, runner=runner)
    with pytest.raises(DomainError) as exc:
        client.list_devices()
    assert_domain(exc, 503, "GO_IOS_UNAVAILABLE")
    assert "QA_GO_IOS_PATH" in exc.value.message
    assert runner.calls == []


def test_list_devices_os_error_on_start_maps_to_503():
    client = make_client(runner=Runner(FileNotFoundError("gone")))
    with pytest.raises(DomainError) as exc:
        client.list_devices()
    assert_domain(exc, 503, "GO_IOS_UNAVAILABLE")


@pytest.mark.parametrize("stdout", [b"", b"   \n", b"definitely not json", b"{broken json", b"[1, 2"])
def test_list_devices_invalid_json_maps_to_502(stdout):
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(stdout))).list_devices()
    assert_domain(exc, 502, "GO_IOS_OUTPUT_INVALID")


def test_list_devices_command_failure_summarizes_json_stderr():
    stderr = b'{"level":"info","msg":"x"}\n{"level":"error","msg":"failed getting device list","err":"usbmuxd down"}\n'
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(b"", stderr, code=1))).list_devices()
    assert_domain(exc, 502, "GO_IOS_COMMAND_FAILED")
    assert "exit 1" in exc.value.message
    assert "failed getting device list: usbmuxd down" in exc.value.message


def test_command_failure_plain_text_and_empty_output():
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(b"", b"plain failure text\n", code=2))).list_devices()
    assert "plain failure text" in exc.value.message
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(b"", b"", code=3))).list_devices()
    assert "no output" in exc.value.message


def test_command_timeout_maps_to_504():
    client = make_client(runner=Runner(subprocess.TimeoutExpired(["ios"], 20)))
    with pytest.raises(DomainError) as exc:
        client.list_devices()
    assert_domain(exc, 504, "GO_IOS_TIMEOUT")


# =========================================================================== 4. detect_wintun / probe_tunnel_status


def _go_ios_dir(iso, with_wintun: bool) -> Path:
    exe = _touch(iso.tmp / "goios" / "ios.exe")
    if with_wintun:
        _touch(exe.parent / "wintun.dll")
    return exe


def test_detect_wintun_next_to_ios_exe(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    client = make_client(path_resolver=lambda: exe, env=iso.env)
    assert client.detect_wintun() == exe.parent / "wintun.dll"


def test_detect_wintun_absent_returns_none(iso):
    exe = _go_ios_dir(iso, with_wintun=False)
    assert make_client(path_resolver=lambda: exe, env=iso.env).detect_wintun() is None
    assert make_client(path_resolver=lambda: None, env=iso.env).detect_wintun() is None


def test_detect_wintun_fallback_locations_in_order(iso):
    exe = _go_ios_dir(iso, with_wintun=False)
    bundle = iso.tmp / "bundle"
    env = {**iso.env, "QA_BUNDLE_ROOT": str(bundle)}
    client = make_client(path_resolver=lambda: exe, env=env)
    system = _touch(iso.system_root / "System32" / "wintun.dll")
    assert client.detect_wintun() == system
    app_data = _touch(iso.app_data / "runtime" / "go-ios" / "wintun.dll")
    assert client.detect_wintun() == app_data
    bundled = _touch(bundle / "runtime" / "go-ios" / "wintun.dll")
    assert client.detect_wintun() == bundled


def test_detect_wintun_rejects_reparse_point_and_directory(iso, monkeypatch):
    exe = _go_ios_dir(iso, with_wintun=True)
    (iso.system_root / "System32" / "wintun.dll").mkdir()
    _fake_reparse_lstat(monkeypatch, {exe.parent / "wintun.dll"})
    assert make_client(path_resolver=lambda: exe, env=iso.env).detect_wintun() is None


class ProbeRecorder:
    def __init__(self, result=None, exc: BaseException | None = None) -> None:
        self.result, self.exc = result, exc
        self.calls: list[tuple] = []

    def __call__(self, *args):
        self.calls.append(args)
        if self.exc is not None:
            raise self.exc
        return self.result


def test_probe_windows_active_tunnel_agent(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    body = json.dumps([{"udid": UDID, "address": "fd00::1", "rsdPort": 1234}, {"udid": UDID2}]).encode()
    http_probe = ProbeRecorder((200, body))
    tcp_probe = ProbeRecorder(True)
    client = make_client(path_resolver=lambda: exe, env=iso.env, http_probe=http_probe, tcp_probe=tcp_probe)
    status = client.probe_tunnel_status()
    assert status.tunnel_running is True
    assert status.tunnel_count == 2
    assert status.tunnel_info_port == 60105
    assert status.go_ios_available is True and status.go_ios_path == str(exe)
    assert status.wintun_available is True and status.wintun_path == str(exe.parent / "wintun.dll")
    assert status.requires_admin_tunnel is True
    assert status.error is None
    assert http_probe.calls == [("127.0.0.1", 60105, "/tunnels", 0.5)]
    assert tcp_probe.calls == []  # no TCP fallback when HTTP answered
    assert status.to_dict()["tunnel_count"] == 2


def test_probe_dict_body_counts_one_and_invalid_body_counts_zero(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    client = make_client(path_resolver=lambda: exe, env=iso.env, http_probe=ProbeRecorder((200, b'{"udid": "x"}')))
    assert client.probe_tunnel_status().tunnel_count == 1
    client = make_client(path_resolver=lambda: exe, env=iso.env, http_probe=ProbeRecorder((200, b"<html>")))
    status = client.probe_tunnel_status()
    assert status.tunnel_running is True and status.tunnel_count == 0


def test_probe_windows_connection_refused_requires_admin_with_copyable_command(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    tcp_probe = ProbeRecorder(False)
    client = make_client(path_resolver=lambda: exe, env=iso.env, http_probe=ProbeRecorder(None), tcp_probe=tcp_probe)
    status = client.probe_tunnel_status()
    assert status.tunnel_running is False
    assert status.tunnel_count == 0
    assert status.requires_admin_tunnel is True
    assert status.admin_command == f"Start-Process -FilePath '{exe}' -ArgumentList 'tunnel','start' -Verb RunAs"
    assert "tunnel agent is not running" in status.error
    assert tcp_probe.calls == [("127.0.0.1", 60105, 0.5)]


def test_probe_windows_without_wintun_reports_missing_dll(iso):
    exe = _go_ios_dir(iso, with_wintun=False)
    client = make_client(path_resolver=lambda: exe, env=iso.env)
    status = client.probe_tunnel_status()
    assert status.wintun_available is False and status.wintun_path is None
    assert status.requires_admin_tunnel is True and status.admin_command is not None
    assert "wintun.dll not found" in status.error
    assert "tunnel agent is not running" not in status.error


def test_probe_never_raises_when_probes_explode(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    client = make_client(
        path_resolver=lambda: exe,
        env=iso.env,
        http_probe=ProbeRecorder(exc=ConnectionRefusedError("refused")),
        tcp_probe=ProbeRecorder(exc=OSError("boom")),
    )
    status = client.probe_tunnel_status()
    assert status.tunnel_running is False and status.requires_admin_tunnel is True


def test_probe_port_open_but_not_agent(iso):
    exe = _go_ios_dir(iso, with_wintun=True)
    client = make_client(
        path_resolver=lambda: exe, env=iso.env, http_probe=ProbeRecorder((404, b"")), tcp_probe=ProbeRecorder(True)
    )
    status = client.probe_tunnel_status(61000)
    assert status.tunnel_running is False and status.tunnel_info_port == 61000
    assert "127.0.0.1:61000 is open but did not answer /tunnels" in status.error


def test_probe_windows_old_ios_does_not_require_admin(iso):
    exe = _go_ios_dir(iso, with_wintun=False)
    status = make_client(path_resolver=lambda: exe, env=iso.env).probe_tunnel_status(ios_version="16.7.2")
    assert status.requires_admin_tunnel is False
    assert status.admin_command is None
    assert status.error is None
    status = make_client(path_resolver=lambda: exe, env=iso.env).probe_tunnel_status(ios_version="17.0")
    assert status.requires_admin_tunnel is True


def test_probe_windows_without_go_ios(iso):
    client = make_client(path_resolver=lambda: None, env=iso.env)
    status = client.probe_tunnel_status()
    assert status.go_ios_available is False and status.go_ios_path is None
    assert status.admin_command is None
    assert "go-ios executable not found" in status.error


def test_admin_command_escapes_single_quotes():
    cmd = gi.build_admin_tunnel_command("C:/Users/O'Brien/ios.exe")
    assert cmd == "Start-Process -FilePath 'C:/Users/O''Brien/ios.exe' -ArgumentList 'tunnel','start' -Verb RunAs"


@pytest.mark.parametrize("os_name", ["Darwin", "Linux"])
def test_probe_non_windows_never_requires_admin_or_wintun(iso, os_name):
    exe = _go_ios_dir(iso, with_wintun=True)
    client = make_client(path_resolver=lambda: exe, env=iso.env, os_name=os_name)
    assert client.is_windows is False
    status = client.probe_tunnel_status(ios_version="17.4")
    assert status.os_name == os_name
    assert status.requires_admin_tunnel is False
    assert status.admin_command is None
    assert status.wintun_available is False and status.wintun_path is None
    assert status.tunnel_running is False
    assert status.error is None

    running = make_client(
        path_resolver=lambda: exe, env=iso.env, os_name=os_name, http_probe=ProbeRecorder((200, b"[{}]"))
    ).probe_tunnel_status()
    assert running.tunnel_running is True and running.tunnel_count == 1 and running.requires_admin_tunnel is False


def test_probe_rejects_invalid_port():
    with pytest.raises(DomainError) as exc:
        make_client().probe_tunnel_status(0)
    assert_domain(exc, 400, "INVALID_REQUEST", "tunnel_info_port")


def test_default_probes_refuse_non_loopback_hosts():
    with pytest.raises(ValueError):
        gi._default_http_probe("10.0.0.1", 60105, "/tunnels", 0.1)
    with pytest.raises(ValueError):
        gi._default_tcp_probe("localhost", 60105, 0.1)


def _closed_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_default_probes_connection_refused_on_loopback():
    port = _closed_loopback_port()
    assert gi._default_http_probe("127.0.0.1", port, "/tunnels", 0.5) is None
    assert gi._default_tcp_probe("127.0.0.1", port, 0.5) is False


def test_default_http_probe_reads_loopback_tunnel_agent():
    body = json.dumps([{"udid": UDID}]).encode()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            payload = body if self.path == "/tunnels" else b"[]"
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        assert gi._default_http_probe("127.0.0.1", port, "/tunnels", 2.0) == (200, body)
        assert gi._default_tcp_probe("127.0.0.1", port, 2.0) is True
        client = GoIosClient(path_resolver=lambda: None, os_name="Linux")
        status = client.probe_tunnel_status(port)
        assert status.tunnel_running is True and status.tunnel_count == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


# =========================================================================== 5. forward / WDA / close


def test_forward_port_spawns_tracked_shell_free_process():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    handle = client.forward_port(UDID, 8100, 8101)
    assert handle.to_dict() == {"udid": UDID, "host_port": 8100, "device_port": 8101, "pid": popen.procs[0].pid}
    argv, kwargs = popen.calls[0]
    assert argv == [EXE, "forward", "8100", "8101", f"--udid={UDID}"]
    assert_safe_proc_kwargs(kwargs)
    assert kwargs["stdout"] is subprocess.DEVNULL and kwargs["stderr"] is subprocess.DEVNULL
    assert client.list_forwards() == [handle]


def test_forward_port_startup_grace_uses_bounded_wait():
    popen = PopenFactory()
    client = make_client(popen_factory=popen, startup_grace_s=0.3)
    client.forward_port(UDID, 8100, 8100)
    assert popen.procs[0].wait_calls == [0.3]


def test_forward_port_immediate_exit_raises_502_and_is_not_tracked():
    popen = PopenFactory(exit_code=1)
    client = make_client(popen_factory=popen)
    with pytest.raises(DomainError) as exc:
        client.forward_port(UDID, 8100, 8100)
    assert_domain(exc, 502, "GO_IOS_COMMAND_FAILED")
    assert client.list_forwards() == []


def test_forward_port_missing_binary_or_spawn_failure():
    with pytest.raises(DomainError) as exc:
        make_client(path_resolver=lambda: None).forward_port(UDID, 8100, 8100)
    assert_domain(exc, 503, "GO_IOS_UNAVAILABLE")
    popen = PopenFactory()
    popen.fail_on = "forward"
    with pytest.raises(DomainError) as exc:
        make_client(popen_factory=popen).forward_port(UDID, 8100, 8100)
    assert_domain(exc, 503, "GO_IOS_UNAVAILABLE")


def test_forward_port_validates_before_spawn():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    for args in ((UDID, 0, 8100), (UDID, 8100, 70000), ("../x", 8100, 8100), (UDID, "8100", 8100)):
        with pytest.raises(DomainError):
            client.forward_port(*args)
    assert popen.calls == []


def test_forward_port_idempotent_conflicts_and_dead_replacement():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    first = client.forward_port(UDID, 8100, 8100)
    assert client.forward_port(UDID, 8100, 8100) is first
    assert len(popen.calls) == 1
    with pytest.raises(DomainError) as exc:
        client.forward_port(UDID, 8100, 9000)
    assert_domain(exc, 409, "GO_IOS_FORWARD_CONFLICT")
    with pytest.raises(DomainError) as exc:
        client.forward_port(UDID2, 8100, 8100)
    assert_domain(exc, 409, "GO_IOS_FORWARD_CONFLICT")
    popen.procs[0].returncode = 0  # helper died
    assert client.list_forwards() == []
    replacement = client.forward_port(UDID, 8100, 9000)
    assert replacement.device_port == 9000 and len(popen.calls) == 2


def test_stop_forward_terminates_and_untracks():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    client.forward_port(UDID, 8100, 8100)
    assert client.stop_forward(UDID, 8100) is True
    proc = popen.procs[0]
    assert proc.terminated == 1 and proc.killed == 0
    assert proc.wait_calls == [gi._STOP_TIMEOUT_S]
    assert client.list_forwards() == []
    assert client.stop_forward(UDID, 8100) is False


def test_stop_forward_kills_when_terminate_hangs_and_skips_exited():
    popen = PopenFactory(wait_hangs=True)
    client = make_client(popen_factory=popen)
    client.forward_port(UDID, 8100, 8100)
    assert client.stop_forward(UDID, 8100) is True
    assert popen.procs[0].terminated == 1 and popen.procs[0].killed == 1

    popen2 = PopenFactory()
    client2 = make_client(popen_factory=popen2)
    client2.forward_port(UDID, 8100, 8100)
    popen2.procs[0].returncode = 0
    assert client2.stop_forward(UDID, 8100) is True
    assert popen2.procs[0].terminated == 0


def test_stop_never_raises_from_cleanup_errors():
    popen = PopenFactory(raise_on_terminate=True)
    client = make_client(popen_factory=popen)
    client.forward_port(UDID, 8100, 8100)
    assert client.stop_forward(UDID, 8100) is True


def test_start_wda_runs_runwda_and_loopback_forward():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    handle = client.start_wda(UDID, WDA_BUNDLE, 8200, device_port=8100)
    runwda_argv, runwda_kwargs = popen.calls[0]
    assert runwda_argv == [
        EXE,
        "runwda",
        f"--bundleid={WDA_BUNDLE}",
        f"--testrunnerbundleid={WDA_BUNDLE}",
        "--xctestconfig=WebDriverAgentRunner.xctest",
        f"--udid={UDID}",
    ]
    assert_safe_proc_kwargs(runwda_kwargs)
    assert popen.calls[1][0] == [EXE, "forward", "8200", "8100", f"--udid={UDID}"]
    assert handle.to_dict() == {
        "udid": UDID,
        "bundle_id": WDA_BUNDLE,
        "host_port": 8200,
        "pid": popen.procs[0].pid,
        "url": "http://127.0.0.1:8200",
    }
    # idempotent for the same bundle/port; conflict for a different one
    assert client.start_wda(UDID, WDA_BUNDLE, 8200) is handle
    assert len(popen.calls) == 2
    with pytest.raises(DomainError) as exc:
        client.start_wda(UDID, "com.other.runner", 8200)
    assert_domain(exc, 409, "GO_IOS_WDA_CONFLICT")


def test_start_wda_custom_runner_and_xctest_config():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    client.start_wda(UDID, BUNDLE, test_runner_bundle_id=WDA_BUNDLE, xctest_config="Custom-Runner_1.xctest")
    argv = popen.calls[0][0]
    assert f"--testrunnerbundleid={WDA_BUNDLE}" in argv
    assert "--xctestconfig=Custom-Runner_1.xctest" in argv


def test_start_wda_terminates_runwda_when_forward_fails():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    client.forward_port(UDID2, 8100, 8100)  # occupy host port 8100
    with pytest.raises(DomainError) as exc:
        client.start_wda(UDID, WDA_BUNDLE, 8100)
    assert_domain(exc, 409, "GO_IOS_FORWARD_CONFLICT")
    runwda = popen.procs[1]
    assert "runwda" in runwda.argv and runwda.terminated == 1
    assert client.stop_wda(UDID) is False


def test_start_wda_runwda_immediate_exit_raises():
    client = make_client(popen_factory=PopenFactory(exit_code=65))
    with pytest.raises(DomainError) as exc:
        client.start_wda(UDID, WDA_BUNDLE)
    assert_domain(exc, 502, "GO_IOS_COMMAND_FAILED")
    assert "runwda" in exc.value.message


def test_stop_wda_stops_forward_and_runner():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    client.start_wda(UDID, WDA_BUNDLE)
    assert client.stop_wda(UDID) is True
    runwda, forward = popen.procs
    assert runwda.terminated == 1 and forward.terminated == 1
    assert client.list_forwards() == []
    assert client.stop_wda(UDID) is False
    with pytest.raises(DomainError):
        client.stop_wda("not-a-udid!")


def test_close_terminates_all_tracked_helpers_and_is_idempotent():
    popen = PopenFactory()
    client = make_client(popen_factory=popen)
    client.start_wda(UDID, WDA_BUNDLE, 8100)
    client.forward_port(UDID2, 9100, 9100)
    client.close()
    assert len(popen.procs) == 3
    assert all(p.terminated == 1 for p in popen.procs)
    assert client.list_forwards() == []
    client.close()
    assert all(p.terminated == 1 for p in popen.procs)


# =========================================================================== 6. apps & IPA install


def test_list_apps_parses_filters_dedups_and_sorts():
    payload = [
        {"CFBundleIdentifier": "com.zeta.app", "CFBundleName": "Zeta", "CFBundleShortVersionString": "2.0"},
        {"CFBundleIdentifier": BUNDLE, "CFBundleDisplayName": "Demo", "CFBundleVersion": "17"},
        {"CFBundleIdentifier": "bad id; rm -rf"},
        {"CFBundleName": "no id"},
        "string-entry",
    ]
    runner = Runner(ok(json.dumps(payload).encode()))
    apps = make_client(runner=runner).list_apps(UDID)
    assert apps == [
        {"bundle_id": BUNDLE, "name": "Demo", "version": "17"},
        {"bundle_id": "com.zeta.app", "name": "Zeta", "version": "2.0"},
    ]
    argv, kwargs = runner.calls[0]
    assert argv == [EXE, "apps", f"--udid={UDID}"]
    assert_safe_proc_kwargs(kwargs)


def test_list_apps_dict_payload_and_unexpected_payload():
    runner = Runner(ok(json.dumps({"apps": [{"bundleId": BUNDLE, "name": "Demo", "version": "1"}]}).encode()))
    assert make_client(runner=runner).list_apps(UDID) == [{"bundle_id": BUNDLE, "name": "Demo", "version": "1"}]
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(b'"oops"'))).list_apps(UDID)
    assert_domain(exc, 502, "GO_IOS_OUTPUT_INVALID")


def test_list_apps_rejects_invalid_udid_without_running():
    runner = Runner()
    with pytest.raises(DomainError):
        make_client(runner=runner).list_apps("../../x")
    assert runner.calls == []


def test_launch_app_argv_and_pid_parsing():
    runner = Runner(ok(b'{"level":"info","msg":"launching"}\n{"pid": 4242}'), ok(b"launched without json"))
    client = make_client(runner=runner)
    assert client.launch_app(UDID, BUNDLE) == {
        "udid": UDID, "bundle_id": BUNDLE, "action": "start", "pid": 4242, "ok": True,
    }
    assert runner.calls[0][0] == [EXE, "launch", BUNDLE, f"--udid={UDID}"]
    assert client.launch_app(UDID, BUNDLE)["pid"] is None


@pytest.mark.parametrize("stdout", [b'{"pid": true}', b'{"pid": -5}', b'{"pid": "12"}', b"[]"])
def test_launch_app_ignores_invalid_pid(stdout):
    assert make_client(runner=Runner(ok(stdout))).launch_app(UDID, BUNDLE)["pid"] is None


def test_kill_app_argv_and_validation():
    runner = Runner()
    client = make_client(runner=runner)
    assert client.kill_app(UDID, BUNDLE) == {"udid": UDID, "bundle_id": BUNDLE, "action": "stop", "ok": True}
    assert runner.calls[0][0] == [EXE, "kill", BUNDLE, f"--udid={UDID}"]
    assert_safe_proc_kwargs(runner.calls[0][1])
    for bad in ("com.x;calc", "nodot", ""):
        with pytest.raises(DomainError):
            client.kill_app(UDID, bad)
        with pytest.raises(DomainError):
            client.launch_app(UDID, bad)
    assert len(runner.calls) == 1


def test_app_command_failure_surfaces_502():
    with pytest.raises(DomainError) as exc:
        make_client(runner=Runner(ok(b"", b'{"msg":"app not installed"}', code=1))).launch_app(UDID, BUNDLE)
    assert_domain(exc, 502, "GO_IOS_COMMAND_FAILED")
    assert "app not installed" in exc.value.message


@pytest.fixture
def ipa_env(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "demo_game").mkdir(parents=True)
    app_data = tmp_path / "appdata"
    (app_data / "apps").mkdir(parents=True)
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("QA_APP_DATA_DIR", str(app_data))
    monkeypatch.setenv("STORAGE_ROOT", str(repo / "storage" / "local"))
    runner = Runner()
    client = make_client(runner=runner, repo_root=repo)
    return SimpleNamespace(repo=repo, app_data=app_data, runner=runner, client=client, tmp=tmp_path)


def test_install_ipa_relative_path_in_demo_game(ipa_env):
    ipa = _touch(ipa_env.repo / "demo_game" / "game.ipa", b"PK")
    result = ipa_env.client.install_ipa(UDID, "demo_game/game.ipa")
    resolved = ipa.resolve()
    assert result == {"udid": UDID, "artifact_path": str(resolved), "ipa_path": str(resolved), "ok": True}
    argv, kwargs = ipa_env.runner.calls[0]
    assert argv == [EXE, "install", f"--path={resolved}", f"--udid={UDID}"]
    assert kwargs["timeout"] == pytest.approx(300.0)
    assert_safe_proc_kwargs(kwargs)


def test_install_ipa_absolute_paths_in_storage_and_app_data(ipa_env):
    storage_ipa = _touch(ipa_env.repo / "storage" / "builds" / "Game.IPA", b"PK")
    app_ipa = _touch(ipa_env.app_data / "apps" / "app.ipa", b"PK")
    assert ipa_env.client.install_ipa(UDID, str(storage_ipa))["ok"] is True
    assert ipa_env.client.install_ipa(UDID, str(app_ipa))["ok"] is True
    assert len(ipa_env.runner.calls) == 2


@pytest.mark.parametrize("name", ["game.apk", "game.zip", "game", "game.ipa.exe"])
def test_install_ipa_requires_ipa_extension(ipa_env, name):
    _touch(ipa_env.repo / "demo_game" / name)
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, f"demo_game/{name}")
    assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert "must end with .ipa" in exc.value.message
    assert ipa_env.runner.calls == []


@pytest.mark.parametrize("value", ["", "   ", None, 5, "demo_game/a\x00.ipa", "d/" + "a" * 1100 + ".ipa"])
def test_install_ipa_rejects_malformed_input(ipa_env, value):
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, value)
    assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert ipa_env.runner.calls == []


def test_install_ipa_outside_allowed_roots_rejected(ipa_env):
    outside = _touch(ipa_env.tmp / "outside" / "evil.ipa")
    traversal = _touch(ipa_env.repo / "secret.ipa")
    for value in (str(outside), "demo_game/../secret.ipa", str(traversal)):
        with pytest.raises(DomainError) as exc:
            ipa_env.client.install_ipa(UDID, value)
        assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert ipa_env.runner.calls == []


def test_install_ipa_missing_file_404(ipa_env):
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/missing.ipa")
    assert_domain(exc, 404, "RESOURCE_NOT_FOUND", "ipa_path")


def test_install_ipa_directory_rejected(ipa_env):
    (ipa_env.repo / "demo_game" / "folder.ipa").mkdir()
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/folder.ipa")
    assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert "regular file" in exc.value.message


def test_install_ipa_reparse_point_rejected(ipa_env, monkeypatch):
    ipa = _touch(ipa_env.repo / "demo_game" / "linked.ipa")
    real = rp.is_link_or_reparse
    monkeypatch.setattr(rp, "is_link_or_reparse", lambda p: Path(p) == ipa or real(p))
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/linked.ipa")
    assert "symlink" in exc.value.message
    assert ipa_env.runner.calls == []


def test_install_ipa_real_symlink_rejected(ipa_env):
    target = _touch(ipa_env.repo / "demo_game" / "real.ipa")
    link = ipa_env.repo / "demo_game" / "link.ipa"
    _try_symlink(link, target)
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/link.ipa")
    assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert ipa_env.runner.calls == []


def test_install_ipa_symlink_escaping_allowed_root_rejected(ipa_env):
    target = _touch(ipa_env.tmp / "outside" / "evil.ipa")
    link = ipa_env.repo / "demo_game" / "escape.ipa"
    _try_symlink(link, target)
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/escape.ipa")
    assert_domain(exc, 400, "INVALID_REQUEST", "ipa_path")
    assert ipa_env.runner.calls == []


def test_install_ipa_oversize_rejected(ipa_env, monkeypatch):
    _touch(ipa_env.repo / "demo_game" / "big.ipa", b"x" * 64)
    monkeypatch.setattr(gi, "MAX_IPA_BYTES", 16)
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/big.ipa")
    assert_domain(exc, 413, "PAYLOAD_TOO_LARGE", "ipa_path")
    assert ipa_env.runner.calls == []


def test_install_ipa_invalid_udid_checked_first(ipa_env):
    _touch(ipa_env.repo / "demo_game" / "game.ipa")
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa("bad udid", "demo_game/game.ipa")
    assert_domain(exc, 400, "INVALID_REQUEST", "udid")
    assert ipa_env.runner.calls == []


def test_install_ipa_command_failure_and_timeout(ipa_env):
    _touch(ipa_env.repo / "demo_game" / "game.ipa")
    ipa_env.runner.results = [ok(b"", b'{"msg":"install failed","err":"ApplicationVerificationFailed"}', code=1),
                              subprocess.TimeoutExpired(["ios"], 300)]
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/game.ipa")
    assert_domain(exc, 502, "GO_IOS_COMMAND_FAILED")
    assert "ApplicationVerificationFailed" in exc.value.message
    with pytest.raises(DomainError) as exc:
        ipa_env.client.install_ipa(UDID, "demo_game/game.ipa")
    assert_domain(exc, 504, "GO_IOS_TIMEOUT")
