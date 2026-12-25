"""Android Black Box provider: optional ``adbutils`` fast path + adb subprocess fallback.

Security boundary:
- ``adbutils`` is imported lazily and only talks to the local adb server on
  ``127.0.0.1:5037``. It is used solely for read-only discovery and
  ``screencap -p``; every failure (missing module, refused socket, API
  mismatch, invalid PNG) falls back to :class:`AdbBlackBoxAdapter`.
- Input, app listing, launch/stop and install always go through
  ``AdbBlackBoxAdapter`` argv vectors (``shell=False``) after strict
  serial/package/component/APK validation mirroring ``device_manager``.
- No ``uiautomator``, accessibility tree, or host shell interpolation.
"""
from __future__ import annotations

from dataclasses import replace as dataclass_replace
import importlib
import logging
import os
import re
import socket
import stat
import subprocess
from pathlib import Path
from types import ModuleType
from typing import Any, Callable

from agent.screenshot_upload.image import ImageValidationError, inspect_image_bytes
from agent.visual_automation.adapters.adb import AdbBlackBoxAdapter, _validate_serial
from agent.visual_automation.core.errors import AdapterError, AdbCommandError, ScenarioConfigError
from agent.visual_automation.core.models import InputAction
from backend.app import runtime_paths
from backend.app.errors import DomainError

from .base import AppAction, DeviceCapabilities, MobileDeviceProvider, ProviderDeviceInfo, ProviderStatus

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[4]
APK_ALLOWED_DIRS = ("demo_game", "storage")
MAX_APK_BYTES = 512 * 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

ADB_SERVER_HOST = "127.0.0.1"
ADB_SERVER_PORT = 5037
_PROBE_TIMEOUT_S = 0.5

PACKAGE_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$")
COMPONENT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)*$|^\.[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*$")
_FOCUS_RE = re.compile(r"([a-zA-Z][a-zA-Z0-9_]*(?:\.[a-zA-Z][a-zA-Z0-9_]*)+)/[A-Za-z0-9_.$]+")

ModuleLoader = Callable[[], ModuleType]
AdbResolver = Callable[[], "Path | str | None"]
CommandRunner = Callable[..., subprocess.CompletedProcess[bytes]]


# --------------------------------------------------------------------------- validation


def _bad(message: str, field: str | None = None, status: int = 400, code: str = "INVALID_REQUEST") -> DomainError:
    return DomainError(status, code, message, field=field, reason=message if field else None)


def _adb_error(exc: Exception) -> DomainError:
    return DomainError(502, "ADB_COMMAND_FAILED", f"adb command failed: {exc}")


def validate_serial(serial: str) -> str:
    try:
        result = _validate_serial(serial)
    except AdapterError as exc:
        raise _bad(str(exc), "serial") from None
    if result is None:
        raise _bad("serial is required", "serial")
    return result


def validate_package(package_name: str) -> str:
    if not isinstance(package_name, str) or len(package_name) > 255 or not PACKAGE_RE.fullmatch(package_name):
        raise _bad("Invalid package name", "package_name")
    return package_name


def validate_component(component: str) -> str:
    if not isinstance(component, str) or len(component) > 255 or not COMPONENT_RE.fullmatch(component):
        raise _bad("Invalid component", "component")
    return component


def parse_foreground_package(text: str) -> str | None:
    """Extract the top app package from ``dumpsys window``/``dumpsys activity`` output."""
    for marker in ("mCurrentFocus", "mFocusedApp", "mResumedActivity", "topResumedActivity"):
        for line in text.splitlines():
            if marker in line and "null" not in line.split(marker, 1)[1][:4]:
                match = _FOCUS_RE.search(line)
                if match:
                    return match.group(1)
    return None


def _is_link_or_reparse(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        st = path.lstat()
    except OSError:
        return True
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def validate_apk_path(apk_path: str, *, repo_root: Path = REPO_ROOT) -> Path:
    if not isinstance(apk_path, str) or not apk_path.strip() or "\x00" in apk_path or len(apk_path) > 1024:
        raise _bad("Invalid apk_path", "apk_path")
    root = repo_root.resolve()
    raw = Path(apk_path)
    if raw.is_absolute():
        candidate = raw
    else:
        candidate = root / raw
        if not candidate.exists() and runtime_paths.is_managed_app_mode():
            managed_candidate = runtime_paths.default_app_data_dir() / raw
            if managed_candidate.exists():
                candidate = managed_candidate
    if candidate.suffix.lower() != ".apk":
        raise _bad("apk_path must end with .apk", "apk_path")
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        raise _bad("apk file not found", "apk_path", 404, "RESOURCE_NOT_FOUND") from None
    allowed = [(root / d).resolve() for d in APK_ALLOWED_DIRS]
    for extra in (runtime_paths.resolve_storage_root().parent, runtime_paths.default_app_data_dir() / "apps"):
        try:
            extra_resolved = extra.resolve()
        except OSError:
            continue
        if extra_resolved not in allowed:
            allowed.append(extra_resolved)
    if not any(resolved.is_relative_to(a) for a in allowed):
        raise _bad("apk_path must be inside demo_game/, storage/, or app data apps/", "apk_path")
    # Reject links at the file itself and at every component below the allowed root.
    probe = Path(os.path.abspath(candidate))
    if _is_link_or_reparse(probe) or resolved != probe.resolve():
        raise _bad("apk_path must not be a symlink", "apk_path")
    if not resolved.is_file():
        raise _bad("apk_path must be a regular file", "apk_path")
    if resolved.stat().st_size > MAX_APK_BYTES:
        raise _bad("apk file too large", "apk_path", 413, "PAYLOAD_TOO_LARGE")
    return resolved


# --------------------------------------------------------------------------- provider


def _default_adbutils_loader() -> ModuleType:
    return importlib.import_module("adbutils")


def _default_adb_resolver() -> Path | None:
    return runtime_paths.resolve_adb_path()


def _default_scrcpy_resolver() -> Path | None:
    return runtime_paths.resolve_scrcpy_server_path()


class AndroidAdbProvider(MobileDeviceProvider):
    platform = "android"

    def __init__(
        self,
        *,
        use_adbutils: bool = True,
        adbutils_loader: ModuleLoader | None = None,
        adb_resolver: AdbResolver | None = None,
        scrcpy_resolver: Callable[[], Path | None] | None = None,
        runner: CommandRunner | None = None,
        repo_root: Path = REPO_ROOT,
    ) -> None:
        self._use_adbutils = bool(use_adbutils)
        self._adbutils_loader = adbutils_loader or _default_adbutils_loader
        self._adb_resolver = adb_resolver or _default_adb_resolver
        self._scrcpy_resolver = scrcpy_resolver or _default_scrcpy_resolver
        self._runner = runner
        self._repo_root = repo_root
        self._capabilities = DeviceCapabilities()

    # ----- backend selection -------------------------------------------------

    def _try_adbutils_client(
        self,
        host: str = ADB_SERVER_HOST,
        port: int = ADB_SERVER_PORT,
        *,
        timeout_s: float = 5.0,
    ) -> Any | None:
        """Return a connected ``adbutils.AdbClient`` or ``None`` (caller falls back).

        Only the IPv4 loopback adb server is allowed; anything else is refused.
        """
        if host != ADB_SERVER_HOST:
            raise ValueError("adbutils fast path only permits the 127.0.0.1 adb server")
        if type(port) is not int or not 0 < port < 65536:
            raise ValueError("invalid adb server port")
        if not self._use_adbutils:
            return None
        try:
            module = self._adbutils_loader()
        except ImportError:
            return None
        try:
            with socket.create_connection((host, port), timeout=_PROBE_TIMEOUT_S):
                pass
            client = module.AdbClient(host=host, port=port, socket_timeout=timeout_s)
            client.server_version()
        except Exception as exc:  # noqa: BLE001 - any socket/protocol/API failure -> subprocess fallback
            logger.debug("adbutils fast path unavailable: %s", exc)
            return None
        return client

    def _resolve_adb(self) -> str | None:
        found = self._adb_resolver()
        return str(found) if found is not None else None

    def _require_adb(self) -> str:
        adb = self._resolve_adb()
        if adb is None:
            raise DomainError(503, "ADB_UNAVAILABLE", "adb executable not found (set QA_ADB_PATH)")
        return adb

    def _adapter(self, serial: str | None, *, timeout_s: float = 15.0) -> AdbBlackBoxAdapter:
        adb = self._require_adb()
        runner = self._runner or (lambda *a, **k: subprocess.run(*a, **k))
        return AdbBlackBoxAdapter(serial=serial, adb_executable=adb, command_timeout_s=timeout_s, runner=runner)

    @staticmethod
    def _shell(adapter: AdbBlackBoxAdapter, *args: str) -> bytes:
        try:
            return adapter._run_adb([*adapter._base_cmd(), *args])
        except (AdbCommandError, AdapterError) as exc:
            raise _adb_error(exc) from None

    def _current_capabilities(self) -> DeviceCapabilities:
        try:
            has_scrcpy = self._scrcpy_resolver() is not None
        except Exception:  # noqa: BLE001
            has_scrcpy = False
        if has_scrcpy == self._capabilities.supports_stream:
            return self._capabilities
        return dataclass_replace(self._capabilities, supports_stream=has_scrcpy)

    def _device_info(self, serial: str, state: str, model: str | None) -> ProviderDeviceInfo:
        return ProviderDeviceInfo(
            serial=serial,
            platform="android",
            state=state,
            model=model or None,
            capabilities=self._current_capabilities(),
        )

    # ----- discovery ---------------------------------------------------------

    def _list_via_adbutils(self, client: Any) -> list[ProviderDeviceInfo]:
        try:
            entries = client.list(extended=True)
        except TypeError:
            entries = client.list()
        devices: list[ProviderDeviceInfo] = []
        for entry in entries:
            serial = getattr(entry, "serial", None)
            state = getattr(entry, "state", None)
            try:
                valid_serial = _validate_serial(serial)
            except AdapterError:
                continue
            if valid_serial is None or not isinstance(state, str):
                continue
            tags = getattr(entry, "tags", None) or {}
            model = tags.get("model") if isinstance(tags, dict) else None
            devices.append(self._device_info(valid_serial, state, model if isinstance(model, str) else None))
        return devices

    def _list_via_subprocess(self) -> list[ProviderDeviceInfo]:
        try:
            infos = self._adapter(None).list_devices()
        except (AdbCommandError, AdapterError) as exc:
            raise _adb_error(exc) from None
        devices: list[ProviderDeviceInfo] = []
        for info in infos:
            try:
                _validate_serial(info.serial)
            except AdapterError:
                continue
            devices.append(self._device_info(info.serial, info.state, info.model))
        return devices

    def list_devices(self) -> list[ProviderDeviceInfo]:
        client = self._try_adbutils_client()
        if client is not None:
            try:
                return self._list_via_adbutils(client)
            except Exception as exc:  # noqa: BLE001 - fall back to subprocess
                logger.debug("adbutils device list failed, falling back: %s", exc)
        if self._resolve_adb() is None:
            return []
        return self._list_via_subprocess()

    def status(self) -> ProviderStatus:
        adb = self._resolve_adb()
        client = self._try_adbutils_client()
        if client is not None:
            try:
                count = len(self._list_via_adbutils(client))
                return ProviderStatus("android", True, "adbutils", adb, count)
            except Exception as exc:  # noqa: BLE001
                logger.debug("adbutils status listing failed, falling back: %s", exc)
        if adb is None:
            return ProviderStatus("android", False, "unavailable", None, 0, "adb executable not found (set QA_ADB_PATH)")
        try:
            count = len(self._list_via_subprocess())
        except DomainError as exc:
            return ProviderStatus("android", False, "adb_subprocess", adb, 0, exc.message)
        return ProviderStatus("android", True, "adb_subprocess", adb, count)

    # ----- capture -----------------------------------------------------------

    @staticmethod
    def _png_facts(data: Any) -> tuple[bytes, int, int] | None:
        if not isinstance(data, (bytes, bytearray)) or not bytes(data).startswith(PNG_SIGNATURE):
            return None
        raw = bytes(data)
        try:
            facts = inspect_image_bytes(raw, "image/png")
        except ImageValidationError:
            return None
        return raw, facts.width, facts.height

    def _capture_via_adbutils(self, client: Any, serial: str) -> tuple[bytes, int, int] | None:
        device = client.device(serial=serial)
        try:
            raw = device.shell(["screencap", "-p"], encoding=None, rstrip=False)
        except TypeError:
            raw = device.shell(["screencap", "-p"], encoding=None)
        return self._png_facts(raw)

    def capture_screenshot(self, serial: str) -> tuple[bytes, int, int]:
        validate_serial(serial)
        client = self._try_adbutils_client()
        if client is not None:
            try:
                result = self._capture_via_adbutils(client, serial)
            except Exception as exc:  # noqa: BLE001 - fall back to subprocess
                logger.debug("adbutils screencap failed, falling back: %s", exc)
                result = None
            if result is not None:
                return result
        try:
            frame = self._adapter(serial).capture_screenshot()
        except (AdbCommandError, AdapterError) as exc:
            raise _adb_error(exc) from None
        return frame.image_bytes, frame.width, frame.height

    # ----- input & app lifecycle (subprocess argv only) -----------------------

    def send_input(self, serial: str, action: InputAction) -> dict[str, Any]:
        validate_serial(serial)
        if not isinstance(action, InputAction):
            raise _bad("action must be an InputAction", "action")
        if action.is_normalized:
            # The adb argv path needs pixel ints; never emit "input tap None None".
            raise DomainError(400, "INVALID_INPUT", "Normalized coordinates must be resolved to pixels before dispatch")
        try:
            self._adapter(serial).perform_action(action)
        except (AdbCommandError, AdapterError) as exc:
            raise _adb_error(exc) from None
        except ScenarioConfigError as exc:
            raise _bad(str(exc)) from None
        return {"serial": serial, "ok": True, "action": action.to_dict()}

    def list_apps(self, serial: str) -> dict[str, Any]:
        validate_serial(serial)
        adapter = self._adapter(serial)
        raw = self._shell(adapter, "shell", "pm", "list", "packages", "-3").decode("utf-8", errors="replace")
        packages = sorted(
            {
                line.strip()[len("package:"):].strip()
                for line in raw.splitlines()
                if line.strip().startswith("package:")
            }
        )
        apps = [p for p in packages if PACKAGE_RE.fullmatch(p)]
        foreground: str | None = None
        for args in (("shell", "dumpsys", "window"), ("shell", "dumpsys", "activity", "activities")):
            try:
                out = adapter._run_adb([*adapter._base_cmd(), *args]).decode("utf-8", errors="replace")
            except (AdbCommandError, AdapterError):
                continue
            foreground = parse_foreground_package(out)
            if foreground:
                break
        return {"apps": apps, "foreground_app": foreground}

    def launch_app(
        self,
        serial: str,
        app_id: str,
        action: AppAction = "start",
        component: str | None = None,
    ) -> dict[str, Any]:
        validate_serial(serial)
        validate_package(app_id)
        if action not in ("start", "stop"):
            raise _bad("action must be 'start' or 'stop'", "action")
        if action == "start" and component:
            validate_component(component)
        adapter = self._adapter(serial)
        if action == "stop":
            self._shell(adapter, "shell", "am", "force-stop", app_id)
        elif component:
            self._shell(adapter, "shell", "am", "start", "-n", f"{app_id}/{component}")
        else:
            self._shell(adapter, "shell", "monkey", "-p", app_id, "-c", "android.intent.category.LAUNCHER", "1")
        return {"serial": serial, "app_id": app_id, "package_name": app_id, "action": action, "ok": True}

    def install_app(self, serial: str, artifact_path: str) -> dict[str, Any]:
        validate_serial(serial)
        path = validate_apk_path(artifact_path, repo_root=self._repo_root)
        adapter = self._adapter(serial, timeout_s=300.0)
        out = self._shell(adapter, "install", "-r", str(path)).decode("utf-8", errors="replace").strip()
        if "Success" not in out:
            raise DomainError(502, "ADB_INSTALL_FAILED", f"adb install failed: {out[:200] or 'no output'}")
        return {"serial": serial, "artifact_path": str(path), "apk_path": str(path), "ok": True}

    def create_adapter(self, serial: str, *, timeout_s: float = 15.0) -> AdbBlackBoxAdapter:
        validate_serial(serial)
        if not isinstance(timeout_s, (int, float)) or isinstance(timeout_s, bool) or not 0 < timeout_s <= 600:
            raise _bad("timeout_s must be in (0, 600]", "timeout_s")
        return self._adapter(serial, timeout_s=float(timeout_s))
