"""iOS Black Box provider: go-ios (device/tunnel/apps/runwda) + loopback WebDriverAgent.

Security boundary:
- Device discovery, app list/launch/stop, IPA install and WDA process control go
  through :class:`GoIosClient` (argv vectors, ``shell=False``, validated inputs).
- Capture and input go through :class:`IosWdaBlackBoxAdapter`, which only talks
  to a loopback WDA origin (``http://127.0.0.1:<port>``) and only to an
  allowlisted set of endpoints (no ``/source`` / element / accessibility trees).
- No privileged action is performed. When an elevated go-ios tunnel is needed the
  status payload only carries a copyable ``admin_command``.
- ``list_devices``/``status``/``get_ios_status``/``get_ios_diagnostics`` never
  crash Android-only setups: a missing go-ios simply reports "unavailable".
"""
from __future__ import annotations

import logging
import os
import re
import threading
from typing import Any, Callable

from agent.visual_automation.adapters.ios_wda import IosWdaBlackBoxAdapter
from agent.visual_automation.core.errors import AdapterError, BlackBoxPolicyError, ScenarioConfigError
from agent.visual_automation.core.models import ActionKind, InputAction
from backend.app.errors import DomainError

from .base import AppAction, DeviceCapabilities, MobileDeviceProvider, ProviderDeviceInfo, ProviderStatus
from .ios_go_ios import (
    _IOS_TUNNEL_MIN_MAJOR,
    DEFAULT_WDA_PORT,
    LOOPBACK_HOST,
    GoIosClient,
    GoIosDevice,
    _major_version,
    validate_bundle_id,
    validate_port,
    validate_udid,
)

logger = logging.getLogger(__name__)

BACKEND_NAME = "go_ios_wda"
DEFAULT_WDA_BUNDLE_ID = "com.facebook.WebDriverAgentRunner.xctrunner"
WDA_BUNDLE_ENV_VAR = "QA_IOS_WDA_BUNDLE_ID"
_WDA_RUNNER_BUNDLE_RE = re.compile(
    r"(?:^|\.)webdriveragentrunner\.xctrunner(?:\.[^.]+)?$", re.IGNORECASE
)
MAX_ADAPTER_TIMEOUT_S = 300.0
WDA_STATUS_PROBE_TIMEOUT_S = 2.0
WDA_PORT_SCAN = 100  # 127.0.0.1:8100..8199 for multiple devices
DEFAULT_WDA_MJPEG_PORT = 9100
WDA_MJPEG_PORT_SCAN = 100  # 127.0.0.1:9100..9199 for per-device MJPEG streams
_ERROR_LIMIT = 300
_BACK_KEYCODES = frozenset({"BACK", "KEYCODE_BACK", "4"})
GO_IOS_MISSING = "go-ios executable not found (set QA_GO_IOS_PATH or run scripts/prepare-go-ios.ps1)"

AdapterFactory = Callable[[str, str, float], IosWdaBlackBoxAdapter]


def _default_adapter_factory(wda_url: str, device_id: str, timeout_s: float) -> IosWdaBlackBoxAdapter:
    return IosWdaBlackBoxAdapter(wda_url=wda_url, device_id=device_id, timeout_s=timeout_s)


def _bad(message: str, field: str | None = None, status: int = 400, code: str = "INVALID_REQUEST") -> DomainError:
    return DomainError(status, code, message, field=field, reason=message if field else None)


def _wda_error(exc: Exception) -> DomainError:
    return DomainError(502, "WDA_REQUEST_FAILED", f"WebDriverAgent request failed: {exc}"[:_ERROR_LIMIT])


def _clip(text: Any) -> str:
    return str(text)[:_ERROR_LIMIT]


def _wda_url(port: int) -> str:
    return f"http://{LOOPBACK_HOST}:{port}"


class IosWdaProvider(MobileDeviceProvider):
    platform = "ios"

    def __init__(
        self,
        *,
        client: GoIosClient | None = None,
        wda_bundle_id: str = DEFAULT_WDA_BUNDLE_ID,
        default_wda_port: int = DEFAULT_WDA_PORT,
        adapter_factory: AdapterFactory | None = None,
    ) -> None:
        self._client = client or GoIosClient()
        self._wda_bundle_id = validate_bundle_id(wda_bundle_id)
        self._default_wda_port = validate_port(default_wda_port, "default_wda_port")
        self._adapter_factory = adapter_factory or _default_adapter_factory
        self._capabilities = DeviceCapabilities(
            black_box_only=True,
            supports_back_key=False,
            supports_install=True,
            supports_stream=True,
        )
        self._restart_lock = threading.Lock()
        self._mjpeg_refs: dict[str, int] = {}

    @property
    def client(self) -> GoIosClient:
        return self._client

    # ----- availability & discovery -------------------------------------------

    def go_ios_path(self) -> str | None:
        return self._client.resolve_path()

    def is_available(self) -> bool:
        return self.go_ios_path() is not None

    def _device_info(self, device: GoIosDevice) -> ProviderDeviceInfo:
        return ProviderDeviceInfo(
            serial=device.udid,
            platform="ios",
            state="device",
            model=device.product_type or device.name,
            os_version=device.product_version,
            capabilities=self._capabilities,
        )

    def _go_ios_devices(self) -> list[GoIosDevice]:
        """Raw go-ios device list; ``[]`` when go-ios is missing or cannot start."""
        if not self.is_available():
            return []
        try:
            return self._client.list_devices()
        except DomainError as exc:
            if exc.code == "GO_IOS_UNAVAILABLE":
                return []
            raise

    def list_devices(self) -> list[ProviderDeviceInfo]:
        return [self._device_info(d) for d in self._go_ios_devices()]

    def status(self) -> ProviderStatus:
        path = self.go_ios_path()
        if path is None:
            return ProviderStatus("ios", False, BACKEND_NAME, None, 0, GO_IOS_MISSING)
        try:
            count = len(self.list_devices())
        except DomainError as exc:
            return ProviderStatus("ios", False, BACKEND_NAME, path, 0, _clip(exc.message))
        except Exception as exc:  # noqa: BLE001 - status must never raise
            return ProviderStatus("ios", False, BACKEND_NAME, path, 0, _clip(exc))
        return ProviderStatus("ios", True, BACKEND_NAME, path, count)

    # ----- WDA endpoint selection ----------------------------------------------

    def wda_port_for(self, serial: str) -> int:
        """Host loopback port of the live WDA forward for ``serial`` (default port otherwise)."""
        validate_udid(serial)
        handle = self._client.get_wda(serial)
        if handle is not None:
            return handle.host_port
        for forward in self._client.list_forwards():
            if forward.udid == serial and forward.device_port == DEFAULT_WDA_PORT:
                return forward.host_port
        return self._default_wda_port

    def _allocate_wda_port(self, serial: str) -> int:
        """Current port for ``serial`` if any, else the first port not forwarded for another device."""
        handle = self._client.get_wda(serial)
        if handle is not None:
            return handle.host_port
        busy = {f.host_port for f in self._client.list_forwards() if f.udid != serial}
        for offset in range(WDA_PORT_SCAN):
            port = self._default_wda_port + offset
            if port < 65536 and port not in busy:
                return port
        raise DomainError(409, "GO_IOS_FORWARD_CONFLICT", "no free loopback port for WebDriverAgent")

    def mjpeg_port_for(self, serial: str) -> int:
        """Allocate or reuse the loopback host port for WDA's device-side MJPEG server (port 9100)."""
        validate_udid(serial)
        existing = [
            f for f in self._client.list_forwards()
            if f.udid == serial and f.device_port == DEFAULT_WDA_MJPEG_PORT
        ]
        if existing:
            return existing[0].host_port
        busy = {f.host_port for f in self._client.list_forwards()}
        for offset in range(WDA_MJPEG_PORT_SCAN):
            port = DEFAULT_WDA_MJPEG_PORT + offset
            if port < 65536 and port not in busy:
                return port
        raise DomainError(409, "GO_IOS_FORWARD_CONFLICT", "no free loopback port for WDA MJPEG stream")

    def ensure_mjpeg_forward(self, serial: str) -> int:
        """Acquire a refcounted ``127.0.0.1:<host_port> -> device:9100`` forward and return ``host_port``."""
        validate_udid(serial)
        with self._restart_lock:
            port = self.mjpeg_port_for(serial)
            handle = self._client.forward_port(serial, port, DEFAULT_WDA_MJPEG_PORT)
            self._mjpeg_refs[serial] = self._mjpeg_refs.get(serial, 0) + 1
            return handle.host_port

    def stop_mjpeg_forward(self, serial: str) -> None:
        """Release one refcount on ``serial``'s WDA MJPEG forward; stops go-ios forward when refcount hits 0."""
        validate_udid(serial)
        with self._restart_lock:
            remaining = self._mjpeg_refs.get(serial, 0) - 1
            if remaining > 0:
                self._mjpeg_refs[serial] = remaining
                return
            self._mjpeg_refs.pop(serial, None)
            for fwd in self._client.list_forwards():
                if fwd.udid == serial and fwd.device_port == DEFAULT_WDA_MJPEG_PORT:
                    self._client.stop_forward(serial, fwd.host_port)

    def create_adapter(self, serial: str, *, timeout_s: float = 15.0) -> IosWdaBlackBoxAdapter:
        validate_udid(serial)
        if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or not 0 < timeout_s <= MAX_ADAPTER_TIMEOUT_S:
            raise _bad(f"timeout_s must be in (0, {MAX_ADAPTER_TIMEOUT_S:g}]", "timeout_s")
        try:
            return self._adapter_factory(_wda_url(self.wda_port_for(serial)), serial, float(timeout_s))
        except (AdapterError, BlackBoxPolicyError) as exc:
            raise _bad(f"Invalid WDA adapter configuration: {exc}") from None

    # ----- capture & input ------------------------------------------------------

    @staticmethod
    def _close_quietly(adapter: Any) -> None:
        try:
            adapter.close()
        except Exception as exc:  # noqa: BLE001 - session cleanup must not mask the result
            logger.debug("WDA session close failed: %s", exc)

    def capture_screenshot(self, serial: str) -> tuple[bytes, int, int]:
        adapter = self.create_adapter(serial)
        try:
            frame = adapter.capture_screenshot()
        except (AdapterError, BlackBoxPolicyError) as exc:
            raise _wda_error(exc) from None
        return frame.image_bytes, frame.width, frame.height

    def send_input(self, serial: str, action: InputAction) -> dict[str, Any]:
        validate_udid(serial)
        if not isinstance(action, InputAction):
            raise _bad("action must be an InputAction", "action")
        if action.is_normalized:
            raise DomainError(400, "INVALID_INPUT", "Normalized coordinates must be resolved to pixels before dispatch")
        if action.kind is ActionKind.KEYEVENT and (action.keycode or "").upper() in _BACK_KEYCODES:
            raise DomainError(
                400, "INVALID_INPUT", "iOS has no hardware BACK key; use an on-screen back control (tap/swipe) instead"
            )
        adapter = self.create_adapter(serial)
        try:
            adapter.perform_action(action)
        except BlackBoxPolicyError as exc:
            raise DomainError(400, "INVALID_INPUT", _clip(exc)) from None
        except ScenarioConfigError as exc:
            raise _bad(_clip(exc)) from None
        except AdapterError as exc:
            raise _wda_error(exc) from None
        finally:
            self._close_quietly(adapter)
        return {"serial": serial, "ok": True, "action": action.to_dict()}

    # ----- apps -----------------------------------------------------------------

    def list_apps(self, serial: str) -> dict[str, Any]:
        validate_udid(serial)
        apps = self._client.list_apps(serial)
        return {"apps": [a["bundle_id"] for a in apps if a.get("bundle_id")], "foreground_app": None}

    def list_packages(self, serial: str) -> dict[str, Any]:
        """Alias of :meth:`list_apps` (Android facade naming)."""
        return self.list_apps(serial)

    def launch_app(
        self,
        serial: str,
        app_id: str,
        action: AppAction = "start",
        component: str | None = None,
    ) -> dict[str, Any]:
        validate_udid(serial)
        validate_bundle_id(app_id)
        if action not in ("start", "stop"):
            raise _bad("action must be 'start' or 'stop'", "action")
        if component:
            raise _bad("component is Android only", "component")
        if action == "stop":
            out = self._client.kill_app(serial, app_id)
        else:
            out = self._client.launch_app(serial, app_id)
        return {
            "serial": serial,
            "app_id": app_id,
            "bundle_id": app_id,
            "action": action,
            "pid": out.get("pid"),
            "ok": True,
        }

    def install_app(self, serial: str, artifact_path: str) -> dict[str, Any]:
        validate_udid(serial)
        out = self._client.install_ipa(serial, artifact_path)
        return {"serial": serial, "artifact_path": out["artifact_path"], "ipa_path": out["ipa_path"], "ok": True}

    # ----- iOS setup status / WDA control (UI-UX-05) ------------------------------

    def get_ios_status(self, serial: str) -> dict[str, Any]:
        """3-step readiness (USB/trust -> tunnel -> WDA). Raises only for an invalid serial."""
        validate_udid(serial)
        go_ios_path = self.go_ios_path()
        error: str | None = None
        device: GoIosDevice | None = None

        if go_ios_path is None:
            error = GO_IOS_MISSING
        else:
            try:
                device = next((d for d in self._go_ios_devices() if d.udid == serial), None)
            except Exception as exc:  # noqa: BLE001 - status polling must not raise
                error = _clip(getattr(exc, "message", exc))
        usb_connected = device is not None
        # go-ios only returns ProductVersion after lockdown pairing ("Trust This Computer").
        trusted = usb_connected and bool(device and device.product_version)
        os_version = device.product_version if device else None
        model = (device.product_type or device.name) if device else None

        major = _major_version(os_version)
        tunnel_required = major is None or major >= _IOS_TUNNEL_MIN_MAJOR
        try:
            tunnel = self._client.probe_tunnel_status(ios_version=os_version)
            tunnel_running = tunnel.tunnel_running
            wintun_available, wintun_path = tunnel.wintun_available, tunnel.wintun_path
            requires_admin, admin_command = tunnel.requires_admin_tunnel, tunnel.admin_command
            tunnel_error = tunnel.error
        except Exception as exc:  # noqa: BLE001
            tunnel_running, wintun_available, wintun_path = False, False, None
            requires_admin, admin_command, tunnel_error = False, None, _clip(exc)

        try:
            port = self.wda_port_for(serial)
        except DomainError:
            port = self._default_wda_port
        wda_url = _wda_url(port)
        tunnel_ok = tunnel_running or not tunnel_required

        if error is None and not usb_connected:
            error = "iOS device is not connected over USB (check the cable and Apple Mobile Device support)"
        elif error is None and not trusted:
            error = "Unlock the device and tap 'Trust This Computer', then retry"
        elif error is None and not tunnel_ok:
            error = tunnel_error or "go-ios tunnel agent is not running"

        wda_reachable = False
        if usb_connected and trusted and tunnel_ok:
            try:
                adapter = self._adapter_factory(wda_url, serial, WDA_STATUS_PROBE_TIMEOUT_S)
                health = adapter.health_status()
                wda_reachable = bool(health.get("reachable")) and bool(health.get("ready"))
                if not wda_reachable and error is None:
                    detail = health.get("error") or "WDA reported not ready"
                    error = _clip(f"WebDriverAgent is not reachable at {wda_url}: {detail}")
            except Exception as exc:  # noqa: BLE001
                error = error or _clip(f"WebDriverAgent probe failed: {exc}")

        ready = usb_connected and trusted and tunnel_ok and wda_reachable
        return {
            "serial": serial,
            "platform": "ios",
            "usb_connected": usb_connected,
            "trusted": trusted,
            "model": model,
            "os_version": os_version,
            "go_ios_available": go_ios_path is not None,
            "go_ios_path": go_ios_path,
            "wintun_available": wintun_available,
            "wintun_path": wintun_path,
            "tunnel_required": tunnel_required,
            "tunnel_running": tunnel_running,
            "requires_admin_tunnel": requires_admin,
            "admin_command": admin_command,
            "wda_reachable": wda_reachable,
            "wda_url": wda_url,
            "wda_port": port,
            "ready": ready,
            "error": None if ready else error,
        }

    def discover_wda_bundle_id(self, serial: str) -> str | None:
        """Auto-discover an installed WebDriverAgent runner bundle on ``serial``.

        Supports both stock ``com.facebook.WebDriverAgentRunner.xctrunner`` and
        re-signed personal/team bundles (e.g. Sideloadly ``...xctrunner.<TEAM>``
        or custom Xcode org prefixes like ``com.myteam.WebDriverAgentRunner.xctrunner``).
        """
        validate_udid(serial)
        try:
            apps = self._client.list_apps(serial)
        except Exception as exc:  # noqa: BLE001 - discovery is best-effort
            logger.debug("WDA bundle discovery skipped for %s: %s", serial, exc)
            return None

        bundle_ids: list[str] = []
        for entry in apps:
            if not isinstance(entry, dict):
                continue
            raw = entry.get("bundle_id") or entry.get("CFBundleIdentifier")
            if not isinstance(raw, str) or not raw.strip():
                continue
            try:
                bundle_ids.append(validate_bundle_id(raw.strip()))
            except DomainError:
                continue

        if self._wda_bundle_id in bundle_ids:
            return self._wda_bundle_id
        prefix = f"{DEFAULT_WDA_BUNDLE_ID}."
        for bid in bundle_ids:
            if bid.startswith(prefix):
                return bid
        for bid in bundle_ids:
            if _WDA_RUNNER_BUNDLE_RE.search(bid):
                return bid
        return None

    def _resolve_wda_bundle_id(self, serial: str, bundle_id: str | None) -> str:
        if bundle_id:
            return validate_bundle_id(bundle_id)
        env_bundle = os.environ.get(WDA_BUNDLE_ENV_VAR, "").strip()
        if env_bundle:
            try:
                return validate_bundle_id(env_bundle)
            except DomainError:
                logger.warning(
                    "Ignoring invalid %s=%r; falling back to auto-discovery",
                    WDA_BUNDLE_ENV_VAR,
                    env_bundle[:120],
                )
        discovered = self.discover_wda_bundle_id(serial)
        if discovered:
            logger.info("Auto-discovered WDA bundle %s on %s", discovered, serial)
            return discovered
        return self._wda_bundle_id

    def restart_wda(self, serial: str, bundle_id: str | None = None) -> dict[str, Any]:
        """Stop then start ``ios runwda`` + loopback forward. Invalid input raises 400; runtime failure is ``ok=False``."""
        validate_udid(serial)
        bundle = self._resolve_wda_bundle_id(serial, bundle_id)
        with self._restart_lock:
            try:
                port = self._allocate_wda_port(serial)
            except DomainError as exc:
                return self._restart_result(serial, False, self._default_wda_port, bundle, None, exc.message)
            try:
                self._client.stop_wda(serial)
                handle = self._client.start_wda(serial, bundle, port, device_port=DEFAULT_WDA_PORT)
            except DomainError as exc:
                return self._restart_result(serial, False, port, bundle, None, exc.message)
            except Exception as exc:  # noqa: BLE001 - surface as a failed restart, not a 500
                logger.warning("WDA restart failed for %s: %s", serial, exc)
                return self._restart_result(serial, False, port, bundle, None, f"{type(exc).__name__}: {exc}")
        return self._restart_result(serial, True, handle.host_port, bundle, handle.pid, None)

    @staticmethod
    def _restart_result(
        serial: str, ok: bool, port: int, bundle_id: str, pid: int | None, error: str | None
    ) -> dict[str, Any]:
        return {
            "serial": serial,
            "ok": ok,
            "wda_url": _wda_url(port),
            "wda_port": port,
            "bundle_id": bundle_id,
            "pid": pid,
            "error": _clip(error) if error else None,
        }

    def get_ios_diagnostics(self) -> dict[str, Any]:
        """Host-level iOS readiness for ``/system/diagnostics`` (never raises)."""
        go_ios_path: str | None = None
        errors: list[str] = []
        result: dict[str, Any] = {
            "go_ios_available": False,
            "go_ios_path": None,
            "wintun_available": False,
            "wintun_path": None,
            "tunnel_running": False,
            "requires_admin_tunnel": False,
            "admin_command": None,
            "device_count": 0,
            "error": None,
        }
        try:
            go_ios_path = self.go_ios_path()
            result.update(go_ios_available=go_ios_path is not None, go_ios_path=go_ios_path)
            tunnel = self._client.probe_tunnel_status()
            result.update(
                wintun_available=tunnel.wintun_available,
                wintun_path=tunnel.wintun_path,
                tunnel_running=tunnel.tunnel_running,
                requires_admin_tunnel=tunnel.requires_admin_tunnel,
                admin_command=tunnel.admin_command,
            )
            if tunnel.error:
                errors.append(tunnel.error)
        except Exception as exc:  # noqa: BLE001
            errors.append(_clip(getattr(exc, "message", exc)))
        if go_ios_path is not None:
            try:
                result["device_count"] = len(self._go_ios_devices())
            except Exception as exc:  # noqa: BLE001
                errors.append(_clip(getattr(exc, "message", exc)))
        if errors:
            result["error"] = _clip("; ".join(dict.fromkeys(errors)))
        return result
