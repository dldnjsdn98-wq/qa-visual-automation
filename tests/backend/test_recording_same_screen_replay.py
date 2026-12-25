"""A recording that taps twice on one screen must replay (found on a real tablet)."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from agent.visual_automation.adapters import ExternalGameAdapterBase
from agent.visual_automation.core.models import AdapterCapabilities, Frame, InputAction, PollingPolicy
from agent.visual_automation.execution.runner import ScenarioRunner
from agent.visual_automation.execution.scenario_loader import load_scenario
from agent.visual_automation.vision.detector import StateDetector
from agent.visual_automation.vision.matching import create_default_matcher
from backend.app.services import qa_runner, qa_step, recorder, recording_media

W, H = 1280, 800


def _png(screen: str) -> bytes:
    """lobby: four buttons. shop / shop_bought: same middle, only a far corner differs."""
    img = Image.new("RGB", (W, H), (10, 14, 44))
    draw = ImageDraw.Draw(img)
    if screen == "lobby":
        for x in (220, 660):
            for y in (240, 440):
                draw.rectangle((x, y, x + 400, y + 140), fill=(255, 210, 60))
    else:
        for x in range(500, 780, 24):
            draw.rectangle((x, 330, x + 11, 470), fill=(70, 220, 140))
        if screen == "popup":  # too small to count as another screen, so the shop anchor stays visible
            for x in range(150, 320, 40):
                draw.rectangle((x, 570, x + 19, 740), fill=(255, 255, 255))
        bought = screen == "shop_bought"
        draw.rectangle((40, 560, 160, 620), fill=(90, 96, 130) if bought else (255, 210, 60))
        draw.line((60, 575, 140, 605), fill=(0, 0, 0), width=5)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class _Game(ExternalGameAdapterBase):
    """Black-box fake game: lobby -> shop -> bought -> lobby."""

    FLOW = ("lobby", "shop", "shop_bought", "lobby")

    def __init__(self) -> None:
        self.taps = 0

    adapter_id = "fake-game"
    capabilities = AdapterCapabilities(adapter_kind="fake_blackbox", black_box_only=True)

    def list_devices(self):
        return ()

    def png(self) -> bytes:
        return _png(self.FLOW[self.taps])

    def capture_screenshot(self) -> Frame:
        return Frame(image_bytes=self.png(), width=W, height=H)

    def perform_action(self, action: InputAction) -> None:
        self.taps += 1


class _PopupGame(_Game):
    FLOW = ("lobby", "shop", "popup")


class _MissedTapGame(_PopupGame):
    """The second tap does nothing, so the shop stays on screen."""

    def perform_action(self, action: InputAction) -> None:
        self.taps = 1


def _record(tmp_path: Path, game: _Game, taps: tuple[tuple[int, int], ...]) -> Path:
    roots = {"recordings_root": tmp_path / "recordings"}
    rec = recorder.start_recording(
        serial="DEV", name="상점 구매", background_capture=False,
        capture_fn=lambda _s: (game.png(), W, H), send_fn=lambda _s, a: game.perform_action(a) or {"ok": True}, **roots,
    )
    rec_id = rec["recording_id"]
    for x, y in taps:
        recorder.record_action(recording_id=rec_id, action=InputAction.tap(x, y), settle_ms=0)
    recorder.stop_recording(rec_id)
    scen_root = tmp_path / "scenarios"
    recorder.export_recording_to_scenario(rec_id, filename="shop.yaml", scenarios_root=scen_root, **roots)
    return scen_root / "shop.yaml"


@pytest.fixture()
def scenario(tmp_path: Path) -> Path:
    return _record(tmp_path, _Game(), ((860, 310), (100, 590), (100, 740)))


def test_export_lists_every_state_that_shows_on_the_same_screen(scenario: Path) -> None:
    spec = load_scenario(scenario)
    assert [step.expected_after_states for step in spec.steps] == [
        ("screen_01", "screen_02"),
        ("screen_02", "screen_01"),
        ("screen_03",),
    ]


def test_export_remembers_the_recorded_app(tmp_path: Path) -> None:
    game = _Game()
    roots = {"recordings_root": tmp_path / "recordings"}
    rec = recorder.start_recording(
        serial="DEV", name="앱", package_name="com.example.game", background_capture=False,
        capture_fn=lambda _s: (game.png(), W, H), send_fn=lambda _s, _a: {"ok": True}, **roots,
    )
    recorder.record_action(recording_id=rec["recording_id"], action=InputAction.tap(10, 10), settle_ms=0)
    recorder.stop_recording(rec["recording_id"])
    recorder.export_recording_to_scenario(
        rec["recording_id"], filename="app.yaml", scenarios_root=tmp_path / "scenarios", **roots
    )
    assert load_scenario(tmp_path / "scenarios" / "app.yaml").app_id == "com.example.game"


def test_same_screen_recording_replays_to_the_end(
    scenario: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    waits: list[float] = []
    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda s, _c, **_k: waits.append(s) or False)
    monkeypatch.setattr(qa_runner, "SAME_SCREEN_SETTLE_S", 0.4321)  # never equal to a recorded delay
    game = _Game()
    report = qa_runner.execute_qa_run(
        serial="DEV", scenario_filename="shop.yaml", mode="baseline", run_ocr=False,
        adapter=game, scenarios_root=scenario.parent, runs_root=tmp_path / "runs",
    )
    assert report["summary"]["passed_steps"] == 3, report["steps"]
    assert [s["detected_state"] for s in report["steps"]] == ["screen_01", "screen_02", "screen_03"]
    # Only the second tap stays on the screen it started from, so only it settles first.
    assert waits.count(qa_runner.SAME_SCREEN_SETTLE_S) == 1


def test_tie_with_an_unexpected_state_stays_uncertain(scenario: Path) -> None:
    spec = load_scenario(scenario)
    game = _Game()
    game.taps = 1
    runner = ScenarioRunner(
        game,
        StateDetector(spec.states, template_matcher=create_default_matcher(), ambiguity_margin=spec.ambiguity_margin),
    )
    policy = PollingPolicy(timeout_s=1.0, interval_s=0.01, max_attempts=1)
    only_one = runner.poll_for_state(("screen_01",), policy)
    assert not only_one.matched
    assert only_one.last_detection.reason == "ambiguous_states"
    assert set(only_one.last_detection.tied_candidates) == {"screen_01", "screen_02"}
    assert runner.poll_for_state(("screen_01", "screen_02"), policy).matched


# ---------------------------------------------------------------------------
# A wrong word is a tiny share of the screen, but it is still a change.
# ---------------------------------------------------------------------------

class _TypoGame(_Game):
    def png(self) -> bytes:
        img = Image.open(BytesIO(super().png())).convert("RGB")
        draw = ImageDraw.Draw(img)
        for x in range(1000, 1060, 8):
            draw.line((x, 60, x + 5, 82), fill=(255, 255, 255), width=2)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()


def _run(scenario: Path, runs: Path, game: _Game, mode: str) -> dict:
    return qa_runner.execute_qa_run(
        serial="DEV", scenario_filename="shop.yaml", mode=mode, run_ocr=False,
        adapter=game, scenarios_root=scenario.parent, runs_root=runs,
    )


def test_small_local_change_is_reported_and_an_identical_run_is_not(
    scenario: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda _s, _c, **_k: False)
    runs = tmp_path / "runs"
    _run(scenario, runs, _Game(), "baseline")

    same = _run(scenario, runs, _Game(), "compare")
    assert (same["summary"]["status"], same["summary"]["headline"]) == ("UNCHANGED", "기존과 동일: 변경 사항 없음")

    typo = _run(scenario, runs, _TypoGame(), "compare")
    assert typo["summary"]["passed_steps"] == 3
    # The frame as a whole still looks 99% alike, which used to read as "no change".
    assert all(s["full_diff"]["visual_similarity"] > 0.99 for s in typo["steps"])
    assert typo["summary"]["status"] == "CHANGED"
    assert typo["summary"]["headline"] == "기존과 달라진 점: 화면이 달라진 스텝 3개"


def test_ignored_region_hides_a_local_change() -> None:
    from agent.visual_automation.core.models import Region
    from agent.visual_automation.vision import compute_visual_diff

    base, typo = _Game().png(), _TypoGame().png()
    assert compute_visual_diff(base, typo).peak_tile_changed_ratio >= 0.08
    masked = compute_visual_diff(base, typo, ignore_regions=(Region(990, 50, 90, 45),))
    assert masked.peak_tile_changed_ratio == 0.0


# ---------------------------------------------------------------------------
# A lookalike seen on its own means the tap did not work.
# ---------------------------------------------------------------------------

def test_previous_screen_behind_a_popup_only_excuses_a_tie(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda _s, _c, **_k: False)
    popup = _record(tmp_path, _PopupGame(), ((860, 310), (100, 590)))
    steps = load_scenario(popup).steps
    assert [(s.expected_after_states, s.tie_states) for s in steps] == [
        (("screen_01",), ()),
        (("screen_02",), ("screen_01",)),
    ]
    text = popup.read_text(encoding="utf-8").replace("timeout_s: 8.0", "timeout_s: 0.3").replace("interval_s: 0.5", "interval_s: 0.05")
    popup.write_text(text, encoding="utf-8")

    good = _run(popup, tmp_path / "runs", _PopupGame(), "baseline")
    assert [s["detected_state"] for s in good["steps"]] == ["screen_01", "screen_02"]

    missed = _run(popup, tmp_path / "runs", _MissedTapGame(), "baseline")
    assert [s["success"] for s in missed["steps"]] == [True, False]
    assert missed["summary"]["status"] == "FAILED"


# ---------------------------------------------------------------------------
# A fixed header is on every screen, so it must not be what tells screens apart (found on a real iPad).
# ---------------------------------------------------------------------------

class _HeaderGame(_Game):
    """Bright, detailed header on every screen; the calmer content below is what changes."""

    FLOW = ("home", "shop", "bag", "quest")
    CONTENT = {"home": (120, 320), "shop": (720, 320), "bag": (120, 560), "quest": (720, 560)}

    def png(self) -> bytes:
        img = Image.new("RGB", (W, H), (10, 14, 44))
        draw = ImageDraw.Draw(img)
        for x in range(120, 1100, 30):
            draw.rectangle((x, 100, x + 14, 220), fill=(255, 255, 255))
        x, y = self.CONTENT[self.FLOW[self.taps]]
        for step in range(0, 400, 40):
            draw.rectangle((x + step, y, x + step + 20, y + 180), fill=(120, 130, 170))
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()


class _DeadBagButton(_HeaderGame):
    FLOW = ("home", "shop", "shop", "quest")


def test_screens_sharing_a_header_are_told_apart(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda _s, _c, **_k: False)
    path = _record(tmp_path, _HeaderGame(), ((200, 700), (400, 700), (600, 700)))
    assert [(s.expected_after_states, s.tie_states) for s in load_scenario(path).steps] == [
        (("screen_01",), ()),
        (("screen_02",), ()),
        (("screen_03",), ()),
    ]
    text = path.read_text(encoding="utf-8").replace("timeout_s: 8.0", "timeout_s: 0.3").replace("interval_s: 0.5", "interval_s: 0.05")
    path.write_text(text, encoding="utf-8")

    good = _run(path, tmp_path / "runs", _HeaderGame(), "baseline")
    assert good["summary"]["passed_steps"] == 3, good["steps"]
    dead = _run(path, tmp_path / "runs", _DeadBagButton(), "baseline")
    assert [s["success"] for s in dead["steps"]][:2] == [True, False]


def test_anchor_prefers_text_over_a_bold_dialog_corner(tmp_path: Path) -> None:
    """Every dialog has the same corner, so the text inside it must identify the screen (found on a real iPad)."""
    paths = []
    for name, dialog in (("dialog", True), ("plain", False)):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        if dialog:
            draw = ImageDraw.Draw(img)
            draw.rectangle((320, 240, 960, 560), fill=(255, 255, 255))
            for y in range(360, 440, 16):
                for x in range(540, 740, 18):
                    draw.rectangle((x, y, x + 8, y + 7), fill=(60, 60, 60))
        paths.append(tmp_path / f"{name}.png")
        img.save(paths[-1])
    region = recording_media.distinct_anchor_regions(paths, [[], []])[0]
    assert 320 < region.x and region.right < 960 and 240 < region.y and region.bottom < 560
    assert region.x < 740 and region.right > 540 and region.y < 440 and region.bottom > 360


def test_anchor_avoids_a_pattern_that_only_moved_on_the_other_screen(tmp_path: Path) -> None:
    """A scrolled list repeats its cards a few pixels off; replay searches nearby, so those cards are poor anchors."""
    paths = []
    for name, shift, unique in (("top", 0, False), ("scrolled", 24, True)):
        img = Image.new("RGB", (W, H), (0, 0, 0))
        draw = ImageDraw.Draw(img)
        for y in range(120 + shift, 420 + shift, 16):  # the denser, repeating part
            for x in range(100, 600, 18):
                draw.rectangle((x, y, x + 8, y + 7), fill=(255, 255, 255))
        if unique:
            for i, x in enumerate(range(800, 1100, 30)):
                draw.rectangle((x, 290 + (i * 37) % 60, x + 14, 360 + (i * 53) % 70), fill=(255, 255, 255))
        paths.append(tmp_path / f"{name}.png")
        img.save(paths[-1])
    region = recording_media.distinct_anchor_regions(paths, [[], []])[1]
    assert region.right > 800
