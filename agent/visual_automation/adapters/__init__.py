"""Phase 4 adapter layer: device/game connection boundary (depends on ``core`` only)."""

from .adb import (
    MAX_ADB_INPUT_TEXT_LENGTH,
    AdbBlackBoxAdapter,
    CommandRunner,
    _encode_adb_input_text,
    _validate_serial,
    parse_adb_devices_output,
)
from .base import DeviceAdapter, ExternalGameAdapterBase, enforce_black_box_adapter
from .ios_wda import (
    MAX_WDA_INPUT_TEXT_LENGTH,
    IosWdaBlackBoxAdapter,
    WdaRequestError,
    is_allowed_wda_endpoint,
    validate_wda_text,
    validate_wda_url,
)

__all__ = [
    "MAX_ADB_INPUT_TEXT_LENGTH",
    "MAX_WDA_INPUT_TEXT_LENGTH",
    "AdbBlackBoxAdapter",
    "CommandRunner",
    "DeviceAdapter",
    "ExternalGameAdapterBase",
    "IosWdaBlackBoxAdapter",
    "WdaRequestError",
    "enforce_black_box_adapter",
    "is_allowed_wda_endpoint",
    "parse_adb_devices_output",
    "validate_wda_text",
    "validate_wda_url",
]
