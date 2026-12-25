"""Platform-neutral Black Box mobile device providers."""
from .android_adb import AndroidAdbProvider
from .base import (
    SUPPORTED_PLATFORMS,
    AppAction,
    DeviceCapabilities,
    MobileDeviceProvider,
    PlatformKind,
    ProviderDeviceInfo,
    ProviderStatus,
)
from .ios_go_ios import ForwardedPortHandle, GoIosClient, GoIosDevice, IosTunnelStatus, WdaSessionHandle
from .ios_wda import IosWdaProvider
from .registry import DeviceProviderRegistry, get_default_ios_provider, get_default_registry

# NOTE: the iOS provider joins the default registry only when go-ios is resolvable (M3-2a).
__all__ = [
    "SUPPORTED_PLATFORMS",
    "AndroidAdbProvider",
    "AppAction",
    "DeviceCapabilities",
    "DeviceProviderRegistry",
    "ForwardedPortHandle",
    "GoIosClient",
    "GoIosDevice",
    "IosTunnelStatus",
    "IosWdaProvider",
    "WdaSessionHandle",
    "get_default_ios_provider",
    "MobileDeviceProvider",
    "PlatformKind",
    "ProviderDeviceInfo",
    "ProviderStatus",
    "get_default_registry",
]
