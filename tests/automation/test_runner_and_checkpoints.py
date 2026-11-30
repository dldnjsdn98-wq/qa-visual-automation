"""Tests for bounded polling ScenarioRunner, UploadSpoolCheckpointSink, and debug isolation (AC-P4-03, AC-P4-04)."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from uuid import uuid4

import pytest

from agent.screenshot_upload.manifest import load_ready_item
from agent.screenshot_upload.origin import BindingGuard
from agent.visual_automation import (
    AdapterCapabilities,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    BlackBoxPolicyError,
    CheckpointPublishError,
    CheckpointSpec,
    DeviceInfo,
    Frame,
    InputAction,
    PillowTemplateMatcher,
    PollingPolicy,
    Region,
    ScenarioRunner,
    ScenarioSpec,
    ScenarioStep,
    StateDetector,
    StateSpec,
    UploadSpoolCheckpointSink,
)

from .conftest import crop_png, make_png


class _FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


class _ScriptedAdapter:
    def __init__(
        self,
        frames: list[bytes],
        *,
        width: int = 120,
        height: int = 90,
        serial: str = "emulator-5554",
        black_box_only: bool = True,
    ) -> None:
        self._frames = list(frames)
        self._index = 0
        self._width = width
        self._height = height
        self._serial = serial
        self._caps = AdapterCapabilities(adapter_kind="mock_blackbox", black_box_only=black_box_only)
        self.actions: list[InputAction] = []

    @property
    def adapter_id(self) -> str:
        return self._serial

    @property
    def capabilities(self) -> AdapterCapabilities:
        return self._caps

    def list_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo(serial=self._serial, state="device", transport="mock")]

    def capture_screenshot(self) -> Frame:
        idx = min(self._index, len(self._frames) - 1)
        self._index += 1
        return Frame(
            image_bytes=self._frames[idx],
            width=self._width,
            height=self._height,
            device_id=self._serial,
            adapter_kind=self._caps.adapter_kind,
        )

    def perform_action(self, action: InputAction) -> None:
        self.actions.append(action)


def _build_two_screen_fixture():
    lobby_png = make_png(120, 90, bg_rgb=(15, 20, 30), rects=[(10, 10, 24, 18, (40, 200, 90))])
    loading_png = make_png(120, 90, bg_rgb=(15, 20, 30))
    shop_png = make_png(120, 90, bg_rgb=(15, 20, 30), rects=[(70, 50, 28, 20, (240, 170, 30))])

    lobby_state = StateSpec(
        name="lobby",
        anchors=(
            AnchorSpec(
                name="lobby_mark",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=crop_png(lobby_png, 10, 10, 24, 18),
                region=Region(5, 5, 34, 28),
                threshold=0.95,
            ),
        ),
    )
    shop_state = StateSpec(
        name="shop",
        anchors=(
            AnchorSpec(
                name="shop_mark",
                role=AnchorRole.REQUIRED,
                kind=AnchorKind.TEMPLATE,
                template_bytes=crop_png(shop_png, 70, 50, 28, 20),
                region=Region(65, 45, 38, 30),
                threshold=0.95,
            ),
        ),
    )
    return lobby_png, loading_png, shop_png, (lobby_state, shop_state)


def test_scenario_runner_bounded_polling_and_upload_spool_checkpoint(tmp_path: Path) -> None:
    lobby_png, loading_png, shop_png, states = _build_two_screen_fixture()
    clock = _FakeClock()

    # Step 1 precondition sees lobby (1 capture); action taps shop; post-poll sees loading, loading, shop (3 captures)
    adapter = _ScriptedAdapter([lobby_png, loading_png, loading_png, shop_png])
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())

    spool_root = tmp_path / "captures"
    debug_dir = tmp_path / "automation_debug"
    backend_origin = "http://127.0.0.1:8001"
    sink = UploadSpoolCheckpointSink.for_spool(spool_root, backend_origin, initialize=True)

    project_id = str(uuid4())
    build_id = str(uuid4())
    locale_id = str(uuid4())
    category_id = str(uuid4())
    situation_id = str(uuid4())
    run_id = str(uuid4())

    scenario = ScenarioSpec(
        name="open_shop_flow",
        states=states,
        steps=(
            ScenarioStep(
                name="enter_shop",
                expected_before_states=("lobby",),
                action=InputAction.tap(80, 60),
                expected_after_states=("shop",),
                polling=PollingPolicy(timeout_s=5.0, interval_s=0.5, max_attempts=6),
                checkpoint=CheckpointSpec(
                    name="shop_main",
                    project_id=project_id,
                    build_id=build_id,
                    locale_id=locale_id,
                    category_id=category_id,
                    situation_id=situation_id,
                    extra_metadata={"tab": "featured"},
                ),
            ),
        ),
    )

    runner = ScenarioRunner(
        adapter,
        detector,
        checkpoint_sink=sink,
        debug_dir=debug_dir,
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    result = runner.run(scenario, run_id=run_id)

    assert result.success is True
    assert result.failed_step is None
    assert result.run_id == run_id
    assert len(result.steps) == 1
    assert result.steps[0].detected_state == "shop"
    assert result.steps[0].attempts == 4  # 1 precondition + 3 post-action polls
    assert clock.sleeps == [0.5, 0.5]
    assert adapter.actions == [InputAction.tap(80, 60)]

    # Verify Phase 2 uploader spool item in captures/pending/<uuid4>/
    assert len(result.checkpoints) == 1
    cp = result.checkpoints[0]
    assert cp.item_dir.parent == spool_root / "pending"
    assert (cp.item_dir / "original.png").read_bytes() == shop_png
    assert cp.file_hash == sha256(shop_png).hexdigest()
    assert (cp.item_dir / "manifest.json").is_file()
    assert (cp.item_dir / "ready.json").is_file()

    # Revalidate using Phase 2 uploader's own strict loader & binding guard!
    ready_item = load_ready_item(cp.item_dir)
    assert ready_item.project_id == project_id
    assert ready_item.file_hash == sha256(shop_png).hexdigest()
    assert ready_item.request["source"] == "automation"
    assert ready_item.request["metadata_version"] == 1
    assert ready_item.request["metadata"]["scenario"] == "open_shop_flow"
    assert ready_item.request["metadata"]["checkpoint"] == "shop_main"
    assert ready_item.request["metadata"]["screen_state"] == "shop"
    assert ready_item.request["metadata"]["run_id"] == run_id
    assert ready_item.request["metadata"]["device"] == "emulator-5554"
    assert ready_item.request["metadata"]["resolution"] == {"width": 120, "height": 90}
    assert ready_item.request["metadata"]["tab"] == "featured"

    # Spool binding inventory remains completely valid
    BindingGuard(spool_root, backend_origin).check()


def test_bounded_polling_stops_on_timeout_and_writes_debug_context(tmp_path: Path) -> None:
    _, loading_png, _, states = _build_two_screen_fixture()
    clock = _FakeClock()
    adapter = _ScriptedAdapter([loading_png])
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    debug_dir = tmp_path / "debug_out"

    scenario = ScenarioSpec(
        name="timeout_case",
        states=states,
        steps=(
            ScenarioStep(
                name="wait_shop",
                action=InputAction.tap(10, 10),
                expected_after_states=("shop",),
                polling=PollingPolicy(timeout_s=1.0, interval_s=0.4, max_attempts=10),
            ),
        ),
    )

    runner = ScenarioRunner(
        adapter,
        detector,
        debug_dir=debug_dir,
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    result = runner.run(scenario)

    assert result.success is False
    assert result.failed_step == "wait_shop"
    step = result.steps[0]
    assert step.reason == "timeout"
    # t=0.0 -> sleep 0.4 -> t=0.4 -> sleep 0.4 -> t=0.8 -> sleep 0.2 (clamped!) -> t=1.0 -> stop
    assert clock.sleeps == [pytest.approx(0.4), pytest.approx(0.4), pytest.approx(0.2)]
    assert step.attempts == 4
    assert len(step.debug_artifacts) == 2

    png_artifact = next(p for p in step.debug_artifacts if p.suffix == ".png")
    json_artifact = next(p for p in step.debug_artifacts if p.suffix == ".json")
    assert png_artifact.read_bytes() == loading_png
    debug_payload = json.loads(json_artifact.read_text(encoding="utf-8"))
    assert debug_payload["reason"] == "timeout"
    assert debug_payload["step_name"] == "wait_shop"
    assert debug_payload["detection"]["status"] == "uncertain"


def test_bounded_polling_stops_on_max_attempts() -> None:
    _, loading_png, _, states = _build_two_screen_fixture()
    clock = _FakeClock()
    adapter = _ScriptedAdapter([loading_png])
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    runner = ScenarioRunner(adapter, detector, clock=clock.monotonic, waiter=clock.sleep)

    outcome = runner.poll_for_state(
        ("shop",),
        PollingPolicy(timeout_s=30.0, interval_s=0.5, max_attempts=3),
    )
    assert outcome.matched is False
    assert outcome.reason == "max_attempts_exceeded"
    assert outcome.attempts == 3
    assert clock.sleeps == [0.5, 0.5]


def test_debug_dir_inside_spool_root_is_rejected(tmp_path: Path) -> None:
    _, _, _, states = _build_two_screen_fixture()
    spool_root = tmp_path / "captures"
    sink = UploadSpoolCheckpointSink.for_spool(spool_root, "http://127.0.0.1:8001", initialize=True)
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    adapter = _ScriptedAdapter([make_png(120, 90)])

    with pytest.raises(CheckpointPublishError, match="outside uploader spool_root"):
        ScenarioRunner(adapter, detector, checkpoint_sink=sink, debug_dir=spool_root / "debug")


def test_upload_spool_for_spool_wraps_filesystem_and_lock_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from agent.screenshot_upload.lock import LockUnavailable
    import agent.visual_automation.execution.checkpoint as cp_mod

    not_a_dir = tmp_path / "file_as_spool"
    not_a_dir.write_text("oops", encoding="utf-8")
    with pytest.raises(CheckpointPublishError, match="Failed to bind uploader spool"):
        UploadSpoolCheckpointSink.for_spool(not_a_dir, "http://127.0.0.1:8001", initialize=True)

    def _raise_lock(*args, **kwargs):
        raise LockUnavailable("lock busy")

    monkeypatch.setattr(cp_mod, "initialize_binding", _raise_lock)
    with pytest.raises(CheckpointPublishError, match="lock busy"):
        UploadSpoolCheckpointSink.for_spool(tmp_path / "locked_spool", "http://127.0.0.1:8001", initialize=True)


def test_runner_rejects_non_black_box_adapter_by_default() -> None:
    _, _, _, states = _build_two_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    adapter = _ScriptedAdapter([make_png(120, 90)], black_box_only=False)

    with pytest.raises(BlackBoxPolicyError):
        ScenarioRunner(adapter, detector)


def test_precondition_failure_skips_action_and_continue_on_failure(tmp_path: Path) -> None:
    _, loading_png, shop_png, states = _build_two_screen_fixture()
    clock = _FakeClock()
    # Step 1 precondition wants lobby, sees loading -> fails without performing action
    # Step 2 (because continue_on_failure=True) runs noop and sees shop -> succeeds
    adapter = _ScriptedAdapter([loading_png, shop_png])
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    debug_dir = tmp_path / "debug_pre"

    scenario = ScenarioSpec(
        name="precondition_flow",
        states=states,
        steps=(
            ScenarioStep(
                name="needs_lobby",
                expected_before_states=("lobby",),
                action=InputAction.tap(50, 50),
                expected_after_states=("shop",),
                polling=PollingPolicy(timeout_s=2.0, interval_s=0.5, max_attempts=2),
                continue_on_failure=True,
            ),
            ScenarioStep(
                name="confirm_shop",
                action=InputAction.noop(),
                expected_after_states=("shop",),
                polling=PollingPolicy(timeout_s=2.0, interval_s=0.5, max_attempts=2),
            ),
        ),
    )

    runner = ScenarioRunner(
        adapter,
        detector,
        debug_dir=debug_dir,
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    result = runner.run(scenario)

    assert result.success is False
    assert result.failed_step == "needs_lobby"
    assert adapter.actions == []  # Tap was never executed because precondition failed
    assert len(result.steps) == 2
    assert result.steps[0].success is False
    assert result.steps[0].reason.startswith("precondition_failed:")
    assert result.steps[1].success is True
    assert result.steps[1].detected_state == "shop"


def test_missing_checkpoint_sink_fails_step_with_debug_context(tmp_path: Path) -> None:
    _, _, shop_png, states = _build_two_screen_fixture()
    clock = _FakeClock()
    adapter = _ScriptedAdapter([shop_png])
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    debug_dir = tmp_path / "debug_no_sink"

    scenario = ScenarioSpec(
        name="no_sink_case",
        states=states,
        steps=(
            ScenarioStep(
                name="capture_shop",
                action=InputAction.noop(),
                expected_after_states=("shop",),
                polling=PollingPolicy(timeout_s=2.0, interval_s=0.2, max_attempts=2),
                checkpoint=CheckpointSpec(
                    name="shop_cp",
                    project_id=str(uuid4()),
                    build_id=str(uuid4()),
                    locale_id=str(uuid4()),
                    category_id=str(uuid4()),
                    situation_id=str(uuid4()),
                ),
            ),
        ),
    )

    runner = ScenarioRunner(
        adapter,
        detector,
        checkpoint_sink=None,
        debug_dir=debug_dir,
        clock=clock.monotonic,
        waiter=clock.sleep,
    )
    result = runner.run(scenario)
    assert result.success is False
    assert result.steps[0].reason == "checkpoint_publish_error"
    assert result.steps[0].error is not None
    assert len(result.steps[0].debug_artifacts) == 2

