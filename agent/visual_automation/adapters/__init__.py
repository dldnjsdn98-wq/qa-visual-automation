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

__all__ = [
    "MAX_ADB_INPUT_TEXT_LENGTH",
    "AdbBlackBoxAdapter",
    "CommandRunner",
    "DeviceAdapter",
    "ExternalGameAdapterBase",
    "enforce_black_box_adapter",
    "parse_adb_devices_output",
]
