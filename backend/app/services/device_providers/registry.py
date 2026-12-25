"""Registry that routes device operations to the per-platform provider."""
from __future__ import annotations

import logging
import threading
from functools import lru_cache

from agent.visual_automation.adapters.base import DeviceAdapter
from backend.app.errors import DomainError

from .android_adb import AndroidAdbProvider
from .base import SUPPORTED_PLATFORMS, MobileDeviceProvider, PlatformKind, ProviderDeviceInfo, ProviderStatus
from .ios_wda import IosWdaProvider

logger = logging.getLogger(__name__)


class DeviceProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, MobileDeviceProvider] = {}
        self._lock = threading.Lock()

    def register(self, provider: MobileDeviceProvider, *, replace: bool = False) -> None:
        if not isinstance(provider, MobileDeviceProvider):
            raise TypeError("provider must be a MobileDeviceProvider")
        platform = getattr(provider, "platform", None)
        if platform not in SUPPORTED_PLATFORMS:
            raise ValueError(f"unsupported provider platform: {platform!r}")
        with self._lock:
            if platform in self._providers and not replace:
                raise ValueError(f"provider for platform {platform!r} already registered")
            self._providers[platform] = provider

    def get(self, platform: PlatformKind | str) -> MobileDeviceProvider:
        provider = self._providers.get(platform) if isinstance(platform, str) else None
        if provider is None:
            message = f"Unsupported or unregistered platform: {platform!r}"
            raise DomainError(400, "INVALID_REQUEST", message, field="platform", reason=message)
        return provider

    def providers(self) -> list[MobileDeviceProvider]:
        with self._lock:
            return list(self._providers.values())

    def list_all_devices(self, platform: PlatformKind | str | None = None) -> list[ProviderDeviceInfo]:
        """List devices; with no platform, a failing provider is skipped (see provider_statuses)."""
        if platform is not None:
            return self.get(platform).list_devices()
        devices: list[ProviderDeviceInfo] = []
        for provider in self.providers():
            try:
                devices.extend(provider.list_devices())
            except DomainError as exc:
                logger.warning("device listing failed for %s: %s", provider.platform, exc.message)
        return devices

    def provider_statuses(self) -> list[ProviderStatus]:
        statuses: list[ProviderStatus] = []
        for provider in self.providers():
            try:
                statuses.append(provider.status())
            except Exception as exc:  # noqa: BLE001 - status must never break the caller
                statuses.append(ProviderStatus(provider.platform, False, "error", error=str(exc)[:200]))
        return statuses

    def resolve_for_serial(
        self, serial: str, platform: PlatformKind | str | None = None
    ) -> tuple[MobileDeviceProvider, ProviderDeviceInfo | None]:
        """Find the provider owning ``serial``.

        With an explicit platform the provider is returned even if the device is
        not currently listed (``None`` info). Without one, the single registered
        provider is used as the default; otherwise an unknown serial is 404.
        """
        if not isinstance(serial, str) or not serial:
            raise DomainError(400, "INVALID_REQUEST", "serial is required", field="serial", reason="serial is required")
        if platform is not None:
            provider = self.get(platform)
            return provider, self._find(provider, serial)
        providers = self.providers()
        for provider in providers:
            info = self._find(provider, serial)
            if info is not None:
                return provider, info
        if len(providers) == 1:
            return providers[0], None
        # Backward compatibility: when only one registered backend is actually usable
        # (e.g. go-ios missing, or adb offline), unknown serials route to it exactly
        # like the historical single-provider default.
        available = [p for p in providers if self._is_available(p)]
        if len(available) == 1:
            return available[0], None
        raise DomainError(404, "RESOURCE_NOT_FOUND", "Device not found on any registered platform")

    @staticmethod
    def _is_available(provider: MobileDeviceProvider) -> bool:
        try:
            return bool(provider.status().available)
        except Exception:  # noqa: BLE001 - an erroring backend is simply unavailable
            return False

    @staticmethod
    def _find(provider: MobileDeviceProvider, serial: str) -> ProviderDeviceInfo | None:
        try:
            devices = provider.list_devices()
        except DomainError:
            return None
        return next((d for d in devices if d.serial == serial), None)

    def create_adapter(
        self, serial: str, platform: PlatformKind | str | None = None, timeout_s: float = 15.0
    ) -> DeviceAdapter:
        provider, _ = self.resolve_for_serial(serial, platform)
        return provider.create_adapter(serial, timeout_s=timeout_s)


@lru_cache(maxsize=1)
def get_default_ios_provider() -> IosWdaProvider:
    """Process-wide iOS provider (its GoIosClient owns the runwda/forward handles)."""
    return IosWdaProvider()


@lru_cache(maxsize=1)
def get_default_registry() -> DeviceProviderRegistry:
    """Android is always registered; iOS joins when go-ios is resolvable.

    Android-only hosts (no go-ios) keep the exact single-provider behaviour.
    ``device_manager`` re-checks iOS availability per request, so installing
    go-ios later does not require a restart for the device APIs.
    """
    registry = DeviceProviderRegistry()
    registry.register(AndroidAdbProvider())
    ios = get_default_ios_provider()
    try:
        ios_available = ios.is_available()
    except Exception:  # noqa: BLE001
        ios_available = False
    if ios_available:
        registry.register(ios)
    return registry
