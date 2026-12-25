"""Live device & app control facade (Black Box only).

Public helpers keep their historical names/signatures; device operations are
delegated to the per-platform providers of
:func:`device_providers.get_default_registry`. The Android provider used here is
bound late to this module's ``resolve_adb_executable`` and ``REPO_ROOT`` so
existing callers (and tests) that patch those symbols keep working.

All adb invocations use ``subprocess.run(..., shell=False)`` with allowlisted
argument vectors; serials, package names and artifact paths are strictly
validated before any provider is touched.
"""
from __future__ import annotations

import io
import logging
import os
import re
import stat
import subprocess
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image

logger = logging.getLogger(__name__)

from agent.visual_automation.adapters.adb import AdbBlackBoxAdapter, _validate_serial
from agent.visual_automation.adapters.base import DeviceAdapter
from agent.visual_automation.core.errors import AdapterError, AdbCommandError
from agent.visual_automation.core.models import InputAction
from backend.app import runtime_paths
from backend.app.errors import DomainError
from backend.app.services.device_providers import (
    SUPPORTED_PLATFORMS,
    AndroidAdbProvider,
    DeviceProviderRegistry,
    IosWdaProvider,
    MobileDeviceProvider,
    get_default_ios_provider,
    get_default_registry,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
APK_ALLOWED_DIRS = ("demo_game", "storage")
MAX_APK_BYTES = 512 * 1024 * 1024

PACKAGE_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$")
COMPONENT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)*$|^\.[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)*$")
_FOCUS_RE = re.compile(r"([a-zA-Z][a-zA-Z0-9_]*(?:\.[a-zA-Z][a-zA-Z0-9_]*)+)/[A-Za-z0-9_.$]+")

NORMALIZED_INPUT_MESSAGE = "Normalized coordinates must be resolved to pixels before dispatch"

SCREEN_PREVIEW_TTL_S = 0.5
SCREEN_PREVIEW_WAIT_TIMEOUT_S = 20.0
SCREEN_PREVIEW_MAX_ENTRIES = 64
SCREEN_MIN_WIDTH = 64
SCREEN_MAX_WIDTH = 2160
SCREEN_MIN_QUALITY = 30
SCREEN_MAX_QUALITY = 95
SCREEN_FORMATS: dict[str, str] = {"png": "image/png", "jpeg": "image/jpeg", "webp": "image/webp"}


class _InflightCapture:
    __slots__ = ("event", "result", "error")

    def __init__(self) -> None:
        self.event = threading.Event()
        self.result: tuple[bytes, int, int] | None = None
        self.error: BaseException | None = None


class _ScreenPreviewCache:
    """Short-TTL + single-flight raw capture cache for Multi-Device Live Wall thumbnails.

    Concurrent thumbnail requests for the same serial share a single ADB/WDA capture so
    multiple tiles or browser tabs never multiply USB capture traffic.
    """

    def __init__(self, *, max_entries: int = SCREEN_PREVIEW_MAX_ENTRIES) -> None:
        self._lock = threading.Lock()
        self._cache: dict[tuple[str, str], tuple[float, bytes, int, int]] = {}
        self._inflight: dict[tuple[str, str], _InflightCapture] = {}
        self._max_entries = max(1, max_entries)

    def clear(self) -> None:
        with self._lock:
            self._cache.clear()

    def get_or_capture(
        self,
        key: tuple[str, str],
        fetch: Callable[[], tuple[bytes, int, int]],
        *,
        ttl_s: float = SCREEN_PREVIEW_TTL_S,
    ) -> tuple[bytes, int, int]:
        now = time.monotonic()
        wait_on: _InflightCapture | None = None
        leader: _InflightCapture | None = None
        with self._lock:
            cached = self._cache.get(key)
            if cached is not None and ttl_s > 0 and (now - cached[0]) < ttl_s:
                return cached[1], cached[2], cached[3]
            existing = self._inflight.get(key)
            if existing is not None:
                wait_on = existing
            else:
                leader = _InflightCapture()
                self._inflight[key] = leader

        if wait_on is not None:
            if not wait_on.event.wait(timeout=SCREEN_PREVIEW_WAIT_TIMEOUT_S):
                raise DomainError(504, "SCREEN_CAPTURE_TIMEOUT", "Timed out waiting for concurrent screen capture")
            if wait_on.error is not None:
                if isinstance(wait_on.error, DomainError):
                    raise DomainError(
                        wait_on.error.status_code,
                        wait_on.error.code,
                        wait_on.error.message,
                        field=wait_on.error.field,
                        reason=wait_on.error.reason,
                    ) from None
                raise wait_on.error
            if wait_on.result is None:
                raise DomainError(502, "SCREEN_CAPTURE_FAILED", "Concurrent screen capture aborted")
            return wait_on.result

        assert leader is not None
        try:
            png, width, height = fetch()
            captured_at = time.monotonic()
            with self._lock:
                if ttl_s > 0:
                    expired = [k for k, v in self._cache.items() if (captured_at - v[0]) >= ttl_s]
                    for k in expired:
                        self._cache.pop(k, None)
                    if len(self._cache) >= self._max_entries and key not in self._cache:
                        oldest_key = min(self._cache, key=lambda k: self._cache[k][0])
                        self._cache.pop(oldest_key, None)
                    self._cache[key] = (captured_at, png, width, height)
                leader.result = (png, width, height)
        except Exception as exc:
            with self._lock:
                leader.error = exc
            raise
        finally:
            with self._lock:
                self._inflight.pop(key, None)
            leader.event.set()
        return png, width, height


_SCREEN_PREVIEW_CACHE = _ScreenPreviewCache()


def clear_screen_preview_cache() -> None:
    """Clear the live-wall thumbnail capture cache (for tests or manual hard refresh)."""
    _SCREEN_PREVIEW_CACHE.clear()


def _bad(message: str, field: str | None = None, status: int = 400, code: str = "INVALID_REQUEST") -> DomainError:
    return DomainError(status, code, message, field=field, reason=message if field else None)


def resolve_adb_executable() -> str | None:
    """Locate adb via runtime_paths SSOT (QA_ADB_PATH, bundle, app_data, PATH, SDK/WinGet)."""
    found = runtime_paths.resolve_adb_path()
    return str(found) if found is not None else None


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


def validate_platform(platform: str | None) -> str | None:
    if platform is None:
        return None
    if not isinstance(platform, str) or platform not in SUPPORTED_PLATFORMS:
        message = f"Unsupported platform: {platform!r}"
        raise DomainError(400, "INVALID_REQUEST", message, field="platform", reason=message)
    return platform


def _require_adb() -> str:
    adb = resolve_adb_executable()
    if adb is None:
        raise DomainError(503, "ADB_UNAVAILABLE", "adb executable not found (set QA_ADB_PATH)")
    return adb


def _adapter(serial: str | None, *, timeout_s: float = 15.0) -> AdbBlackBoxAdapter:
    adb = _require_adb()
    return AdbBlackBoxAdapter(
        serial=serial,
        adb_executable=adb,
        command_timeout_s=timeout_s,
        runner=lambda *a, **k: subprocess.run(*a, **k),
    )


def _adb_error(exc: Exception) -> DomainError:
    return DomainError(502, "ADB_COMMAND_FAILED", f"adb command failed: {exc}")


def _shell(adapter: AdbBlackBoxAdapter, *shell_args: str) -> bytes:
    try:
        return adapter._run_adb([*adapter._base_cmd(), *shell_args])
    except (AdbCommandError, AdapterError) as exc:
        raise _adb_error(exc) from None


# --------------------------------------------------------------------------- provider routing


def _adbutils_allowed() -> bool:
    """Use the adbutils fast path only when a real adb binary was resolved.

    The adb server the fast path talks to is the one started by that binary;
    a missing/placeholder adb (e.g. patched in tests) keeps everything on the
    deterministic subprocess path.
    """
    adb = resolve_adb_executable()
    if not adb:
        return False
    path = Path(adb)
    return path.is_absolute() and path.is_file()


def _android_provider() -> AndroidAdbProvider:
    # Late-bound to module globals so patched resolve_adb_executable/REPO_ROOT apply.
    return AndroidAdbProvider(
        use_adbutils=_adbutils_allowed(),
        adb_resolver=lambda: resolve_adb_executable(),
        runner=lambda *a, **k: subprocess.run(*a, **k),
        repo_root=REPO_ROOT,
    )


def _registry() -> DeviceProviderRegistry:
    """Default registry view with the Android provider bound to this facade."""
    registry = DeviceProviderRegistry()
    for provider in get_default_registry().providers():
        if provider.platform == "android":
            continue
        registry.register(provider)
    registry.register(_android_provider())
    return registry


def _provider_for(serial: str, platform: str | None, registry: DeviceProviderRegistry | None = None) -> MobileDeviceProvider:
    reg = registry or _registry()
    if platform is not None:
        return reg.get(platform)
    providers = reg.providers()
    if len(providers) == 1:
        # Single platform: route directly without an extra device listing round trip.
        return providers[0]
    provider, _ = reg.resolve_for_serial(serial, None)
    return provider


def _screen_size_dict(size: Any) -> dict[str, int] | None:
    """``(w, h)`` -> ``{"width", "height"}`` (frontend ``DeviceScreenSize``); anything else -> ``None``."""
    if not isinstance(size, (tuple, list)) or len(size) != 2:
        return None
    width, height = size
    if not all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in (width, height)):
        return None
    return {"width": width, "height": height}


def _device_dict(info: Any, *, extended: bool) -> dict[str, Any]:
    item = {"serial": info.serial, "state": info.state, "model": info.model}
    if extended:
        item.update(
            {
                "platform": info.platform,
                "os_version": getattr(info, "os_version", None),
                "screen_size": _screen_size_dict(getattr(info, "screen_size", None)),
                "capabilities": info.capabilities.to_dict(),
                "scale_factor": info.scale_factor,
            }
        )
    return item


def _ios_provider() -> IosWdaProvider:
    """The registered iOS provider; the process-wide instance when go-ios was absent at startup.

    Status/restart must answer (with "go-ios unavailable") even on Android-only
    hosts, so this never routes through ``registry.get`` (which 400s there).
    """
    for provider in get_default_registry().providers():
        if provider.platform == "ios" and isinstance(provider, IosWdaProvider):
            return provider
    return get_default_ios_provider()


# --------------------------------------------------------------------------- public API


def list_devices(platform: str | None = None, *, include_providers: bool = False) -> dict[str, Any]:
    """List devices with the legacy keys (``adb_available``/``adb_path``/``devices``).

    The platform-aware shape (``providers`` + per-device ``platform``,
    ``capabilities``, ``scale_factor``) is returned when a ``platform`` is
    requested or ``include_providers`` is set; the plain call keeps the exact
    legacy response for existing clients.
    """
    validate_platform(platform)
    extended = platform is not None or bool(include_providers)
    adb = resolve_adb_executable()
    registry = _registry()
    result: dict[str, Any]
    if platform is not None and platform != "android":
        result = {"adb_available": adb is not None, "adb_path": adb, "devices": []}
        try:
            infos = registry.list_all_devices(platform)
        except DomainError as exc:
            result["error"] = exc.message
        else:
            result["devices"] = [_device_dict(d, extended=True) for d in infos]
    elif adb is None:
        result = {"adb_available": False, "adb_path": None, "devices": []}
    else:
        try:
            infos = registry.get("android").list_devices()
        except DomainError as exc:
            result = {"adb_available": False, "adb_path": adb, "devices": [], "error": exc.message}
        else:
            result = {
                "adb_available": True,
                "adb_path": adb,
                "devices": [_device_dict(d, extended=extended) for d in infos],
            }
    if platform is None and extended:
        # Merge non-Android providers whether or not adb is resolvable: a host
        # without Android platform-tools must still list its iOS devices.
        for provider in registry.providers():
            if provider.platform == "android":
                continue
            try:
                result["devices"].extend(_device_dict(d, extended=True) for d in provider.list_devices())
            except DomainError:
                continue  # reported through providers[] status
    if extended:
        statuses = registry.provider_statuses()
        if platform is not None:
            statuses = [s for s in statuses if s.platform == platform]
        result["providers"] = [s.to_dict() for s in statuses]
    return result


def capture_screen(serial: str, platform: str | None = None) -> tuple[bytes, int, int]:
    validate_serial(serial)
    validate_platform(platform)
    return _provider_for(serial, platform).capture_screenshot(serial)


def capture_screen_variant(
    serial: str,
    *,
    platform: str | None = None,
    max_width: int | None = None,
    image_format: str | None = None,
    quality: int = 75,
    ttl_s: float = SCREEN_PREVIEW_TTL_S,
) -> tuple[bytes, str, int, int, int, int]:
    """Capture screen; return raw PNG unchanged when no preview transform is requested.

    When ``max_width`` or a non-PNG ``image_format`` (``jpeg`` / ``webp``) is given, uses the
    per-serial single-flight + short-TTL preview cache and encodes a lightweight thumbnail
    suitable for the Multi-Device Live Wall grid.

    Returns ``(payload, media_type, orig_width, orig_height, encoded_width, encoded_height)``.
    """
    validate_serial(serial)
    validate_platform(platform)
    fmt = (image_format or "png").lower()
    if fmt not in SCREEN_FORMATS:
        raise _bad(f"Unsupported screen format: {image_format!r}", "format")
    if max_width is not None and (
        isinstance(max_width, bool) or not isinstance(max_width, int) or not SCREEN_MIN_WIDTH <= max_width <= SCREEN_MAX_WIDTH
    ):
        raise _bad(f"max_width must be between {SCREEN_MIN_WIDTH} and {SCREEN_MAX_WIDTH}", "max_width")
    if isinstance(quality, bool) or not isinstance(quality, int) or not SCREEN_MIN_QUALITY <= quality <= SCREEN_MAX_QUALITY:
        raise _bad(f"quality must be between {SCREEN_MIN_QUALITY} and {SCREEN_MAX_QUALITY}", "quality")

    if max_width is None and fmt == "png":
        png, width, height = capture_screen(serial, platform=platform)
        return png, "image/png", width, height, width, height

    png, orig_w, orig_h = _SCREEN_PREVIEW_CACHE.get_or_capture(
        (serial, platform or ""),
        lambda: capture_screen(serial, platform=platform),
        ttl_s=ttl_s,
    )
    try:
        with Image.open(io.BytesIO(png)) as img:
            work = img
            if max_width is not None and img.width > max_width:
                new_h = max(1, round(img.height * (max_width / img.width)))
                work = img.resize((max_width, new_h), Image.Resampling.LANCZOS)
            enc_w, enc_h = work.size
            buf = io.BytesIO()
            if fmt == "jpeg":
                if work.mode in ("RGBA", "LA", "P"):
                    rgb = Image.new("RGB", work.size, (15, 23, 42))
                    rgba = work.convert("RGBA")
                    rgb.paste(rgba, mask=rgba.split()[-1])
                    work = rgb
                elif work.mode != "RGB":
                    work = work.convert("RGB")
                work.save(buf, format="JPEG", quality=quality, optimize=True)
            elif fmt == "webp":
                work.save(buf, format="WEBP", quality=quality, method=4)
            else:
                work.save(buf, format="PNG", optimize=True)
            return buf.getvalue(), SCREEN_FORMATS[fmt], orig_w, orig_h, enc_w, enc_h
    except DomainError:
        raise
    except Exception as exc:  # noqa: BLE001 - corrupt screenshot bytes or codec error
        logger.exception("Failed to encode screen preview for %s (%s)", serial, fmt)
        raise DomainError(502, "SCREEN_ENCODE_FAILED", f"Failed to encode screen preview: {type(exc).__name__}") from exc


def parse_foreground_package(text: str) -> str | None:
    """Extract the top app package from ``dumpsys window``/``dumpsys activity`` output."""
    for marker in ("mCurrentFocus", "mFocusedApp", "mResumedActivity", "topResumedActivity"):
        for line in text.splitlines():
            if marker in line and "null" not in line.split(marker, 1)[1][:4]:
                match = _FOCUS_RE.search(line)
                if match:
                    return match.group(1)
    return None


def list_packages(serial: str, platform: str | None = None) -> dict[str, Any]:
    validate_serial(serial)
    validate_platform(platform)
    out = _provider_for(serial, platform).list_apps(serial)
    return {"packages": list(out.get("apps") or []), "foreground_package": out.get("foreground_app")}


def launch_app(
    serial: str,
    package_name: str,
    action: str = "start",
    component: str | None = None,
    platform: str | None = None,
) -> dict[str, Any]:
    validate_serial(serial)
    validate_package(package_name)
    validate_platform(platform)
    if action not in ("start", "stop"):
        raise _bad("action must be 'start' or 'stop'", "action")
    if action == "start" and component and (not COMPONENT_RE.fullmatch(component) or len(component) > 255):
        raise _bad("Invalid component", "component")
    _provider_for(serial, platform).launch_app(serial, package_name, action, component)  # type: ignore[arg-type]
    return {"serial": serial, "package_name": package_name, "action": action, "ok": True}


def _is_link_or_reparse(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        st = path.lstat()
    except OSError:
        return True
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def validate_apk_path(apk_path: str) -> Path:
    if not isinstance(apk_path, str) or not apk_path.strip() or "\x00" in apk_path or len(apk_path) > 1024:
        raise _bad("Invalid apk_path", "apk_path")
    root = REPO_ROOT.resolve()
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


def install_app(serial: str, artifact_path: str, platform: str | None = None) -> dict[str, Any]:
    """Install a local app artifact through the owning platform provider."""
    validate_serial(serial)
    validate_platform(platform)
    provider = _provider_for(serial, platform)
    if provider.platform == "android":
        # Validate before any adb call (same allowlist as the legacy install-apk route).
        path = validate_apk_path(artifact_path)
        out = provider.install_app(serial, str(path))
        resolved = str(out.get("artifact_path") or path)
        return {"serial": serial, "platform": "android", "artifact_path": resolved, "ok": True}
    out = provider.install_app(serial, artifact_path)
    return {"serial": serial, "platform": provider.platform, "artifact_path": out.get("artifact_path"), "ok": True}


def install_apk(serial: str, apk_path: str) -> dict[str, Any]:
    validate_serial(serial)
    path = validate_apk_path(apk_path)
    out = _provider_for(serial, "android").install_app(serial, str(path))
    return {"serial": serial, "apk_path": str(out.get("apk_path") or path), "ok": True}


def send_input(serial: str, action: InputAction, platform: str | None = None) -> dict[str, Any]:
    validate_serial(serial)
    validate_platform(platform)
    if not isinstance(action, InputAction):
        raise _bad("action must be an InputAction", "action")
    if action.is_normalized:
        raise DomainError(400, "INVALID_INPUT", NORMALIZED_INPUT_MESSAGE)
    out = _provider_for(serial, platform).send_input(serial, action)
    return {"serial": serial, "ok": bool(out.get("ok", True)), "action": action.to_dict()}


def get_ios_status(serial: str) -> dict[str, Any]:
    """3-step iOS readiness (USB/trust -> tunnel -> WDA); raises 400 only for an invalid UDID."""
    return _ios_provider().get_ios_status(serial)


def restart_ios_wda(serial: str, bundle_id: str | None = None) -> dict[str, Any]:
    """Restart ``ios runwda`` + loopback forward; invalid input is 400, runtime failure is ``ok=False``."""
    return _ios_provider().restart_wda(serial, bundle_id)


def get_ios_diagnostics() -> dict[str, Any]:
    """Host-level iOS toolchain summary for ``/system/diagnostics`` (never raises)."""
    return _ios_provider().get_ios_diagnostics()


def create_adapter(serial: str, platform: str | None = None, timeout_s: float = 15.0) -> DeviceAdapter:
    """Return a Black Box ``DeviceAdapter`` for ``serial`` from the owning provider."""
    validate_serial(serial)
    validate_platform(platform)
    return _provider_for(serial, platform).create_adapter(serial, timeout_s=timeout_s)
