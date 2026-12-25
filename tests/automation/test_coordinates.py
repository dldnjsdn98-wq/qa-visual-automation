"""Unit tests for resolution-independent coordinates (M2-2a).

Covers agent/visual_automation/core/coordinates.py and the coordinate-related
extensions in agent/visual_automation/core/models.py. Pure stdlib math, no device.
"""
from __future__ import annotations

import math

import pytest

from agent.visual_automation.core import models
from agent.visual_automation.core.coordinates import (
    ExpectedOrientation,
    NormalizedPoint,
    NormalizedRegion,
    Region,
    Resolution,
    align_logical_size,
    map_screenshot_point_to_logical,
    scale_pixel_point,
    scale_pixel_region,
)
from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import (
    ActionKind,
    AnchorKind,
    AnchorSpec,
    InputAction,
    ScenarioSpec,
    ScenarioStep,
    StateSpec,
    WatchRegionSpec,
)

BAD_UNIT_VALUES = [True, False, float("nan"), float("inf"), -float("inf"), -0.1, 1.1, "0.5", None]


# --------------------------------------------------------------------------- (a) Resolution


def test_models_reexports_coordinate_region() -> None:
    assert models.Region is Region


@pytest.mark.parametrize(
    ("width", "height", "orientation", "landscape", "portrait"),
    [
        (1920, 1080, "landscape", True, False),
        (1080, 1920, "portrait", False, True),
        (100, 100, "square", False, False),
    ],
)
def test_resolution_orientation(width: int, height: int, orientation: str, landscape: bool, portrait: bool) -> None:
    res = Resolution(width, height)
    assert res.orientation == orientation
    assert res.is_landscape is landscape
    assert res.is_portrait is portrait
    assert res.aspect_ratio == pytest.approx(width / height)


def test_resolution_matches_orientation() -> None:
    portrait, landscape, square = Resolution(1080, 1920), Resolution(1920, 1080), Resolution(500, 500)
    assert portrait.matches_orientation(ExpectedOrientation.PORTRAIT)
    assert not portrait.matches_orientation(ExpectedOrientation.LANDSCAPE)
    assert landscape.matches_orientation(ExpectedOrientation.LANDSCAPE)
    assert not landscape.matches_orientation(ExpectedOrientation.PORTRAIT)
    for res in (portrait, landscape, square):
        assert res.matches_orientation(ExpectedOrientation.ANY)
    assert not square.matches_orientation(ExpectedOrientation.PORTRAIT)
    assert not square.matches_orientation(ExpectedOrientation.LANDSCAPE)
    with pytest.raises(ScenarioConfigError):
        portrait.matches_orientation("portrait")  # type: ignore[arg-type]


def test_resolution_swapped_and_dict_roundtrip() -> None:
    res = Resolution(1179, 2556)
    assert res.swapped() == Resolution(2556, 1179)
    assert res.swapped().swapped() == res
    assert res.to_dict() == {"width": 1179, "height": 2556}
    assert Resolution.from_dict(res.to_dict()) == res


@pytest.mark.parametrize(
    "data",
    [
        {"width": 100},
        {"width": 100, "height": 200, "depth": 3},
        [100, 200],
        "100x200",
        {"width": True, "height": 200},
        {"width": 100, "height": 0},
    ],
)
def test_resolution_from_dict_rejects_bad_input(data: object) -> None:
    with pytest.raises(ScenarioConfigError):
        Resolution.from_dict(data)  # type: ignore[arg-type]


@pytest.mark.parametrize("value", [True, False, 0, -1, 1.0, 1920.5, "1920", None])
def test_resolution_rejects_non_positive_or_non_int(value: object) -> None:
    with pytest.raises(ScenarioConfigError):
        Resolution(value, 100)  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        Resolution(100, value)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (b) NormalizedPoint / NormalizedRegion


@pytest.mark.parametrize("value", BAD_UNIT_VALUES)
def test_normalized_point_rejects_invalid(value: object) -> None:
    with pytest.raises(ScenarioConfigError):
        NormalizedPoint(value, 0.5)  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        NormalizedPoint(0.5, value)  # type: ignore[arg-type]


def test_normalized_point_accepts_int_bounds_as_float() -> None:
    point = NormalizedPoint(0, 1)
    assert (point.x, point.y) == (0.0, 1.0)
    assert isinstance(point.x, float) and isinstance(point.y, float)


def test_normalized_point_pixel_roundtrip_and_clamp() -> None:
    res = Resolution(1080, 1920)
    assert NormalizedPoint(0.5, 0.5).to_pixels(res) == (540, 960)
    assert NormalizedPoint(1.0, 1.0).to_pixels(res) == (1079, 1919)
    assert NormalizedPoint(0.0, 0.0).to_pixels(res) == (0, 0)
    back = NormalizedPoint.from_pixels(540, 960, res)
    assert (back.x, back.y) == (0.5, 0.5)
    assert back.to_pixels(res) == (540, 960)
    clamped = NormalizedPoint.from_pixels(-10, 5000, res)
    assert (clamped.x, clamped.y) == (0.0, 1.0)
    with pytest.raises(ScenarioConfigError):
        NormalizedPoint.from_pixels(1.5, 2, res)  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        NormalizedPoint(0.5, 0.5).to_pixels((1080, 1920))  # type: ignore[arg-type]
    assert NormalizedPoint.from_dict({"x": 0.25, "y": 0.75}) == NormalizedPoint(0.25, 0.75)


@pytest.mark.parametrize("field", ["x", "y", "width", "height"])
@pytest.mark.parametrize("value", BAD_UNIT_VALUES)
def test_normalized_region_rejects_invalid_component(field: str, value: object) -> None:
    kwargs: dict[str, object] = {"x": 0.1, "y": 0.1, "width": 0.2, "height": 0.2}
    kwargs[field] = value
    with pytest.raises(ScenarioConfigError):
        NormalizedRegion(**kwargs)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"x": 0.6, "y": 0.0, "width": 0.5, "height": 0.1},  # x + width > 1
        {"x": 0.0, "y": 0.7, "width": 0.1, "height": 0.4},  # y + height > 1
        {"x": 0.1, "y": 0.1, "width": 0.0, "height": 0.2},  # zero width
        {"x": 0.1, "y": 0.1, "width": 0.2, "height": 0.0},  # zero height
    ],
)
def test_normalized_region_rejects_out_of_frame_or_empty(kwargs: dict[str, float]) -> None:
    with pytest.raises(ScenarioConfigError):
        NormalizedRegion(**kwargs)


def test_normalized_region_accepts_exact_unit_edges() -> None:
    region = NormalizedRegion(0.5, 0.0, 0.5, 1.0)
    assert region.to_pixel_region(Resolution(1000, 800)) == Region(500, 0, 500, 800)
    # float noise 0.1 + 0.2 must not trip the x + width <= 1 bound or round outward
    noisy = NormalizedRegion(0.7, 0.1, 0.1 + 0.2, 0.2)
    assert noisy.to_pixel_region(Resolution(1000, 1000)) == Region(700, 100, 300, 200)


def test_normalized_region_float_noise_does_not_grow_pixels() -> None:
    region = NormalizedRegion(0.1, 0.1, 0.2, 0.2)
    assert region.to_pixel_region(Resolution(1000, 1000)) == Region(100, 100, 200, 200)


def test_normalized_region_pixel_roundtrip() -> None:
    res = Resolution(1000, 1000)
    pixel = Region(100, 200, 300, 400)
    normalized = NormalizedRegion.from_pixel_region(pixel, res)
    assert (normalized.x, normalized.y, normalized.width, normalized.height) == pytest.approx((0.1, 0.2, 0.3, 0.4))
    assert normalized.to_pixel_region(res) == pixel
    assert NormalizedRegion.from_dict(normalized.to_dict()) == normalized


def test_normalized_region_tiny_and_edge_regions_stay_inside_frame() -> None:
    res = Resolution(100, 100)
    assert NormalizedRegion(0.0, 0.0, 0.0001, 0.0001).to_pixel_region(res) == Region(0, 0, 1, 1)
    assert NormalizedRegion(0.9999, 0.9999, 0.0001, 0.0001).to_pixel_region(res) == Region(99, 99, 1, 1)


def test_normalized_region_from_pixel_region_clips_and_rejects_outside() -> None:
    res = Resolution(1000, 1000)
    clipped = NormalizedRegion.from_pixel_region(Region(900, 900, 200, 200), res)
    assert (clipped.x, clipped.y, clipped.width, clipped.height) == pytest.approx((0.9, 0.9, 0.1, 0.1))
    assert clipped.x + clipped.width <= 1.0
    with pytest.raises(ScenarioConfigError):
        NormalizedRegion.from_pixel_region(Region(1000, 0, 10, 10), res)
    with pytest.raises(ScenarioConfigError):
        NormalizedRegion.from_pixel_region((0, 0, 10, 10), res)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "data",
    [
        {"x": 0.1, "y": 0.1, "width": 0.2},
        {"x": 0.1, "y": 0.1, "width": 0.2, "height": 0.2, "extra": 1},
        None,
    ],
)
def test_normalized_region_from_dict_rejects_bad_input(data: object) -> None:
    with pytest.raises(ScenarioConfigError):
        NormalizedRegion.from_dict(data)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (c) orientation alignment


def test_align_logical_size_swaps_only_on_opposite_orientation() -> None:
    logical_portrait = Resolution(393, 852)
    assert align_logical_size(logical_portrait, Resolution(2556, 1179)) == Resolution(852, 393)
    assert align_logical_size(logical_portrait, Resolution(1179, 2556)) == logical_portrait
    assert align_logical_size(Resolution(852, 393), Resolution(1179, 2556)) == Resolution(393, 852)
    assert align_logical_size(Resolution(500, 500), Resolution(1920, 1080)) == Resolution(500, 500)
    assert align_logical_size(logical_portrait, Resolution(1000, 1000)) == logical_portrait
    with pytest.raises(ScenarioConfigError):
        align_logical_size((393, 852), Resolution(1179, 2556))  # type: ignore[arg-type]


def test_map_retina_iphone_portrait_px_to_pt() -> None:
    screenshot, logical = Resolution(1179, 2556), Resolution(393, 852)
    assert map_screenshot_point_to_logical(588, 1278, screenshot, logical) == (196, 426)
    assert map_screenshot_point_to_logical(0, 0, screenshot, logical) == (0, 0)
    # bottom-right pixel rounds to 393/852 and is clamped into [0, w-1] x [0, h-1]
    assert map_screenshot_point_to_logical(1178, 2555, screenshot, logical) == (392, 851)


def test_map_retina_iphone_landscape_px_to_pt_with_portrait_window_size() -> None:
    screenshot = Resolution(2556, 1179)
    for logical in (Resolution(393, 852), Resolution(852, 393)):
        assert map_screenshot_point_to_logical(2400, 900, screenshot, logical) == (800, 300)
        assert map_screenshot_point_to_logical(2555, 1178, screenshot, logical) == (851, 392)


def test_map_screenshot_point_rejects_bad_input() -> None:
    with pytest.raises(ScenarioConfigError):
        map_screenshot_point_to_logical(1.0, 2, Resolution(10, 10), Resolution(5, 5))  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        map_screenshot_point_to_logical(True, 2, Resolution(10, 10), Resolution(5, 5))  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        map_screenshot_point_to_logical(1, 2, None, Resolution(5, 5))  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (d) scaling


@pytest.mark.parametrize(
    ("region", "source", "target", "expected"),
    [
        (Region(100, 200, 300, 400), Resolution(1000, 2000), Resolution(2000, 4000), Region(200, 400, 600, 800)),
        (Region(108, 192, 540, 960), Resolution(1080, 1920), Resolution(720, 1280), Region(72, 128, 360, 640)),
        (Region(0, 0, 1080, 1920), Resolution(1080, 1920), Resolution(1440, 2560), Region(0, 0, 1440, 2560)),
        (Region(900, 1800, 500, 500), Resolution(1000, 2000), Resolution(500, 1000), Region(450, 900, 50, 100)),
    ],
)
def test_scale_pixel_region(region: Region, source: Resolution, target: Resolution, expected: Region) -> None:
    scaled = scale_pixel_region(region, source, target)
    assert scaled == expected
    assert scaled.right <= target.width and scaled.bottom <= target.height


def test_scale_pixel_point() -> None:
    assert scale_pixel_point(540, 960, Resolution(1080, 1920), Resolution(2160, 3840)) == (1080, 1920)
    assert scale_pixel_point(1079, 1919, Resolution(1080, 1920), Resolution(540, 960)) == (539, 959)


# --------------------------------------------------------------------------- (e) InputAction


def test_tap_normalized_resolves_to_pixels() -> None:
    action = InputAction.tap_normalized(0.5, 0.25)
    assert action.is_normalized
    assert action.to_dict() == {"kind": "tap", "nx": 0.5, "ny": 0.25}
    resolved = action.resolve_for_resolution(Resolution(1080, 1920))
    assert resolved == InputAction.tap(540, 480)
    assert not resolved.is_normalized
    # reference resolution is ignored for normalized actions
    assert action.resolve_for_resolution(Resolution(1080, 1920), Resolution(10, 10)) == resolved


def test_swipe_normalized_resolves_to_pixels() -> None:
    action = InputAction.swipe_normalized(0.1, 0.5, 0.9, 0.5, duration_ms=200)
    resolved = action.resolve_for_resolution(Resolution(1920, 1080))
    assert resolved == InputAction.swipe(192, 540, 1728, 540, duration_ms=200)


def test_pixel_action_scaled_by_reference_resolution() -> None:
    ref, live = Resolution(1080, 1920), Resolution(2160, 3840)
    assert InputAction.tap(540, 960).resolve_for_resolution(live, ref) == InputAction.tap(1080, 1920)
    swipe = InputAction.swipe(100, 200, 300, 400, duration_ms=None)
    assert swipe.resolve_for_resolution(live, ref) == InputAction.swipe(200, 400, 600, 800, duration_ms=None)


def test_resolve_returns_self_when_no_scaling_needed() -> None:
    res = Resolution(1080, 1920)
    tap = InputAction.tap(10, 20)
    assert tap.resolve_for_resolution(res) is tap
    assert tap.resolve_for_resolution(res, Resolution(1080, 1920)) is tap
    key = InputAction.keyevent("KEYCODE_BACK")
    assert key.resolve_for_resolution(res, Resolution(10, 10)) is key
    with pytest.raises(ScenarioConfigError):
        tap.resolve_for_resolution((1080, 1920))  # type: ignore[arg-type]
    with pytest.raises(ScenarioConfigError):
        tap.resolve_for_resolution(res, (1, 1))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"kind": ActionKind.TAP, "x": 1, "y": 1, "nx": 0.5, "ny": 0.5},  # mixed
        {"kind": ActionKind.TAP, "nx": 0.5},  # partial
        {"kind": ActionKind.TAP, "nx": 0.5, "ny": 0.5, "nx2": 0.1},  # swipe field on tap
        {"kind": ActionKind.TAP, "nx": float("nan"), "ny": 0.5},
        {"kind": ActionKind.TAP, "nx": True, "ny": 0.5},
        {"kind": ActionKind.TAP, "nx": 1.5, "ny": 0.5},
        {"kind": ActionKind.SWIPE, "nx": 0.1, "ny": 0.1, "nx2": 0.2},  # missing ny2
        {"kind": ActionKind.SWIPE, "nx": 0.1, "ny": 0.1, "nx2": 0.2, "ny2": 0.2, "x2": 5},
        {"kind": ActionKind.KEYEVENT, "keycode": "KEYCODE_BACK", "nx": 0.5},
        {"kind": ActionKind.NOOP, "ny": 0.5},
    ],
)
def test_input_action_rejects_invalid_normalized(kwargs: dict[str, object]) -> None:
    with pytest.raises(ScenarioConfigError):
        InputAction(**kwargs)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (f) AnchorSpec / WatchRegionSpec


def _ocr_anchor(**kwargs: object) -> AnchorSpec:
    return AnchorSpec(name="title", kind=AnchorKind.OCR, ocr_text="START", **kwargs)  # type: ignore[arg-type]


def test_anchor_normalized_region_resolves() -> None:
    anchor = _ocr_anchor(normalized_region=NormalizedRegion(0.1, 0.1, 0.5, 0.5))
    assert anchor.resolve_region(Resolution(1000, 1000)) == Region(100, 100, 500, 500)
    assert anchor.resolve_region(Resolution(2000, 1000), Resolution(10, 10)) == Region(200, 100, 1000, 500)


def test_anchor_pixel_region_scaled_and_none() -> None:
    anchor = _ocr_anchor(region=Region(100, 200, 300, 400))
    assert anchor.resolve_region(Resolution(1000, 2000)) == Region(100, 200, 300, 400)
    assert anchor.resolve_region(Resolution(2000, 4000), Resolution(1000, 2000)) == Region(200, 400, 600, 800)
    assert _ocr_anchor().resolve_region(Resolution(100, 100)) is None


def test_anchor_rejects_both_or_wrong_region_types() -> None:
    with pytest.raises(ScenarioConfigError):
        _ocr_anchor(region=Region(0, 0, 10, 10), normalized_region=NormalizedRegion(0, 0, 0.5, 0.5))
    with pytest.raises(ScenarioConfigError):
        _ocr_anchor(normalized_region=Region(0, 0, 10, 10))
    with pytest.raises(ScenarioConfigError):
        _ocr_anchor(normalized_region=NormalizedRegion(0, 0, 0.5, 0.5)).resolve_region((10, 10))  # type: ignore[arg-type]


def test_watch_region_spec_normalized_and_pixel() -> None:
    watch = WatchRegionSpec(name="gold", normalized_region=NormalizedRegion(0.5, 0.0, 0.5, 0.1))
    assert watch.region is None
    assert watch.resolve_region(Resolution(1920, 1080)) == Region(960, 0, 960, 108)
    pixel = WatchRegionSpec(name="hp", region=Region(10, 20, 30, 40))
    assert pixel.resolve_region(Resolution(200, 200)) == Region(10, 20, 30, 40)
    assert pixel.resolve_region(Resolution(200, 200), Resolution(100, 100)) == Region(20, 40, 60, 80)


def test_watch_region_spec_requires_exactly_one_region() -> None:
    with pytest.raises(ScenarioConfigError):
        WatchRegionSpec(name="none")
    with pytest.raises(ScenarioConfigError):
        WatchRegionSpec(name="both", region=Region(0, 0, 1, 1), normalized_region=NormalizedRegion(0, 0, 0.1, 0.1))
    with pytest.raises(ScenarioConfigError):
        WatchRegionSpec(name="wrong", normalized_region=(0, 0, 0.1, 0.1))  # type: ignore[arg-type]


# --------------------------------------------------------------------------- (g) ScenarioSpec


def _scenario(**kwargs: object) -> ScenarioSpec:
    state = StateSpec(name="home", anchors=(_ocr_anchor(),))
    step = ScenarioStep(name="tap", action=InputAction.tap_normalized(0.5, 0.5), expected_after_states=("home",))
    return ScenarioSpec(name="coords", states=(state,), steps=(step,), **kwargs)  # type: ignore[arg-type]


def test_scenario_defaults() -> None:
    spec = _scenario()
    assert spec.reference_resolution is None
    assert spec.expected_orientation is ExpectedOrientation.ANY
    assert spec.ignore_regions == ()
    assert spec.resolve_ignore_regions(Resolution(100, 100)) == ()


def test_scenario_resolves_ignore_regions_with_reference() -> None:
    spec = _scenario(
        reference_resolution=Resolution(1000, 2000),
        expected_orientation=ExpectedOrientation.PORTRAIT,
        ignore_regions=[Region(0, 0, 100, 100), NormalizedRegion(0.5, 0.5, 0.5, 0.5)],
    )
    assert isinstance(spec.ignore_regions, tuple)
    assert spec.reference_resolution.matches_orientation(spec.expected_orientation)  # type: ignore[union-attr]
    assert spec.resolve_ignore_regions(Resolution(500, 1000)) == (Region(0, 0, 50, 50), Region(250, 500, 250, 500))
    # same resolution as reference: pixel region unchanged
    assert spec.resolve_ignore_regions(Resolution(1000, 2000))[0] == Region(0, 0, 100, 100)


def test_scenario_ignore_regions_without_reference_clip_or_skip() -> None:
    spec = _scenario(ignore_regions=(Region(400, 900, 200, 200), Region(600, 0, 10, 10)))
    assert spec.resolve_ignore_regions(Resolution(500, 1000)) == (Region(400, 900, 100, 100),)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"reference_resolution": (1000, 2000)},
        {"expected_orientation": "portrait"},
        {"ignore_regions": "0,0,10,10"},
        {"ignore_regions": ((0, 0, 10, 10),)},
        {"reference_resolution": Resolution(1000, 2000), "ignore_regions": (Region(2000, 0, 10, 10),)},
    ],
)
def test_scenario_rejects_invalid_coordinate_fields(kwargs: dict[str, object]) -> None:
    with pytest.raises(ScenarioConfigError):
        _scenario(**kwargs)


def test_scenario_resolve_ignore_regions_requires_resolution() -> None:
    with pytest.raises(ScenarioConfigError):
        _scenario().resolve_ignore_regions((100, 100))  # type: ignore[arg-type]


def test_normalized_values_are_finite_floats() -> None:
    region = NormalizedRegion(0, 0, 1, 1)
    assert all(isinstance(v, float) and math.isfinite(v) for v in region.to_dict().values())
    assert region.to_pixel_region(Resolution(7, 3)) == Region(0, 0, 7, 3)
