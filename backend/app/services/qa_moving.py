"""Parts of a screen that are expected to change (clock, banner animation), kept per baseline step.

Responsibility: turn the changed areas of a compare run the user confirmed as normal into
``moving_regions`` of the matching baseline steps, in baseline pixels. Later compare runs leave
those areas out. They live with the baseline because their place depends on that device's screen,
and per step so that an area on one screen never hides a change on another.

Change here: how confirmed areas are merged, the size limit, what a new baseline inherits.
"""
from __future__ import annotations

import io
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops

from agent.visual_automation.core.coordinates import Resolution
from agent.visual_automation.core.models import Region
from backend.app.errors import DomainError
from backend.app.services import qa_run_store
from backend.app.services.qa_baselines import _match_baseline_step, _resolve_baseline

__all__ = ["accept_changes", "clear_accepted_changes", "inherit_moving_regions", "step_moving_regions"]

# Above this share of the screen the screen itself changed; a new baseline is the right answer.
MAX_MOVING_SHARE = 0.35
# Areas at least this tall are pictures, not text: two in the same rows are one thing sliding across.
TALL_SHARE = 0.15
# Two baseline crops differing in fewer pixels show the same element (a clock at another second).
SAME_LOOK_SHARE = 0.2


def step_moving_regions(step: dict[str, Any] | None) -> tuple[Region, ...]:
    """Valid ``moving_regions`` of a stored step (a hand-edited report must not crash a run)."""
    regions: list[Region] = []
    raw = (step or {}).get("moving_regions")
    for item in raw if isinstance(raw, list) else []:
        try:
            regions.append(Region(item["x"], item["y"], item["width"], item["height"]))
        except Exception:  # noqa: BLE001
            continue
    return tuple(regions)


def _joined(a: Region, b: Region, tall: float) -> Region | None:
    """One region for two that overlap, or that sit side by side in the same rows.

    Text (a clock) joins only its close neighbours, so other values in that row stay compared.
    """
    x, y = min(a.x, b.x), min(a.y, b.y)
    union = Region(x, y, max(a.right, b.right) - x, max(a.bottom, b.bottom) - y)
    if union.width < a.width + b.width and union.height < a.height + b.height:
        return union
    shared_rows = min(a.bottom, b.bottom) - max(a.y, b.y)
    gap = union.width - a.width - b.width
    near = gap <= 2 * min(a.width, b.width) or min(a.height, b.height) >= tall
    if shared_rows >= 0.7 * union.height and near:
        return union
    return None


def _merge(regions: list[Region], screen_height: int) -> list[Region]:
    tall = TALL_SHARE * screen_height
    merged: list[Region] = []
    for region in regions:
        index = 0
        while index < len(merged):
            union = _joined(merged[index], region, tall)
            if union is None:
                index += 1
            else:
                region = union
                merged.pop(index)
                index = 0  # the larger region may now reach earlier ones
        merged.append(region)
    return merged


def _on_most_steps(found: dict[int, tuple[Region, ...]], total: int) -> list[tuple[Region, int]]:
    """``(area, step)`` that changed at the same place on at least half of the steps: a clock in a header.

    Same place means about the same box. A larger area that merely includes the clock (clock and
    banner of one screen joined) must not spread: it would hide real changes on the other screens.
    """

    def same_place(a: Region, b: Region) -> bool:
        width = min(a.right, b.right) - max(a.x, b.x)
        height = min(a.bottom, b.bottom) - max(a.y, b.y)
        if width <= 0 or height <= 0:
            return False
        return 2 * width * height >= a.width * a.height + b.width * b.height - width * height

    return [
        (area, index)
        for index, areas in found.items()
        for area in areas
        if total >= 4 and 2 * sum(any(same_place(area, o) for o in others) for others in found.values()) >= total
    ]


def _open_gray(png: bytes | None) -> Image.Image | None:
    if png is None:
        return None
    try:
        with Image.open(io.BytesIO(png)) as raw:
            return raw.convert("L")
    except Exception:  # noqa: BLE001 - a damaged capture is no evidence
        return None


def _looks_same(a: Image.Image | None, b: Image.Image | None, area: Region) -> bool:
    """Whether two baseline screens show the same element in ``area``."""
    if a is None or b is None or a.size != b.size:
        return False
    box = (area.x, area.y, area.right, area.bottom)
    histogram = ImageChops.difference(a.crop(box), b.crop(box)).histogram()
    return sum(histogram[13:]) <= SAME_LOOK_SHARE * area.width * area.height


def _load_compare(root: Path, run_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """The compare run and the baseline it was compared against."""
    run = qa_run_store.load_run(root, run_id)
    if run.get("mode") != "compare" or not run.get("baseline_run_id"):
        raise DomainError(409, "NOT_A_COMPARE_RUN", "Only compare runs have changes to accept", field="run_id", reason="mode is not compare")
    baseline_id = str(run["baseline_run_id"])
    qa_run_store.check_run_id(baseline_id)
    baseline = qa_run_store.read_report(root / baseline_id)
    if baseline is None or baseline_id in qa_run_store.CLEANUP_IN_PROGRESS:
        raise DomainError(404, "BASELINE_NOT_FOUND", "Baseline run not found", field="baseline_run_id", reason="not found")
    return run, baseline


def accept_changes(
    run_id: str,
    *,
    step_index: int | None = None,
    project_slug: str | None = None,
    runs_root: str | Path | None = None,
) -> dict[str, Any]:
    """Leave this run's changed areas out of later comparisons with the same baseline.

    When the whole run is confirmed, an area that changed on most steps also counts for the other
    steps whose baseline shows the same thing there; screens with other content stay compared.
    """
    qa_run_store.check_run_id(run_id)
    root = qa_run_store.root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    with qa_run_store.BASELINE_LOCK:
        run, baseline = _load_compare(root, run_id)
        size = qa_run_store.report_screen_size(baseline)
        if size is None or qa_run_store.report_screen_size(run) != size:
            # Resizing leaves noise around every edge; remembering it would hide real changes.
            raise DomainError(
                409, "SCREEN_SIZE_DIFFERS", "Changes can only be accepted on the baseline's screen size",
                field="run_id", reason="screen size differs from the baseline",
            )
        screen_area, screen_height = size["width"] * size["height"], size["height"]
        steps = [s for s in run.get("steps") or [] if isinstance(s, dict) and s.get("success")]
        found: dict[int, tuple[Region, ...]] = {}
        for step in steps:
            diff = step.get("full_diff") or {}
            areas = step_moving_regions({"moving_regions": diff.get("changed_regions")})
            if diff.get("visual_changed") and areas and step_index in (None, step["step_index"]):
                found[step["step_index"]] = areas
        header = _on_most_steps(found, len(steps)) if step_index is None else []
        targets = {
            s["step_index"]: _match_baseline_step(baseline.get("steps") or [], s["step_index"], s["name"]) for s in steps
        }
        baseline_dir = root / str(baseline["run_id"])
        screens = {
            index: _open_gray(qa_run_store.read_artifact(baseline_dir, (target or {}).get("screenshot_artifact")))
            for index, target in targets.items()
            if header
        }
        accepted: list[int] = []
        for step in steps:
            index = step["step_index"]
            target = targets[index]
            new = [
                *found.get(index, ()),
                *(area for area, source in header if _looks_same(screens[index], screens[source], area)),
            ]
            if target is None or not new:
                continue
            regions = _merge([*step_moving_regions(target), *new], screen_height)
            if sum(r.width * r.height for r in regions) > MAX_MOVING_SHARE * screen_area:
                raise DomainError(
                    409, "CHANGE_TOO_LARGE", "The changed area is too large to leave out; save a new baseline instead",
                    field="step_index", reason=f"step {step['step_index']} changed on most of the screen",
                )
            target["moving_regions"] = [r.to_dict() for r in regions]
            accepted.append(index)
        if not accepted:
            raise DomainError(409, "NO_CHANGES_TO_ACCEPT", "This run has no full-screen changes to accept", field="run_id", reason="no changed areas")
        qa_run_store.write_report(root / str(baseline["run_id"]), baseline)
    return {"run_id": run_id, "baseline_run_id": baseline["run_id"], "accepted_steps": accepted}


def clear_accepted_changes(
    run_id: str, *, project_slug: str | None = None, runs_root: str | Path | None = None
) -> dict[str, Any]:
    """Compare every part of the screen again for this run's baseline."""
    qa_run_store.check_run_id(run_id)
    root = qa_run_store.root_for(runs_root, project_slug, kind="QA_RUNS", create=False)
    with qa_run_store.BASELINE_LOCK:
        _, baseline = _load_compare(root, run_id)
        cleared = [
            s["step_index"] for s in baseline.get("steps") or [] if isinstance(s, dict) and s.pop("moving_regions", None)
        ]
        if cleared:
            qa_run_store.write_report(root / str(baseline["run_id"]), baseline)
    return {"run_id": run_id, "baseline_run_id": baseline["run_id"], "cleared_steps": cleared}


def inherit_moving_regions(
    root: Path,
    scenario_filename: str,
    platform: str,
    screen_size: dict[str, int] | None,
    steps: list[dict[str, Any]],
) -> None:
    """Give a new baseline's steps the confirmed areas of the one it replaces (same screen size only)."""
    if screen_size is None:
        return
    try:
        _, previous = _resolve_baseline(
            root, scenario_filename, None, platform, target_screen_size=Resolution(**screen_size)
        )
    except DomainError:
        return  # first baseline
    if qa_run_store.report_screen_size(previous) != screen_size:
        return
    for step in steps:
        old = _match_baseline_step(previous.get("steps") or [], step["step_index"], step["name"])
        regions = step_moving_regions(old)
        if regions:
            step["moving_regions"] = [r.to_dict() for r in regions]
