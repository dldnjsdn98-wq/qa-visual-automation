"""Tests for ROI visual/data diff engine and watch_regions scenario schema."""

from __future__ import annotations

import io
import json

import pytest
from PIL import Image

from agent.visual_automation.core.errors import ScenarioConfigError
from agent.visual_automation.core.models import Region, WatchRegionSpec
from agent.visual_automation.execution.scenario_loader import load_scenario, parse_scenario_dict
from agent.visual_automation.vision.diff import compare_roi, compute_visual_diff


def _png(color=(40, 80, 120), size=(100, 80), box=None, box_color=(250, 250, 250)) -> bytes:
    img = Image.new("RGB", size, color)
    if box is not None:
        x, y, w, h = box
        img.paste(Image.new("RGB", (w, h), box_color), (x, y))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


ROI = Region(10, 10, 40, 30)


def test_identical_images_unchanged() -> None:
    png = _png()
    diff = compute_visual_diff(png, png)
    assert diff.similarity == 1.0
    assert diff.changed_pixel_ratio == 0.0
    result, _ = compare_roi(WatchRegionSpec("hud", ROI), png, png, baseline_text="10", current_text="10")
    assert result.status == "UNCHANGED"


def test_localized_ui_change_in_roi() -> None:
    base = _png()
    cur = _png(box=(15, 15, 30, 20))
    result, diff_png = compare_roi(WatchRegionSpec("hud", ROI), base, cur, baseline_text="a", current_text="a")
    assert result.status == "UI_CHANGED"
    assert result.visual_changed and not result.data_changed
    assert result.changed_pixel_ratio > 0.3
    with Image.open(io.BytesIO(diff_png)) as img:
        assert img.format == "PNG"
        assert img.size == (ROI.width, ROI.height)


def test_change_outside_roi_is_ignored() -> None:
    base = _png()
    cur = _png(box=(70, 50, 20, 20))
    result, _ = compare_roi(WatchRegionSpec("hud", ROI), base, cur, baseline_text="a", current_text="a")
    assert result.status == "UNCHANGED"


def test_ocr_data_change() -> None:
    png = _png()
    result, _ = compare_roi(WatchRegionSpec("score", ROI), png, png, baseline_text="Score 10", current_text="Score 20")
    assert result.status == "DATA_CHANGED"
    assert result.data_changed


def test_expected_text_mismatch_is_regression() -> None:
    png = _png()
    spec = WatchRegionSpec("score", ROI, expected_text="Score 30")
    result, _ = compare_roi(spec, png, png, baseline_text="Score 10", current_text="Score 20")
    assert result.status == "REGRESSION"
    ok, _ = compare_roi(spec, png, png, baseline_text="Score 10", current_text=" score  30 ")
    assert ok.status != "REGRESSION"


def test_expect_change() -> None:
    png = _png()
    spec = WatchRegionSpec("score", ROI, expect_change=True)
    changed, _ = compare_roi(spec, png, png, baseline_text="1", current_text="2")
    assert changed.status == "EXPECTED_CHANGE"
    same, _ = compare_roi(spec, png, png, baseline_text="1", current_text="1")
    assert same.status == "REGRESSION"


def test_size_mismatch_and_empty_region() -> None:
    diff = compute_visual_diff(_png(size=(100, 80)), _png(size=(50, 40)))
    assert diff.size_mismatch and diff.similarity == 0.0
    with pytest.raises(ValueError):
        compute_visual_diff(_png(), _png(), region=Region(500, 500, 10, 10))


def test_watch_region_validation() -> None:
    with pytest.raises(ScenarioConfigError):
        WatchRegionSpec("", ROI)
    with pytest.raises(ScenarioConfigError):
        WatchRegionSpec("x", ROI, visual_threshold=1.5)


def _scenario(watch_regions=None) -> dict:
    step = {"name": "s1", "action": {"kind": "noop"}, "expected_after_states": ["a"]}
    if watch_regions is not None:
        step["watch_regions"] = watch_regions
    return {
        "name": "sc",
        "states": [{"name": "a", "anchors": [{"name": "t", "template_path": "t.png"}]}],
        "steps": [step],
    }


def test_load_scenario_parses_watch_regions(tmp_path) -> None:
    data = _scenario(
        [
            {"name": "score", "region": {"x": 1, "y": 2, "width": 30, "height": 10}, "expected_text": "10"},
            {"name": "hud", "region": {"x": 0, "y": 0, "width": 5, "height": 5}, "check_ocr": False, "visual_threshold": 0.9},
        ]
    )
    path = tmp_path / "sc.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    spec = load_scenario(path)
    watches = spec.steps[0].watch_regions
    assert [w.name for w in watches] == ["score", "hud"]
    assert watches[0].expected_text == "10" and watches[0].check_visual is True
    assert watches[1].check_ocr is False and watches[1].visual_threshold == 0.9


def test_scenario_without_watch_regions_unchanged() -> None:
    assert parse_scenario_dict(_scenario()).steps[0].watch_regions == ()


@pytest.mark.parametrize(
    "bad",
    [
        [{"name": "a", "region": {"x": 0, "y": 0, "width": 1, "height": 1}}] * 2,
        [{"name": "a", "region": {"x": 0, "y": 0, "width": 0, "height": 1}}],
        [{"name": "a", "region": {"x": 0, "y": 0, "width": 1, "height": 1}, "visual_threshold": 2}],
        [{"name": "a", "region": {"x": 0, "y": 0, "width": 1, "height": 1}, "check_ocr": "yes"}],
        [{"name": "a"}],
        "nope",
    ],
)
def test_invalid_watch_regions_rejected(bad) -> None:
    with pytest.raises(ScenarioConfigError):
        parse_scenario_dict(_scenario(bad))


# --------------------------------------------------------------------------- M2-2b
# ignore masks, cross-resolution diff, normalized ROI resolution

from agent.visual_automation.core.coordinates import NormalizedRegion, Resolution  # noqa: E402


def _scaled_scene(size: tuple[int, int]) -> bytes:
    """Same scene drawn at any resolution: background + box at a fixed fraction."""
    w, h = size
    return _png(size=size, box=(w // 10, h // 8, w // 2, h // 2), box_color=(230, 200, 20))


def _rgb_at(png: bytes, xy: tuple[int, int]) -> tuple[int, int, int]:
    with Image.open(io.BytesIO(png)) as img:
        return img.convert("RGB").getpixel(xy)


def test_legacy_call_has_zero_ignored_ratio_and_identical_metrics() -> None:
    base = _png()
    cur = _png(box=(15, 15, 30, 20))
    legacy = compute_visual_diff(base, cur, region=ROI, pixel_tolerance=12)
    explicit = compute_visual_diff(
        base, cur, region=ROI, pixel_tolerance=12, ignore_regions=(), allow_cross_resolution=False
    )
    assert legacy == explicit
    assert legacy.ignored_pixel_ratio == 0.0 and not legacy.size_mismatch


def test_ignore_mask_hides_change_inside_mask() -> None:
    base = _png()
    cur = _png(box=(15, 15, 30, 20))
    diff = compute_visual_diff(base, cur, ignore_regions=[Region(10, 10, 40, 30)])
    assert diff.similarity == 1.0
    assert diff.changed_pixel_ratio == 0.0
    assert diff.ignored_pixel_ratio == pytest.approx((40 * 30) / (100 * 80))
    # ignored area is tinted (muted), never painted with the magenta change highlight
    pixel = _rgb_at(diff.diff_png_bytes, (25, 25))
    assert pixel != (255, 0, 80)
    unmasked = compute_visual_diff(base, cur)
    assert unmasked.changed_pixel_ratio > 0 and unmasked.similarity < 1.0


def test_ignore_mask_still_detects_change_outside_mask() -> None:
    base = _png()
    cur = _png(box=(15, 15, 30, 20))
    cur_img = Image.open(io.BytesIO(cur)).convert("RGB")
    cur_img.paste(Image.new("RGB", (10, 10), (0, 255, 0)), (80, 60))
    buf = io.BytesIO()
    cur_img.save(buf, format="PNG")
    diff = compute_visual_diff(base, buf.getvalue(), ignore_regions=[NormalizedRegion(0.1, 0.125, 0.4, 0.375)])
    evaluated = 100 * 80 - 40 * 30
    assert diff.ignored_pixel_ratio == pytest.approx((40 * 30) / (100 * 80))
    assert diff.changed_pixel_ratio == pytest.approx(100 / evaluated)
    assert diff.similarity < 1.0
    assert _rgb_at(diff.diff_png_bytes, (85, 65)) == (255, 0, 80)


def test_ignore_mask_translated_into_cropped_region() -> None:
    base = _png()
    cur = _png(box=(15, 15, 10, 10))  # change at frame (15..25, 15..25)
    diff = compute_visual_diff(base, cur, region=ROI, ignore_regions=[Region(15, 15, 10, 10), Region(90, 70, 5, 5)])
    assert diff.changed_pixel_ratio == 0.0 and diff.similarity == 1.0
    assert diff.ignored_pixel_ratio == pytest.approx(100 / (ROI.width * ROI.height))


def test_fully_masked_image_does_not_divide_by_zero() -> None:
    base = _png()
    cur = _png(color=(200, 10, 10))
    diff = compute_visual_diff(base, cur, ignore_regions=[NormalizedRegion(0.0, 0.0, 1.0, 1.0)])
    assert diff.similarity == 1.0
    assert diff.changed_pixel_ratio == 0.0
    assert diff.ignored_pixel_ratio == 1.0


def test_ignore_regions_reject_bad_types() -> None:
    with pytest.raises(TypeError):
        compute_visual_diff(_png(), _png(), ignore_regions=[(0, 0, 10, 10)])  # type: ignore[list-item]
    with pytest.raises(TypeError):
        compute_visual_diff(_png(), _png(), ignore_regions=Region(0, 0, 1, 1))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        compute_visual_diff(_png(), _png(), region=ROI, normalized_region=NormalizedRegion(0, 0, 0.5, 0.5))


def test_cross_resolution_diff_scaled_identical_image() -> None:
    base = _scaled_scene((200, 160))
    cur = _scaled_scene((100, 80))
    legacy = compute_visual_diff(base, cur)
    assert legacy.size_mismatch and legacy.similarity == 0.0
    cross = compute_visual_diff(base, cur, allow_cross_resolution=True)
    assert cross.size_mismatch  # informational metadata only
    assert (cross.width, cross.height) == (200, 160)
    assert cross.similarity > 0.97
    assert cross.changed_pixel_ratio < 0.05
    # a real change is still detected across resolutions
    changed = compute_visual_diff(base, _png(size=(100, 80), color=(10, 10, 10)), allow_cross_resolution=True)
    assert changed.similarity < cross.similarity and changed.changed_pixel_ratio > 0.5


def test_normalized_region_resolved_per_image() -> None:
    base = _scaled_scene((200, 160))
    cur = _scaled_scene((100, 80))
    roi = NormalizedRegion(0.1, 0.125, 0.5, 0.5)  # exactly the box
    diff = compute_visual_diff(base, cur, normalized_region=roi, allow_cross_resolution=True)
    assert (diff.width, diff.height) == (100, 80)
    assert diff.similarity > 0.99 and diff.changed_pixel_ratio == 0.0


def test_pixel_region_with_reference_resolution_scaled_per_image() -> None:
    base = _scaled_scene((200, 160))
    cur = _scaled_scene((100, 80))
    diff = compute_visual_diff(
        base, cur, region=Region(20, 20, 100, 80), reference_resolution=Resolution(200, 160),
        allow_cross_resolution=True,
    )
    assert (diff.width, diff.height) == (100, 80)
    assert diff.similarity > 0.99
    with pytest.raises(ValueError):
        compute_visual_diff(base, cur, region=Region(500, 500, 5, 5), reference_resolution=Resolution(200, 160))


def test_compare_roi_normalized_only_spec_crops_intended_region() -> None:
    spec = WatchRegionSpec("gold", normalized_region=NormalizedRegion(0.5, 0.5, 0.5, 0.5), check_ocr=False)
    # change only in the top-left quadrant: outside the watched ROI
    base = _png(size=(200, 160))
    cur = _png(size=(200, 160), box=(0, 0, 50, 50))
    result, diff_png = compare_roi(spec, base, cur)
    assert result.region == Region(100, 80, 100, 80)
    assert result.status == "UNCHANGED"
    with Image.open(io.BytesIO(diff_png)) as img:
        assert img.size == (100, 80)
    # change inside the watched bottom-right quadrant is detected
    cur_in = _png(size=(200, 160), box=(120, 100, 50, 40))
    changed, _ = compare_roi(spec, base, cur_in)
    assert changed.status == "UI_CHANGED"


def test_compare_roi_normalized_only_across_resolutions() -> None:
    spec = WatchRegionSpec("box", normalized_region=NormalizedRegion(0.1, 0.125, 0.5, 0.5), check_ocr=False)
    base = _scaled_scene((200, 160))
    cur = _scaled_scene((100, 80))
    result, diff_png = compare_roi(spec, base, cur, allow_cross_resolution=True)
    assert result.region == Region(10, 10, 50, 40)  # resolved for the current image
    assert result.status == "UNCHANGED"
    with Image.open(io.BytesIO(diff_png)) as img:
        assert img.size == (100, 80)  # baseline crop space
    # without cross-resolution opt-in the legacy size-mismatch contract still applies
    strict, _ = compare_roi(spec, base, cur)
    assert strict.visual_similarity == 0.0 and strict.status == "UI_CHANGED"


def test_compare_roi_pixel_spec_with_reference_and_ignore_regions() -> None:
    spec = WatchRegionSpec("hud", Region(0, 0, 100, 80), check_ocr=False)
    base = _png(size=(200, 160))
    cur = _png(size=(200, 160), box=(10, 10, 40, 40))
    result, _ = compare_roi(spec, base, cur, reference_resolution=Resolution(100, 80))
    assert result.region == Region(0, 0, 200, 160)
    assert result.status == "UI_CHANGED"
    masked, _ = compare_roi(
        spec, base, cur, reference_resolution=Resolution(100, 80), ignore_regions=[Region(5, 5, 20, 20)]
    )
    assert masked.status == "UNCHANGED" and masked.changed_pixel_ratio == 0.0


def _list_screen(
    scrolled: int, *, label_of: dict[int, str] | None = None, header: str = "Bag 44 / 60", badge: tuple[int, int] | None = None
) -> bytes:
    """A fixed header and footer around a list of cards; ``scrolled`` moves only the list."""
    from PIL import ImageDraw

    img = Image.new("RGB", (800, 1200), (13, 20, 33))
    body = Image.new("RGB", (800, 900), (13, 20, 33))
    draw = ImageDraw.Draw(body)
    for i in range(24):
        x, y = 20 + i % 4 * 195, 30 + i // 4 * 210 - scrolled
        draw.rectangle((x, y, x + 175, y + 190), fill=(30, 47, 80), outline=(160, 110, 240), width=4)
        draw.ellipse((x + 50, y + 30, x + 120, y + 100), fill=(40 + i * 9, 220 - i * 8, 90 + i * 5))
        draw.text((x + 30, y + 120), (label_of or {}).get(i, f"Item {i}"), fill=(255, 255, 255), font_size=34)
    img.paste(body, (0, 150))
    draw = ImageDraw.Draw(img)
    draw.text((30, 60), header, fill=(255, 255, 255), font_size=40)
    draw.rectangle((0, 1050, 800, 1200), fill=(24, 36, 58))
    draw.text((300, 1100), "Quest", fill=(255, 255, 255), font_size=40)
    if badge is not None:
        draw.rectangle((*badge, badge[0] + 60, badge[1] + 8), fill=(250, 80, 80))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.parametrize("stopped", [89, 93, 98, 111])
def test_a_list_that_stopped_a_few_pixels_off_is_no_change_after_a_scroll(stopped: int) -> None:
    base, cur = _list_screen(100), _list_screen(stopped)
    assert len(compute_visual_diff(base, cur).changed_regions) >= 1
    after = compute_visual_diff(base, cur, after_scroll=True)
    assert after.changed_regions == () and after.peak_tile_changed_ratio < 0.08


@pytest.mark.parametrize("label", ["", "Item 99", "Item 99!!"])
def test_a_changed_label_in_the_shifted_list_is_still_found(label: str) -> None:
    after = compute_visual_diff(_list_screen(100), _list_screen(107, label_of={9: label}), after_scroll=True)
    assert len(after.changed_regions) == 1
    area = after.changed_regions[0]
    assert area.x < 400 and area.right > 260 and area.y < 640 and area.bottom > 590  # card 9 only


def test_scroll_slack_stops_at_a_real_move_and_leaves_the_header_compared() -> None:
    assert compute_visual_diff(_list_screen(100), _list_screen(140), after_scroll=True).changed_regions
    header = compute_visual_diff(_list_screen(100), _list_screen(107, header="Bag 45 / 60"), after_scroll=True)
    assert len(header.changed_regions) == 1 and header.changed_regions[0].bottom < 150


@pytest.mark.parametrize("stopped", [88, 93, 107, 112])
@pytest.mark.parametrize("badge", [(500, 30), (60, 400), (480, 700), (600, 1130)])  # header, two cards, footer
def test_a_thin_new_badge_is_found_whatever_the_shift(stopped: int, badge: tuple[int, int]) -> None:
    after = compute_visual_diff(_list_screen(100), _list_screen(stopped, badge=badge), after_scroll=True)
    assert len(after.changed_regions) == 1
    area = after.changed_regions[0]
    assert area.x <= badge[0] < area.right and area.y <= badge[1] < area.bottom


def test_scroll_slack_works_beside_ignored_areas_and_on_tiny_images() -> None:
    noisy = _list_screen(107, header="Bag 99 / 11")
    after = compute_visual_diff(_list_screen(100), noisy, after_scroll=True, moving_regions=[Region(0, 0, 800, 145)])
    assert after.changed_regions == () and after.similarity > 0.999
    for size in ((3, 3), (9, 120), (300, 101)):
        compute_visual_diff(_png(size=size), _png(size=size, color=(200, 0, 0)), after_scroll=True)
