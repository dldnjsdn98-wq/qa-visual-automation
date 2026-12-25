"""Strict Black Box iOS adapter driving WebDriverAgent (WDA) over loopback HTTP.

Policy (M3-1a):
- Only an explicit allowlist of WDA endpoints may be requested: ``GET /status``,
  ``POST /session``, ``DELETE /session/{id}``, ``GET /screenshot``,
  ``GET /session/{id}/wda/screen``, ``POST /session/{id}/actions`` (W3C touch
  pointer), ``POST /session/{id}/wda/pressButton``, ``POST /session/{id}/wda/keys``,
  ``POST /session/{id}/wda/apps/launch`` and ``POST /session/{id}/wda/apps/terminate``.
  Accessibility / DOM tree endpoints (``/source``, ``/element(s)`` ...) are never
  reachable: every request path is checked against the allowlist before dispatch.
- ``wda_url`` must be a plain loopback origin (``http://127.0.0.1:<port>``,
  ``http://localhost:<port>`` or ``http://[::1]:<port>``). The default transport
  bypasses environment proxies and refuses HTTP redirects so requests cannot leave
  the host.
- No third-party import at module import time (stdlib ``urllib`` transport; the
  Pillow-backed image inspection is imported lazily on screenshot capture).

Coordinates: actions arrive in *screenshot pixel* space (Retina ``px``). They are
mapped to WDA logical points (``pt``) using the latest screenshot resolution and the
``/wda/screen`` logical size aligned to the screenshot orientation.
"""

from __future__ import annotations

import base64
import binascii
import json
import math
import re
import time
import urllib.error
import urllib.request
from typing import Any, Callable, Mapping
from urllib.parse import urlsplit

from ..core.coordinates import Resolution, align_logical_size, map_screenshot_point_to_logical
from ..core.errors import AdapterError, BlackBoxPolicyError, ScenarioConfigError
from ..core.models import ActionKind, AdapterCapabilities, DeviceInfo, Frame, InputAction
from .adb import DRAG_MIN_DURATION_MS


ADAPTER_KIND = "ios_wda_blackbox"
DEFAULT_WDA_URL = "http://127.0.0.1:8100"
DEFAULT_TIMEOUT_S = 15.0
MAX_TIMEOUT_S = 300.0
MAX_WDA_INPUT_TEXT_LENGTH = 1024
MAX_SWIPE_DURATION_MS = 60_000
DEFAULT_SWIPE_DURATION_MS = 300
TAP_HOLD_MS = 50
DRAG_REST_MS = 500  # measured on an iPad: 150 ms still let the list stop up to 14 px apart
# Base64 of the 20 MiB screenshot ceiling is ~27 MiB; leave headroom for JSON framing.
MAX_WDA_RESPONSE_BYTES = 32 * 1024 * 1024
_ERROR_DETAIL_LIMIT = 300

# (method, url, body, headers, timeout_s) -> (http_status, response_body)
HttpRequest = Callable[[str, str, "bytes | None", Mapping[str, str], float], "tuple[int, bytes]"]

_LOOPBACK_NETLOC = re.compile(r"^(?P<host>127\.0\.0\.1|localhost|\[::1\]):(?P<port>[0-9]{1,5})$")
_SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9-]{1,128}$")
_BUNDLE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{0,254}$")
_DEVICE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,127}$")

_SID = r"[A-Za-z0-9-]{1,128}"
_ALLOWED_ENDPOINTS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (method, re.compile(pattern))
    for method, pattern in (
        ("GET", r"^/status$"),
        ("POST", r"^/session$"),
        ("DELETE", rf"^/session/{_SID}$"),
        ("GET", r"^/screenshot$"),
        ("GET", rf"^/session/{_SID}/wda/screen$"),
        ("POST", rf"^/session/{_SID}/actions$"),
        ("POST", rf"^/session/{_SID}/wda/pressButton$"),
        ("POST", rf"^/session/{_SID}/wda/keys$"),
        ("POST", rf"^/session/{_SID}/wda/apps/launch$"),
        ("POST", rf"^/session/{_SID}/wda/apps/terminate$"),
    )
)

# iOS exposes no hardware BACK key; only HOME is mapped to a WDA hardware button.
_HOME_KEYCODES = frozenset({"HOME", "KEYCODE_HOME", "3"})
_BACK_KEYCODES = frozenset({"BACK", "KEYCODE_BACK", "4"})


class WdaRequestError(AdapterError):
    """Raised when an allowlisted WDA request fails, times out, or returns an error."""

    def __init__(
        self,
        message: str,
        *,
        method: str = "",
        path: str = "",
        status: int | None = None,
        wda_error: str | None = None,
    ) -> None:
        super().__init__(message)
        self.method = method
        self.path = path
        self.status = status
        self.wda_error = wda_error


def validate_wda_url(wda_url: object) -> str:
    """Return the normalized loopback origin or raise ``BlackBoxPolicyError``.

    Only ``http://127.0.0.1:<port>``, ``http://localhost:<port>`` and
    ``http://[::1]:<port>`` (optionally with a single trailing ``/``) are accepted.
    Credentials, other hosts/schemes, paths, queries, fragments and whitespace are
    rejected.
    """
    if not isinstance(wda_url, str) or not wda_url:
        raise BlackBoxPolicyError("wda_url must be a non-empty string")
    if any(ord(ch) <= 0x20 or ord(ch) >= 0x7F for ch in wda_url):
        raise BlackBoxPolicyError("wda_url must not contain whitespace, control or non-ASCII characters")
    try:
        parts = urlsplit(wda_url)
    except ValueError as exc:
        raise BlackBoxPolicyError(f"wda_url is malformed: {exc}") from exc
    if parts.scheme != "http":
        raise BlackBoxPolicyError("wda_url must use plain http:// to a loopback WDA endpoint")
    if "@" in parts.netloc:
        raise BlackBoxPolicyError("wda_url must not embed credentials")
    match = _LOOPBACK_NETLOC.fullmatch(parts.netloc.lower())
    if match is None:
        raise BlackBoxPolicyError(
            "wda_url host must be 127.0.0.1, localhost or [::1] with an explicit port"
        )
    if parts.path not in ("", "/") or parts.query or parts.fragment or "?" in wda_url or "#" in wda_url:
        raise BlackBoxPolicyError("wda_url must not contain a path, query or fragment")
    port = int(match.group("port"))
    if not 1 <= port <= 65535:
        raise BlackBoxPolicyError("wda_url port must be in 1..65535")
    return f"http://{match.group('host')}:{port}"


def validate_wda_text(value: object) -> str:
    """Validate text for ``/wda/keys``: non-empty, bounded, no NUL/control characters."""
    if not isinstance(value, str) or not value:
        raise AdapterError("WDA text input must be a non-empty string")
    if len(value) > MAX_WDA_INPUT_TEXT_LENGTH:
        raise AdapterError(
            f"WDA text input exceeds maximum length of {MAX_WDA_INPUT_TEXT_LENGTH} characters"
        )
    for ch in value:
        code = ord(ch)
        if code < 0x20 or 0x7F <= code <= 0x9F or 0xD800 <= code <= 0xDFFF:
            raise AdapterError(f"WDA text input must not contain control characters; rejected {ch!r}")
    return value


def _validate_bundle_id(bundle_id: object) -> str:
    if not isinstance(bundle_id, str) or not _BUNDLE_ID_PATTERN.fullmatch(bundle_id):
        raise AdapterError(f"Invalid iOS bundle identifier: {bundle_id!r}")
    return bundle_id


def is_allowed_wda_endpoint(method: str, path: str) -> bool:
    """True if ``method path`` is in the strict Black Box WDA allowlist."""
    return any(m == method and pattern.fullmatch(path) for m, pattern in _ALLOWED_ENDPOINTS)


class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
    """Never follow redirects: a 3xx surfaces as an HTTP error status instead."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


_LOOPBACK_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _RefuseRedirects())


def _read_bounded(stream: Any) -> bytes:
    data = stream.read(MAX_WDA_RESPONSE_BYTES + 1)
    if len(data) > MAX_WDA_RESPONSE_BYTES:
        raise AdapterError(f"WDA response exceeds {MAX_WDA_RESPONSE_BYTES} bytes")
    return data


def urllib_http_request(
    method: str,
    url: str,
    body: bytes | None,
    headers: Mapping[str, str],
    timeout_s: float,
) -> tuple[int, bytes]:
    """Default stdlib transport: no proxies, no redirects, bounded read and timeout."""
    request = urllib.request.Request(url, data=body, method=method, headers=dict(headers))
    try:
        with _LOOPBACK_OPENER.open(request, timeout=timeout_s) as response:
            return int(response.status), _read_bounded(response)
    except urllib.error.HTTPError as exc:
        try:
            return int(exc.code), _read_bounded(exc)
        finally:
            exc.close()


def _positive_int_dimension(label: str, value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise AdapterError(f"WDA screen {label} must be a finite number")
    rounded = int(round(value))
    if rounded <= 0:
        raise AdapterError(f"WDA screen {label} must be positive")
    return rounded


class IosWdaBlackBoxAdapter:
    """Default Black Box iOS adapter using strictly allowlisted WDA HTTP endpoints."""

    def __init__(
        self,
        *,
        wda_url: str = DEFAULT_WDA_URL,
        device_id: str | None = None,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        http_request: HttpRequest | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._base_url = validate_wda_url(wda_url)
        if device_id is not None and (
            not isinstance(device_id, str) or not _DEVICE_ID_PATTERN.fullmatch(device_id)
        ):
            raise AdapterError(f"Invalid iOS device id: {device_id!r}")
        if (
            isinstance(timeout_s, bool)
            or not isinstance(timeout_s, (int, float))
            or not math.isfinite(timeout_s)
            or not 0 < timeout_s <= MAX_TIMEOUT_S
        ):
            raise AdapterError(f"timeout_s must be a finite number in (0, {MAX_TIMEOUT_S}]")
        self._device_id = device_id
        self._timeout_s = float(timeout_s)
        self._http_request: HttpRequest = http_request or urllib_http_request
        self._clock = clock
        self._session_id: str | None = None
        self._logical_size: Resolution | None = None
        self._screenshot_resolution: Resolution | None = None
        self._capabilities = AdapterCapabilities(
            adapter_kind=ADAPTER_KIND,
            black_box_only=True,
            supports_screencap=True,
            supports_tap=True,
            supports_swipe=True,
            supports_keyevent=True,  # HOME only; iOS has no hardware BACK key
            supports_text=True,
        )

    # ------------------------------------------------------------------ identity
    @property
    def base_url(self) -> str:
        return self._base_url

    @property
    def adapter_id(self) -> str:
        if self._device_id is not None:
            return self._device_id
        return "ios_wda:" + self._base_url.removeprefix("http://")

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._capabilities

    @property
    def session_id(self) -> str | None:
        return self._session_id

    @property
    def screenshot_resolution(self) -> Resolution | None:
        """Pixel size of the most recent screenshot (None before the first capture)."""
        return self._screenshot_resolution

    @property
    def logical_screen_size(self) -> Resolution | None:
        """WDA logical size in points, aligned to the latest screenshot orientation."""
        if self._logical_size is None:
            return None
        if self._screenshot_resolution is None:
            return self._logical_size
        return align_logical_size(self._logical_size, self._screenshot_resolution)

    @property
    def scale_factor(self) -> float | None:
        """Physical px per logical pt (e.g. 3.0 on Retina 3x) when both sizes are known."""
        logical = self.logical_screen_size
        if logical is None or self._screenshot_resolution is None:
            return None
        return self._screenshot_resolution.width / logical.width

    # ------------------------------------------------------------------ transport
    def _request(self, method: str, path: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if not is_allowed_wda_endpoint(method, path):
            raise BlackBoxPolicyError(
                f"WDA endpoint '{method} {path}' is not in the Black Box allowlist"
            )
        body = None if payload is None else json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
        try:
            status, raw = self._http_request(method, self._base_url + path, body, headers, self._timeout_s)
        except AdapterError:
            raise
        except TimeoutError as exc:
            raise WdaRequestError(
                f"WDA {method} {path} timed out after {self._timeout_s}s", method=method, path=path
            ) from exc
        except (urllib.error.URLError, OSError, ValueError) as exc:
            raise WdaRequestError(
                f"WDA {method} {path} failed: {exc}", method=method, path=path
            ) from exc

        parsed: Any = {}
        if raw:
            try:
                parsed = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                if not 200 <= status < 300:
                    raise WdaRequestError(
                        f"WDA {method} {path} returned HTTP {status}", method=method, path=path, status=status
                    ) from exc
                raise WdaRequestError(
                    f"WDA {method} {path} returned invalid JSON", method=method, path=path, status=status
                ) from exc
        if not isinstance(parsed, dict):
            raise WdaRequestError(
                f"WDA {method} {path} returned a non-object JSON body", method=method, path=path, status=status
            )
        value = parsed.get("value")
        legacy_status = parsed.get("status")
        wda_error = value.get("error") if isinstance(value, dict) else None
        if (
            not 200 <= status < 300  # includes refused 3xx redirects
            or wda_error is not None
            or (type(legacy_status) is int and legacy_status != 0)
        ):
            message = value.get("message") if isinstance(value, dict) else None
            detail = ": ".join(str(part) for part in (wda_error, message) if part) or "no error detail"
            raise WdaRequestError(
                f"WDA {method} {path} failed (HTTP {status}): {detail[:_ERROR_DETAIL_LIMIT]}",
                method=method,
                path=path,
                status=status,
                wda_error=str(wda_error) if wda_error is not None else None,
            )
        return parsed

    # ------------------------------------------------------------------ session
    def _ensure_session(self) -> str:
        if self._session_id is not None:
            return self._session_id
        response = self._request(
            "POST", "/session", {"capabilities": {"alwaysMatch": {}, "firstMatch": [{}]}}
        )
        value = response.get("value")
        session_id = response.get("sessionId")
        if session_id is None and isinstance(value, dict):
            session_id = value.get("sessionId")
        if not isinstance(session_id, str) or not _SESSION_ID_PATTERN.fullmatch(session_id):
            raise AdapterError(f"WDA returned an invalid session id: {session_id!r}")
        self._session_id = session_id
        self._logical_size = None
        return session_id

    def close(self) -> None:
        """Delete the WDA session (idempotent). Local state is cleared even on failure."""
        session_id = self._session_id
        self._session_id = None
        self._logical_size = None
        if session_id is not None:
            self._request("DELETE", f"/session/{session_id}")

    def __enter__(self) -> IosWdaBlackBoxAdapter:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    # ------------------------------------------------------------------ status
    def _status_value(self) -> dict[str, Any]:
        value = self._request("GET", "/status").get("value")
        return value if isinstance(value, dict) else {}

    def health_status(self) -> dict[str, Any]:
        """Non-raising WDA reachability/readiness summary."""
        try:
            value = self._status_value()
        except (AdapterError, BlackBoxPolicyError) as exc:
            return {
                "adapter_kind": ADAPTER_KIND,
                "wda_url": self._base_url,
                "reachable": False,
                "ready": False,
                "error": str(exc)[:_ERROR_DETAIL_LIMIT],
            }
        raw_os = value.get("os")
        os_info: dict[str, Any] = raw_os if isinstance(raw_os, dict) else {}
        return {
            "adapter_kind": ADAPTER_KIND,
            "wda_url": self._base_url,
            "reachable": True,
            "ready": value.get("ready", True) is True,
            "message": value.get("message"),
            "os_name": os_info.get("name"),
            "os_version": os_info.get("version"),
            "session_id": self._session_id,
        }

    def list_devices(self) -> list[DeviceInfo]:
        """Return the single WDA-attached device (state reflects WDA readiness)."""
        value = self._status_value()
        model = value.get("device")
        return [
            DeviceInfo(
                serial=self.adapter_id,
                state="device" if value.get("ready", True) is True else "offline",
                model=model if isinstance(model, str) and model else None,
                transport="wda",
            )
        ]

    # ------------------------------------------------------------------ capture
    def capture_screenshot(self) -> Frame:
        from agent.screenshot_upload.image import ImageValidationError, inspect_image_bytes

        value = self._request("GET", "/screenshot").get("value")
        if not isinstance(value, str) or not value:
            raise AdapterError("WDA screenshot response did not contain base64 image data")
        try:
            image_bytes = base64.b64decode("".join(value.split()), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise AdapterError(f"WDA screenshot is not valid base64: {exc}") from exc
        if not image_bytes:
            raise AdapterError("WDA screenshot decoded to empty bytes")
        try:
            facts = inspect_image_bytes(image_bytes)
        except ImageValidationError as exc:
            raise AdapterError(f"WDA screenshot returned invalid image bytes: {exc}") from exc
        self._screenshot_resolution = Resolution(width=facts.width, height=facts.height)
        return Frame(
            image_bytes=image_bytes,
            width=facts.width,
            height=facts.height,
            media_type=facts.media_type,
            captured_at_monotonic=self._clock(),
            device_id=self.adapter_id,
            adapter_kind=ADAPTER_KIND,
        )

    def fetch_logical_screen_size(self) -> Resolution:
        """Query ``/wda/screen`` for the logical screen size in points (cached per session)."""
        if self._logical_size is not None:
            return self._logical_size
        session_id = self._ensure_session()
        value = self._request("GET", f"/session/{session_id}/wda/screen").get("value")
        screen = value.get("screenSize") if isinstance(value, dict) else None
        if not isinstance(screen, dict):
            raise AdapterError("WDA /wda/screen response is missing screenSize")
        try:
            size = Resolution(
                width=_positive_int_dimension("width", screen.get("width")),
                height=_positive_int_dimension("height", screen.get("height")),
            )
        except ScenarioConfigError as exc:
            raise AdapterError(f"WDA /wda/screen returned an invalid size: {exc}") from exc
        self._logical_size = size
        return size

    def _map_point(self, x: int, y: int) -> tuple[int, int]:
        if self._screenshot_resolution is None:
            # Pixel actions are authored in screenshot space; learn it before mapping.
            self.capture_screenshot()
        assert self._screenshot_resolution is not None
        logical = self.fetch_logical_screen_size()
        return map_screenshot_point_to_logical(x, y, self._screenshot_resolution, logical)

    # ------------------------------------------------------------------ actions
    def tap(self, x: int, y: int) -> None:
        self.perform_action(InputAction.tap(x, y))

    def swipe(self, x1: int, y1: int, x2: int, y2: int, *, duration_ms: int | None = 300) -> None:
        self.perform_action(InputAction.swipe(x1, y1, x2, y2, duration_ms=duration_ms))

    def keyevent(self, keycode: str | int) -> None:
        self.perform_action(InputAction.keyevent(keycode))

    def input_text(self, value: str) -> None:
        self.perform_action(InputAction.input_text(value))

    def press_home(self) -> None:
        self.keyevent("HOME")

    def launch_app(self, bundle_id: str) -> None:
        bid = _validate_bundle_id(bundle_id)
        session_id = self._ensure_session()
        self._request("POST", f"/session/{session_id}/wda/apps/launch", {"bundleId": bid})

    def terminate_app(self, bundle_id: str) -> None:
        bid = _validate_bundle_id(bundle_id)
        session_id = self._ensure_session()
        self._request("POST", f"/session/{session_id}/wda/apps/terminate", {"bundleId": bid})

    @staticmethod
    def _touch_actions(steps: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "actions": [
                {
                    "type": "pointer",
                    "id": "finger1",
                    "parameters": {"pointerType": "touch"},
                    "actions": steps,
                }
            ]
        }

    def perform_action(self, action: InputAction) -> None:
        if action.kind is ActionKind.NOOP:
            return
        if action.is_normalized:
            raise AdapterError(
                "Normalized InputAction must be resolved to pixels via "
                "resolve_for_resolution() before dispatch"
            )
        if action.kind is ActionKind.TAP:
            assert action.x is not None and action.y is not None
            lx, ly = self._map_point(action.x, action.y)
            session_id = self._ensure_session()
            self._request(
                "POST",
                f"/session/{session_id}/actions",
                self._touch_actions(
                    [
                        {"type": "pointerMove", "duration": 0, "x": lx, "y": ly},
                        {"type": "pointerDown", "button": 0},
                        {"type": "pause", "duration": TAP_HOLD_MS},
                        {"type": "pointerUp", "button": 0},
                    ]
                ),
            )
            return
        if action.kind is ActionKind.SWIPE:
            assert None not in (action.x, action.y, action.x2, action.y2)
            duration = DEFAULT_SWIPE_DURATION_MS if action.duration_ms is None else action.duration_ms
            if duration > MAX_SWIPE_DURATION_MS:
                raise AdapterError(f"Swipe duration_ms must be <= {MAX_SWIPE_DURATION_MS}")
            x1, y1 = self._map_point(action.x, action.y)  # type: ignore[arg-type]
            x2, y2 = self._map_point(action.x2, action.y2)  # type: ignore[arg-type]
            # A slow swipe rests before lifting, or the list keeps gliding and stops elsewhere every time.
            rest = [{"type": "pause", "duration": DRAG_REST_MS}] if duration >= DRAG_MIN_DURATION_MS else []
            session_id = self._ensure_session()
            self._request(
                "POST",
                f"/session/{session_id}/actions",
                self._touch_actions(
                    [
                        {"type": "pointerMove", "duration": 0, "x": x1, "y": y1},
                        {"type": "pointerDown", "button": 0},
                        {"type": "pointerMove", "duration": duration, "x": x2, "y": y2},
                        *rest,
                        {"type": "pointerUp", "button": 0},
                    ]
                ),
            )
            return
        if action.kind is ActionKind.KEYEVENT:
            keycode = action.keycode or ""
            if keycode in _BACK_KEYCODES:
                raise BlackBoxPolicyError(
                    "iOS has no hardware BACK key; use an on-screen back control (tap/swipe) instead"
                )
            if keycode not in _HOME_KEYCODES:
                raise AdapterError(
                    f"Unsupported iOS keyevent {keycode!r}; only HOME (HOME/KEYCODE_HOME/3) is supported"
                )
            session_id = self._ensure_session()
            self._request("POST", f"/session/{session_id}/wda/pressButton", {"name": "home"})
            return
        if action.kind is ActionKind.TEXT:
            text = validate_wda_text(action.text)
            session_id = self._ensure_session()
            self._request("POST", f"/session/{session_id}/wda/keys", {"value": list(text)})
            return
        raise BlackBoxPolicyError(f"Unsupported action kind: {action.kind!r}")


__all__ = [
    "ADAPTER_KIND",
    "DEFAULT_WDA_URL",
    "MAX_WDA_INPUT_TEXT_LENGTH",
    "HttpRequest",
    "IosWdaBlackBoxAdapter",
    "WdaRequestError",
    "is_allowed_wda_endpoint",
    "urllib_http_request",
    "validate_wda_text",
    "validate_wda_url",
]
