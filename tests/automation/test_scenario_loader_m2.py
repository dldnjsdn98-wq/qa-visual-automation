"""M2-2b scenario loader tests: normalized coordinates, reference resolution, ignore regions."""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest

from agent.visual_automation.core.coordinates import (
    ExpectedOrientation,
    NormalizedRegion,
    Region,
    Resolution,
)
from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import ActionKind
from agent.visual_automation.execution.scenario_loader import load_scenario, parse_scenario_dict


def _base(**top: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": "m2",
        "states": [
            {
                "name": "home",
                "anchors": [{"name": "title", "kind": "ocr", "ocr_text": "START"}],
            }
        ],
        "steps": [
            {"name": "s1", "action": {"kind": "noop"}, "expected_after_states": ["home"]}
        ],
    }
    data.update(top)
    return data


def _with_action(action: dict[str, Any]) -> dict[str, Any]:
    data = _base()
    data["steps"][0]["action"] = action
    return data


# --------------------------------------------------------------------------- defaults


def test_omitted_fields_keep_backward_compatible_defaults() -> None:
    spec = parse_scenario_dict(_base())
    assert spec.reference_resolution is None
    assert spec.expected_orientation is ExpectedOrientation.ANY
    assert spec.ignore_regions == ()
    assert spec.states[0].anchors[0].normalized_region is None


def test_null_fields_are_treated_as_omitted() -> None:
    spec = parse_scenario_dict(
        _base(reference_resolution=None, expected_orientation=None, ignore_regions=None)
    )
    assert spec.reference_resolution is None
    assert spec.expected_orientation is ExpectedOrientation.ANY
    assert spec.ignore_regions == ()


# --------------------------------------------------------------------------- top-level fields


def test_parses_reference_resolution_and_orientation() -> None:
    spec = parse_scenario_dict(
        _base(reference_resolution={"width": 1080, "height": 1920}, expected_orientation="portrait")
    )
    assert spec.reference_resolution == Resolution(1080, 1920)
    assert spec.expected_orientation is ExpectedOrientation.PORTRAIT
    assert spec.reference_resolution.matches_orientation(spec.expected_orientation)


@pytest.mark.parametrize("value", ["landscape", "portrait", "any"])
def test_all_orientations_accepted(value: str) -> None:
    assert parse_scenario_dict(_base(expected_orientation=value)).expected_orientation.value == value


@pytest.mark.parametrize("value", ["sideways", "LANDSCAPE ", "", 1, True, ["any"]])
def test_invalid_orientation_rejected(value: Any) -> None:
    with pytest.raises(ScenarioConfigError, match="expected_orientation"):
        parse_scenario_dict(_base(expected_orientation=value))


@pytest.mark.parametrize(
    "value",
    [
        {"width": 0, "height": 100},
        {"width": 100},
        {"width": 100, "height": 100, "dpi": 3},
        {"width": 100.0, "height": 100},
        [1080, 1920],
        "1080x1920",
    ],
)
def test_invalid_reference_resolution_rejected(value: Any) -> None:
    with pytest.raises(ScenarioConfigError, match="reference_resolution"):
        parse_scenario_dict(_base(reference_resolution=value))


def test_parses_ignore_regions_in_all_explicit_forms() -> None:
    spec = parse_scenario_dict(
        _base(
            ignore_regions=[
                {"x": 0, "y": 0, "width": 100, "height": 40},
                {"x": 0, "y": 0, "width": 10, "height": 10, "normalized": False},
                {"x": 0.9, "y": 0.0, "width": 0.1, "height": 0.05, "normalized": True},
                {"x": 0, "y": 0, "width": 1, "height": 1, "normalized": True},
                {"region": {"x": 5, "y": 6, "width": 7, "height": 8}},
                {"normalized_region": {"x": 0.25, "y": 0.5, "width": 0.5, "height": 0.25}},
            ]
        )
    )
    assert spec.ignore_regions == (
        Region(0, 0, 100, 40),
        Region(0, 0, 10, 10),
        NormalizedRegion(0.9, 0.0, 0.1, 0.05),
        NormalizedRegion(0.0, 0.0, 1.0, 1.0),
        Region(5, 6, 7, 8),
        NormalizedRegion(0.25, 0.5, 0.5, 0.25),
    )
    assert spec.resolve_ignore_regions(Resolution(200, 200))[2] == Region(180, 0, 20, 10)


@pytest.mark.parametrize(
    "bad",
    [
        "0,0,10,10",
        [[0, 0, 10, 10]],
        [{"x": 0, "y": 0, "width": 10}],
        [{"x": 0, "y": 0, "width": 0, "height": 10}],
        [{"x": -1, "y": 0, "width": 10, "height": 10}],
        [{"x": 0.1, "y": 0.1, "width": 0.2, "height": 0.2}],  # floats need normalized: true
        [{"x": 0, "y": 0, "width": 10, "height": 10, "normalized": "yes"}],
        [{"x": 0, "y": 0, "width": 10, "height": 10, "colour": "red"}],
        [{"x": 0.5, "y": 0.0, "width": 0.6, "height": 0.1, "normalized": True}],  # x + w > 1
        [{"x": 0, "y": 0, "width": 2, "height": 1, "normalized": True}],
        [{"region": {"x": 0, "y": 0, "width": 1, "height": 1},
          "normalized_region": {"x": 0, "y": 0, "width": 1, "height": 1}}],
        [{"region": {"x": 0, "y": 0, "width": 1, "height": 1}, "normalized": True}],
        [{"region": None}],
        [{"region": "0,0,1,1"}],
        [{"normalized_region": {"x": 0, "y": 0, "width": 0.5}}],
        [{"normalized_region": {"x": 0, "y": 0, "width": 0.5, "height": 0.5, "z": 1}}],
    ],
)
def test_malformed_ignore_regions_rejected(bad: Any) -> None:
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(_base(ignore_regions=bad))


def test_pixel_ignore_region_outside_reference_resolution_rejected() -> None:
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(
            _base(
                reference_resolution={"width": 100, "height": 100},
                ignore_regions=[{"x": 200, "y": 0, "width": 10, "height": 10}],
            )
        )


# --------------------------------------------------------------------------- actions


def test_normalized_tap_and_swipe() -> None:
    tap = parse_scenario_dict(_with_action({"kind": "tap", "nx": 0.5, "ny": 1})).steps[0].action
    assert tap.kind is ActionKind.TAP and tap.is_normalized
    assert (tap.nx, tap.ny) == (0.5, 1.0) and tap.x is None
    assert tap.resolve_for_resolution(Resolution(1000, 500)).to_dict() == {"kind": "tap", "x": 500, "y": 499}

    swipe = parse_scenario_dict(
        _with_action({"kind": "swipe", "nx": 0.1, "ny": 0.5, "nx2": 0.9, "ny2": 0.5, "duration_ms": 250})
    ).steps[0].action
    assert swipe.kind is ActionKind.SWIPE and swipe.is_normalized
    resolved = swipe.resolve_for_resolution(Resolution(1000, 2000))
    assert (resolved.x, resolved.y, resolved.x2, resolved.y2, resolved.duration_ms) == (100, 1000, 900, 1000, 250)


def test_pixel_tap_and_swipe_still_supported() -> None:
    tap = parse_scenario_dict(_with_action({"kind": "tap", "x": 10, "y": 20})).steps[0].action
    assert (tap.x, tap.y) == (10, 20) and not tap.is_normalized
    swipe = parse_scenario_dict(
        _with_action({"kind": "swipe", "x": 1, "y": 2, "x2": 3, "y2": 4})
    ).steps[0].action
    assert (swipe.x, swipe.y, swipe.x2, swipe.y2) == (1, 2, 3, 4)


@pytest.mark.parametrize(
    "action",
    [
        {"kind": "tap", "nx": 0.5},
        {"kind": "tap", "nx": 1.5, "ny": 0.5},
        {"kind": "tap", "nx": 0.5, "ny": 0.5, "x": 1},
        {"kind": "tap", "nx": True, "ny": 0.5},
        {"kind": "tap", "nx": "0.5", "ny": 0.5},
        {"kind": "tap", "nx": 0.5, "ny": 0.5, "nx2": 0.1},
        {"kind": "swipe", "nx": 0.1, "ny": 0.1, "nx2": 0.2},
        {"kind": "swipe", "nx": 0.1, "ny": 0.1, "nx2": 0.2, "ny2": 0.2, "x2": 3},
        {"kind": "keyevent", "keycode": "KEYCODE_BACK", "nx": 0.5},
        {"kind": "noop", "ny": 0.5},
    ],
)
def test_invalid_normalized_actions_rejected(action: dict[str, Any]) -> None:
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(_with_action(action))


# --------------------------------------------------------------------------- anchors & watch regions


def test_normalized_anchor_region() -> None:
    data = _base()
    data["states"][0]["anchors"][0]["normalized_region"] = {"x": 0.25, "y": 0.0, "width": 0.5, "height": 0.2}
    anchor = parse_scenario_dict(data).states[0].anchors[0]
    assert anchor.region is None
    assert anchor.normalized_region == NormalizedRegion(0.25, 0.0, 0.5, 0.2)
    assert anchor.resolve_region(Resolution(400, 1000)) == Region(100, 0, 200, 200)


@pytest.mark.parametrize(
    "anchor_patch",
    [
        {"normalized_region": {"x": 0.5, "y": 0, "width": 0.6, "height": 0.1}},
        {"normalized_region": {"x": 0, "y": 0, "width": 0.5}},
        {"normalized_region": "0,0,1,1"},
        {
            "normalized_region": {"x": 0, "y": 0, "width": 0.5, "height": 0.5},
            "region": {"x": 0, "y": 0, "width": 5, "height": 5},
        },
    ],
)
def test_invalid_normalized_anchor_rejected(anchor_patch: dict[str, Any]) -> None:
    data = _base()
    data["states"][0]["anchors"][0].update(anchor_patch)
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(data)


def test_normalized_and_pixel_watch_regions() -> None:
    data = _base()
    data["steps"][0]["watch_regions"] = [
        {"name": "gold", "normalized_region": {"x": 0.5, "y": 0.0, "width": 0.5, "height": 0.1}},
        {"name": "hp", "region": {"x": 1, "y": 2, "width": 3, "height": 4}},
    ]
    gold, hp = parse_scenario_dict(data).steps[0].watch_regions
    assert gold.region is None and gold.normalized_region == NormalizedRegion(0.5, 0.0, 0.5, 0.1)
    assert gold.resolve_region(Resolution(1920, 1080)) == Region(960, 0, 960, 108)
    assert hp.region == Region(1, 2, 3, 4) and hp.normalized_region is None


@pytest.mark.parametrize(
    "watch",
    [
        {"name": "none"},
        {"name": "both", "region": {"x": 0, "y": 0, "width": 1, "height": 1},
         "normalized_region": {"x": 0, "y": 0, "width": 0.1, "height": 0.1}},
        {"name": "bad", "normalized_region": {"x": 0, "y": 0, "width": 0, "height": 0.1}},
        {"name": "bad2", "normalized_region": [0, 0, 0.1, 0.1]},
    ],
)
def test_invalid_watch_regions_rejected(watch: dict[str, Any]) -> None:
    data = _base()
    data["steps"][0]["watch_regions"] = [watch]
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(data)


# --------------------------------------------------------------------------- file round trip


def test_load_scenario_file_with_all_m2_fields(tmp_path) -> None:
    data = _base(
        reference_resolution={"width": 1920, "height": 1080},
        expected_orientation="landscape",
        ignore_regions=[{"normalized_region": {"x": 0, "y": 0, "width": 1, "height": 0.05}}],
    )
    data["steps"][0]["action"] = {"kind": "tap", "nx": 0.5, "ny": 0.5}
    data["steps"][0]["watch_regions"] = [
        {"name": "score", "normalized_region": {"x": 0.8, "y": 0, "width": 0.2, "height": 0.1}}
    ]
    path = tmp_path / "m2.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    original = copy.deepcopy(data)
    spec = load_scenario(path)
    assert spec.reference_resolution == Resolution(1920, 1080)
    assert spec.expected_orientation is ExpectedOrientation.LANDSCAPE
    assert spec.resolve_ignore_regions(Resolution(960, 540)) == (Region(0, 0, 960, 27),)
    assert spec.steps[0].action.is_normalized
    assert spec.steps[0].watch_regions[0].resolve_region(Resolution(960, 540)) == Region(768, 0, 192, 54)
    assert data == original  # parsing does not mutate input
