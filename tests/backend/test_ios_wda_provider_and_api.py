"""M3-2a/M3-2b QA: IosWdaProvider unit tests + iOS HTTP route tests.

No real go-ios binary, iOS device, tunnel agent, WebDriverAgent, adb or DB is
used. ``GoIosClient`` is replaced by :class:`FakeGoIosClient` and the WDA HTTP
adapter by :class:`FakeAdapter` (injected through ``adapter_factory``). HTTP
tests go through FastAPI ``TestClient`` without lifespan (no DB) and patch only
``device_manager`` seams (``_ios_provider`` / ``_registry`` /
``resolve_adb_executable``) and ``runtime_paths.collect_runtime_diagnostics``.
"""
from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace
from typing import Any, Iterator

import pytest
from fastapi.testclient import TestClient

from agent.visual_automation.adapters.ios_wda import IosWdaBlackBoxAdapter
from agent.visual_automation.core.errors import AdapterError, BlackBoxPolicyError
from agent.visual_automation.core.models import ActionKind, InputAction
from backend.app import runtime_paths as rp
from backend.app.errors import DomainError
from backend.app.main import app
from backend.app.services import device_manager as dm
from backend.app.services.device_providers import ios_wda as iw
from backend.app.services.device_providers.base import (
    DeviceCapabilities,
    MobileDeviceProvider,
    ProviderDeviceInfo,
    ProviderStatus,
)
from backend.app.services.device_providers.ios_go_ios import (
    ForwardedPortHandle,
    GoIosDevice,
    IosTunnelStatus,
    WdaSessionHandle,
)
from backend.app.services.device_providers.ios_wda import IosWdaProvider
from backend.app.services.device_providers.registry import DeviceProviderRegistry

UDID = "00008030-001A2B3C4D5E6F70"
UDID2 = "abcdef0123456789abcdef0123456789abcdef01"
BUNDLE = "com.example.demo"
WDA_BUNDLE = iw.DEFAULT_WDA_BUNDLE_ID
GO_IOS = r"C:\tools\go-ios\ios.exe"
ADMIN_CMD = "Start-Process -Verb RunAs -FilePath 'C:\\tools\\go-ios\\ios.exe' -ArgumentList 'tunnel','start'"
BASE = "/api/v1/devices"

client = TestClient(app)  # no lifespan -> no DB


@pytest.fixture(autouse=True)
def _isolate_wda_bundle_env(monkeypatch):
    """Ensure host QA_IOS_WDA_BUNDLE_ID never leaks into unit tests."""
    monkeypatch.delenv(iw.WDA_BUNDLE_ENV_VAR, raising=False)


# --------------------------------------------------------------------------- fakes


def _tunnel(
    *,
    running: bool = True,
    wintun: bool = True,
    requires_admin: bool = False,
    admin_command: str | None = None,
    error: str | None = None,
) -> IosTunnelStatus:
    return IosTunnelStatus(
        os_name="nt",
        go_ios_available=True,
        go_ios_path=GO_IOS,
        wintun_available=wintun,
        wintun_path=r"C:\tools\go-ios\wintun.dll" if wintun else None,
        tunnel_running=running,
        tunnel_info_port=60105,
        requires_admin_tunnel=requires_admin,
        admin_command=admin_command,
        error=error,
    )


def _device(udid: str = UDID, version: str | None = "17.4", product: str | None = "iPhone15,2") -> GoIosDevice:
    return GoIosDevice(udid=udid, name="QA iPhone", product_type=product, product_version=version, connection_type="USB")


class FakeGoIosClient:
    """Duck-typed stand-in for :class:`GoIosClient` recording every call."""

    def __init__(
        self,
        *,
        path: str | None = GO_IOS,
        devices: list[GoIosDevice] | None = None,
        tunnel: IosTunnelStatus | None = None,
    ) -> None:
        self.path = path
        self.devices = [_device()] if devices is None else devices
        self.tunnel = tunnel or _tunnel()
        self.list_devices_exc: Exception | None = None
        self.tunnel_exc: Exception | None = None
        self.start_exc: Exception | None = None
        self.wda: dict[str, WdaSessionHandle] = {}
        self.forwards: list[ForwardedPortHandle] = []
        self.apps: list[dict[str, Any]] = []
        self.calls: list[tuple[Any, ...]] = []

    def resolve_path(self) -> str | None:
        return self.path

    def list_devices(self) -> list[GoIosDevice]:
        self.calls.append(("list_devices",))
        if self.list_devices_exc is not None:
            raise self.list_devices_exc
        return list(self.devices)

    def probe_tunnel_status(self, ios_version: str | None = None, **_: Any) -> IosTunnelStatus:
        self.calls.append(("probe_tunnel_status", ios_version))
        if self.tunnel_exc is not None:
            raise self.tunnel_exc
        return self.tunnel

    def get_wda(self, udid: str) -> WdaSessionHandle | None:
        return self.wda.get(udid)

    def list_forwards(self) -> list[ForwardedPortHandle]:
        return list(self.forwards)

    def list_apps(self, udid: str) -> list[dict[str, Any]]:
        self.calls.append(("list_apps", udid))
        return list(self.apps)

    def launch_app(self, udid: str, bundle_id: str) -> dict[str, Any]:
        self.calls.append(("launch_app", udid, bundle_id))
        return {"pid": 4321}

    def kill_app(self, udid: str, bundle_id: str) -> dict[str, Any]:
        self.calls.append(("kill_app", udid, bundle_id))
        return {}

    def install_ipa(self, udid: str, ipa_path: str) -> dict[str, Any]:
        self.calls.append(("install_ipa", udid, ipa_path))
        if not str(ipa_path).lower().endswith(".ipa"):
            raise DomainError(400, "INVALID_REQUEST", "ipa_path must end with .ipa", field="ipa_path", reason="x")
        resolved = rf"C:\repo\{ipa_path}"
        return {"artifact_path": resolved, "ipa_path": resolved}

    def stop_wda(self, udid: str) -> bool:
        self.calls.append(("stop_wda", udid))
        self.wda.pop(udid, None)
        return True

    def start_wda(self, udid: str, bundle_id: str, host_port: int, *, device_port: int = 8100) -> WdaSessionHandle:
        self.calls.append(("start_wda", udid, bundle_id, host_port, device_port))
        if self.start_exc is not None:
            raise self.start_exc
        handle = WdaSessionHandle(udid, bundle_id, host_port, 9999, f"http://127.0.0.1:{host_port}")
        self.wda[udid] = handle
        return handle

    def names(self) -> list[str]:
        return [c[0] for c in self.calls]


class FakeAdapter:
    def __init__(self, url: str, device_id: str, timeout_s: float, *, health: dict[str, Any] | None = None) -> None:
        self.url, self.device_id, self.timeout_s = url, device_id, timeout_s
        self.health = health if health is not None else {"reachable": True, "ready": True}
        self.actions: list[InputAction] = []
        self.closed = 0
        self.capture_exc: Exception | None = None
        self.action_exc: Exception | None = None
        self.health_exc: Exception | None = None

    def capture_screenshot(self) -> Any:
        if self.capture_exc is not None:
            raise self.capture_exc
        return SimpleNamespace(image_bytes=b"\x89PNG-fake", width=1170, height=2532)

    def perform_action(self, action: InputAction) -> None:
        if self.action_exc is not None:
            raise self.action_exc
        self.actions.append(action)

    def health_status(self) -> dict[str, Any]:
        if self.health_exc is not None:
            raise self.health_exc
        return dict(self.health)

    def close(self) -> None:
        self.closed += 1


class AdapterRecorder:
    """``adapter_factory`` that records created adapters and lets tests pre-configure them."""

    def __init__(self, **adapter_kwargs: Any) -> None:
        self.created: list[FakeAdapter] = []
        self.adapter_kwargs = adapter_kwargs
        self.setup: Any = None
        self.raise_exc: Exception | None = None

    def __call__(self, url: str, device_id: str, timeout_s: float) -> FakeAdapter:
        if self.raise_exc is not None:
            raise self.raise_exc
        adapter = FakeAdapter(url, device_id, timeout_s, **self.adapter_kwargs)
        if self.setup is not None:
            self.setup(adapter)
        self.created.append(adapter)
        return adapter


def _provider(go_ios: FakeGoIosClient | None = None, factory: AdapterRecorder | None = None) -> tuple[IosWdaProvider, FakeGoIosClient, AdapterRecorder]:
    fake = go_ios or FakeGoIosClient()
    rec = factory or AdapterRecorder()
    return IosWdaProvider(client=fake, adapter_factory=rec), fake, rec  # type: ignore[arg-type]


@contextmanager
def _raises(status: int, code: str | None = None) -> Iterator[Any]:
    with pytest.raises(DomainError) as info:
        yield info
    assert info.value.status == status, info.value.message
    if code is not None:
        assert info.value.code == code


# --------------------------------------------------------------------------- 1. provider: discovery / status


def test_list_devices_maps_go_ios_devices():
    provider, fake, _ = _provider(FakeGoIosClient(devices=[_device(), _device(UDID2, "16.7", None)]))
    infos = provider.list_devices()
    assert [i.serial for i in infos] == [UDID, UDID2]
    first, second = infos
    assert (first.platform, first.state, first.model, first.os_version) == ("ios", "device", "iPhone15,2", "17.4")
    assert second.model == "QA iPhone"  # falls back to name when product_type is missing
    caps = first.capabilities
    assert caps.black_box_only is True and caps.supports_back_key is False and caps.supports_install is True
    assert fake.names() == ["list_devices"]


def test_list_devices_missing_go_ios_is_graceful_empty():
    provider, fake, _ = _provider(FakeGoIosClient(path=None))
    assert provider.list_devices() == []
    assert provider.is_available() is False
    assert "list_devices" not in fake.names()  # go-ios never invoked


def test_list_devices_go_ios_unavailable_error_is_empty_but_other_errors_propagate():
    provider, fake, _ = _provider()
    fake.list_devices_exc = DomainError(503, "GO_IOS_UNAVAILABLE", "cannot start go-ios")
    assert provider.list_devices() == []
    fake.list_devices_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "boom")
    with _raises(502, "GO_IOS_COMMAND_FAILED"):
        provider.list_devices()


def test_status_available_missing_and_failing():
    provider, fake, _ = _provider(FakeGoIosClient(devices=[_device(), _device(UDID2)]))
    assert provider.status() == ProviderStatus("ios", True, "go_ios_wda", GO_IOS, 2, None)

    missing, _, _ = _provider(FakeGoIosClient(path=None))
    st = missing.status()
    assert (st.available, st.binary_path, st.device_count, st.error) == (False, None, 0, iw.GO_IOS_MISSING)

    fake.list_devices_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "lockdown failed")
    st = provider.status()
    assert (st.available, st.binary_path, st.error) == (False, GO_IOS, "lockdown failed")

    fake.list_devices_exc = RuntimeError("unexpected")
    st = provider.status()  # must never raise
    assert st.available is False and st.error == "unexpected"


# --------------------------------------------------------------------------- 1. provider: adapter / capture / input


def test_create_adapter_uses_loopback_default_port_and_live_forward():
    provider, fake, rec = _provider()
    adapter = provider.create_adapter(UDID, timeout_s=7)
    assert (adapter.url, adapter.device_id, adapter.timeout_s) == ("http://127.0.0.1:8100", UDID, 7.0)

    fake.forwards = [ForwardedPortHandle(UDID2, 8100, 8100, 1), ForwardedPortHandle(UDID, 8102, 8100, 2)]
    assert provider.create_adapter(UDID).url == "http://127.0.0.1:8102"
    fake.wda[UDID] = WdaSessionHandle(UDID, WDA_BUNDLE, 8105, 3, "http://127.0.0.1:8105")
    assert provider.create_adapter(UDID).url == "http://127.0.0.1:8105"  # live runwda handle wins


def test_create_adapter_default_factory_builds_real_loopback_adapter():
    provider = IosWdaProvider(client=FakeGoIosClient())  # type: ignore[arg-type]
    adapter = provider.create_adapter(UDID)
    assert isinstance(adapter, IosWdaBlackBoxAdapter)
    assert adapter.base_url == "http://127.0.0.1:8100"
    assert adapter.adapter_id == UDID


@pytest.mark.parametrize("timeout", [0, -1, 301, True, "5"])
def test_create_adapter_rejects_bad_timeout(timeout):
    provider, _, rec = _provider()
    with _raises(400):
        provider.create_adapter(UDID, timeout_s=timeout)
    assert rec.created == []


def test_create_adapter_rejects_bad_udid_and_maps_adapter_config_errors():
    provider, _, rec = _provider()
    with _raises(400):
        provider.create_adapter("not a udid!")
    rec.raise_exc = AdapterError("bad url")
    with _raises(400, "INVALID_REQUEST"):
        provider.create_adapter(UDID)


def test_capture_screenshot_returns_frame_bytes_and_size():
    provider, _, rec = _provider()
    assert provider.capture_screenshot(UDID) == (b"\x89PNG-fake", 1170, 2532)
    rec.setup = lambda a: setattr(a, "capture_exc", AdapterError("WDA 500"))
    with _raises(502, "WDA_REQUEST_FAILED"):
        provider.capture_screenshot(UDID)


@pytest.mark.parametrize(
    "action",
    [
        InputAction.tap(10, 20),
        InputAction.swipe(10, 900, 10, 100, duration_ms=250),
        InputAction.keyevent("HOME"),
    ],
    ids=["tap", "swipe", "home"],
)
def test_send_input_allowed_actions_pass_and_close_session(action):
    provider, _, rec = _provider()
    out = provider.send_input(UDID, action)
    assert out == {"serial": UDID, "ok": True, "action": action.to_dict()}
    (adapter,) = rec.created
    assert adapter.actions == [action]
    assert adapter.closed == 1


@pytest.mark.parametrize("keycode", ["BACK", "KEYCODE_BACK", "4"])
def test_send_input_back_rejected_with_400_before_touching_wda(keycode):
    provider, _, rec = _provider()
    with _raises(400, "INVALID_INPUT") as info:
        provider.send_input(UDID, InputAction(kind=ActionKind.KEYEVENT, keycode=keycode))
    assert "BACK" in info.value.message
    assert rec.created == []


def test_send_input_rejects_normalized_and_maps_adapter_errors():
    provider, _, rec = _provider()
    with _raises(400, "INVALID_INPUT"):
        provider.send_input(UDID, InputAction.tap_normalized(0.5, 0.5))
    with _raises(400):
        provider.send_input(UDID, "tap")  # type: ignore[arg-type]
    assert rec.created == []

    rec.setup = lambda a: setattr(a, "action_exc", BlackBoxPolicyError("text not allowed"))
    with _raises(400, "INVALID_INPUT"):
        provider.send_input(UDID, InputAction.tap(1, 1))
    rec.setup = lambda a: setattr(a, "action_exc", AdapterError("connection refused"))
    with _raises(502, "WDA_REQUEST_FAILED"):
        provider.send_input(UDID, InputAction.tap(1, 1))
    assert [a.closed for a in rec.created] == [1, 1]  # closed even on failure


# --------------------------------------------------------------------------- 1. provider: apps


def test_list_packages_filters_entries_without_bundle_id():
    provider, fake, _ = _provider()
    fake.apps = [{"bundle_id": "com.a.one", "name": "One"}, {"bundle_id": None}, {"name": "x"}, {"bundle_id": "com.b.two"}]
    assert provider.list_packages(UDID) == {"apps": ["com.a.one", "com.b.two"], "foreground_app": None}
    assert ("list_apps", UDID) in fake.calls
    with _raises(400):
        provider.list_packages("zz")


def test_launch_app_start_and_stop():
    provider, fake, _ = _provider()
    started = provider.launch_app(UDID, BUNDLE)
    assert started == {"serial": UDID, "app_id": BUNDLE, "bundle_id": BUNDLE, "action": "start", "pid": 4321, "ok": True}
    stopped = provider.launch_app(UDID, BUNDLE, "stop")
    assert stopped["action"] == "stop" and stopped["pid"] is None and stopped["ok"] is True
    assert fake.calls[-2:] == [("launch_app", UDID, BUNDLE), ("kill_app", UDID, BUNDLE)]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"app_id": "bad bundle"},
        {"app_id": BUNDLE, "action": "restart"},
        {"app_id": BUNDLE, "component": ".MainActivity"},
    ],
)
def test_launch_app_rejects_invalid_input_without_go_ios_call(kwargs):
    provider, fake, _ = _provider()
    with _raises(400):
        provider.launch_app(UDID, **kwargs)
    assert fake.calls == []


def test_install_app_ipa_delegates_and_propagates_validation():
    provider, fake, _ = _provider()
    out = provider.install_app(UDID, "demo_game/build/app.ipa")
    assert out == {
        "serial": UDID,
        "artifact_path": r"C:\repo\demo_game/build/app.ipa",
        "ipa_path": r"C:\repo\demo_game/build/app.ipa",
        "ok": True,
    }
    assert fake.calls == [("install_ipa", UDID, "demo_game/build/app.ipa")]
    with _raises(400):
        provider.install_app(UDID, "demo_game/build/app.apk")
    with _raises(400):
        provider.install_app("bad udid", "x.ipa")


# --------------------------------------------------------------------------- 1. provider: get_ios_status (3 stages)


def test_ios_status_ready_all_stages_green():
    provider, fake, rec = _provider(FakeGoIosClient(tunnel=_tunnel(running=True)))
    st = provider.get_ios_status(UDID)
    assert st["ready"] is True and st["error"] is None
    # stage 1: USB / trust
    assert (st["usb_connected"], st["trusted"], st["model"], st["os_version"]) == (True, True, "iPhone15,2", "17.4")
    # stage 2: tunnel
    assert (st["tunnel_required"], st["tunnel_running"], st["wintun_available"]) == (True, True, True)
    assert st["requires_admin_tunnel"] is False and st["admin_command"] is None
    # stage 3: WDA (probe uses the short status timeout on loopback)
    assert (st["wda_reachable"], st["wda_url"], st["wda_port"]) == (True, "http://127.0.0.1:8100", 8100)
    (probe,) = rec.created
    assert probe.timeout_s == iw.WDA_STATUS_PROBE_TIMEOUT_S
    assert st["go_ios_available"] is True and st["go_ios_path"] == GO_IOS
    assert ("probe_tunnel_status", "17.4") in fake.calls


def test_ios_status_go_ios_missing():
    provider, _, rec = _provider(FakeGoIosClient(path=None))
    st = provider.get_ios_status(UDID)
    assert st["go_ios_available"] is False and st["usb_connected"] is False
    assert st["ready"] is False and st["error"] == iw.GO_IOS_MISSING
    assert rec.created == []


def test_ios_status_stage1_not_connected_and_not_trusted():
    provider, fake, rec = _provider(FakeGoIosClient(devices=[_device(UDID2)]))
    st = provider.get_ios_status(UDID)
    assert st["usb_connected"] is False and st["trusted"] is False
    assert "not connected" in st["error"]

    fake.devices = [_device(version=None)]  # paired lockdown not completed -> no ProductVersion
    st = provider.get_ios_status(UDID)
    assert st["usb_connected"] is True and st["trusted"] is False
    assert st["tunnel_required"] is True  # unknown version -> assume tunnel needed
    assert "Trust This Computer" in st["error"]
    assert st["wda_reachable"] is False and rec.created == []


def test_ios_status_stage1_device_listing_error_is_reported_not_raised():
    provider, fake, _ = _provider()
    fake.list_devices_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "usbmuxd not running")
    st = provider.get_ios_status(UDID)
    assert st["usb_connected"] is False and st["error"] == "usbmuxd not running"


def test_ios_status_stage2_tunnel_down_carries_admin_command_and_skips_wda():
    tunnel = _tunnel(running=False, wintun=False, requires_admin=True, admin_command=ADMIN_CMD, error="tunnel agent not running")
    provider, _, rec = _provider(FakeGoIosClient(tunnel=tunnel))
    st = provider.get_ios_status(UDID)
    assert (st["usb_connected"], st["trusted"]) == (True, True)
    assert (st["tunnel_required"], st["tunnel_running"], st["wintun_available"], st["wintun_path"]) == (True, False, False, None)
    assert st["requires_admin_tunnel"] is True and st["admin_command"] == ADMIN_CMD
    assert st["error"] == "tunnel agent not running"
    assert st["wda_reachable"] is False and st["ready"] is False
    assert rec.created == []  # no WDA probe while tunnel is down


def test_ios_status_stage2_tunnel_not_required_below_ios17():
    provider, _, rec = _provider(FakeGoIosClient(devices=[_device(version="16.7")], tunnel=_tunnel(running=False)))
    st = provider.get_ios_status(UDID)
    assert st["tunnel_required"] is False and st["tunnel_running"] is False
    assert st["ready"] is True and st["error"] is None
    assert len(rec.created) == 1


def test_ios_status_stage2_tunnel_probe_exception_falls_back():
    provider, fake, _ = _provider()
    fake.tunnel_exc = OSError("probe crashed")
    st = provider.get_ios_status(UDID)
    assert (st["tunnel_running"], st["wintun_available"], st["requires_admin_tunnel"], st["admin_command"]) == (False, False, False, None)
    assert st["ready"] is False and st["error"] == "probe crashed"


def test_ios_status_stage3_wda_not_ready_and_probe_failure():
    rec = AdapterRecorder(health={"reachable": True, "ready": False, "error": "session pending"})
    provider, fake, _ = _provider(factory=rec)
    fake.wda[UDID] = WdaSessionHandle(UDID, WDA_BUNDLE, 8101, 77, "http://127.0.0.1:8101")
    st = provider.get_ios_status(UDID)
    assert st["wda_port"] == 8101 and st["wda_url"] == "http://127.0.0.1:8101"
    assert st["wda_reachable"] is False and st["ready"] is False
    assert "http://127.0.0.1:8101" in st["error"] and "session pending" in st["error"]

    rec.setup = lambda a: setattr(a, "health_exc", ConnectionRefusedError("refused"))
    st = provider.get_ios_status(UDID)
    assert st["wda_reachable"] is False and "WebDriverAgent probe failed" in st["error"]


def test_ios_status_invalid_udid_raises_400():
    provider, fake, _ = _provider()
    with _raises(400, "INVALID_REQUEST"):
        provider.get_ios_status("../etc/passwd")
    assert fake.calls == []


# --------------------------------------------------------------------------- 1. provider: restart_wda


def test_restart_wda_default_bundle_stop_then_start(monkeypatch):
    monkeypatch.delenv(iw.WDA_BUNDLE_ENV_VAR, raising=False)
    provider, fake, _ = _provider()
    out = provider.restart_wda(UDID)
    assert out == {
        "serial": UDID,
        "ok": True,
        "wda_url": "http://127.0.0.1:8100",
        "wda_port": 8100,
        "bundle_id": WDA_BUNDLE,
        "pid": 9999,
        "error": None,
    }
    assert fake.names() == ["list_apps", "stop_wda", "start_wda"]
    assert fake.calls[-1] == ("start_wda", UDID, WDA_BUNDLE, 8100, 8100)


def test_restart_wda_auto_discovers_resigned_and_env_bundles(monkeypatch):
    monkeypatch.delenv(iw.WDA_BUNDLE_ENV_VAR, raising=False)
    provider, fake, _ = _provider()
    resigned = f"{WDA_BUNDLE}.TEAMID0000"
    fake.apps = [
        {"bundle_id": "com.example.game"},
        {"bundle_id": resigned},
    ]
    out = provider.restart_wda(UDID)
    assert out["ok"] is True
    assert out["bundle_id"] == resigned
    assert fake.calls[-1] == ("start_wda", UDID, resigned, 8100, 8100)

    # Custom Xcode org prefix fallback when default prefix is absent
    custom = "com.myteam.WebDriverAgentRunner.xctrunner"
    fake.apps = [{"bundle_id": custom}]
    out2 = provider.restart_wda(UDID)
    assert out2["ok"] is True and out2["bundle_id"] == custom

    # Environment variable override takes precedence without needing list_apps
    env_bundle = "com.env.WebDriverAgentRunner.xctrunner"
    monkeypatch.setenv(iw.WDA_BUNDLE_ENV_VAR, env_bundle)
    fake.calls.clear()
    out3 = provider.restart_wda(UDID)
    assert out3["ok"] is True and out3["bundle_id"] == env_bundle
    assert fake.names() == ["stop_wda", "start_wda"]

    # Explicit bundle_id skips both env and list_apps
    fake.calls.clear()
    out4 = provider.restart_wda(UDID, "com.explicit.MyWDA.xctrunner")
    assert out4["ok"] is True and out4["bundle_id"] == "com.explicit.MyWDA.xctrunner"
    assert fake.names() == ["stop_wda", "start_wda"]


def test_restart_wda_discovery_handles_invalid_env_malformed_entries_and_list_error(monkeypatch):
    provider, fake, _ = _provider()
    # Invalid host env must NOT fail with client 400; it logs and falls back to discovery.
    monkeypatch.setenv(iw.WDA_BUNDLE_ENV_VAR, "not a valid bundle!")
    resigned = f"{WDA_BUNDLE}.TEAM123"
    fake.apps = [
        "non-dict-entry",
        {"bundle_id": "bad bundle"},
        {"bundle_id": "com.xctrunner.webdriveragentrunner.decoy"},
        {"bundle_id": resigned},
    ]
    out = provider.restart_wda(UDID)
    assert out["ok"] is True and out["bundle_id"] == resigned

    # When list_apps raises, discovery degrades cleanly to DEFAULT_WDA_BUNDLE_ID.
    def _boom(_udid: str):
        raise DomainError(502, "GO_IOS_COMMAND_FAILED", "device busy")

    monkeypatch.setattr(fake, "list_apps", _boom)
    out2 = provider.restart_wda(UDID)
    assert out2["ok"] is True and out2["bundle_id"] == WDA_BUNDLE


def test_restart_wda_explicit_bundle_and_port_allocation_skips_other_devices():
    provider, fake, _ = _provider()
    fake.forwards = [ForwardedPortHandle(UDID2, 8100, 8100, 1), ForwardedPortHandle(UDID2, 8101, 8100, 2)]
    out = provider.restart_wda(UDID, "com.example.MyWDA.xctrunner")
    assert out["ok"] is True and out["bundle_id"] == "com.example.MyWDA.xctrunner"
    assert out["wda_port"] == 8102 and out["wda_url"] == "http://127.0.0.1:8102"

    # A second restart reuses the device's live port.
    again = provider.restart_wda(UDID)
    assert again["wda_port"] == 8102


@pytest.mark.parametrize("bundle", ["bad bundle", "nodots", "com.example/../x", "x" * 300])
def test_restart_wda_invalid_bundle_raises_400_without_go_ios_call(bundle):
    provider, fake, _ = _provider()
    with _raises(400, "INVALID_REQUEST"):
        provider.restart_wda(UDID, bundle)
    assert fake.calls == []


def test_restart_wda_runtime_failures_are_ok_false():
    provider, fake, _ = _provider()
    fake.start_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "runwda exited early")
    out = provider.restart_wda(UDID)
    assert out["ok"] is False and out["pid"] is None and out["error"] == "runwda exited early"

    fake.start_exc = RuntimeError("pipe broken")
    out = provider.restart_wda(UDID)
    assert out["ok"] is False and out["error"] == "RuntimeError: pipe broken"

    fake.start_exc = None
    fake.forwards = [ForwardedPortHandle(UDID2, 8100 + i, 8100, i) for i in range(iw.WDA_PORT_SCAN)]
    out = provider.restart_wda(UDID)
    assert out["ok"] is False and "no free loopback port" in out["error"]
    assert out["wda_port"] == 8100


def test_restart_wda_invalid_udid_raises_400():
    provider, fake, _ = _provider()
    with _raises(400):
        provider.restart_wda("not-a-udid!")
    assert fake.calls == []


# --------------------------------------------------------------------------- 1. provider: get_ios_diagnostics


def test_ios_diagnostics_available():
    tunnel = _tunnel(running=False, requires_admin=True, admin_command=ADMIN_CMD)
    provider, _, _ = _provider(FakeGoIosClient(devices=[_device(), _device(UDID2)], tunnel=tunnel))
    diag = provider.get_ios_diagnostics()
    assert diag == {
        "go_ios_available": True,
        "go_ios_path": GO_IOS,
        "wintun_available": True,
        "wintun_path": r"C:\tools\go-ios\wintun.dll",
        "tunnel_running": False,
        "requires_admin_tunnel": True,
        "admin_command": ADMIN_CMD,
        "device_count": 2,
        "error": None,
    }


def test_ios_diagnostics_go_ios_missing_skips_device_listing():
    provider, fake, _ = _provider(FakeGoIosClient(path=None, tunnel=_tunnel(running=False, wintun=False, error="go-ios missing")))
    diag = provider.get_ios_diagnostics()
    assert diag["go_ios_available"] is False and diag["go_ios_path"] is None
    assert diag["device_count"] == 0 and diag["error"] == "go-ios missing"
    assert "list_devices" not in fake.names()


def test_ios_diagnostics_never_raises_and_dedupes_errors():
    provider, fake, _ = _provider()
    fake.tunnel_exc = DomainError(502, "X", "same failure")
    fake.list_devices_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "same failure")
    diag = provider.get_ios_diagnostics()
    assert diag["go_ios_available"] is True and diag["device_count"] == 0
    assert diag["tunnel_running"] is False
    assert diag["error"] == "same failure"

    fake.tunnel_exc = None
    fake.tunnel = _tunnel(error="tunnel info port closed")
    fake.list_devices_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "lockdown")
    assert provider.get_ios_diagnostics()["error"] == "tunnel info port closed; lockdown"


# --------------------------------------------------------------------------- 2. HTTP: ios-status / ios-wda/restart


@pytest.fixture
def ios_http(monkeypatch):
    """Route ``device_manager`` iOS calls to a provider backed by fakes."""

    def install(go_ios: FakeGoIosClient | None = None, factory: AdapterRecorder | None = None):
        provider, fake, rec = _provider(go_ios, factory)
        monkeypatch.setattr(dm, "_ios_provider", lambda: provider)
        return provider, fake, rec

    return install


def test_http_ios_status_ready(ios_http):
    ios_http()
    r = client.get(f"{BASE}/{UDID}/ios-status")
    assert r.status_code == 200
    body = r.json()
    assert body["ready"] is True and body["error"] is None
    assert body["serial"] == UDID and body["platform"] == "ios"
    assert body["wda_url"] == "http://127.0.0.1:8100"


def test_http_ios_status_tunnel_down(ios_http):
    tunnel = _tunnel(running=False, requires_admin=True, admin_command=ADMIN_CMD, error="tunnel agent not running")
    ios_http(FakeGoIosClient(tunnel=tunnel))
    body = client.get(f"{BASE}/{UDID}/ios-status").json()
    assert body["ready"] is False
    assert body["tunnel_required"] is True and body["tunnel_running"] is False
    assert body["requires_admin_tunnel"] is True and body["admin_command"] == ADMIN_CMD
    assert body["wda_reachable"] is False and body["error"] == "tunnel agent not running"


def test_http_ios_status_invalid_udid_400(ios_http):
    _, fake, _ = ios_http()
    r = client.get(f"{BASE}/zz-not-a-udid/ios-status")
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "INVALID_REQUEST"
    assert fake.calls == []


def test_http_ios_wda_restart_default_body(ios_http, monkeypatch):
    monkeypatch.delenv(iw.WDA_BUNDLE_ENV_VAR, raising=False)
    _, fake, _ = ios_http()
    r = client.post(f"{BASE}/{UDID}/ios-wda/restart", json={})
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True and body["bundle_id"] == WDA_BUNDLE and body["error"] is None
    assert fake.names() == ["list_apps", "stop_wda", "start_wda"]


def test_http_ios_wda_restart_explicit_bundle(ios_http):
    _, fake, _ = ios_http()
    r = client.post(f"{BASE}/{UDID}/ios-wda/restart", json={"bundle_id": "com.example.MyWDA.xctrunner"})
    assert r.status_code == 200
    assert r.json()["bundle_id"] == "com.example.MyWDA.xctrunner"
    assert fake.calls[-1][2] == "com.example.MyWDA.xctrunner"


@pytest.mark.parametrize("bundle", ["bad bundle", "com..example", "nodots"])
def test_http_ios_wda_restart_invalid_bundle_400(ios_http, bundle):
    _, fake, _ = ios_http()
    r = client.post(f"{BASE}/{UDID}/ios-wda/restart", json={"bundle_id": bundle})
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "INVALID_REQUEST"
    assert fake.calls == []


def test_http_ios_wda_restart_overlong_bundle_rejected_by_schema(ios_http):
    _, fake, _ = ios_http()
    r = client.post(f"{BASE}/{UDID}/ios-wda/restart", json={"bundle_id": "a." + "x" * 260})
    assert r.status_code == 422  # pydantic max_length=255 -> VALIDATION_ERROR envelope
    assert fake.calls == []


def test_http_ios_wda_restart_runtime_failure_ok_false(ios_http):
    _, fake, _ = ios_http()
    fake.start_exc = DomainError(502, "GO_IOS_COMMAND_FAILED", "runwda exited early")
    r = client.post(f"{BASE}/{UDID}/ios-wda/restart", json={})
    assert r.status_code == 200
    assert r.json()["ok"] is False and r.json()["error"] == "runwda exited early"


# --------------------------------------------------------------------------- 2. HTTP: device list shapes


class FakeAndroidProvider(MobileDeviceProvider):
    platform = "android"

    def status(self) -> ProviderStatus:
        return ProviderStatus("android", True, "adb", "adb", 1)

    def list_devices(self) -> list[ProviderDeviceInfo]:
        return [ProviderDeviceInfo("OPD2413", "android", "device", "CPH2413", "14", (1080, 2400))]

    def capture_screenshot(self, serial):  # pragma: no cover - not used
        raise NotImplementedError

    def send_input(self, serial, action):  # pragma: no cover
        raise NotImplementedError

    def list_apps(self, serial):  # pragma: no cover
        raise NotImplementedError

    def launch_app(self, serial, app_id, action="start", component=None):  # pragma: no cover
        raise NotImplementedError

    def install_app(self, serial, artifact_path):  # pragma: no cover
        raise NotImplementedError

    def create_adapter(self, serial, *, timeout_s=15.0):  # pragma: no cover
        raise NotImplementedError


class SizedIosProvider(IosWdaProvider):
    """iOS provider whose device info carries a logical screen size (pt)."""

    def _device_info(self, device: GoIosDevice) -> ProviderDeviceInfo:
        return ProviderDeviceInfo(
            serial=device.udid,
            platform="ios",
            state="device",
            model=device.product_type,
            os_version=device.product_version,
            screen_size=(390, 844),
            scale_factor=3.0,
            capabilities=DeviceCapabilities(supports_back_key=False, supports_stream=False),
        )


@pytest.fixture
def device_registry(monkeypatch):
    def install(ios: IosWdaProvider, adb: str | None = "adb"):
        registry = DeviceProviderRegistry()
        registry.register(FakeAndroidProvider())
        registry.register(ios)
        monkeypatch.setattr(dm, "resolve_adb_executable", lambda: adb)
        monkeypatch.setattr(dm, "_registry", lambda: registry)
        return registry

    return install


def test_http_devices_plain_keeps_legacy_shape(device_registry):
    device_registry(SizedIosProvider(client=FakeGoIosClient(), adapter_factory=AdapterRecorder()))  # type: ignore[arg-type]
    body = client.get(BASE).json()
    assert set(body) == {"adb_available", "adb_path", "devices"}
    assert body["devices"] == [{"serial": "OPD2413", "state": "device", "model": "CPH2413"}]


def test_http_devices_include_providers_returns_ios_os_version_and_screen_size(device_registry):
    device_registry(SizedIosProvider(client=FakeGoIosClient(), adapter_factory=AdapterRecorder()))  # type: ignore[arg-type]
    r = client.get(BASE, params={"include_providers": "true"})
    assert r.status_code == 200
    body = r.json()
    by_serial = {d["serial"]: d for d in body["devices"]}
    android, ios = by_serial["OPD2413"], by_serial[UDID]
    assert android["screen_size"] == {"width": 1080, "height": 2400}
    assert ios["platform"] == "ios" and ios["os_version"] == "17.4" and ios["model"] == "iPhone15,2"
    assert ios["screen_size"] == {"width": 390, "height": 844}
    assert ios["scale_factor"] == 3.0
    assert ios["capabilities"]["supports_back_key"] is False
    providers = {p["platform"]: p for p in body["providers"]}
    assert providers["ios"]["available"] is True and providers["ios"]["device_count"] == 1
    assert providers["ios"]["backend"] == "go_ios_wda"


def test_http_devices_include_providers_with_real_ios_provider_has_null_screen_size(device_registry):
    """Current IosWdaProvider does not populate screen_size from go-ios; the key is present and null."""
    device_registry(IosWdaProvider(client=FakeGoIosClient(), adapter_factory=AdapterRecorder()))  # type: ignore[arg-type]
    body = client.get(BASE, params={"include_providers": "true"}).json()
    ios = next(d for d in body["devices"] if d["serial"] == UDID)
    assert ios["os_version"] == "17.4"
    assert "screen_size" in ios and ios["screen_size"] is None


def test_http_devices_platform_ios_lists_only_ios(device_registry):
    device_registry(SizedIosProvider(client=FakeGoIosClient(), adapter_factory=AdapterRecorder()))  # type: ignore[arg-type]
    body = client.get(BASE, params={"platform": "ios"}).json()
    assert [d["serial"] for d in body["devices"]] == [UDID]
    assert [p["platform"] for p in body["providers"]] == ["ios"]


def test_http_devices_include_providers_without_adb_still_lists_ios(device_registry):
    """Regression: with adb unresolvable, include_providers=true must still merge non-Android
    providers, so the iOS device is listed while adb_available stays False
    (backend/app/services/device_manager.py list_devices)."""
    device_registry(SizedIosProvider(client=FakeGoIosClient(), adapter_factory=AdapterRecorder()), adb=None)  # type: ignore[arg-type]
    body = client.get(BASE, params={"include_providers": "true"}).json()
    assert body["adb_available"] is False
    assert [d["serial"] for d in body["devices"]] == [UDID]


# --------------------------------------------------------------------------- 2. HTTP: /system/diagnostics ios block

IOS_DIAG_KEYS = {
    "go_ios_available", "go_ios_path", "wintun_available", "wintun_path", "tunnel_running",
    "requires_admin_tunnel", "admin_command", "device_count", "error",
}


@pytest.fixture
def base_diag(monkeypatch):
    calls: list[dict[str, Any]] = []

    def fake_collect(*args: Any, **kwargs: Any) -> dict[str, Any]:
        calls.append(kwargs)
        return {"app_mode": "dev", "database": {"status": "ok"}, "adb": {"status": "missing"}}

    monkeypatch.setattr(rp, "collect_runtime_diagnostics", fake_collect)
    return calls


def test_http_diagnostics_includes_ios_block_from_provider(base_diag, ios_http):
    tunnel = _tunnel(running=True)
    ios_http(FakeGoIosClient(tunnel=tunnel))
    r = client.get("/api/v1/system/diagnostics")
    assert r.status_code == 200
    body = r.json()
    assert body["app_mode"] == "dev" and body["database"] == {"status": "ok"}
    assert base_diag == [{"include_go_ios": True, "include_scrcpy": True}]
    ios = body["ios"]
    assert set(ios) == IOS_DIAG_KEYS
    assert ios["go_ios_available"] is True and ios["tunnel_running"] is True
    assert ios["device_count"] == 1 and ios["error"] is None


def test_http_diagnostics_ios_fail_safe_when_provider_raises(base_diag, monkeypatch):
    def boom() -> dict[str, Any]:
        raise RuntimeError("go-ios exploded")

    monkeypatch.setattr(dm, "get_ios_diagnostics", boom)
    r = client.get("/api/v1/system/diagnostics")
    assert r.status_code == 200
    ios = r.json()["ios"]
    assert set(ios) == IOS_DIAG_KEYS
    assert ios["go_ios_available"] is False and ios["device_count"] == 0 and ios["admin_command"] is None
    assert ios["error"] == "iOS diagnostics failed: RuntimeError: go-ios exploded"


def test_http_diagnostics_ios_invalid_payload_and_extra_keys(base_diag, monkeypatch):
    monkeypatch.setattr(dm, "get_ios_diagnostics", lambda: ["not", "a", "dict"])
    ios = client.get("/api/v1/system/diagnostics").json()["ios"]
    assert ios["go_ios_available"] is False and ios["error"] == "iOS diagnostics returned an invalid payload"

    monkeypatch.setattr(dm, "get_ios_diagnostics", lambda: {"go_ios_available": True, "secret": "x"})
    ios = client.get("/api/v1/system/diagnostics").json()["ios"]
    assert set(ios) == IOS_DIAG_KEYS  # unknown keys dropped, gaps filled
    assert ios["go_ios_available"] is True and ios["error"] is None and ios["device_count"] == 0
