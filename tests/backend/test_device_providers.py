"""Unit tests for backend.app.services.device_providers (M2-1a).

No real adb binary, adb server, socket or device is touched: subprocess calls go
through an injected recording runner and the ``adbutils`` fast path uses a fake
module plus a patched loopback probe.
"""
from __future__ import annotations

import subprocess
from io import BytesIO
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest
from PIL import Image

from agent.visual_automation.adapters.adb import AdbBlackBoxAdapter
from agent.visual_automation.core.models import InputAction
from backend.app.errors import DomainError
from backend.app.services import device_providers as dp
from backend.app.services.device_providers import android_adb
from backend.app.services.device_providers.android_adb import AndroidAdbProvider
from backend.app.services.device_providers.base import (
    DeviceCapabilities,
    MobileDeviceProvider,
    ProviderDeviceInfo,
    ProviderStatus,
)
from backend.app.services.device_providers.registry import DeviceProviderRegistry, get_default_registry

FAKE_ADB = "C:/fake-sdk/platform-tools/adb.exe"
SERIAL = "emulator-5554"


def _png(width: int, height: int) -> bytes:
    buf = BytesIO()
    Image.new("RGB", (width, height), (10, 20, 30)).save(buf, format="PNG")
    return buf.getvalue()


def _no_adbutils() -> ModuleType:
    raise ImportError("adbutils not installed")


class RecordingRunner:
    """Fake ``subprocess.run`` that answers allowlisted adb argv vectors."""

    def __init__(self, *, png: bytes | None = None, install_output: bytes = b"Success\n") -> None:
        self.calls: list[tuple[list[str], dict[str, Any]]] = []
        self.png = png if png is not None else _png(32, 64)
        self.install_output = install_output

    def __call__(self, cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        self.calls.append((list(cmd), dict(kwargs)))
        tail = cmd[3:] if cmd[1:2] == ["-s"] else cmd[1:]
        out = b""
        if tail == ["devices", "-l"]:
            out = (
                b"List of devices attached\n"
                b"emulator-5554          device product:sdk model:Pixel_7 device:emu\n"
                b"bad;serial             device model:Evil\n"
            )
        elif tail == ["exec-out", "screencap", "-p"]:
            out = self.png
        elif tail[:4] == ["shell", "pm", "list", "packages"]:
            out = b"package:com.example.game\npackage:org.demo.app\npackage:not valid\n"
        elif tail == ["shell", "dumpsys", "window"]:
            out = b"  mCurrentFocus=Window{1a2b u0 com.example.game/com.example.game.MainActivity}\n"
        elif tail[:1] == ["install"]:
            out = self.install_output
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr=b"")

    @property
    def argvs(self) -> list[list[str]]:
        return [cmd for cmd, _ in self.calls]


class ForbiddenRunner:
    def __call__(self, *args: Any, **kwargs: Any) -> Any:  # pragma: no cover - failure path
        raise AssertionError(f"subprocess must not be used on the adbutils fast path: {args!r}")


def _assert_safe_calls(runner: RecordingRunner) -> None:
    assert runner.calls, "expected at least one adb invocation"
    for cmd, kwargs in runner.calls:
        assert kwargs.get("shell") is False
        assert isinstance(cmd, list) and all(isinstance(part, str) for part in cmd)
        assert cmd[0] == FAKE_ADB
        assert not any("uiautomator" in part for part in cmd)


@pytest.fixture
def runner() -> RecordingRunner:
    return RecordingRunner()


@pytest.fixture
def subprocess_provider(runner: RecordingRunner, tmp_path: Path) -> AndroidAdbProvider:
    return AndroidAdbProvider(
        adbutils_loader=_no_adbutils,
        adb_resolver=lambda: FAKE_ADB,
        runner=runner,
        repo_root=tmp_path,
    )


@pytest.fixture
def isolated_runtime_dirs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the extra APK allowlist roots (storage parent, app data apps/) into tmp."""
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "ext" / "storage" / "local"))
    monkeypatch.setenv("QA_APP_DATA_DIR", str(tmp_path / "appdata"))
    return tmp_path


# --------------------------------------------------------------------------- (a) base models


def test_device_capabilities_to_dict_defaults_black_box() -> None:
    caps = DeviceCapabilities().to_dict()
    assert caps["black_box_only"] is True
    assert caps["supports_stream"] is False
    assert caps["supports_screencap"] is True
    assert set(caps) == {
        "black_box_only",
        "supports_screencap",
        "supports_tap",
        "supports_swipe",
        "supports_keyevent",
        "supports_back_key",
        "supports_text",
        "supports_install",
        "supports_stream",
    }


def test_provider_device_info_to_dict() -> None:
    info = ProviderDeviceInfo(
        serial=SERIAL,
        platform="android",
        state="device",
        model="Pixel_7",
        os_version="15",
        screen_size=(1080, 2400),
        scale_factor=2.5,
    )
    data = info.to_dict()
    assert data["serial"] == SERIAL
    assert data["platform"] == "android"
    assert data["screen_size"] == [1080, 2400]
    assert data["scale_factor"] == 2.5
    assert data["capabilities"] == DeviceCapabilities().to_dict()
    assert ProviderDeviceInfo(serial="x", platform="ios", state="device").to_dict()["screen_size"] is None


def test_provider_status_to_dict() -> None:
    status = ProviderStatus("android", True, "adbutils", FAKE_ADB, 2)
    assert status.to_dict() == {
        "platform": "android",
        "available": True,
        "backend": "adbutils",
        "binary_path": FAKE_ADB,
        "device_count": 2,
        "error": None,
    }


def test_live_stream_slot_disabled_by_default(subprocess_provider: AndroidAdbProvider) -> None:
    assert subprocess_provider.supports_live_stream() is False
    with pytest.raises(NotImplementedError):
        subprocess_provider.open_live_stream(SERIAL)


# --------------------------------------------------------------------------- (b) subprocess fallback


def test_status_reports_adb_subprocess_when_adbutils_missing(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    status = subprocess_provider.status()
    assert status.backend == "adb_subprocess"
    assert status.available is True
    assert status.binary_path == FAKE_ADB
    assert status.device_count == 1  # invalid serial skipped
    _assert_safe_calls(runner)


def test_subprocess_list_devices_skips_invalid_serials(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    devices = subprocess_provider.list_devices()
    assert [d.serial for d in devices] == [SERIAL]
    assert devices[0].model == "Pixel_7"
    assert devices[0].platform == "android"
    assert devices[0].state == "device"
    assert runner.argvs == [[FAKE_ADB, "devices", "-l"]]
    _assert_safe_calls(runner)


def test_subprocess_capture_screenshot_returns_png(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    data, width, height = subprocess_provider.capture_screenshot(SERIAL)
    assert data == runner.png
    assert data.startswith(android_adb.PNG_SIGNATURE)
    assert (width, height) == (32, 64)
    assert runner.argvs == [[FAKE_ADB, "-s", SERIAL, "exec-out", "screencap", "-p"]]
    _assert_safe_calls(runner)


def test_subprocess_send_input_tap_and_swipe(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    result = subprocess_provider.send_input(SERIAL, InputAction.tap(10, 20))
    assert result == {"serial": SERIAL, "ok": True, "action": {"kind": "tap", "x": 10, "y": 20}}
    subprocess_provider.send_input(SERIAL, InputAction.swipe(1, 2, 3, 4, duration_ms=150))
    assert runner.argvs == [
        [FAKE_ADB, "-s", SERIAL, "shell", "input", "tap", "10", "20"],
        [FAKE_ADB, "-s", SERIAL, "shell", "input", "swipe", "1", "2", "3", "4", "150"],
    ]
    _assert_safe_calls(runner)


def test_send_input_rejects_non_input_action(subprocess_provider: AndroidAdbProvider) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.send_input(SERIAL, {"kind": "tap", "x": 1, "y": 1})  # type: ignore[arg-type]
    assert excinfo.value.status == 400


def test_subprocess_list_apps_filters_packages_and_detects_foreground(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    result = subprocess_provider.list_apps(SERIAL)
    assert result == {"apps": ["com.example.game", "org.demo.app"], "foreground_app": "com.example.game"}
    assert runner.argvs[0] == [FAKE_ADB, "-s", SERIAL, "shell", "pm", "list", "packages", "-3"]
    assert runner.argvs[1] == [FAKE_ADB, "-s", SERIAL, "shell", "dumpsys", "window"]
    _assert_safe_calls(runner)


def test_subprocess_launch_app_start_component_and_stop(
    subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    started = subprocess_provider.launch_app(SERIAL, "com.example.game")
    assert started == {
        "serial": SERIAL,
        "app_id": "com.example.game",
        "package_name": "com.example.game",
        "action": "start",
        "ok": True,
    }
    subprocess_provider.launch_app(SERIAL, "com.example.game", "start", ".MainActivity")
    stopped = subprocess_provider.launch_app(SERIAL, "com.example.game", "stop")
    assert stopped["action"] == "stop"
    assert runner.argvs == [
        [FAKE_ADB, "-s", SERIAL, "shell", "monkey", "-p", "com.example.game", "-c",
         "android.intent.category.LAUNCHER", "1"],
        [FAKE_ADB, "-s", SERIAL, "shell", "am", "start", "-n", "com.example.game/.MainActivity"],
        [FAKE_ADB, "-s", SERIAL, "shell", "am", "force-stop", "com.example.game"],
    ]
    _assert_safe_calls(runner)


def test_launch_app_rejects_unknown_action(subprocess_provider: AndroidAdbProvider) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.launch_app(SERIAL, "com.example.game", "restart")  # type: ignore[arg-type]
    assert excinfo.value.status == 400


def test_subprocess_install_app_from_demo_game(
    isolated_runtime_dirs: Path, runner: RecordingRunner, subprocess_provider: AndroidAdbProvider
) -> None:
    apk = isolated_runtime_dirs / "demo_game" / "build" / "game.apk"
    apk.parent.mkdir(parents=True)
    apk.write_bytes(b"PK\x03\x04fake-apk")
    result = subprocess_provider.install_app(SERIAL, "demo_game/build/game.apk")
    resolved = str(apk.resolve())
    assert result == {"serial": SERIAL, "artifact_path": resolved, "apk_path": resolved, "ok": True}
    assert runner.argvs == [[FAKE_ADB, "-s", SERIAL, "install", "-r", resolved]]
    assert runner.calls[0][1]["timeout"] == 300.0
    _assert_safe_calls(runner)


def test_subprocess_install_app_failure_output_is_502(
    isolated_runtime_dirs: Path, tmp_path: Path
) -> None:
    apk = isolated_runtime_dirs / "storage" / "game.apk"
    apk.parent.mkdir(parents=True)
    apk.write_bytes(b"PK\x03\x04")
    provider = AndroidAdbProvider(
        use_adbutils=False,
        adb_resolver=lambda: FAKE_ADB,
        runner=RecordingRunner(install_output=b"Failure [INSTALL_FAILED_VERSION_DOWNGRADE]\n"),
        repo_root=tmp_path,
    )
    with pytest.raises(DomainError) as excinfo:
        provider.install_app(SERIAL, str(apk))
    assert excinfo.value.status == 502
    assert excinfo.value.code == "ADB_INSTALL_FAILED"


def test_subprocess_nonzero_exit_maps_to_502(tmp_path: Path) -> None:
    def failing(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess(cmd, 1, stdout=b"", stderr=b"device offline")

    provider = AndroidAdbProvider(
        use_adbutils=False, adb_resolver=lambda: FAKE_ADB, runner=failing, repo_root=tmp_path
    )
    with pytest.raises(DomainError) as excinfo:
        provider.capture_screenshot(SERIAL)
    assert excinfo.value.status == 502
    assert excinfo.value.code == "ADB_COMMAND_FAILED"
    status = provider.status()
    assert status.available is False
    assert status.backend == "adb_subprocess"
    assert status.error


def test_create_adapter_returns_bound_black_box_adapter(
    subprocess_provider: AndroidAdbProvider,
) -> None:
    adapter = subprocess_provider.create_adapter(SERIAL, timeout_s=5)
    assert isinstance(adapter, AdbBlackBoxAdapter)
    assert adapter.serial == SERIAL
    assert adapter.capabilities.black_box_only is True
    for bad in (0, -1, 601, True, "5"):
        with pytest.raises(DomainError):
            subprocess_provider.create_adapter(SERIAL, timeout_s=bad)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (c) adbutils fast path


class _FakeConn:
    def __enter__(self) -> "_FakeConn":
        return self

    def __exit__(self, *exc: Any) -> None:
        return None


class FakeDevice:
    def __init__(self, shell_result: Any) -> None:
        self.shell_result = shell_result
        self.shell_calls: list[tuple[Any, dict[str, Any]]] = []

    def shell(self, cmd: Any, **kwargs: Any) -> Any:
        self.shell_calls.append((cmd, kwargs))
        if isinstance(self.shell_result, BaseException):
            raise self.shell_result
        return self.shell_result


def _fake_adbutils(*, shell_result: Any, entries: list[Any] | None = None) -> tuple[ModuleType, dict[str, Any]]:
    state: dict[str, Any] = {"clients": [], "device": FakeDevice(shell_result)}

    class AdbClient:
        def __init__(self, host: str, port: int, socket_timeout: float) -> None:
            self.kwargs = {"host": host, "port": port, "socket_timeout": socket_timeout}
            state["clients"].append(self)

        def server_version(self) -> int:
            return 41

        def list(self, extended: bool = False) -> list[Any]:
            return list(entries or [])

        def device(self, serial: str) -> FakeDevice:
            state["device_serial"] = serial
            return state["device"]

    module = ModuleType("adbutils")
    module.AdbClient = AdbClient  # type: ignore[attr-defined]
    return module, state


@pytest.fixture
def loopback_probe(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, Any]]:
    probes: list[tuple[Any, Any]] = []

    def fake_create_connection(address: Any, timeout: Any = None) -> _FakeConn:
        probes.append((address, timeout))
        return _FakeConn()

    monkeypatch.setattr(android_adb.socket, "create_connection", fake_create_connection)
    return probes


def _fast_provider(module: ModuleType, runner: Any, tmp_path: Path) -> AndroidAdbProvider:
    return AndroidAdbProvider(
        adbutils_loader=lambda: module, adb_resolver=lambda: FAKE_ADB, runner=runner, repo_root=tmp_path
    )


def test_adbutils_status_and_list_devices_without_subprocess(
    loopback_probe: list[tuple[Any, Any]], tmp_path: Path
) -> None:
    entries = [
        SimpleNamespace(serial=SERIAL, state="device", tags={"model": "Pixel_7"}),
        SimpleNamespace(serial="R5CT1234", state="unauthorized", tags={}),
        SimpleNamespace(serial="bad serial;rm", state="device", tags={}),
        SimpleNamespace(serial=None, state="device", tags={}),
    ]
    module, state = _fake_adbutils(shell_result=b"", entries=entries)
    provider = _fast_provider(module, ForbiddenRunner(), tmp_path)

    status = provider.status()
    assert status.backend == "adbutils"
    assert status.available is True
    assert status.device_count == 2

    devices = provider.list_devices()
    assert [(d.serial, d.state, d.model) for d in devices] == [
        (SERIAL, "device", "Pixel_7"),
        ("R5CT1234", "unauthorized", None),
    ]
    assert all(addr == ("127.0.0.1", 5037) for addr, _ in loopback_probe)
    assert all(c.kwargs["host"] == "127.0.0.1" and c.kwargs["port"] == 5037 for c in state["clients"])


def test_adbutils_screencap_without_subprocess(
    loopback_probe: list[tuple[Any, Any]], tmp_path: Path
) -> None:
    png = _png(40, 20)
    module, state = _fake_adbutils(shell_result=png)
    provider = _fast_provider(module, ForbiddenRunner(), tmp_path)
    assert provider.capture_screenshot(SERIAL) == (png, 40, 20)
    assert state["device_serial"] == SERIAL
    cmd, kwargs = state["device"].shell_calls[0]
    assert cmd == ["screencap", "-p"]
    assert kwargs.get("encoding") is None


@pytest.mark.parametrize("shell_result", [b"not-a-png", b"\x89PNG\r\n\x1a\ntruncated", ConnectionResetError("reset")])
def test_adbutils_screencap_falls_back_to_subprocess(
    loopback_probe: list[tuple[Any, Any]], tmp_path: Path, shell_result: Any
) -> None:
    module, _ = _fake_adbutils(shell_result=shell_result)
    runner = RecordingRunner(png=_png(16, 8))
    provider = _fast_provider(module, runner, tmp_path)
    data, width, height = provider.capture_screenshot(SERIAL)
    assert data == runner.png
    assert (width, height) == (16, 8)
    assert runner.argvs == [[FAKE_ADB, "-s", SERIAL, "exec-out", "screencap", "-p"]]
    _assert_safe_calls(runner)


def test_adbutils_connection_refused_falls_back_to_subprocess(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def refused(address: Any, timeout: Any = None) -> Any:
        raise ConnectionRefusedError("no adb server")

    monkeypatch.setattr(android_adb.socket, "create_connection", refused)
    module, state = _fake_adbutils(shell_result=b"")
    runner = RecordingRunner()
    provider = _fast_provider(module, runner, tmp_path)
    assert provider.status().backend == "adb_subprocess"
    assert [d.serial for d in provider.list_devices()] == [SERIAL]
    assert state["clients"] == []
    _assert_safe_calls(runner)


def test_adbutils_list_error_falls_back_to_subprocess(
    loopback_probe: list[tuple[Any, Any]], tmp_path: Path
) -> None:
    module, _ = _fake_adbutils(shell_result=b"")

    def broken_list(self: Any, extended: bool = False) -> Any:
        raise OSError("protocol error")

    module.AdbClient.list = broken_list  # type: ignore[attr-defined]
    runner = RecordingRunner()
    provider = _fast_provider(module, runner, tmp_path)
    assert [d.serial for d in provider.list_devices()] == [SERIAL]
    assert provider.status().backend == "adb_subprocess"


def test_adbutils_input_still_uses_subprocess_argv(
    loopback_probe: list[tuple[Any, Any]], tmp_path: Path
) -> None:
    module, state = _fake_adbutils(shell_result=b"")
    runner = RecordingRunner()
    provider = _fast_provider(module, runner, tmp_path)
    provider.send_input(SERIAL, InputAction.keyevent("KEYCODE_BACK"))
    assert runner.argvs == [[FAKE_ADB, "-s", SERIAL, "shell", "input", "keyevent", "KEYCODE_BACK"]]
    assert state["device"].shell_calls == []
    _assert_safe_calls(runner)


@pytest.mark.parametrize("host", ["10.0.0.5", "localhost", "0.0.0.0", "::1", "127.0.0.2"])
def test_adbutils_rejects_non_loopback_host(host: str, tmp_path: Path) -> None:
    module, state = _fake_adbutils(shell_result=b"")
    provider = _fast_provider(module, ForbiddenRunner(), tmp_path)
    with pytest.raises(ValueError, match="127.0.0.1"):
        provider._try_adbutils_client(host)
    assert state["clients"] == []


@pytest.mark.parametrize("port", [0, 65536, -1, "5037", True])
def test_adbutils_rejects_invalid_port(port: Any, tmp_path: Path) -> None:
    module, _ = _fake_adbutils(shell_result=b"")
    provider = _fast_provider(module, ForbiddenRunner(), tmp_path)
    with pytest.raises(ValueError):
        provider._try_adbutils_client("127.0.0.1", port)


def test_use_adbutils_false_never_loads_module(tmp_path: Path) -> None:
    def loader() -> ModuleType:  # pragma: no cover - failure path
        raise AssertionError("adbutils loader must not be called")

    runner = RecordingRunner()
    provider = AndroidAdbProvider(
        use_adbutils=False, adbutils_loader=loader, adb_resolver=lambda: FAKE_ADB, runner=runner, repo_root=tmp_path
    )
    assert provider.status().backend == "adb_subprocess"


# --------------------------------------------------------------------------- (d) validation


@pytest.mark.parametrize("serial", ["", "bad serial", "a;rm -rf", "-s", "x" * 200, None, 123])
def test_rejects_bad_serial_before_running_adb(serial: Any, tmp_path: Path) -> None:
    provider = AndroidAdbProvider(
        use_adbutils=False, adb_resolver=lambda: FAKE_ADB, runner=ForbiddenRunner(), repo_root=tmp_path
    )
    for call in (
        lambda: provider.capture_screenshot(serial),
        lambda: provider.send_input(serial, InputAction.tap(1, 1)),
        lambda: provider.list_apps(serial),
        lambda: provider.launch_app(serial, "com.example.game"),
        lambda: provider.install_app(serial, "demo_game/x.apk"),
    ):
        with pytest.raises(DomainError) as excinfo:
            call()
        assert excinfo.value.status == 400
        assert excinfo.value.details and excinfo.value.details[0]["field"] == "serial"


@pytest.mark.parametrize(
    "package", ["", "nodots", "1com.example", "com..example", "com.example;rm", "com.example game", "com.-x", None, "a." + "b" * 300]
)
def test_rejects_bad_package(package: Any, subprocess_provider: AndroidAdbProvider, runner: RecordingRunner) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.launch_app(SERIAL, package)
    assert excinfo.value.status == 400
    assert excinfo.value.details[0]["field"] == "package_name"
    assert runner.calls == []


@pytest.mark.parametrize("component", ["bad/comp", ".Main;rm", "Main Activity", "..Main", "$Main"])
def test_rejects_bad_component(component: str, subprocess_provider: AndroidAdbProvider, runner: RecordingRunner) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.launch_app(SERIAL, "com.example.game", "start", component)
    assert excinfo.value.status == 400
    assert excinfo.value.details[0]["field"] == "component"
    assert runner.calls == []


def test_rejects_non_apk_extension(isolated_runtime_dirs: Path, subprocess_provider: AndroidAdbProvider) -> None:
    target = isolated_runtime_dirs / "demo_game" / "game.zip"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"PK")
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.install_app(SERIAL, "demo_game/game.zip")
    assert excinfo.value.status == 400
    assert "apk" in excinfo.value.message


def test_rejects_apk_outside_allowlisted_dirs(
    isolated_runtime_dirs: Path, subprocess_provider: AndroidAdbProvider, runner: RecordingRunner
) -> None:
    outside = isolated_runtime_dirs / "elsewhere" / "game.apk"
    outside.parent.mkdir(parents=True)
    outside.write_bytes(b"PK")
    for path in (str(outside), "elsewhere/game.apk", "demo_game/../elsewhere/game.apk"):
        with pytest.raises(DomainError) as excinfo:
            subprocess_provider.install_app(SERIAL, path)
        assert excinfo.value.status == 400, path
        assert "inside" in excinfo.value.message
    assert runner.calls == []


def test_missing_apk_is_404(isolated_runtime_dirs: Path, subprocess_provider: AndroidAdbProvider) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.install_app(SERIAL, "demo_game/missing.apk")
    assert excinfo.value.status == 404


@pytest.mark.parametrize("apk_path", ["", "   ", "demo_game/\x00.apk", 42])
def test_rejects_malformed_apk_path(apk_path: Any, subprocess_provider: AndroidAdbProvider) -> None:
    with pytest.raises(DomainError) as excinfo:
        subprocess_provider.install_app(SERIAL, apk_path)
    assert excinfo.value.status == 400


def test_missing_adb_is_503_and_status_unavailable(tmp_path: Path) -> None:
    provider = AndroidAdbProvider(
        use_adbutils=False, adb_resolver=lambda: None, runner=ForbiddenRunner(), repo_root=tmp_path
    )
    assert provider.list_devices() == []
    status = provider.status()
    assert (status.available, status.backend, status.binary_path) == (False, "unavailable", None)
    assert status.error
    for call in (
        lambda: provider.capture_screenshot(SERIAL),
        lambda: provider.send_input(SERIAL, InputAction.tap(1, 1)),
        lambda: provider.list_apps(SERIAL),
        lambda: provider.launch_app(SERIAL, "com.example.game"),
        lambda: provider.create_adapter(SERIAL),
    ):
        with pytest.raises(DomainError) as excinfo:
            call()
        assert excinfo.value.status == 503
        assert excinfo.value.code == "ADB_UNAVAILABLE"


def test_parse_foreground_package_variants() -> None:
    assert android_adb.parse_foreground_package("mCurrentFocus=null\n") is None
    text = "mCurrentFocus=null\n  mFocusedApp=ActivityRecord{1 u0 org.demo.app/.Main t5}\n"
    assert android_adb.parse_foreground_package(text) == "org.demo.app"
    assert android_adb.parse_foreground_package("") is None


# --------------------------------------------------------------------------- (e) registry


class FakeProvider(MobileDeviceProvider):
    def __init__(
        self,
        platform: str,
        serials: tuple[str, ...] = (),
        *,
        list_error: Exception | None = None,
        status_error: Exception | None = None,
    ) -> None:
        self.platform = platform  # type: ignore[assignment]
        self.serials = serials
        self.list_error = list_error
        self.status_error = status_error
        self.adapter_calls: list[tuple[str, float]] = []

    def status(self) -> ProviderStatus:
        if self.status_error is not None:
            raise self.status_error
        return ProviderStatus(self.platform, True, "fake", None, len(self.serials))  # type: ignore[arg-type]

    def list_devices(self) -> list[ProviderDeviceInfo]:
        if self.list_error is not None:
            raise self.list_error
        return [ProviderDeviceInfo(serial=s, platform=self.platform, state="device") for s in self.serials]  # type: ignore[arg-type]

    def capture_screenshot(self, serial: str) -> tuple[bytes, int, int]:
        raise NotImplementedError

    def send_input(self, serial: str, action: InputAction) -> dict[str, Any]:
        raise NotImplementedError

    def list_apps(self, serial: str) -> dict[str, Any]:
        raise NotImplementedError

    def launch_app(self, serial: str, app_id: str, action: Any = "start", component: str | None = None) -> dict[str, Any]:
        raise NotImplementedError

    def install_app(self, serial: str, artifact_path: str) -> dict[str, Any]:
        raise NotImplementedError

    def create_adapter(self, serial: str, *, timeout_s: float = 15.0) -> Any:
        self.adapter_calls.append((serial, timeout_s))
        return ("adapter", self.platform, serial)


def test_registry_register_and_duplicate_rejection() -> None:
    registry = DeviceProviderRegistry()
    android = FakeProvider("android")
    registry.register(android)
    assert registry.get("android") is android
    with pytest.raises(ValueError, match="already registered"):
        registry.register(FakeProvider("android"))
    replacement = FakeProvider("android")
    registry.register(replacement, replace=True)
    assert registry.get("android") is replacement
    assert registry.providers() == [replacement]


def test_registry_rejects_invalid_providers() -> None:
    registry = DeviceProviderRegistry()
    with pytest.raises(TypeError):
        registry.register(object())  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="unsupported"):
        registry.register(FakeProvider("windows"))
    with pytest.raises(DomainError) as excinfo:
        registry.get("ios")
    assert excinfo.value.status == 400
    with pytest.raises(DomainError):
        registry.get(None)  # type: ignore[arg-type]


def test_registry_list_all_devices_isolates_failing_provider() -> None:
    registry = DeviceProviderRegistry()
    registry.register(FakeProvider("android", list_error=DomainError(502, "ADB_COMMAND_FAILED", "boom")))
    registry.register(FakeProvider("ios", ("ios-udid-1",)))
    assert [d.serial for d in registry.list_all_devices()] == ["ios-udid-1"]
    assert [d.serial for d in registry.list_all_devices("ios")] == ["ios-udid-1"]
    with pytest.raises(DomainError):
        registry.list_all_devices("android")


def test_registry_provider_statuses_error_isolation() -> None:
    registry = DeviceProviderRegistry()
    registry.register(FakeProvider("android", status_error=RuntimeError("x" * 500)))
    registry.register(FakeProvider("ios", ("u1",)))
    statuses = {s.platform: s for s in registry.provider_statuses()}
    assert statuses["android"].available is False
    assert statuses["android"].backend == "error"
    assert statuses["android"].error is not None
    assert statuses["android"].error.startswith("xxx") and len(statuses["android"].error) <= 200
    assert statuses["ios"].available is True
    assert statuses["ios"].device_count == 1


def test_registry_resolve_for_serial() -> None:
    registry = DeviceProviderRegistry()
    android = FakeProvider("android", (SERIAL,))
    ios = FakeProvider("ios", ("ios-udid-1",))
    registry.register(android)
    registry.register(ios)

    provider, info = registry.resolve_for_serial("ios-udid-1")
    assert provider is ios and info is not None and info.serial == "ios-udid-1"

    provider, info = registry.resolve_for_serial("not-listed", "android")
    assert provider is android and info is None

    with pytest.raises(DomainError) as excinfo:
        registry.resolve_for_serial("unknown")
    assert excinfo.value.status == 404
    for bad in ("", None):
        with pytest.raises(DomainError) as excinfo:
            registry.resolve_for_serial(bad)  # type: ignore[arg-type]
        assert excinfo.value.status == 400


def test_registry_resolve_single_provider_default_and_listing_error() -> None:
    registry = DeviceProviderRegistry()
    android = FakeProvider("android", list_error=DomainError(503, "ADB_UNAVAILABLE", "no adb"))
    registry.register(android)
    provider, info = registry.resolve_for_serial(SERIAL)
    assert provider is android and info is None


def test_registry_create_adapter_routes_to_owning_provider() -> None:
    registry = DeviceProviderRegistry()
    android = FakeProvider("android", (SERIAL,))
    ios = FakeProvider("ios", ("ios-udid-1",))
    registry.register(android)
    registry.register(ios)
    assert registry.create_adapter("ios-udid-1", timeout_s=7.5) == ("adapter", "ios", "ios-udid-1")
    assert ios.adapter_calls == [("ios-udid-1", 7.5)]
    assert registry.create_adapter(SERIAL, "android") == ("adapter", "android", SERIAL)
    assert android.adapter_calls == [(SERIAL, 15.0)]


def test_get_default_registry_registers_android_and_is_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("backend.app.runtime_paths.resolve_go_ios_path", lambda: None)
    get_default_registry.cache_clear()
    try:
        registry = get_default_registry()
        assert isinstance(registry, DeviceProviderRegistry)
        assert isinstance(registry.get("android"), AndroidAdbProvider)
        assert [p.platform for p in registry.providers()] == ["android"]
        assert get_default_registry() is registry
        assert dp.get_default_registry is get_default_registry
    finally:
        get_default_registry.cache_clear()


def test_android_provider_supports_stream_reflects_scrcpy_availability(tmp_path: Path) -> None:
    adb_out = f"List of devices attached\n{SERIAL} device model:OPD2413\n".encode("utf-8")
    runner = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, adb_out, b"")

    with_scrcpy = AndroidAdbProvider(
        adbutils_loader=_no_adbutils,
        adb_resolver=lambda: FAKE_ADB,
        scrcpy_resolver=lambda: tmp_path / "scrcpy-server",
        runner=runner,
        repo_root=tmp_path,
    )
    devices_on = with_scrcpy.list_devices()
    assert len(devices_on) == 1
    assert devices_on[0].capabilities.supports_stream is True

    without_scrcpy = AndroidAdbProvider(
        adbutils_loader=_no_adbutils,
        adb_resolver=lambda: FAKE_ADB,
        scrcpy_resolver=lambda: None,
        runner=runner,
        repo_root=tmp_path,
    )
    devices_off = without_scrcpy.list_devices()
    assert len(devices_off) == 1
    assert devices_off[0].capabilities.supports_stream is False


def test_package_exports() -> None:
    assert set(dp.__all__) >= {
        "AndroidAdbProvider",
        "DeviceCapabilities",
        "DeviceProviderRegistry",
        "MobileDeviceProvider",
        "ProviderDeviceInfo",
        "ProviderStatus",
        "SUPPORTED_PLATFORMS",
        "get_default_registry",
    }
    assert dp.SUPPORTED_PLATFORMS == ("android", "ios")
