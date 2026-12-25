"""Pure Pillow ROI visual diff and ROI data (OCR text) comparison.

No backend imports and no device I/O: callers supply PNG bytes and optional
OCR text for baseline/current captures.
"""

from __future__ import annotations

from dataclasses import dataclass
import io
from typing import Sequence

from PIL import Image, ImageChops, ImageDraw

from ..core.coordinates import (
    NormalizedRegion,
    Region,
    Resolution,
    UiScaleMode,
    aspect_ratios_compatible,
    map_normalized_region,
    scale_pixel_region,
)
from ..core.models import WatchRegionSpec


_CHANGE_HIGHLIGHT = (255, 0, 80)
_IGNORE_TINT = (70, 84, 104)
_IGNORE_OUTLINE = (128, 140, 160)


@dataclass(frozen=True)
class VisualDiffResult:
    similarity: float
    changed_pixel_ratio: float
    diff_png_bytes: bytes
    width: int
    height: int
    size_mismatch: bool = False
    # Fraction of compared pixels excluded by ``ignore_regions`` (0.0 when none).
    ignored_pixel_ratio: float = 0.0
    # True when baseline and current frames have incompatible aspect ratios (> 8% rel diff).
    aspect_ratio_mismatch: bool = False
    # Highest changed-pixel fraction of any small tile (~2.5% of the short side). Whole-frame
    # averages hide a wrong word or price; one mostly-changed tile does not.
    peak_tile_changed_ratio: float = 0.0
    # Areas of neighbouring tiles that changed by at least ``tile_threshold``, in baseline pixels.
    changed_regions: tuple[Region, ...] = ()


@dataclass(frozen=True)
class RoiComparisonResult:
    name: str
    region: Region
    status: str
    visual_similarity: float | None
    changed_pixel_ratio: float | None
    visual_changed: bool
    baseline_text: str | None
    current_text: str | None
    expected_text: str | None
    data_changed: bool
    reason: str

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "region": self.region.to_dict(),
            "status": self.status,
            "visual_similarity": self.visual_similarity,
            "changed_pixel_ratio": self.changed_pixel_ratio,
            "visual_changed": self.visual_changed,
            "baseline_text": self.baseline_text,
            "current_text": self.current_text,
            "expected_text": self.expected_text,
            "data_changed": self.data_changed,
            "reason": self.reason,
        }


def _load_rgb(png: bytes) -> Image.Image:
    with Image.open(io.BytesIO(png)) as img:
        return img.convert("RGB")


def _crop(img: Image.Image, region: Region | None) -> Image.Image:
    if region is None:
        return img
    clipped = region.clip_to(img.width, img.height)
    if clipped is None:
        raise ValueError("region is empty after clamping to image bounds")
    return img.crop((clipped.x, clipped.y, clipped.right, clipped.bottom))


def _encode_png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _image_resolution(img: Image.Image) -> Resolution:
    return Resolution(width=img.width, height=img.height)


def _region_for_image(
    resolution: Resolution,
    region: Region | None,
    normalized_region: NormalizedRegion | None,
    reference_resolution: Resolution | None,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> Region | None:
    """Resolve the crop region in pixels of one image (None = whole image).

    - ``normalized_region`` -> pixels of this image's resolution (honoring ``ui_scale_mode``
      when ``reference_resolution`` is given and non-stretch).
    - pixel ``region`` + ``reference_resolution`` -> scaled per ``ui_scale_mode``.
    - pixel ``region`` alone -> used verbatim (legacy behavior).
    """
    if normalized_region is not None:
        return map_normalized_region(
            normalized_region,
            resolution,
            reference_resolution=reference_resolution,
            scale_mode=ui_scale_mode,
        )
    if region is None:
        return None
    if reference_resolution is None or reference_resolution == resolution:
        return region
    clipped = region.clip_to(reference_resolution.width, reference_resolution.height)
    if clipped is None:
        raise ValueError("region lies outside reference_resolution")
    return scale_pixel_region(
        clipped, reference_resolution, resolution, scale_mode=ui_scale_mode
    )


def _ignore_boxes(
    ignore_regions: Sequence[Region | NormalizedRegion],
    *,
    frame: Resolution,
    crop: Region | None,
    reference_resolution: Resolution | None,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> list[tuple[int, int, int, int]]:
    """Resolve ignore regions to ``(left, top, right, bottom)`` boxes in compared-image space.

    ``frame`` is the full (uncropped) resolution of the image defining the compared
    space; boxes are translated by the ``crop`` origin and clipped to the crop bounds.
    Pixel regions are authored against ``reference_resolution`` when given, otherwise
    against ``frame``. Regions that fall completely outside are skipped.
    """
    if crop is None:
        crop = Region(0, 0, frame.width, frame.height)
    else:
        crop = crop.clip_to(frame.width, frame.height) or crop
    boxes: list[tuple[int, int, int, int]] = []
    for index, item in enumerate(ignore_regions):
        if isinstance(item, NormalizedRegion):
            resolved: Region | None = map_normalized_region(
                item,
                frame,
                reference_resolution=reference_resolution,
                scale_mode=ui_scale_mode,
            )
        elif isinstance(item, Region):
            if reference_resolution is not None and reference_resolution != frame:
                ref_clipped = item.clip_to(reference_resolution.width, reference_resolution.height)
                resolved = (
                    scale_pixel_region(
                        ref_clipped,
                        reference_resolution,
                        frame,
                        scale_mode=ui_scale_mode,
                    )
                    if ref_clipped is not None
                    else None
                )
            else:
                resolved = item
        else:
            raise TypeError(f"ignore_regions[{index}] must be a Region or NormalizedRegion")
        if resolved is None:
            continue
        left = max(resolved.x, crop.x)
        top = max(resolved.y, crop.y)
        right = min(resolved.right, crop.right)
        bottom = min(resolved.bottom, crop.bottom)
        if right <= left or bottom <= top:
            continue
        boxes.append((left - crop.x, top - crop.y, right - crop.x, bottom - crop.y))
    return boxes


def _changed_areas(tiles: Image.Image, tile: int, threshold: float, width: int, height: int) -> tuple[Region, ...]:
    """Boxes around groups of changed tiles (up to one unchanged tile apart), one tile wider on each side."""
    columns = tiles.width
    pending = {(i % columns, i // columns) for i, v in enumerate(tiles.tobytes()) if v / 255.0 >= threshold}
    areas: list[Region] = []
    while pending:
        group = [pending.pop()]
        for x, y in group:  # grows while iterating
            near = {(x + dx, y + dy) for dx in range(-2, 3) for dy in range(-2, 3)} & pending
            pending -= near
            group.extend(near)
        left = max(0, (min(x for x, _ in group) - 1) * tile)
        top = max(0, (min(y for _, y in group) - 1) * tile)
        right = min(width, (max(x for x, _ in group) + 2) * tile)
        bottom = min(height, (max(y for _, y in group) + 2) * tile)
        areas.append(Region(left, top, right - left, bottom - top))
    return tuple(sorted(areas, key=lambda r: (r.y, r.x)))


# A drag never stops a list at exactly the same pixel; about 9 px of 1668 was measured on an iPad.
SCROLL_SLACK_SHARE = 0.01
_SCROLL_ROWS = 4  # rows judged together: thinner than any text, so a scrolled part may start anywhere


def _absorb_scroll(base: Image.Image, cur: Image.Image, diff: Image.Image, tolerance: int, tile: int) -> Image.Image:
    """``diff`` without what is only a list that stopped a few pixels higher or lower.

    Each small block is compared in place and with the one shift that explains most of the screen,
    and keeps the smaller difference. Changed, missing or added content differs both ways.
    """
    limit = round(base.height * SCROLL_SLACK_SHARE)
    columns, rows = base.width // tile, base.height // _SCROLL_ROWS
    if limit < 1 or columns < 1:
        return diff

    def blocks(image: Image.Image, width: int) -> Image.Image:
        r, g, b = image.split()
        mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > tolerance else 0)
        return mask.crop((0, 0, image.width // width * width, rows * _SCROLL_ROWS)).reduce((width, _SCROLL_ROWS))

    def shifted(old: Image.Image, new: Image.Image, by: int) -> Image.Image:
        return ImageChops.difference(old.crop((0, by, old.width, old.height + by)), new)

    def total(image: Image.Image) -> int:
        return sum(i * n for i, n in enumerate(image.histogram()))

    def marked(image: Image.Image) -> Image.Image:
        return image.point(lambda v: 255 if v else 0)

    # Narrow copies find the shift: only rows matter for it.
    narrow = 4 if tile >= 8 else 1
    old, new, still = (image.reduce((narrow, 1)) for image in (base, cur, diff))
    still = blocks(still, tile // narrow)
    left, _, by = min(
        (total(ImageChops.darker(still, blocks(shifted(old, new, d), tile // narrow))), abs(d), d)
        for d in range(-limit, limit + 1)
    )
    if by == 0 or left > total(still) / 2:
        return diff

    def full_size(small: Image.Image, outside: int) -> Image.Image:
        mask = Image.new("L", base.size, outside)
        mask.paste(small.resize((columns * tile, rows * _SCROLL_ROWS), Image.Resampling.NEAREST), (0, 0))
        return mask

    moved = shifted(base, cur, by)
    in_place, after = blocks(diff, tile), blocks(moved, tile)
    better = marked(ImageChops.subtract(in_place, after))
    result = Image.composite(moved, diff, full_size(better, 0))
    edges = _list_edges(better, marked(ImageChops.subtract(after, ImageChops.multiply(marked(in_place), after))), abs(by))
    if edges is None:
        return result
    # New content enters at the ends of the list. It is no taller than the shift; changed text is.
    thin = -(-abs(by) // _SCROLL_ROWS) + 1
    rest = Image.new("L", (columns, rows + thin), 0)
    rest.paste(marked(ImageChops.darker(in_place, after)), (0, 0))
    tall = rest
    for i in range(1, thin + 1):
        tall = ImageChops.darker(tall, ImageChops.offset(rest, 0, -i))
    keep = tall
    for i in range(1, thin + 1):
        keep = ImageChops.lighter(keep, ImageChops.offset(tall, 0, i))
    keep = keep.crop((0, 0, columns, rows))
    first, last = edges
    keep.paste(255, (0, first[1], columns, last[0]))  # inside the list
    keep.paste(255, (0, 0, columns, first[0]))
    keep.paste(255, (0, last[1], columns, rows))
    return Image.composite(result, Image.new("RGB", base.size, (0, 0, 0)), full_size(keep, 255))


def _list_edges(moved: Image.Image, fixed: Image.Image, shift: int) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """Block rows ``(from, to)`` where the scrolled part may begin and end.

    ``moved`` marks blocks that only the shift explains and ``fixed`` those that only stay in place.
    An edge lies between the outermost moved row and the nearest fixed row beyond it.
    """
    columns, rows = moved.size
    enough = max(1, columns // 10)  # a clock may fit the shift by chance; a list is wider
    listed = [y for y in range(rows) if moved.crop((0, y, columns, y + 1)).histogram()[255] >= enough]
    if not listed:
        return None
    standing = [y for y in range(rows) if fixed.crop((0, y, columns, y + 1)).getbbox()]
    reach = -(-shift // _SCROLL_ROWS) + 1  # the shift itself drags the fixed part this far into the list
    above = max((y for y in standing if y < listed[0]), default=-1)
    below = min((y for y in standing if y > listed[-1]), default=rows)
    return (max(0, above + 1 - reach), listed[0]), (listed[-1] + 1, min(rows, below + reach))


def compute_visual_diff(
    baseline_png: bytes,
    current_png: bytes,
    *,
    region: Region | None = None,
    normalized_region: NormalizedRegion | None = None,
    reference_resolution: Resolution | None = None,
    ignore_regions: Sequence[Region | NormalizedRegion] = (),
    allow_cross_resolution: bool = False,
    pixel_tolerance: int = 12,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    moving_regions: Sequence[Region] = (),
    tile_threshold: float = 0.08,
    after_scroll: bool = False,
) -> VisualDiffResult:
    """Compare two PNGs (optionally cropped) and render a diff overlay.

    Legacy call (``region``/``pixel_tolerance`` only) behaves exactly as before: the
    same pixel ``region`` crops both images and a size mismatch forces
    ``similarity=0.0``.

    - ``normalized_region`` (or ``region`` + ``reference_resolution``) is resolved
      independently against each image's own resolution.
    - ``allow_cross_resolution=True``: on size mismatch the current crop is resized to
      the baseline crop with BILINEAR and real metrics are computed;
      ``size_mismatch`` stays ``True`` as informational metadata.
    - ``ignore_regions`` are resolved in the baseline image space (the compared space)
      and excluded from every metric; they are tinted (not highlighted) in the overlay.
    - ``moving_regions`` are excluded the same way but are always baseline pixels.
    - ``after_scroll=True``: a list that stopped a few pixels off (same size only) is no change.
    """
    if region is not None and normalized_region is not None:
        raise ValueError("pass either region or normalized_region, not both")
    if region is not None and not isinstance(region, Region):
        raise TypeError("region must be a Region")
    if normalized_region is not None and not isinstance(normalized_region, NormalizedRegion):
        raise TypeError("normalized_region must be a NormalizedRegion")
    if reference_resolution is not None and not isinstance(reference_resolution, Resolution):
        raise TypeError("reference_resolution must be a Resolution")
    if isinstance(ignore_regions, (Region, NormalizedRegion)):
        raise TypeError("ignore_regions must be a sequence of regions")

    base_full = _load_rgb(baseline_png)
    cur_full = _load_rgb(current_png)
    base_res = _image_resolution(base_full)
    cur_res = _image_resolution(cur_full)
    base_region = _region_for_image(
        base_res, region, normalized_region, reference_resolution, ui_scale_mode=ui_scale_mode
    )
    cur_region = _region_for_image(
        cur_res, region, normalized_region, reference_resolution, ui_scale_mode=ui_scale_mode
    )
    base = _crop(base_full, base_region)
    cur = _crop(cur_full, cur_region)
    size_mismatch = base.size != cur.size
    aspect_ratio_mismatch = (
        size_mismatch
        and allow_cross_resolution
        and not aspect_ratios_compatible(base_res, cur_res)
    )
    if size_mismatch:
        cur_resized = cur.resize(base.size, Image.Resampling.BILINEAR)
    else:
        cur_resized = cur
    width, height = base.size
    frame_total = width * height

    boxes = _ignore_boxes(
        ignore_regions,
        frame=base_res,
        crop=base_region,
        reference_resolution=reference_resolution,
        ui_scale_mode=ui_scale_mode,
    )
    boxes += _ignore_boxes(moving_regions, frame=base_res, crop=base_region, reference_resolution=None)
    active: Image.Image | None = None
    ignored = 0
    if boxes:
        active = Image.new("L", base.size, 255)
        draw = ImageDraw.Draw(active)
        for left, top, right, bottom in boxes:
            draw.rectangle((left, top, right - 1, bottom - 1), fill=0)
        ignored = active.histogram()[0]

    tile = min(max(8, min(base.size) // 40), *base.size)
    diff = ImageChops.difference(base, cur_resized)
    if active is not None:
        diff = Image.composite(diff, Image.new("RGB", base.size, (0, 0, 0)), active)
    if after_scroll and not size_mismatch:
        diff = _absorb_scroll(base, cur_resized, diff, pixel_tolerance, tile)
        if active is not None:
            diff = Image.composite(diff, Image.new("RGB", base.size, (0, 0, 0)), active)
    total = frame_total - ignored
    r, g, b = diff.split()
    max_channel = ImageChops.lighter(ImageChops.lighter(r, g), b)
    mask = max_channel.point(lambda v: 255 if v > pixel_tolerance else 0)
    if active is not None:
        mask = Image.composite(mask, Image.new("L", base.size, 0), active)
    changed = mask.histogram()[255]
    changed_ratio = changed / total if total else 0.0
    peak_tile = 0.0
    changed_regions: tuple[Region, ...] = ()
    if changed:
        # Whole tiles only: a sliver at the edge would reach any ratio with a few pixels.
        tiles = mask.crop((0, 0, width - width % tile, height - height % tile)).reduce(tile)
        peak_tile = tiles.getextrema()[1] / 255.0
        changed_regions = _changed_areas(tiles, tile, tile_threshold, width, height)

    channel_sum = sum(
        sum(i * count for i, count in enumerate(ch.histogram())) for ch in (r, g, b)
    )
    mean_abs = channel_sum / (total * 3) if total else 0.0
    similarity = max(0.0, min(1.0, 1.0 - mean_abs / 255.0))
    if size_mismatch and not allow_cross_resolution:
        similarity = 0.0

    dimmed = Image.blend(cur_resized, Image.new("RGB", cur_resized.size, (0, 0, 0)), 0.55)
    if active is not None:
        # Muted slate tint + outline marks excluded areas (distinct from magenta changes).
        tinted = Image.blend(dimmed, Image.new("RGB", dimmed.size, _IGNORE_TINT), 0.6)
        dimmed = Image.composite(dimmed, tinted, active)
        outline = ImageDraw.Draw(dimmed)
        for left, top, right, bottom in boxes:
            outline.rectangle((left, top, right - 1, bottom - 1), outline=_IGNORE_OUTLINE)
    highlight = Image.new("RGB", cur_resized.size, _CHANGE_HIGHLIGHT)
    overlay = Image.composite(highlight, dimmed, mask)
    return VisualDiffResult(
        similarity=similarity,
        changed_pixel_ratio=changed_ratio,
        diff_png_bytes=_encode_png(overlay),
        width=width,
        height=height,
        size_mismatch=size_mismatch,
        ignored_pixel_ratio=ignored / frame_total if frame_total else 0.0,
        aspect_ratio_mismatch=aspect_ratio_mismatch,
        peak_tile_changed_ratio=peak_tile,
        changed_regions=changed_regions,
    )


def _normalize_text(value: str | None) -> str:
    if value is None:
        return ""
    return " ".join(value.split()).casefold()


def compare_roi(
    spec: WatchRegionSpec,
    baseline_png: bytes,
    current_png: bytes,
    *,
    baseline_text: str | None = None,
    current_text: str | None = None,
    reference_resolution: Resolution | None = None,
    ignore_regions: Sequence[Region | NormalizedRegion] = (),
    allow_cross_resolution: bool = False,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> tuple[RoiComparisonResult, bytes]:
    """Compare one watched ROI; returns the result and the diff overlay PNG bytes.

    The ROI is resolved per image (normalized-only specs never fall back to the full
    frame); ``RoiComparisonResult.region`` records the ROI resolved for the current image.
    When ``allow_cross_resolution=True`` and baseline vs current aspect ratios are
    incompatible, stretched pixel regression is skipped (``CROSS_DEVICE_UNVERIFIED``)
    while OCR text checks remain fully active.
    """
    with Image.open(io.BytesIO(current_png)) as probe:
        current_resolution = Resolution(width=probe.width, height=probe.height)
    resolved_region = spec.resolve_region(
        current_resolution, reference_resolution, ui_scale_mode=ui_scale_mode
    )
    visual = compute_visual_diff(
        baseline_png,
        current_png,
        region=spec.region,
        normalized_region=spec.normalized_region,
        reference_resolution=reference_resolution,
        ignore_regions=ignore_regions,
        allow_cross_resolution=allow_cross_resolution,
        ui_scale_mode=ui_scale_mode,
    )
    aspect_unverified = visual.aspect_ratio_mismatch and spec.check_visual
    visual_changed = spec.check_visual and not aspect_unverified and visual.similarity < spec.visual_threshold
    data_changed = spec.check_ocr and _normalize_text(baseline_text) != _normalize_text(current_text)

    if (
        spec.expected_text is not None
        and spec.check_ocr
        and _normalize_text(current_text) != _normalize_text(spec.expected_text)
    ):
        status = "REGRESSION"
        reason = f"current text {current_text!r} does not match expected {spec.expected_text!r}"
    elif spec.expect_change:
        if data_changed or visual_changed:
            status, reason = "EXPECTED_CHANGE", "change observed as expected"
        elif aspect_unverified:
            status = "CROSS_DEVICE_UNVERIFIED"
            reason = "aspect ratio mismatch between baseline and current device; visual diff skipped"
        else:
            status, reason = "REGRESSION", "expected a change but ROI is unchanged"
    elif data_changed:
        status = "DATA_CHANGED"
        reason = f"text changed from {baseline_text!r} to {current_text!r}"
    elif aspect_unverified:
        status = "CROSS_DEVICE_UNVERIFIED"
        reason = "aspect ratio mismatch between baseline and current device; visual diff skipped"
    elif visual_changed:
        status = "UI_CHANGED"
        reason = f"visual similarity {visual.similarity:.4f} below threshold {spec.visual_threshold}"
    else:
        status, reason = "UNCHANGED", "no change detected"

    result = RoiComparisonResult(
        name=spec.name,
        region=resolved_region,
        status=status,
        visual_similarity=None if aspect_unverified else visual.similarity,
        changed_pixel_ratio=None if aspect_unverified else visual.changed_pixel_ratio,
        visual_changed=visual_changed,
        baseline_text=baseline_text,
        current_text=current_text,
        expected_text=spec.expected_text,
        data_changed=data_changed,
        reason=reason,
    )
    return result, visual.diff_png_bytes
