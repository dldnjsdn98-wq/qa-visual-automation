"""Tests for Black Box ADB adapter and extensible external adapter boundary (AC-P4-01)."""

from __future__ import annotations

import subprocess

import pytest

from agent.visual_automation import (
    AdapterCapabilities,
    AdapterError,
    AdbBlackBoxAdapter,
    AdbCommandError,
    BlackBoxPolicyError,
    DeviceInfo,
    ExternalGameAdapterBase,
    Frame,
    InputAction,
    ScenarioConfigError,
    enforce_black_box_adapter,
    parse_adb_devices_output,
)

from .conftest import make_png


class _RecordingRunner:
    def __init__(self, stdout: bytes = b"", stderr: bytes = b"", returncode: int = 0) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode
        self.calls: list[tuple[list[str], dict[str, object]]] = []

    def __call__(self, cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        self.calls.append((list(cmd), dict(kwargs)))
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=self.returncode,
            stdout=self.stdout,
            stderr=self.stderr,
        )


def test_parse_adb_devices_output() -> None:
    raw = (
        b"* daemon not running; starting now at tcp:5037\n"
        b"* daemon started successfully\n"
        b"List of devices attached\n"
        b"emulator-5554          device product:sdk_gphone64 model:Pixel_8 transport_id:1\n"
        b"R5CT1234567            unauthorized transport_id:2\n"
    )
    devices = parse_adb_devices_output(raw)
    assert devices == [
        DeviceInfo(serial="emulator-5554", state="device", model="Pixel_8", transport="adb"),
        DeviceInfo(serial="R5CT1234567", state="unauthorized", model=None, transport="adb"),
    ]


def test_adb_adapter_allowed_commands_and_shell_false() -> None:
    png = make_png(120, 80, bg_rgb=(10, 20, 30))
    runner = _RecordingRunner(stdout=png)
    adapter = AdbBlackBoxAdapter(serial="emulator-5554", adb_executable="adb", runner=runner, clock=lambda: 42.5)

    frame = adapter.capture_screenshot()
    assert frame.image_bytes == png
    assert frame.width == 120
    assert frame.height == 80
    assert frame.media_type == "image/png"
    assert frame.captured_at_monotonic == 42.5
    assert frame.device_id == "emulator-5554"
    assert frame.adapter_kind == "adb_blackbox"

    adapter.tap(100, 200)
    adapter.swipe(10, 20, 300, 400, duration_ms=250)
    adapter.keyevent("KEYCODE_BACK")
    adapter.input_text("hello world 123")
    adapter.perform_action(InputAction.noop())

    commands = [cmd for cmd, _ in runner.calls]
    assert commands == [
        ["adb", "-s", "emulator-5554", "exec-out", "screencap", "-p"],
        ["adb", "-s", "emulator-5554", "shell", "input", "tap", "100", "200"],
        ["adb", "-s", "emulator-5554", "shell", "input", "swipe", "10", "20", "300", "400", "250"],
        ["adb", "-s", "emulator-5554", "shell", "input", "keyevent", "KEYCODE_BACK"],
        ["adb", "-s", "emulator-5554", "shell", "input", "text", "hello%sworld%s123"],
    ]
    for _, kwargs in runner.calls:
        assert kwargs["shell"] is False


def test_adb_adapter_rejects_shell_metacharacters_in_text() -> None:
    runner = _RecordingRunner()
    adapter = AdbBlackBoxAdapter(runner=runner)

    for payload in ("abc;rm -rf /", "a|b", "$(id)", "a&b", "quote'test", 'double"quote'):
        with pytest.raises(BlackBoxPolicyError):
            adapter.input_text(payload)

    assert runner.calls == []


def test_adb_adapter_enforces_text_max_length() -> None:
    runner = _RecordingRunner()
    adapter = AdbBlackBoxAdapter(runner=runner)

    with pytest.raises(AdapterError, match="maximum length"):
        adapter.input_text("a" * 1025)
    assert runner.calls == []

    adapter.input_text("a" * 1024)
    assert len(runner.calls) == 1


def test_adb_adapter_rejects_invalid_serial_and_actions() -> None:
    with pytest.raises(AdapterError):
        AdbBlackBoxAdapter(serial="-s injected")

    with pytest.raises(ScenarioConfigError):
        InputAction.tap(-1, 10)

    with pytest.raises(ScenarioConfigError):
        InputAction.keyevent("KEYCODE_BACK; id")

    with pytest.raises(ScenarioConfigError):
        InputAction.input_text("line1\nline2")


def test_adb_adapter_handles_subprocess_failures_and_bad_png() -> None:
    bad_png_adapter = AdbBlackBoxAdapter(runner=_RecordingRunner(stdout=b"not-a-png"))
    with pytest.raises(AdapterError, match="invalid image bytes"):
        bad_png_adapter.capture_screenshot()

    fail_exit = AdbBlackBoxAdapter(runner=_RecordingRunner(stderr=b"device offline", returncode=1))
    with pytest.raises(AdbCommandError) as exc_info:
        fail_exit.tap(10, 20)
    assert exc_info.value.returncode == 1
    assert "device offline" in exc_info.value.stderr

    def missing_adb(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        raise FileNotFoundError("adb")

    with pytest.raises(AdbCommandError, match="not found"):
        AdbBlackBoxAdapter(runner=missing_adb).list_devices()

    def timeout_adb(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        raise subprocess.TimeoutExpired(cmd=cmd, timeout=1.0)

    with pytest.raises(AdbCommandError, match="timed out"):
        AdbBlackBoxAdapter(runner=timeout_adb, command_timeout_s=1.0).list_devices()


class _OptionalSourceAdapter(ExternalGameAdapterBase):
    def __init__(self, *, black_box_only: bool) -> None:
        self._caps = AdapterCapabilities(
            adapter_kind="source_game_bridge",
            black_box_only=black_box_only,
        )

    @property
    def adapter_id(self) -> str:
        return "custom-pc-bridge"

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial="custom-pc-bridge", state="device", transport="custom")]

    def capture_screenshot(self) -> Frame:
        png = make_png(64, 64)
        return Frame(image_bytes=png, width=64, height=64, device_id=self.adapter_id, adapter_kind=self._caps.adapter_kind)

    def perform_action(self, action: InputAction) -> None:
        return None


def test_external_adapter_black_box_policy_boundary() -> None:
    non_bb = _OptionalSourceAdapter(black_box_only=False)
    with pytest.raises(BlackBoxPolicyError):
        enforce_black_box_adapter(non_bb)

    # Explicit opt-in is required when non-black-box authorization is scoped
    enforce_black_box_adapter(non_bb, allow_non_black_box=True)

    bb_custom = _OptionalSourceAdapter(black_box_only=True)
    enforce_black_box_adapter(bb_custom)


def test_slow_swipe_rests_before_lifting_so_a_list_does_not_glide() -> None:
    runner = _RecordingRunner()
    AdbBlackBoxAdapter(adb_executable="adb", runner=runner).swipe(100, 900, 100, 300, duration_ms=500)
    (command, _), = runner.calls
    assert command[:2] == ["adb", "shell"] and len(command) == 3
    gesture, lift = command[2].split("; r=$?; ")
    parts = gesture.split(" && ")
    assert parts[0] == "input motionevent DOWN 100 900"
    assert parts[-3:] == ["input motionevent MOVE 100 300", "sleep 0.15", "input motionevent MOVE 100 300"]
    assert lift == "input motionevent UP 100 300; exit $r"


def test_slow_swipe_falls_back_when_motion_events_are_missing() -> None:
    class _OldDevice(_RecordingRunner):
        def __call__(self, cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[bytes]:
            self.returncode = 1 if "motionevent" in cmd[-1] else 0
            return super().__call__(cmd, **kwargs)

    runner = _OldDevice()
    AdbBlackBoxAdapter(adb_executable="adb", runner=runner).swipe(1, 2, 3, 4, duration_ms=800)
    assert runner.calls[-1][0] == ["adb", "shell", "input", "swipe", "1", "2", "3", "4", "800"]
    assert len(runner.calls) == 2
