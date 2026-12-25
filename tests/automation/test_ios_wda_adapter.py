"""Mock tests for the strict Black Box iOS WDA adapter (M3-1a).

All tests use an injected fake HTTP transport except the loopback transport test,
which talks to a throwaway ``http.server`` bound to 127.0.0.1 in-process.
No real iOS device / WDA is used (device run: NOT_RUN).
"""

from __future__ import annotations

import ast
import base64
import http.server
import json
from pathlib import Path
import sys
import threading
import urllib.error
from typing import Any, Callable, Mapping

import pytest

from agent.visual_automation import (
    AdapterError,
    BlackBoxPolicyError,
    DeviceAdapter,
    DeviceInfo,
    Frame,
    InputAction,
    IosWdaBlackBoxAdapter,
    Resolution,
    ScenarioConfigError,
    WdaRequestError,
    enforce_black_box_adapter,
)
from agent.visual_automation.adapters import (
    MAX_WDA_INPUT_TEXT_LENGTH,
    is_allowed_wda_endpoint,
    validate_wda_text,
    validate_wda_url,
)
from agent.visual_automation.adapters import ios_wda as ios_wda_module

from .conftest import make_png


SID = "5A1B2C3D-0000-4E5F-8899-AABBCCDDEEFF"
BASE = "http://127.0.0.1:8100"
FORBIDDEN_FRAGMENTS = ("/source", "/element", "/elements", "accessib", "/window/rect", "/execute")

Responder = Callable[[str, str, Any], "tuple[int, Any]"]


class FakeWda:
    """Records requests and replies with canned WDA JSON responses."""

    def __init__(
        self,
        *,
        screenshot: bytes | None = None,
        screen_size: tuple[float, float] = (393, 852),
        session_id: str = SID,
    ) -> None:
        self.calls: list[tuple[str, str, Any, dict[str, str], float]] = []
        self.overrides: dict[tuple[str, str], Responder | tuple[int, Any]] = {}
        self.screenshot = screenshot if screenshot is not None else make_png(1179, 2556)
        self.screen_size = screen_size
        self.session_id = session_id

    def __call__(
        self, method: str, url: str, body: bytes | None, headers: Mapping[str, str], timeout_s: float
    ) -> tuple[int, bytes]:
        assert url.startswith(BASE), url
        path = url[len(BASE):]
        payload = json.loads(body) if body is not None else None
        self.calls.append((method, path, payload, dict(headers), timeout_s))
        override = self.overrides.get((method, path))
        if override is not None:
            status, data = override(method, path, payload) if callable(override) else override
        else:
            status, data = self._default(method, path)
        raw = data if isinstance(data, bytes) else json.dumps(data).encode("utf-8")
        return status, raw

    def _default(self, method: str, path: str) -> tuple[int, Any]:
        if (method, path) == ("GET", "/status"):
            return 200, {
                "value": {
                    "ready": True,
                    "message": "WebDriverAgent is ready to accept commands",
                    "device": "iphone",
                    "os": {"name": "iOS", "version": "18.1"},
                },
                "sessionId": None,
            }
        if (method, path) == ("POST", "/session"):
            return 200, {"value": {"sessionId": self.session_id, "capabilities": {}}, "sessionId": self.session_id}
        if (method, path) == ("GET", "/screenshot"):
            return 200, {"value": base64.b64encode(self.screenshot).decode("ascii"), "sessionId": None}
        if (method, path) == ("GET", f"/session/{self.session_id}/wda/screen"):
            width, height = self.screen_size
            return 200, {
                "value": {
                    "statusBarSize": {"width": width, "height": 54},
                    "scale": 3,
                    "screenSize": {"width": width, "height": height},
                },
                "sessionId": self.session_id,
            }
        return 200, {"value": None, "sessionId": self.session_id}

    def paths(self) -> list[tuple[str, str]]:
        return [(method, path) for method, path, *_ in self.calls]

    def bodies(self, method: str, path: str) -> list[Any]:
        return [body for m, p, body, *_ in self.calls if (m, p) == (method, path)]


def _adapter(fake: FakeWda, **kwargs: Any) -> IosWdaBlackBoxAdapter:
    return IosWdaBlackBoxAdapter(wda_url=BASE, http_request=fake, clock=lambda: 42.0, **kwargs)


def _touch_steps(fake: FakeWda) -> list[list[dict[str, Any]]]:
    bodies = fake.bodies("POST", f"/session/{SID}/actions")
    steps = []
    for body in bodies:
        (pointer,) = body["actions"]
        assert pointer["type"] == "pointer"
        assert pointer["parameters"] == {"pointerType": "touch"}
        steps.append(pointer["actions"])
    return steps


# --------------------------------------------------------------------------- URL policy
@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://127.0.0.1:8100", "http://127.0.0.1:8100"),
        ("http://127.0.0.1:8100/", "http://127.0.0.1:8100"),
        ("http://localhost:8100", "http://localhost:8100"),
        ("http://LOCALHOST:9100", "http://localhost:9100"),
        ("http://[::1]:8100", "http://[::1]:8100"),
    ],
)
def test_loopback_urls_accepted(url: str, expected: str) -> None:
    assert validate_wda_url(url) == expected
    adapter = IosWdaBlackBoxAdapter(wda_url=url, http_request=FakeWda())
    assert adapter.base_url == expected


@pytest.mark.parametrize(
    "url",
    [
        "http://192.168.0.10:8100",
        "http://10.0.0.5:8100",
        "http://example.com:8100",
        "http://127.0.0.2:8100",
        "http://localhost.evil.com:8100",
        "http://0.0.0.0:8100",
        "https://127.0.0.1:8100",
        "file:///etc/passwd",
        "ftp://127.0.0.1:8100",
        "http://user:pw@127.0.0.1:8100",
        "http://user@127.0.0.1:8100",
        "http://127.0.0.1:8100@evil.com",
        "http://127.0.0.1:8100/source",
        "http://127.0.0.1:8100/session/x",
        "http://127.0.0.1:8100?next=http://evil.com",
        "http://127.0.0.1:8100?",
        "http://127.0.0.1:8100#frag",
        "http://127.0.0.1",
        "http://127.0.0.1:",
        "http://127.0.0.1:0",
        "http://127.0.0.1:70000",
        "http://[::1",
        " http://127.0.0.1:8100",
        "http://127.0.0.1:8100\n",
        "http://127.0.0.1:8100\\@evil.com",
        "",
        None,
        8100,
    ],
)
def test_non_loopback_or_injected_urls_rejected(url: object) -> None:
    fake = FakeWda()
    with pytest.raises(BlackBoxPolicyError):
        IosWdaBlackBoxAdapter(wda_url=url, http_request=fake)  # type: ignore[arg-type]
    assert fake.calls == []


def test_invalid_timeout_and_device_id_rejected() -> None:
    for bad in (0, -1, float("nan"), float("inf"), 301, True):
        with pytest.raises(AdapterError):
            IosWdaBlackBoxAdapter(wda_url=BASE, timeout_s=bad, http_request=FakeWda())
    with pytest.raises(AdapterError):
        IosWdaBlackBoxAdapter(wda_url=BASE, device_id="../evil", http_request=FakeWda())


# --------------------------------------------------------------------------- Black Box policy
def test_capabilities_and_protocol_conformance() -> None:
    adapter = _adapter(FakeWda())
    assert isinstance(adapter, DeviceAdapter)
    caps = adapter.capabilities
    assert caps.black_box_only is True
    assert caps.adapter_kind == "ios_wda_blackbox"
    enforce_black_box_adapter(adapter)
    assert adapter.adapter_id == "ios_wda:127.0.0.1:8100"
    assert _adapter(FakeWda(), device_id="00008110-001A2B3C").adapter_id == "00008110-001A2B3C"


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/source"),
        ("GET", f"/session/{SID}/source"),
        ("POST", f"/session/{SID}/element"),
        ("POST", f"/session/{SID}/elements"),
        ("GET", f"/session/{SID}/wda/accessibleSource"),
        ("POST", f"/session/{SID}/execute/sync"),
        ("GET", "/screenshot/../source"),
        ("GET", f"/session/{SID}/screenshot/x"),
        ("POST", "/status"),
        ("DELETE", "/session"),
        ("DELETE", "/session/../source"),
    ],
)
def test_non_allowlisted_endpoints_blocked_before_dispatch(method: str, path: str) -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    assert not is_allowed_wda_endpoint(method, path)
    with pytest.raises(BlackBoxPolicyError):
        adapter._request(method, path)
    assert fake.calls == []


def test_full_flow_uses_only_allowlisted_endpoints_and_never_source() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    adapter.health_status()
    adapter.list_devices()
    adapter.capture_screenshot()
    adapter.tap(100, 200)
    adapter.swipe(100, 2000, 100, 500, duration_ms=250)
    adapter.keyevent("HOME")
    adapter.input_text("hello")
    adapter.launch_app("com.example.game")
    adapter.terminate_app("com.example.game")
    adapter.close()

    assert fake.calls, "expected HTTP traffic"
    for method, path in fake.paths():
        assert is_allowed_wda_endpoint(method, path), (method, path)
        lowered = path.lower()
        assert not any(fragment in lowered for fragment in FORBIDDEN_FRAGMENTS), path
    assert ("DELETE", f"/session/{SID}") in fake.paths()


def test_module_has_no_third_party_imports_at_import_time() -> None:
    source = Path(ios_wda_module.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] in sys.stdlib_module_names, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                assert (node.module or "").split(".")[0] in sys.stdlib_module_names, node.module


# --------------------------------------------------------------------------- Retina mapping
def test_retina_3x_portrait_tap_and_swipe_mapping() -> None:
    fake = FakeWda(screenshot=make_png(1179, 2556), screen_size=(393, 852))
    adapter = _adapter(fake)

    frame = adapter.capture_screenshot()
    assert isinstance(frame, Frame)
    assert (frame.width, frame.height) == (1179, 2556)
    assert frame.adapter_kind == "ios_wda_blackbox"
    assert frame.media_type == "image/png"
    assert frame.device_id == adapter.adapter_id
    assert frame.captured_at_monotonic == 42.0
    assert frame.image_bytes == fake.screenshot
    assert adapter.scale_factor is None  # logical size not queried yet

    adapter.tap(590, 1278)
    adapter.swipe(589, 2400, 589, 300, duration_ms=400)

    assert adapter.screenshot_resolution == Resolution(1179, 2556)
    assert adapter.logical_screen_size == Resolution(393, 852)
    assert adapter.scale_factor == pytest.approx(3.0)

    tap_steps, swipe_steps = _touch_steps(fake)
    assert tap_steps == [
        {"type": "pointerMove", "duration": 0, "x": 197, "y": 426},
        {"type": "pointerDown", "button": 0},
        {"type": "pause", "duration": 50},
        {"type": "pointerUp", "button": 0},
    ]
    assert swipe_steps == [
        {"type": "pointerMove", "duration": 0, "x": 196, "y": 800},
        {"type": "pointerDown", "button": 0},
        {"type": "pointerMove", "duration": 400, "x": 196, "y": 100},
        {"type": "pause", "duration": 500},  # a slow drag rests, so the list does not glide on
        {"type": "pointerUp", "button": 0},
    ]
    # /wda/screen is queried once per session and cached.
    assert fake.paths().count(("GET", f"/session/{SID}/wda/screen")) == 1


def test_retina_3x_landscape_auto_aligns_portrait_logical_size() -> None:
    fake = FakeWda(screenshot=make_png(2556, 1179), screen_size=(393, 852))
    adapter = _adapter(fake)

    adapter.capture_screenshot()
    adapter.tap(2400, 600)
    adapter.swipe(300, 900, 2100, 900, duration_ms=None)

    assert adapter.logical_screen_size == Resolution(852, 393)
    assert adapter.scale_factor == pytest.approx(3.0)
    tap_steps, swipe_steps = _touch_steps(fake)
    assert tap_steps[0] == {"type": "pointerMove", "duration": 0, "x": 800, "y": 200}
    assert swipe_steps[0] == {"type": "pointerMove", "duration": 0, "x": 100, "y": 300}
    assert swipe_steps[2] == {"type": "pointerMove", "duration": 300, "x": 700, "y": 300}
    assert swipe_steps[3] == {"type": "pointerUp", "button": 0}  # a flick lifts while moving


def test_landscape_logical_size_already_landscape_is_not_swapped() -> None:
    fake = FakeWda(screenshot=make_png(2556, 1179), screen_size=(852.0, 393.0))
    adapter = _adapter(fake)
    adapter.capture_screenshot()
    adapter.tap(2555, 1178)  # bottom-right edge clamps inside the logical screen
    assert adapter.logical_screen_size == Resolution(852, 393)
    (tap_steps,) = _touch_steps(fake)
    assert tap_steps[0] == {"type": "pointerMove", "duration": 0, "x": 851, "y": 392}


def test_tap_without_prior_screenshot_captures_once_to_learn_resolution() -> None:
    fake = FakeWda(screenshot=make_png(1179, 2556), screen_size=(393, 852))
    adapter = _adapter(fake)
    adapter.tap(1179 // 2, 2556 // 2)
    assert fake.paths().count(("GET", "/screenshot")) == 1
    (tap_steps,) = _touch_steps(fake)
    assert tap_steps[0]["x"] == 196 and tap_steps[0]["y"] == 426


def test_orientation_change_between_captures_is_respected() -> None:
    fake = FakeWda(screenshot=make_png(1179, 2556), screen_size=(393, 852))
    adapter = _adapter(fake)
    adapter.capture_screenshot()
    adapter.tap(1178, 0)
    fake.screenshot = make_png(2556, 1179)
    adapter.capture_screenshot()
    adapter.tap(2555, 0)
    first, second = _touch_steps(fake)
    assert (first[0]["x"], first[0]["y"]) == (392, 0)
    assert (second[0]["x"], second[0]["y"]) == (851, 0)


def test_invalid_wda_screen_size_rejected() -> None:
    for bad in ({"width": 0, "height": 852}, {"width": "393", "height": 852}, {"width": float("nan")}):
        fake = FakeWda()
        fake.overrides[("GET", f"/session/{SID}/wda/screen")] = (
            200,
            json.dumps({"value": {"screenSize": bad}}, allow_nan=True).encode(),
        )
        adapter = _adapter(fake)
        adapter.capture_screenshot()
        with pytest.raises(AdapterError):
            adapter.tap(1, 1)
        assert ("POST", f"/session/{SID}/actions") not in fake.paths()


def test_excessive_swipe_duration_rejected_before_dispatch() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(AdapterError):
        adapter.swipe(1, 1, 2, 2, duration_ms=60_001)
    assert fake.calls == []


# --------------------------------------------------------------------------- normalized / noop
def test_normalized_actions_rejected_before_dispatch() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(AdapterError, match="resolve_for_resolution"):
        adapter.perform_action(InputAction.tap_normalized(0.5, 0.5))
    with pytest.raises(AdapterError, match="resolve_for_resolution"):
        adapter.perform_action(InputAction.swipe_normalized(0.1, 0.9, 0.1, 0.1))
    adapter.perform_action(InputAction.noop())
    assert fake.calls == []


# --------------------------------------------------------------------------- keys
@pytest.mark.parametrize("keycode", ["HOME", "home", 3, "KEYCODE_HOME"])
def test_home_keyevent_maps_to_press_button(keycode: str | int) -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    adapter.keyevent(keycode)
    assert fake.bodies("POST", f"/session/{SID}/wda/pressButton") == [{"name": "home"}]


@pytest.mark.parametrize("keycode", ["BACK", "KEYCODE_BACK", 4])
def test_back_keyevent_rejected_cleanly(keycode: str | int) -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(BlackBoxPolicyError, match="no hardware BACK"):
        adapter.keyevent(keycode)
    assert fake.calls == []


@pytest.mark.parametrize("keycode", ["ENTER", "KEYCODE_VOLUME_UP", 66])
def test_unsupported_keyevent_rejected(keycode: str | int) -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(AdapterError, match="only HOME"):
        adapter.keyevent(keycode)
    assert fake.calls == []


# --------------------------------------------------------------------------- text
def test_text_input_posts_wda_keys() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    adapter.input_text("Hi 한글!")
    assert fake.bodies("POST", f"/session/{SID}/wda/keys") == [{"value": list("Hi 한글!")}]


@pytest.mark.parametrize(
    "value",
    ["", "a\x00b", "line\nbreak", "tab\t", "esc\x1b", "del\x7f", "c1\x85", "x" * (MAX_WDA_INPUT_TEXT_LENGTH + 1), None],
)
def test_text_validation_rejects_bad_input(value: object) -> None:
    with pytest.raises(AdapterError):
        validate_wda_text(value)


def test_overlong_text_rejected_before_dispatch() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(AdapterError, match="maximum length"):
        adapter.input_text("x" * (MAX_WDA_INPUT_TEXT_LENGTH + 1))
    with pytest.raises(ScenarioConfigError):
        adapter.input_text("bad\x00")  # rejected by InputAction itself
    assert fake.calls == []


# --------------------------------------------------------------------------- apps / session
def test_launch_and_terminate_app() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    adapter.launch_app("com.example.game")
    adapter.terminate_app("com.example.game")
    assert fake.bodies("POST", f"/session/{SID}/wda/apps/launch") == [{"bundleId": "com.example.game"}]
    assert fake.bodies("POST", f"/session/{SID}/wda/apps/terminate") == [{"bundleId": "com.example.game"}]


@pytest.mark.parametrize("bundle_id", ["", "com.foo/../source", "com.foo bar", ".hidden", "a" * 300, None])
def test_invalid_bundle_id_rejected_before_dispatch(bundle_id: object) -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    with pytest.raises(AdapterError):
        adapter.launch_app(bundle_id)  # type: ignore[arg-type]
    with pytest.raises(AdapterError):
        adapter.terminate_app(bundle_id)  # type: ignore[arg-type]
    assert fake.calls == []


def test_session_auto_created_once_reused_and_closed() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    assert adapter.session_id is None
    adapter.keyevent("HOME")
    adapter.input_text("a")
    assert adapter.session_id == SID
    assert fake.paths().count(("POST", "/session")) == 1
    assert fake.bodies("POST", "/session") == [{"capabilities": {"alwaysMatch": {}, "firstMatch": [{}]}}]

    adapter.close()
    assert adapter.session_id is None
    assert fake.paths()[-1] == ("DELETE", f"/session/{SID}")
    adapter.close()  # idempotent: no second DELETE
    assert fake.paths().count(("DELETE", f"/session/{SID}")) == 1

    adapter.keyevent("HOME")
    assert fake.paths().count(("POST", "/session")) == 2


def test_context_manager_closes_session() -> None:
    fake = FakeWda()
    with _adapter(fake) as adapter:
        adapter.keyevent("HOME")
    assert fake.paths()[-1] == ("DELETE", f"/session/{SID}")


def test_close_clears_local_session_even_if_delete_fails() -> None:
    fake = FakeWda()
    adapter = _adapter(fake)
    adapter.keyevent("HOME")
    fake.overrides[("DELETE", f"/session/{SID}")] = (500, {"value": {"error": "unknown error", "message": "boom"}})
    with pytest.raises(WdaRequestError):
        adapter.close()
    assert adapter.session_id is None


@pytest.mark.parametrize(
    "response",
    [
        {"value": {"capabilities": {}}},
        {"value": {"sessionId": "../source"}, "sessionId": "../source"},
        {"value": {}, "sessionId": "abc/def"},
        {"value": {}, "sessionId": 123},
    ],
)
def test_invalid_session_id_rejected(response: dict[str, Any]) -> None:
    fake = FakeWda()
    fake.overrides[("POST", "/session")] = (200, response)
    adapter = _adapter(fake)
    with pytest.raises(AdapterError, match="invalid session id"):
        adapter.keyevent("HOME")
    assert fake.paths() == [("POST", "/session")]


# --------------------------------------------------------------------------- errors / timeouts
def test_wda_http_error_maps_to_adapter_error() -> None:
    fake = FakeWda()
    fake.overrides[("POST", f"/session/{SID}/wda/pressButton")] = (
        404,
        {"value": {"error": "invalid session id", "message": "Session does not exist", "traceback": "x" * 5000}},
    )
    adapter = _adapter(fake)
    with pytest.raises(WdaRequestError) as info:
        adapter.keyevent("HOME")
    err = info.value
    assert isinstance(err, AdapterError)
    assert err.status == 404
    assert err.wda_error == "invalid session id"
    assert "Session does not exist" in str(err)
    assert "xxxx" not in str(err)  # traceback is not echoed


def test_error_in_value_with_http_200_and_legacy_status_are_errors() -> None:
    fake = FakeWda()
    fake.overrides[("GET", "/screenshot")] = (200, {"value": {"error": "unable to capture", "message": "x"}})
    with pytest.raises(WdaRequestError):
        _adapter(fake).capture_screenshot()
    fake2 = FakeWda()
    fake2.overrides[("GET", "/screenshot")] = (200, {"status": 13, "value": "boom"})
    with pytest.raises(WdaRequestError):
        _adapter(fake2).capture_screenshot()


def test_redirect_status_is_an_error() -> None:
    fake = FakeWda()
    fake.overrides[("GET", "/status")] = (302, b"")
    adapter = _adapter(fake)
    with pytest.raises(WdaRequestError):
        adapter.list_devices()


@pytest.mark.parametrize(
    "exc",
    [
        TimeoutError("timed out"),
        urllib.error.URLError("connection refused"),
        ConnectionRefusedError(10061, "refused"),
        OSError("network down"),
    ],
)
def test_transport_exceptions_map_to_adapter_error(exc: BaseException) -> None:
    def raising(*_args: Any, **_kwargs: Any) -> tuple[int, bytes]:
        raise exc

    adapter = IosWdaBlackBoxAdapter(wda_url=BASE, http_request=raising)
    with pytest.raises(WdaRequestError) as info:
        adapter.capture_screenshot()
    assert isinstance(info.value, AdapterError)
    assert info.value.path == "/screenshot"


def test_timeout_is_passed_to_transport() -> None:
    fake = FakeWda()
    adapter = _adapter(fake, timeout_s=7.5)
    adapter.health_status()
    assert fake.calls[0][4] == 7.5


@pytest.mark.parametrize(
    "payload",
    [b"not json", b"[1, 2]", json.dumps({"value": "!!!not-base64!!!"}).encode(), json.dumps({"value": ""}).encode(),
     json.dumps({"value": base64.b64encode(b"GIF89a-not-an-allowed-image").decode()}).encode()],
)
def test_bad_screenshot_payloads_map_to_adapter_error(payload: bytes) -> None:
    fake = FakeWda()
    fake.overrides[("GET", "/screenshot")] = (200, payload)
    adapter = _adapter(fake)
    with pytest.raises(AdapterError):
        adapter.capture_screenshot()
    assert adapter.screenshot_resolution is None


def test_screenshot_base64_with_line_breaks_is_accepted() -> None:
    png = make_png(30, 60)
    encoded = base64.encodebytes(png).decode("ascii")  # inserts newlines every 76 chars
    fake = FakeWda()
    fake.overrides[("GET", "/screenshot")] = (200, {"value": encoded})
    frame = _adapter(fake).capture_screenshot()
    assert frame.image_bytes == png and (frame.width, frame.height) == (30, 60)


# --------------------------------------------------------------------------- status / devices
def test_health_status_ready_and_unreachable() -> None:
    fake = FakeWda()
    health = _adapter(fake).health_status()
    assert health["reachable"] is True and health["ready"] is True
    assert health["os_name"] == "iOS" and health["os_version"] == "18.1"
    assert health["wda_url"] == BASE

    def refused(*_args: Any, **_kwargs: Any) -> tuple[int, bytes]:
        raise urllib.error.URLError("[WinError 10061] refused")

    down = IosWdaBlackBoxAdapter(wda_url=BASE, http_request=refused).health_status()
    assert down["reachable"] is False and down["ready"] is False
    assert "refused" in down["error"]


def test_list_devices_reports_wda_device() -> None:
    fake = FakeWda()
    devices = _adapter(fake, device_id="00008110-001A2B3C").list_devices()
    assert devices == [DeviceInfo(serial="00008110-001A2B3C", state="device", model="iphone", transport="wda")]
    fake.overrides[("GET", "/status")] = (200, {"value": {"ready": False}})
    assert _adapter(fake).list_devices()[0].state == "offline"


# --------------------------------------------------------------------------- real loopback transport
class _Handler(http.server.BaseHTTPRequestHandler):
    requests_seen: list[tuple[str, str]] = []

    def log_message(self, *_args: Any) -> None:  # silence test output
        return

    def _reply(self, status: int, payload: dict[str, Any] | None = None, headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload).encode() if payload is not None else b""
        self.send_response(status)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        self.requests_seen.append(("GET", self.path))
        if self.path == "/status":
            self._reply(200, {"value": {"ready": True, "os": {"name": "iOS", "version": "17.5"}}})
        elif self.path == "/screenshot":
            self._reply(302, None, {"Location": "/source"})
        else:
            self._reply(404, {"value": {"error": "unknown command", "message": self.path}})

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or b"{}")
        self.requests_seen.append(("POST", self.path))
        if self.path == "/session":
            assert "capabilities" in body
            self._reply(200, {"value": {"sessionId": "LOOP-1"}, "sessionId": "LOOP-1"})
        else:
            self._reply(200, {"value": None})


def test_default_urllib_transport_against_local_loopback_server() -> None:
    _Handler.requests_seen = []
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        adapter = IosWdaBlackBoxAdapter(wda_url=f"http://127.0.0.1:{port}", timeout_s=5)
        health = adapter.health_status()
        assert health["reachable"] is True and health["os_version"] == "17.5"
        adapter.keyevent("HOME")
        assert adapter.session_id == "LOOP-1"
        # A redirect (here towards /source) must not be followed.
        with pytest.raises(WdaRequestError) as info:
            adapter.capture_screenshot()
        assert info.value.status == 302
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    assert ("GET", "/source") not in _Handler.requests_seen
    assert ("POST", "/session/LOOP-1/wda/pressButton") in _Handler.requests_seen
