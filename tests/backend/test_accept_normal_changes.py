"""A clock or a sliding banner is confirmed as normal once; real changes are still reported."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from agent.visual_automation.core.models import Region
from backend.app.errors import DomainError
from backend.app.services import qa_baselines, qa_moving, qa_run_store, qa_step
from tests.backend.test_recording_same_screen_replay import H, W, _Game, _record, _run

BANNER_STEP = 2


class _LiveGame(_Game):
    """The recorded game plus a clock on every screen and a highlight sliding over the second one."""

    def __init__(self, clock: int, slide: int = 0, typo: bool = False, wipe: bool = False) -> None:
        super().__init__()
        self.clock, self.slide, self.typo, self.wipe = clock, slide, typo, wipe

    def png(self) -> bytes:
        img = Image.open(BytesIO(super().png())).convert("RGB")
        draw = ImageDraw.Draw(img)
        draw.rectangle((900 + self.clock * 6, 20, 912 + self.clock * 6, 44), fill=(255, 255, 255))
        if self.taps == BANNER_STEP:
            draw.rectangle((300 + self.slide, 100, 360 + self.slide, 200), fill=(200, 120, 220))
        if self.typo:
            draw.rectangle((1100, 560, 1150, 590), fill=(255, 255, 255))
        if self.wipe:
            draw.rectangle((0, 0, W, H - 200), fill=(90, 90, 90))
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()


@pytest.fixture()
def setup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda _s, _c, **_k: False)
    scenario = _record(tmp_path, _LiveGame(0), ((860, 310), (100, 590), (100, 740)))
    runs = tmp_path / "runs"
    assert _run(scenario, runs, _LiveGame(0), "baseline")["summary"]["status"] == "BASELINE_SAVED"
    return scenario, runs


def test_confirmed_areas_are_left_out_but_new_changes_are_not(setup: tuple[Path, Path]) -> None:
    scenario, runs = setup
    first = _run(scenario, runs, _LiveGame(4, slide=120), "compare")
    assert first["summary"]["screen_changed_steps"] == 3
    assert qa_moving.accept_changes(first["run_id"], runs_root=runs)["accepted_steps"] == [1, 2, 3]

    # The clock shows another time and the highlight stands between the two places seen so far.
    again = _run(scenario, runs, _LiveGame(2, slide=60), "compare")
    assert (again["summary"]["status"], again["summary"]["screen_changed_steps"]) == ("UNCHANGED", 0)
    assert all(s["full_diff"]["moving_regions"] >= 1 for s in again["steps"])

    typo = _run(scenario, runs, _LiveGame(2, slide=60, typo=True), "compare")
    assert typo["summary"]["screen_changed_steps"] == 3
    found = typo["steps"][0]["full_diff"]["changed_regions"]
    assert len(found) == 1 and found[0]["x"] < 1100 and found[0]["x"] + found[0]["width"] > 1150


def test_one_step_only_and_undo(setup: tuple[Path, Path]) -> None:
    scenario, runs = setup
    first = _run(scenario, runs, _LiveGame(4), "compare")
    assert qa_moving.accept_changes(first["run_id"], step_index=1, runs_root=runs)["accepted_steps"] == [1]
    second = _run(scenario, runs, _LiveGame(4), "compare")
    assert [s["full_diff"]["visual_changed"] for s in second["steps"]] == [False, True, True]

    assert qa_moving.clear_accepted_changes(second["run_id"], runs_root=runs)["cleared_steps"] == [1]
    assert _run(scenario, runs, _LiveGame(4), "compare")["summary"]["screen_changed_steps"] == 3


def test_new_and_promoted_baselines_keep_the_confirmed_areas(setup: tuple[Path, Path]) -> None:
    scenario, runs = setup
    first = _run(scenario, runs, _LiveGame(4), "compare")
    qa_moving.accept_changes(first["run_id"], runs_root=runs)
    replaced = _run(scenario, runs, _LiveGame(1), "baseline")
    assert all(s["moving_regions"] for s in replaced["steps"])
    compare = _run(scenario, runs, _LiveGame(3), "compare")
    assert (compare["baseline_run_id"], compare["summary"]["status"]) == (replaced["run_id"], "UNCHANGED")
    promoted = qa_baselines.promote_run_to_baseline(compare["run_id"], runs_root=runs)
    assert [s["moving_regions"] for s in promoted["steps"]] == [s["moving_regions"] for s in replaced["steps"]]


def test_refuses_a_whole_screen_change_and_runs_without_changes(setup: tuple[Path, Path]) -> None:
    scenario, runs = setup
    same = _run(scenario, runs, _LiveGame(0), "compare")
    with pytest.raises(DomainError) as nothing:
        qa_moving.accept_changes(same["run_id"], runs_root=runs)
    assert nothing.value.code == "NO_CHANGES_TO_ACCEPT"
    with pytest.raises(DomainError) as not_compare:
        qa_moving.accept_changes(same["baseline_run_id"], runs_root=runs)
    assert not_compare.value.code == "NOT_A_COMPARE_RUN"

    # A wiped screen also fails state detection, so mark the step as passed to reach the size check.
    wiped = _run(scenario, runs, _LiveGame(0, wipe=True), "compare")
    wiped["steps"][0]["success"] = True
    qa_run_store.write_report(runs / wiped["run_id"], wiped)
    with pytest.raises(DomainError) as too_large:
        qa_moving.accept_changes(wiped["run_id"], runs_root=runs)
    assert too_large.value.code == "CHANGE_TOO_LARGE"


def test_a_header_seen_changing_on_most_steps_counts_for_all() -> None:
    clock, banner = Region(100, 0, 60, 30), Region(300, 200, 400, 200)
    found = {1: (clock,), 2: (banner,), 3: (Region(110, 0, 70, 30),)}
    assert qa_moving._on_most_steps(found, 4) == [(clock, 1), (Region(110, 0, 70, 30), 3)]
    assert qa_moving._on_most_steps(found, 5) == []
    # Clock and banner joined on one screen: this box hid a misspelled item name on another one.
    joined = Region(100, 0, 600, 400)
    assert qa_moving._on_most_steps({1: (joined,), 2: (clock,), 3: (clock,), 4: (clock,)}, 4) == [(clock, 2), (clock, 3), (clock, 4)]


def _capture(clock: int, content: tuple[int, int, int], banner: int | None = None) -> bytes:
    img = Image.new("RGB", (W, H), (10, 14, 44))
    draw = ImageDraw.Draw(img)
    draw.rectangle((900 + clock * 6, 20, 912 + clock * 6, 44), fill=(255, 255, 255))
    draw.rectangle((200, 200, 800, 420), fill=content)
    if banner is not None:
        draw.rectangle((300 + banner, 220, 360 + banner, 400), fill=(255, 255, 255))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _store(runs: Path, run_id: str, mode: str, shots: list[bytes], diffs: list[list[Region]], size=(W, H), **extra) -> str:
    steps = []
    (runs / run_id).mkdir(parents=True)
    for index, (shot, areas) in enumerate(zip(shots, diffs), start=1):
        (runs / run_id / f"s{index}.png").write_bytes(shot)
        steps.append({
            "step_index": index, "name": f"step{index}", "success": True, "screenshot_artifact": f"s{index}.png", "rois": [],
            "full_diff": {"visual_changed": bool(areas), "changed_regions": [a.to_dict() for a in areas]} if mode == "compare" else None,
        })
    qa_run_store.write_report(runs / run_id, {
        "run_id": run_id, "mode": mode, "scenario_filename": "x.yaml", "steps": steps, "summary": {},
        "screen_size": {"width": size[0], "height": size[1]}, **extra,
    })
    return run_id


def test_header_reaches_only_steps_that_show_the_same_thing_there(tmp_path: Path) -> None:
    """Lobby twice (banner), then two other screens; only the clock is on all four."""
    clock, banner = Region(880, 0, 100, 60), Region(280, 200, 200, 220)
    lobby, shop, bag = (120, 40, 160), (40, 90, 60), (90, 60, 30)
    shots = [_capture(1, lobby, 0), _capture(2, lobby, 60), _capture(3, shop), _capture(4, bag)]
    base = _store(tmp_path, "b" * 32, "baseline", shots, [[]] * 4)
    run = _store(tmp_path, "c" * 32, "compare", shots, [[clock, banner], [clock, banner], [], []], baseline_run_id=base)
    assert qa_moving.accept_changes(run, runs_root=tmp_path)["accepted_steps"] == [1, 2, 3, 4]
    stored = [qa_moving.step_moving_regions(s) for s in qa_run_store.read_report(tmp_path / base)["steps"]]
    assert set(stored[0]) == set(stored[1]) == {clock, banner}
    assert stored[2] == stored[3] == (clock,)


def test_refuses_a_run_from_another_screen_size(tmp_path: Path) -> None:
    shots = [_capture(1, (1, 2, 3))]
    base = _store(tmp_path, "b" * 32, "baseline", shots, [[]])
    run = _store(tmp_path, "c" * 32, "compare", shots, [[Region(0, 0, 50, 50)]], size=(2 * W, 2 * H), baseline_run_id=base)
    with pytest.raises(DomainError) as differs:
        qa_moving.accept_changes(run, runs_root=tmp_path)
    assert differs.value.code == "SCREEN_SIZE_DIFFERS"


def test_areas_join_only_when_they_belong_together() -> None:
    clock, gold = Region(100, 10, 60, 30), Region(900, 10, 90, 30)
    assert len(qa_moving._merge([clock, gold], 800)) == 2  # text in one row, far apart
    # A highlight seen at both ends of a banner also passes everything in between.
    assert qa_moving._merge([Region(100, 50, 80, 200), Region(900, 50, 80, 200)], 800) == [Region(100, 50, 880, 200)]
    assert len(qa_moving._merge([Region(100, 50, 80, 200), Region(900, 500, 80, 200)], 800)) == 2


def test_steps_after_a_drag_allow_a_list_a_few_pixels_off(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from backend.app.services import qa_report

    seen: list[bool] = []
    real = qa_report.StepDiffer.add_full_diff

    def spy(self, *args, after_scroll: bool = False, **kwargs) -> None:
        seen.append(after_scroll)
        real(self, *args, after_scroll=after_scroll, **kwargs)

    monkeypatch.setattr(qa_step, "_sleep_cancellable", lambda _s, _c, **_k: False)
    monkeypatch.setattr(qa_report.StepDiffer, "add_full_diff", spy)
    scenario = _record(tmp_path, _LiveGame(0), ((860, 310), (100, 590), (100, 740)))
    text = scenario.read_text(encoding="utf-8")
    import yaml

    data = yaml.safe_load(text)
    x, y = data["steps"][1]["action"]["x"], data["steps"][1]["action"]["y"]
    data["steps"][1]["action"] = {"kind": "swipe", "x": x, "y": y, "x2": x + 10, "y2": y - 300, "duration_ms": 500}
    data["steps"][1].pop("tap_target", None)
    scenario.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    _run(scenario, tmp_path / "runs", _LiveGame(0), "baseline")
    assert seen == [False, True, True]
