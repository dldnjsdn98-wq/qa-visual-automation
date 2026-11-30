"""Phase 5 Record & Replay tests covering AC-P5-01, AC-P5-02, AC-P5-03, and CLI."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
from uuid import uuid4

import pytest

from agent.visual_automation import (
    AdapterCapabilities,
    AnchorKind,
    AnchorRole,
    AnchorSpec,
    BlackBoxPolicyError,
    CheckpointPublishError,
    DeviceInfo,
    Frame,
    InputAction,
    PillowTemplateMatcher,
    PollingPolicy,
    Region,
    ScenarioConfigError,
    ScenarioRunner,
    StateDetector,
    StateSpec,
    load_scenario_json,
)
from agent.visual_automation import cli as cli_module
from agent.visual_automation.cli import main as cli_main
from agent.visual_automation.recording import (
    ActionRecorder,
    RecordingReplayer,
    generate_scenario_draft,
    load_recording,
)

from .conftest import crop_png, make_png


class _FakeClock:
    def __init__(self) -> None:
        self.now = 10.0
        self.sleeps: list[float] = []
        self._utc_base = datetime(2026, 11, 29, 15, 0, 0, tzinfo=timezone.utc)

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds

    def utc_now(self) -> datetime:
        return self._utc_base + timedelta(seconds=self.now)


class _ScriptedAdapter:
    def __init__(
        self,
        frames: list[bytes],
        *,
        width: int = 160,
        height: int = 120,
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


def _three_screen_fixture():
    lobby_png = make_png(
        160,
        120,
        bg_rgb=(15, 20, 30),
        rects=[(20, 20, 28, 22, (40, 200, 90))],  # lobby play button
    )
    loading_png = make_png(160, 120, bg_rgb=(15, 20, 30))
    shop_png = make_png(
        160,
        120,
        bg_rgb=(15, 20, 30),
        rects=[(96, 64, 32, 24, (240, 170, 30))],  # shop gold banner
    )
    settings_png = make_png(
        160,
        120,
        bg_rgb=(15, 20, 30),
        rects=[(60, 16, 36, 20, (70, 150, 240))],  # settings blue header
    )

    states = (
        StateSpec(
            name="lobby",
            anchors=(
                AnchorSpec(
                    name="lobby_btn",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(lobby_png, 20, 20, 28, 22),
                    region=Region(12, 12, 44, 38),
                    threshold=0.95,
                ),
            ),
        ),
        StateSpec(
            name="shop",
            anchors=(
                AnchorSpec(
                    name="shop_banner",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(shop_png, 96, 64, 32, 24),
                    region=Region(88, 56, 48, 40),
                    threshold=0.95,
                ),
            ),
        ),
        StateSpec(
            name="settings",
            anchors=(
                AnchorSpec(
                    name="settings_header",
                    role=AnchorRole.REQUIRED,
                    kind=AnchorKind.TEMPLATE,
                    template_bytes=crop_png(settings_png, 60, 16, 36, 20),
                    region=Region(52, 8, 52, 36),
                    threshold=0.95,
                ),
            ),
        ),
    )
    return lobby_png, loading_png, shop_png, settings_png, states


def test_recorder_persists_actions_screenshots_timestamps_and_states(tmp_path: Path) -> None:
    lobby_png, loading_png, shop_png, settings_png, states = _three_screen_fixture()
    clock = _FakeClock()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())

    # Step 1 (tap): before=lobby, after polls loading -> shop
    # Step 2 (swipe): before=shop, after=settings
    # Step 3 (keyevent): before=settings, after=lobby
    adapter = _ScriptedAdapter([lobby_png, loading_png, shop_png, shop_png, settings_png, settings_png, lobby_png])
    recordings_dir = tmp_path / "recordings"
    spool_root = tmp_path / "captures"

    recorder = ActionRecorder(
        adapter,
        recordings_dir,
        session_name="shop_and_settings_tour",
        recording_id="rec-tour-01",
        detector=detector,
        spool_root=spool_root,
        settle_polling=PollingPolicy(timeout_s=3.0, interval_s=0.5, max_attempts=4),
        clock=clock.monotonic,
        waiter=clock.sleep,
        utc_now=clock.utc_now,
    )

    s1 = recorder.record_step(InputAction.tap(34, 31), step_name="open_shop")
    s2 = recorder.record_step(InputAction.swipe(110, 76, 40, 76, duration_ms=250), step_name="swipe_to_settings")
    s3 = recorder.record_step(InputAction.keyevent("KEYCODE_BACK"), step_name="back_to_lobby")
    session = recorder.finalize()

    assert session.recording_id == "rec-tour-01"
    assert len(session.steps) == 3
    assert (s1.before_state, s1.after_state) == ("lobby", "shop")
    assert (s2.before_state, s2.after_state) == ("shop", "settings")
    assert (s3.before_state, s3.after_state) == ("settings", "lobby")
    assert clock.sleeps == [0.5]  # waited once during step 1 loading -> shop

    # Reload from disk and verify exact unmodified PNG preservation & metadata
    loaded = load_recording(session.recording_dir)
    assert loaded.recording_id == "rec-tour-01"
    assert loaded.name == "shop_and_settings_tour"
    assert len(loaded.steps) == 3
    assert loaded.resolve_step_image(loaded.steps[0].before_image).read_bytes() == lobby_png
    assert loaded.resolve_step_image(loaded.steps[0].after_image).read_bytes() == shop_png
    assert loaded.steps[0].before_sha256 == sha256(lobby_png).hexdigest()
    assert loaded.steps[0].after_sha256 == sha256(shop_png).hexdigest()
    assert loaded.steps[0].timestamp_utc.endswith("+00:00")
    assert loaded.steps[1].action == InputAction.swipe(110, 76, 40, 76, duration_ms=250)
    assert loaded.steps[2].action == InputAction.keyevent("KEYCODE_BACK")


def test_recorder_and_loader_enforce_spool_isolation_and_path_safety(tmp_path: Path) -> None:
    lobby_png, _, _, _, states = _three_screen_fixture()
    spool_root = tmp_path / "captures"
    spool_root.mkdir()
    adapter = _ScriptedAdapter([lobby_png])

    # recordings_dir inside spool_root must be rejected
    with pytest.raises(CheckpointPublishError, match="outside uploader spool_root"):
        ActionRecorder(adapter, spool_root / "recordings", session_name="bad", spool_root=spool_root)

    # Non-black-box adapter rejected by default
    non_bb = _ScriptedAdapter([lobby_png], black_box_only=False)
    with pytest.raises(BlackBoxPolicyError):
        ActionRecorder(non_bb, tmp_path / "recs", session_name="bad_bb")

    # Tampered recording.json with path traversal image must be rejected
    bad_dir = tmp_path / "tampered"
    bad_dir.mkdir()
    (bad_dir / "recording.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "recording_id": "rec-bad",
                "name": "tampered",
                "created_at_utc": "2026-11-29T15:00:00+00:00",
                "device_id": "dev1",
                "adapter_kind": "adb_blackbox",
                "steps": [
                    {
                        "index": 1,
                        "name": "escape",
                        "timestamp_utc": "2026-11-29T15:00:01+00:00",
                        "monotonic_s": 1.0,
                        "action": {"kind": "tap", "x": 10, "y": 10},
                        "before_image": "../secret.png",
                        "after_image": "step_01_after.png",
                        "before_sha256": "0" * 64,
                        "after_sha256": "0" * 64,
                        "before_resolution": {"width": 160, "height": 120},
                        "after_resolution": {"width": 160, "height": 120},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ScenarioConfigError, match="safe basename"):
        load_recording(bad_dir)


def test_replayer_validates_states_and_records_failures(tmp_path: Path) -> None:
    lobby_png, loading_png, shop_png, settings_png, states = _three_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    recordings_dir = tmp_path / "recordings"

    # Record a 2-step flow: lobby -> shop -> settings
    rec_adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, settings_png])
    recorder = ActionRecorder(
        rec_adapter,
        recordings_dir,
        session_name="replay_target",
        recording_id="rec-replay-01",
        detector=detector,
    )
    recorder.record_step(InputAction.tap(34, 31), step_name="enter_shop")
    recorder.record_step(InputAction.tap(110, 76), step_name="open_settings")
    session = recorder.finalize()

    # 1) Passing replay (with bounded polling over a loading frame)
    pass_clock = _FakeClock()
    pass_adapter = _ScriptedAdapter([lobby_png, loading_png, shop_png, shop_png, settings_png])
    pass_report_dir = tmp_path / "replay_pass"
    replayer = RecordingReplayer(
        pass_adapter,
        detector,
        polling=PollingPolicy(timeout_s=5.0, interval_s=0.5, max_attempts=5),
        failure_dir=pass_report_dir,
        spool_root=tmp_path / "captures",
        clock=pass_clock.monotonic,
        waiter=pass_clock.sleep,
    )
    pass_report = replayer.replay(session.recording_dir)
    assert pass_report.success is True
    assert pass_report.passed_steps == 2
    assert pass_report.failed_step is None
    assert pass_adapter.actions == [InputAction.tap(34, 31), InputAction.tap(110, 76)]
    assert pass_report.report_path is not None and pass_report.report_path.is_file()

    # 2) Failing replay on step 2 (device stays on shop instead of transitioning to settings)
    fail_clock = _FakeClock()
    fail_adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, shop_png, shop_png])
    fail_dir = tmp_path / "replay_fail"
    fail_replayer = RecordingReplayer(
        fail_adapter,
        detector,
        polling=PollingPolicy(timeout_s=2.0, interval_s=0.5, max_attempts=2),
        failure_dir=fail_dir,
        clock=fail_clock.monotonic,
        waiter=fail_clock.sleep,
    )
    fail_report = fail_replayer.replay(session.recording_dir)
    assert fail_report.success is False
    assert fail_report.passed_steps == 1
    assert fail_report.failed_step == "open_settings"
    failed_step = fail_report.steps[1]
    assert failed_step.expected_after_state == "settings"
    assert failed_step.actual_after_state == "shop"
    assert failed_step.reason == "after_state_mismatch:max_attempts_exceeded"
    assert len(failed_step.debug_artifacts) == 2
    assert any(p.suffix == ".png" and p.read_bytes() == shop_png for p in failed_step.debug_artifacts)
    assert fail_report.report_path is not None
    saved_report = json.loads(fail_report.report_path.read_text(encoding="utf-8"))
    assert saved_report["failed_step"] == "open_settings"

    # 3) Before-state mismatch aborts BEFORE performing action
    pre_adapter = _ScriptedAdapter([settings_png])  # expected lobby
    pre_replayer = RecordingReplayer(
        pre_adapter,
        detector,
        polling=PollingPolicy(timeout_s=2.0, interval_s=0.5, max_attempts=2),
        clock=_FakeClock().monotonic,
        waiter=_FakeClock().sleep,
    )
    pre_report = pre_replayer.replay(session.recording_dir)
    assert pre_report.success is False
    assert pre_report.steps[0].reason.startswith("before_state_mismatch:")
    assert pre_adapter.actions == []


def test_draft_generator_creates_reviewable_candidates_and_executable_phase4_scenario(tmp_path: Path) -> None:
    lobby_png, _, shop_png, settings_png, _ = _three_screen_fixture()
    recordings_dir = tmp_path / "recordings"

    # Record WITHOUT a pre-existing detector (unlabeled recording!)
    rec_adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, settings_png])
    recorder = ActionRecorder(
        rec_adapter,
        recordings_dir,
        session_name="unlabeled_flow",
        recording_id="rec-draft-01",
        detector=None,
    )
    recorder.record_step(InputAction.tap(34, 31), step_name="tap_play")
    recorder.record_step(InputAction.tap(112, 76), step_name="tap_shop_banner")
    session = recorder.finalize()

    draft_dir = tmp_path / "draft_out"
    result = generate_scenario_draft(
        session.recording_dir,
        draft_dir,
        spool_root=tmp_path / "captures",
        crop_size=24,
        roi_padding=12,
        default_threshold=0.90,
        checkpoint_defaults={
            "project_id": str(uuid4()),
            "build_id": str(uuid4()),
            "locale_id": str(uuid4()),
            "category_id": str(uuid4()),
            "situation_id": str(uuid4()),
        },
    )

    assert result.scenario_draft_path.is_file()
    assert result.candidates_path.is_file()
    assert result.state_count == 3
    assert result.transition_count == 2
    assert len(result.template_paths) >= 3
    for tmpl in result.template_paths:
        assert tmpl.is_file()

    candidates_doc = json.loads(result.candidates_path.read_text(encoding="utf-8"))
    assert len(candidates_doc["state_candidates"]) == 3
    assert len(candidates_doc["transition_candidates"]) == 2
    assert all(item["needs_review"] is True for item in candidates_doc["transition_candidates"])

    # Load generated draft directly with Phase 4 scenario_loader and execute it!
    draft_spec = load_scenario_json(result.scenario_draft_path)
    assert len(draft_spec.states) == 3
    assert len(draft_spec.steps) == 2

    # Strip checkpoints to execute pure visual validation with Phase 4 ScenarioRunner
    run_adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, settings_png])
    draft_detector = StateDetector(draft_spec.states, template_matcher=PillowTemplateMatcher())
    no_cp_steps = tuple(
        step.__class__(
            name=step.name,
            action=step.action,
            expected_after_states=step.expected_after_states,
            polling=PollingPolicy(timeout_s=2.0, interval_s=0.2, max_attempts=2),
            expected_before_states=step.expected_before_states,
        )
        for step in draft_spec.steps
    )
    runnable_spec = draft_spec.__class__(
        name=draft_spec.name,
        states=draft_spec.states,
        steps=no_cp_steps,
    )
    runner = ScenarioRunner(run_adapter, draft_detector, clock=_FakeClock().monotonic, waiter=_FakeClock().sleep)
    run_res = runner.run(runnable_spec)
    assert run_res.success is True
    assert len(run_res.steps) == 2


def test_cli_generate_draft_and_spool_isolation_guards(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    lobby_png, _, shop_png, _, states = _three_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    rec_adapter = _ScriptedAdapter([lobby_png, shop_png])
    recorder = ActionRecorder(
        rec_adapter,
        tmp_path / "recordings",
        session_name="cli_rec",
        recording_id="rec-cli-01",
        detector=detector,
    )
    recorder.record_step(InputAction.tap(34, 31), step_name="open_shop")
    session = recorder.finalize()

    # 1) CLI generate-draft succeeds
    draft_out = tmp_path / "cli_draft"
    exit_code = cli_main(
        [
            "generate-draft",
            str(session.recording_dir),
            "--output-dir",
            str(draft_out),
            "--crop-size",
            "24",
            "--roi-padding",
            "10",
        ]
    )
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["states"] == 2
    assert payload["transitions"] == 1
    assert Path(payload["scenario_draft"]).is_file()

    # 2) CLI generate-draft blocks output_dir inside spool_root
    spool = tmp_path / "captures"
    spool.mkdir()
    bad_code = cli_main(
        [
            "generate-draft",
            str(session.recording_dir),
            "--output-dir",
            str(spool / "draft_bad"),
            "--spool-root",
            str(spool),
        ]
    )
    assert bad_code == 2
    err = json.loads(capsys.readouterr().err)
    assert err["error"] == "CheckpointPublishError"
    assert not (spool / "draft_bad").exists()

    # 3) CLI replay blocks failure_dir inside spool_root before touching ADB
    bad_replay = cli_main(
        [
            "replay",
            str(session.recording_dir),
            "--scenario",
            str(draft_out / "scenario_draft.json"),
            "--failure-dir",
            str(spool / "replay_fail"),
            "--spool-root",
            str(spool),
        ]
    )
    assert bad_replay == 2
    err2 = json.loads(capsys.readouterr().err)
    assert err2["error"] == "CheckpointPublishError"
    assert not (spool / "replay_fail").exists()


# --------------------------------------------------------------------------- Phase 5 gap fixes


def _record_unlabeled(tmp_path: Path, frames: list[bytes], *, recording_id: str):
    recorder = ActionRecorder(
        _ScriptedAdapter(frames),
        tmp_path / "recordings",
        session_name="unlabeled",
        recording_id=recording_id,
        detector=None,
    )
    recorder.record_step(InputAction.tap(34, 31), step_name="tap_play")
    return recorder.finalize()


def test_load_recording_detects_image_sha256_tampering(tmp_path: Path) -> None:
    lobby_png, _, shop_png, _, _ = _three_screen_fixture()
    session = _record_unlabeled(tmp_path, [lobby_png, shop_png], recording_id="rec-tamper-01")
    assert load_recording(session.recording_dir).recording_id == "rec-tamper-01"

    after_path = session.resolve_step_image(session.steps[0].after_image)
    after_path.write_bytes(shop_png + b"tampered")
    with pytest.raises(ScenarioConfigError, match="SHA-256 mismatch"):
        load_recording(session.recording_dir)

    before_path = session.resolve_step_image(session.steps[0].before_image)
    after_path.write_bytes(shop_png)  # restore
    before_path.write_bytes(lobby_png + b"tampered")
    with pytest.raises(ScenarioConfigError, match="SHA-256 mismatch"):
        load_recording(session.recording_dir)

    # Explicit opt-out still loads
    assert load_recording(session.recording_dir, verify_hashes=False).recording_id == "rec-tamper-01"


def test_replayer_unlabeled_after_state_both_modes(tmp_path: Path) -> None:
    lobby_png, _, shop_png, _, states = _three_screen_fixture()
    detector = StateDetector(states, template_matcher=PillowTemplateMatcher())
    session = _record_unlabeled(tmp_path, [lobby_png, shop_png], recording_id="rec-unlabeled-01")
    assert session.steps[0].after_state is None

    # Default (strict): fails BEFORE executing the input action.
    strict_adapter = _ScriptedAdapter([shop_png])
    strict = RecordingReplayer(strict_adapter, detector).replay(session.recording_dir)
    assert strict.success is False
    assert strict.failed_step == "tap_play"
    assert strict.steps[0].reason == "missing_expected_after_state"
    assert strict_adapter.actions == []

    # Lenient: executes the action and records the observed post-action state.
    lenient_adapter = _ScriptedAdapter([shop_png])
    lenient = RecordingReplayer(lenient_adapter, detector).replay(
        session.recording_dir, require_expected_after_state=False
    )
    assert lenient.success is True
    assert lenient_adapter.actions == [InputAction.tap(34, 31)]
    assert lenient.steps[0].expected_after_state is None
    assert lenient.steps[0].actual_after_state == "shop"
    assert lenient.steps[0].reason == "step_replayed_unlabeled_after"


def _patch_adb(monkeypatch: pytest.MonkeyPatch, adapter: _ScriptedAdapter) -> None:
    monkeypatch.setattr(cli_module, "AdbBlackBoxAdapter", lambda serial=None, adb_executable="adb": adapter)


def test_cli_record_subcommand_and_spool_isolation(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lobby_png, _, shop_png, _, _ = _three_screen_fixture()
    adapter = _ScriptedAdapter([lobby_png, shop_png, shop_png, shop_png])
    _patch_adb(monkeypatch, adapter)

    out_dir = tmp_path / "cli_recordings"
    code = cli_main(
        [
            "record",
            "--output-dir", str(out_dir),
            "--name", "cli_record",
            "--recording-id", "rec-cli-record",
            "--action", "tap:34,31",
            "--action", "noop",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["recording_id"] == "rec-cli-record"
    assert payload["steps"] == 2
    assert Path(payload["recording_path"]).is_file()
    assert adapter.actions == [InputAction.tap(34, 31)]  # noop is not sent to the device
    assert len(load_recording(payload["recording_dir"]).steps) == 2

    # --output-dir inside --spool-root is rejected before touching the device
    spool = tmp_path / "captures"
    spool.mkdir()
    bad = cli_main(
        ["record", "--output-dir", str(spool / "recs"), "--name", "bad", "--spool-root", str(spool)]
    )
    assert bad == 2
    assert json.loads(capsys.readouterr().err)["error"] == "CheckpointPublishError"
    assert not (spool / "recs").exists()

    # Invalid --action spec is a config error
    bad_action = cli_main(
        ["record", "--output-dir", str(tmp_path / "r2"), "--name", "x", "--action", "tap:1"]
    )
    assert bad_action == 2
    assert json.loads(capsys.readouterr().err)["error"] == "ScenarioConfigError"


def test_cli_replay_allow_unlabeled_after(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lobby_png, _, shop_png, _, _ = _three_screen_fixture()
    session = _record_unlabeled(tmp_path, [lobby_png, shop_png], recording_id="rec-cli-unlabeled")
    draft_out = tmp_path / "draft"
    assert cli_main(["generate-draft", str(session.recording_dir), "--output-dir", str(draft_out),
                     "--crop-size", "24"]) == 0
    capsys.readouterr()
    scenario = str(draft_out / "scenario_draft.json")

    strict_adapter = _ScriptedAdapter([shop_png])
    _patch_adb(monkeypatch, strict_adapter)
    assert cli_main(["replay", str(session.recording_dir), "--scenario", scenario, "--matcher", "pillow"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["steps"][0]["reason"] == "missing_expected_after_state"
    assert strict_adapter.actions == []

    lenient_adapter = _ScriptedAdapter([shop_png])
    _patch_adb(monkeypatch, lenient_adapter)
    code = cli_main(
        ["replay", str(session.recording_dir), "--scenario", scenario, "--matcher", "pillow",
         "--allow-unlabeled-after"]
    )
    assert code == 0
    assert json.loads(capsys.readouterr().out)["success"] is True
    assert lenient_adapter.actions == [InputAction.tap(34, 31)]


def test_agent_router_forwards_record_command(monkeypatch: pytest.MonkeyPatch) -> None:
    import agent.__main__ as router

    seen: list[list[str]] = []
    monkeypatch.setattr(cli_module, "main", lambda argv=None: (seen.append(list(argv or [])) or 0))
    assert router.main(["record", "--output-dir", "o", "--name", "n", "--action", "noop"]) == 0
    assert seen == [["record", "--output-dir", "o", "--name", "n", "--action", "noop"]]
