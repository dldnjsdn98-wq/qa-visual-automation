"""Platform-neutral mobile device provider contract (Black Box only).

A provider owns device discovery, capture, allowlisted input, and app lifecycle
for one platform (``android`` today, ``ios`` later). Shared analysis/execution
code consumes providers through this interface and the ``DeviceAdapter``
protocol returned by :meth:`MobileDeviceProvider.create_adapter`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from agent.visual_automation.adapters.base import DeviceAdapter
from agent.visual_automation.core.models import InputAction

PlatformKind = Literal["android", "ios"]
SUPPORTED_PLATFORMS: tuple[PlatformKind, ...] = ("android", "ios")
AppAction = Literal["start", "stop"]


@dataclass(frozen=True)
class DeviceCapabilities:
    """Black Box capability declaration for one device/provider."""

    black_box_only: bool = True
    supports_screencap: bool = True
    supports_tap: bool = True
    supports_swipe: bool = True
    supports_keyevent: bool = True
    supports_back_key: bool = True
    supports_text: bool = True
    supports_install: bool = True
    supports_stream: bool = False

    def to_dict(self) -> dict[str, bool]:
        return asdict(self)


@dataclass(frozen=True)
class ProviderDeviceInfo:
    serial: str
    platform: PlatformKind
    state: str
    model: str | None = None
    os_version: str | None = None
    screen_size: tuple[int, int] | None = None
    scale_factor: float = 1.0
    capabilities: DeviceCapabilities = field(default_factory=DeviceCapabilities)

    def to_dict(self) -> dict[str, Any]:
        return {
            "serial": self.serial,
            "platform": self.platform,
            "state": self.state,
            "model": self.model,
            "os_version": self.os_version,
            "screen_size": list(self.screen_size) if self.screen_size is not None else None,
            "scale_factor": self.scale_factor,
            "capabilities": self.capabilities.to_dict(),
        }


@dataclass(frozen=True)
class ProviderStatus:
    platform: PlatformKind
    available: bool
    backend: str
    binary_path: str | None = None
    device_count: int = 0
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class MobileDeviceProvider(ABC):
    """Abstract Black Box device provider for one mobile platform.

    Implementations MUST NOT use UI hierarchy dumps, accessibility trees, or
    host shell interpolation; only screencap, allowlisted input, app list,
    launch/stop, and install are permitted.
    """

    platform: PlatformKind

    @abstractmethod
    def status(self) -> ProviderStatus:
        """Report backend availability without raising."""

    @abstractmethod
    def list_devices(self) -> list[ProviderDeviceInfo]:
        """Return reachable devices ([] when the platform tooling is unavailable)."""

    @abstractmethod
    def capture_screenshot(self, serial: str) -> tuple[bytes, int, int]:
        """Return ``(original_image_bytes, width, height)``."""

    @abstractmethod
    def send_input(self, serial: str, action: InputAction) -> dict[str, Any]:
        """Execute one allowlisted Black Box input action."""

    @abstractmethod
    def list_apps(self, serial: str) -> dict[str, Any]:
        """Return ``{"apps": [...], "foreground_app": str | None}``."""

    @abstractmethod
    def launch_app(
        self,
        serial: str,
        app_id: str,
        action: AppAction = "start",
        component: str | None = None,
    ) -> dict[str, Any]:
        """Start or stop an app by platform app id (Android package name)."""

    @abstractmethod
    def install_app(self, serial: str, artifact_path: str) -> dict[str, Any]:
        """Install an allowlisted local artifact (Android ``.apk``)."""

    @abstractmethod
    def create_adapter(self, serial: str, *, timeout_s: float = 15.0) -> DeviceAdapter:
        """Return a Black Box ``DeviceAdapter`` bound to ``serial``."""

    # Future live-stream (e.g. scrcpy) extension slot. Disabled by default.
    def supports_live_stream(self) -> bool:
        return False

    def open_live_stream(self, serial: str) -> Any:
        raise NotImplementedError(f"{type(self).__name__} does not support live streaming")
