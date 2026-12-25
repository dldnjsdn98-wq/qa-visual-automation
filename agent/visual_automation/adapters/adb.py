"""Default Black Box ADB adapter.

Permits ONLY Black Box ADB commands: ``devices``, ``exec-out screencap -p``,
and ``shell input`` (``tap``, ``swipe``, ``keyevent``, ``text``) with
``shell=False`` and strict serial/text sanitization.
"""

from __future__ import annotations

import re
import subprocess
import time
from typing import Callable, Sequence

from agent.screenshot_upload.image import ImageValidationError, inspect_image_bytes

from ..core.errors import AdapterError, AdbCommandError, BlackBoxPolicyError
from ..core.models import ActionKind, AdapterCapabilities, DeviceInfo, Frame, InputAction


CommandRunner = Callable[..., subprocess.CompletedProcess[bytes]]

_SAFE_SERIAL_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,127}$")
MAX_ADB_INPUT_TEXT_LENGTH = 1024
# Characters that have special meaning in Android's /system/bin/sh when adbd
# executes `sh -c "input text ..."`. Rejecting them prevents shell injection.
_FORBIDDEN_ADB_TEXT_CHARS = frozenset(";|&$`()<>\\\"'*?[]~#!{}")


def _validate_serial(serial: str | None) -> str | None:
    if serial is None:
        return None
    if not isinstance(serial, str) or not _SAFE_SERIAL_PATTERN.fullmatch(serial):
        raise AdapterError(f"Invalid ADB device serial: {serial!r}")
    return serial


def _encode_adb_input_text(value: str) -> str:
    """Validate and encode text for ``adb shell input text``.

    Android's ``input text`` treats ``%s`` as a space and passes arguments
    through device ``/system/bin/sh``. Reject control chars and shell
    metacharacters rather than trying to execute arbitrary shell syntax.
    """
    if not value:
        raise AdapterError("ADB text input cannot be empty")
    if len(value) > MAX_ADB_INPUT_TEXT_LENGTH:
        raise AdapterError(
            f"ADB text input exceeds maximum length of {MAX_ADB_INPUT_TEXT_LENGTH} characters"
        )
    for ch in value:
        code = ord(ch)
        if code < 0x20 or code >= 0x7F:
            raise AdapterError(
                f"ADB input text only accepts printable ASCII characters; rejected {ch!r}"
            )
        if ch in _FORBIDDEN_ADB_TEXT_CHARS:
            raise BlackBoxPolicyError(
                f"ADB input text contains forbidden shell metacharacter: {ch!r}"
            )
    return value.replace(" ", "%s")


def parse_adb_devices_output(raw_output: bytes | str) -> list[DeviceInfo]:
    """Parse ``adb devices -l`` output into structured DeviceInfo records."""
    text = raw_output.decode("utf-8", errors="replace") if isinstance(raw_output, bytes) else raw_output
    devices: list[DeviceInfo] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("List of devices attached") or stripped.startswith("*"):
            continue
        parts = stripped.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        model: str | None = None
        for token in parts[2:]:
            if token.startswith("model:"):
                model = token.split(":", 1)[1] or None
                break
        devices.append(DeviceInfo(serial=serial, state=state, model=model, transport="adb"))
    return devices


# From this duration a swipe is a drag (scrolling a list), below it a flick (turning a page).
DRAG_MIN_DURATION_MS = 400
DRAG_MOVES = 12
DRAG_REST_S = 0.15


class AdbBlackBoxAdapter:
    """Default Black Box Android adapter using strictly allowlisted ADB commands."""

    def __init__(
        self,
        *,
        serial: str | None = None,
        adb_executable: str = "adb",
        command_timeout_s: float = 15.0,
        runner: CommandRunner | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if not isinstance(adb_executable, str) or not adb_executable.strip():
            raise AdapterError("adb_executable must be a non-empty path or command name")
        if command_timeout_s <= 0:
            raise AdapterError("command_timeout_s must be positive")
        self._serial = _validate_serial(serial)
        self._adb_executable = adb_executable
        self._command_timeout_s = float(command_timeout_s)
        self._runner: CommandRunner = runner or subprocess.run
        self._clock = clock
        self._capabilities = AdapterCapabilities(
            adapter_kind="adb_blackbox",
            black_box_only=True,
            supports_screencap=True,
            supports_tap=True,
            supports_swipe=True,
            supports_keyevent=True,
            supports_text=True,
        )

    @property
    def serial(self) -> str | None:
        return self._serial

    @property
    def adapter_id(self) -> str:
        return self._serial or "adb:default"

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._capabilities

    def _base_cmd(self) -> list[str]:
        cmd = [self._adb_executable]
        if self._serial is not None:
            cmd.extend(["-s", self._serial])
        return cmd

    def _run_adb(self, args: Sequence[str]) -> bytes:
        cmd = list(args)
        try:
            completed = self._runner(
                cmd,
                capture_output=True,
                check=False,
                shell=False,
                timeout=self._command_timeout_s,
            )
        except FileNotFoundError as exc:
            raise AdbCommandError(
                f"ADB executable not found: {self._adb_executable}",
                command=cmd,
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise AdbCommandError(
                f"ADB command timed out after {self._command_timeout_s}s",
                command=cmd,
            ) from exc
        except OSError as exc:
            raise AdbCommandError(f"Failed to launch ADB command: {exc}", command=cmd) from exc

        stdout = completed.stdout if isinstance(completed.stdout, bytes) else bytes(completed.stdout or b"")
        stderr_bytes = completed.stderr if isinstance(completed.stderr, bytes) else bytes(completed.stderr or b"")
        stderr_text = stderr_bytes.decode("utf-8", errors="replace").strip()

        if completed.returncode != 0:
            raise AdbCommandError(
                f"ADB command failed (exit {completed.returncode}): {stderr_text or 'no stderr'}",
                command=cmd,
                returncode=completed.returncode,
                stderr=stderr_text,
            )
        return stdout

    def list_devices(self) -> list[DeviceInfo]:
        output = self._run_adb([self._adb_executable, "devices", "-l"])
        return parse_adb_devices_output(output)

    def capture_screenshot(self) -> Frame:
        raw_png = self._run_adb([*self._base_cmd(), "exec-out", "screencap", "-p"])
        if not raw_png:
            raise AdapterError("ADB screencap returned empty output")
        try:
            facts = inspect_image_bytes(raw_png)
        except ImageValidationError as exc:
            raise AdapterError(f"ADB screencap returned invalid image bytes: {exc}") from exc
        return Frame(
            image_bytes=raw_png,
            width=facts.width,
            height=facts.height,
            media_type=facts.media_type,
            captured_at_monotonic=self._clock(),
            device_id=self.adapter_id,
            adapter_kind=self._capabilities.adapter_kind,
        )

    def tap(self, x: int, y: int) -> None:
        self.perform_action(InputAction.tap(x, y))

    def swipe(self, x1: int, y1: int, x2: int, y2: int, *, duration_ms: int | None = 300) -> None:
        self.perform_action(InputAction.swipe(x1, y1, x2, y2, duration_ms=duration_ms))

    def keyevent(self, keycode: str | int) -> None:
        self.perform_action(InputAction.keyevent(keycode))

    def input_text(self, value: str) -> None:
        self.perform_action(InputAction.input_text(value))

    def _drag(self, action: InputAction) -> bool:
        """Slow swipe that rests before lifting; ``False`` when the device lacks ``input motionevent``.

        ``input swipe`` lifts at full speed, so a list keeps gliding and stops somewhere else on
        every replay. Resting first ends the scroll exactly where the finger is.
        """
        x1, y1, x2, y2 = (int(v) for v in (action.x, action.y, action.x2, action.y2))
        points = [
            (round(x1 + (x2 - x1) * i / DRAG_MOVES), round(y1 + (y2 - y1) * i / DRAG_MOVES))
            for i in range(1, DRAG_MOVES + 1)
        ]
        script = " && ".join([
            f"input motionevent DOWN {x1} {y1}",
            *(f"input motionevent MOVE {x} {y}" for x, y in points),
            f"sleep {DRAG_REST_S}",
            f"input motionevent MOVE {x2} {y2}",
        ])
        # The finger is lifted even when a step failed; the exit code still reports the failure.
        try:
            self._run_adb([*self._base_cmd(), "shell", f"{script}; r=$?; input motionevent UP {x2} {y2}; exit $r"])
        except AdbCommandError as exc:
            if exc.returncode is None:  # timeout or adb missing: a second gesture would not help
                raise
            return False
        return True

    def perform_action(self, action: InputAction) -> None:
        if action.kind is ActionKind.NOOP:
            return
        if action.is_normalized:
            # Never emit ``input tap None None``: normalized coordinates are only
            # meaningful once resolved against the live frame resolution.
            raise AdapterError(
                "Normalized InputAction must be resolved to pixels via "
                "resolve_for_resolution() before dispatch"
            )
        if action.kind is ActionKind.TAP:
            self._run_adb([*self._base_cmd(), "shell", "input", "tap", str(action.x), str(action.y)])
            return
        if action.kind is ActionKind.SWIPE:
            if (action.duration_ms or 0) >= DRAG_MIN_DURATION_MS and self._drag(action):
                return
            cmd = [
                *self._base_cmd(),
                "shell",
                "input",
                "swipe",
                str(action.x),
                str(action.y),
                str(action.x2),
                str(action.y2),
            ]
            if action.duration_ms is not None:
                cmd.append(str(action.duration_ms))
            self._run_adb(cmd)
            return
        if action.kind is ActionKind.KEYEVENT:
            assert action.keycode is not None
            self._run_adb([*self._base_cmd(), "shell", "input", "keyevent", action.keycode])
            return
        if action.kind is ActionKind.TEXT:
            assert action.text is not None
            encoded = _encode_adb_input_text(action.text)
            self._run_adb([*self._base_cmd(), "shell", "input", "text", encoded])
            return
        raise BlackBoxPolicyError(f"Unsupported action kind: {action.kind!r}")
