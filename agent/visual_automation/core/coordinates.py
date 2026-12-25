"""Resolution-independent coordinate primitives (stdlib only).

This module owns the pixel-space :class:`Region` primitive together with the
normalized (``0.0..1.0``) coordinate types used to author scenarios once and run
them on devices with different resolutions, orientations, and pixel densities
(e.g. Retina ``px`` screenshots vs. WDA logical ``pt`` input coordinates).

``Region`` is defined here (instead of ``models``) so that ``models`` can depend on
the coordinate helpers without an import cycle. ``models.Region`` re-exports the
identical class, so existing ``from ..core.models import Region`` callers are unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import math
from typing import Any, Mapping

from .errors import ScenarioConfigError


# Absolute tolerance for float noise when converting normalized values to pixel edges
# (e.g. ``(0.1 + 0.2) * 1000 == 300.00000000000006`` must not ceil to 301).
_PIXEL_EDGE_EPS = 1e-6
# Tolerance for ``x + width <= 1.0`` style bound checks of normalized regions.
_UNIT_SUM_EPS = 1e-9


@dataclass(frozen=True)
class Region:
    """Pixel-space bounding box (top-left origin)."""

    x: int
    y: int
    width: int
    height: int

    def __post_init__(self) -> None:
        for name, value in (
            ("x", self.x),
            ("y", self.y),
            ("width", self.width),
            ("height", self.height),
        ):
            if type(value) is not int:
                raise ScenarioConfigError(f"Region.{name} must be an integer")
        if self.x < 0 or self.y < 0:
            raise ScenarioConfigError("Region origin (x, y) must be non-negative")
        if self.width <= 0 or self.height <= 0:
            raise ScenarioConfigError("Region dimensions (width, height) must be positive")

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height

    def clip_to(self, frame_width: int, frame_height: int) -> Region | None:
        """Clamp region to frame bounds; return None if completely outside."""
        x1 = max(0, self.x)
        y1 = max(0, self.y)
        x2 = min(frame_width, self.right)
        y2 = min(frame_height, self.bottom)
        if x2 <= x1 or y2 <= y1:
            return None
        return Region(x=x1, y=y1, width=x2 - x1, height=y2 - y1)

    def to_dict(self) -> dict[str, int]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height}


class ExpectedOrientation(StrEnum):
    """Scenario-declared screen orientation requirement."""

    LANDSCAPE = "landscape"
    PORTRAIT = "portrait"
    ANY = "any"


class UiScaleMode(StrEnum):
    """How a game/app scales its UI canvas across different screen aspect ratios.

    - ``stretch`` (default): independent X/Y proportional scaling (legacy behavior).
    - ``match_width``: uniform scale ``target.w / source.w``, centered vertically.
    - ``match_height``: uniform scale ``target.h / source.h``, centered horizontally.
    - ``expand``: uniform ``min(sx, sy)`` (Unity CanvasScaler Expand), centered.
    - ``shrink``: uniform ``max(sx, sy)`` (Unity CanvasScaler Shrink), centered.
    - ``letterbox``: uniform ``min(sx, sy)`` inside a centered safe viewport.
    """

    STRETCH = "stretch"
    MATCH_WIDTH = "match_width"
    MATCH_HEIGHT = "match_height"
    EXPAND = "expand"
    SHRINK = "shrink"
    LETTERBOX = "letterbox"


# Canonical long/short ratio labels used to group compatible devices into baseline buckets.
_ASPECT_BUCKETS: tuple[tuple[str, float], ...] = (
    ("1x1", 1.0),
    ("4x3", 4.0 / 3.0),
    ("3x2", 1.5),
    ("16x10", 1.6),
    ("16x9", 16.0 / 9.0),
    ("18x9", 2.0),
    ("20x9", 2.2),  # Covers both 19.5:9 (2.17) iPhones and 20:9 (2.22) Android phones
    ("21x9", 21.0 / 9.0),
)
DEFAULT_ASPECT_RATIO_REL_TOL = 0.08


def expected_ui_scale(
    source: Resolution,
    target: Resolution,
    mode: UiScaleMode = UiScaleMode.STRETCH,
) -> float:
    """Estimate the uniform UI template scale factor from ``source`` to ``target``."""
    source = _require_resolution("source", source)
    target = _require_resolution("target", target)
    if not isinstance(mode, UiScaleMode):
        raise ScenarioConfigError("mode must be a UiScaleMode")
    sx = target.width / source.width
    sy = target.height / source.height
    if mode is UiScaleMode.MATCH_WIDTH:
        return sx
    if mode is UiScaleMode.MATCH_HEIGHT:
        return sy
    if mode in (UiScaleMode.EXPAND, UiScaleMode.LETTERBOX):
        return min(sx, sy)
    if mode is UiScaleMode.SHRINK:
        return max(sx, sy)
    return math.sqrt(sx * sy)


def aspect_ratio_bucket(resolution: Resolution) -> str:
    """Return a canonical orientation + aspect-ratio bucket label (e.g. ``portrait_20x9``).

    Devices with the same orientation and nearly identical aspect ratio (e.g. 1080x2400
    and 1440x3200, or 19.5:9 and 20:9 phones) share a bucket, while materially different
    aspect ratios (e.g. 16:10 tablet vs 20:9 phone) map to distinct buckets.
    """
    res = _require_resolution("resolution", resolution)
    long_side = max(res.width, res.height)
    short_side = min(res.width, res.height)
    ratio = long_side / short_side
    best_name: str | None = None
    best_rel = float("inf")
    for name, ref_ratio in _ASPECT_BUCKETS:
        rel = abs(ratio - ref_ratio) / max(ratio, ref_ratio)
        if rel < best_rel:
            best_rel = rel
            best_name = name
    if best_name is not None and best_rel <= 0.05:
        label = best_name
    else:
        label = f"{ratio:.2f}"
    return f"{res.orientation}_{label}"


def aspect_ratios_compatible(
    a: Resolution,
    b: Resolution,
    *,
    rel_tol: float = DEFAULT_ASPECT_RATIO_REL_TOL,
) -> bool:
    """Return True when ``a`` and ``b`` share orientation and aspect ratio within ``rel_tol``."""
    a = _require_resolution("a", a)
    b = _require_resolution("b", b)
    if a.orientation != b.orientation:
        return False
    ra = a.aspect_ratio
    rb = b.aspect_ratio
    return abs(ra - rb) / max(ra, rb) <= rel_tol


def _require_mapping(data: Any, label: str, keys: tuple[str, ...]) -> Mapping[str, Any]:
    if not isinstance(data, Mapping):
        raise ScenarioConfigError(f"{label} must be a mapping with keys {list(keys)}")
    missing = [key for key in keys if key not in data]
    if missing:
        raise ScenarioConfigError(f"{label} is missing required keys {missing}")
    unknown = sorted(str(key) for key in data if key not in keys)
    if unknown:
        raise ScenarioConfigError(f"{label} has unknown keys {unknown}")
    return data


def _require_unit_float(label: str, value: Any) -> float:
    """Validate a finite, non-bool real number in ``[0.0, 1.0]`` and return it as float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ScenarioConfigError(f"{label} must be a finite number in [0.0, 1.0]")
    result = float(value)
    if not math.isfinite(result) or not 0.0 <= result <= 1.0:
        raise ScenarioConfigError(f"{label} must be a finite number in [0.0, 1.0]")
    return result


def _require_pixel_int(label: str, value: Any) -> int:
    if type(value) is not int:
        raise ScenarioConfigError(f"{label} must be an integer")
    return value


def _require_resolution(label: str, value: Any) -> Resolution:
    if not isinstance(value, Resolution):
        raise ScenarioConfigError(f"{label} must be a Resolution")
    return value


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


@dataclass(frozen=True)
class Resolution:
    """Strictly positive integer screen/frame size (pixels or logical points)."""

    width: int
    height: int

    def __post_init__(self) -> None:
        for name, value in (("width", self.width), ("height", self.height)):
            if type(value) is not int or value <= 0:
                raise ScenarioConfigError(f"Resolution.{name} must be a positive integer")

    @property
    def orientation(self) -> str:
        if self.width > self.height:
            return "landscape"
        if self.height > self.width:
            return "portrait"
        return "square"

    @property
    def is_landscape(self) -> bool:
        return self.width > self.height

    @property
    def is_portrait(self) -> bool:
        return self.height > self.width

    @property
    def aspect_ratio(self) -> float:
        return self.width / self.height

    def matches_orientation(self, expected: ExpectedOrientation) -> bool:
        """Return True if ``expected`` is ANY or equals this resolution's orientation.

        A square resolution only matches ``ANY``.
        """
        if not isinstance(expected, ExpectedOrientation):
            raise ScenarioConfigError("expected orientation must be an ExpectedOrientation")
        if expected is ExpectedOrientation.ANY:
            return True
        return self.orientation == expected.value

    def swapped(self) -> Resolution:
        return Resolution(width=self.height, height=self.width)

    def to_dict(self) -> dict[str, int]:
        return {"width": self.width, "height": self.height}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Resolution:
        obj = _require_mapping(data, "Resolution", ("width", "height"))
        return cls(width=obj["width"], height=obj["height"])


@dataclass(frozen=True)
class NormalizedPoint:
    """Resolution-independent point; ``(0, 0)`` is top-left, ``(1, 1)`` bottom-right."""

    x: float
    y: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "x", _require_unit_float("NormalizedPoint.x", self.x))
        object.__setattr__(self, "y", _require_unit_float("NormalizedPoint.y", self.y))

    def to_pixels(self, resolution: Resolution) -> tuple[int, int]:
        """Map to integer pixels, rounded and clamped into ``[0, w-1] x [0, h-1]``."""
        res = _require_resolution("resolution", resolution)
        px = _clamp(round(self.x * res.width), 0, res.width - 1)
        py = _clamp(round(self.y * res.height), 0, res.height - 1)
        return px, py

    @classmethod
    def from_pixels(cls, x: int, y: int, resolution: Resolution) -> NormalizedPoint:
        """Normalize integer pixels; out-of-frame pixels are clamped to ``[0.0, 1.0]``."""
        res = _require_resolution("resolution", resolution)
        px = _require_pixel_int("x", x)
        py = _require_pixel_int("y", y)
        return cls(
            x=min(1.0, max(0.0, px / res.width)),
            y=min(1.0, max(0.0, py / res.height)),
        )

    def to_dict(self) -> dict[str, float]:
        return {"x": self.x, "y": self.y}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> NormalizedPoint:
        obj = _require_mapping(data, "NormalizedPoint", ("x", "y"))
        return cls(x=obj["x"], y=obj["y"])


@dataclass(frozen=True)
class NormalizedRegion:
    """Resolution-independent bounding box expressed as fractions of the frame size."""

    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        for name in ("x", "y", "width", "height"):
            object.__setattr__(
                self, name, _require_unit_float(f"NormalizedRegion.{name}", getattr(self, name))
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ScenarioConfigError("NormalizedRegion width and height must be > 0.0")
        if self.x + self.width > 1.0 + _UNIT_SUM_EPS:
            raise ScenarioConfigError("NormalizedRegion x + width must be <= 1.0")
        if self.y + self.height > 1.0 + _UNIT_SUM_EPS:
            raise ScenarioConfigError("NormalizedRegion y + height must be <= 1.0")

    def to_pixel_region(self, resolution: Resolution) -> Region:
        """Floor the top-left edge, ceil the bottom-right edge, clamp inside the frame.

        The result is always at least 1x1 pixel and fully inside ``resolution``.
        """
        res = _require_resolution("resolution", resolution)
        left = _clamp(math.floor(self.x * res.width + _PIXEL_EDGE_EPS), 0, res.width - 1)
        top = _clamp(math.floor(self.y * res.height + _PIXEL_EDGE_EPS), 0, res.height - 1)
        right = _clamp(
            math.ceil((self.x + self.width) * res.width - _PIXEL_EDGE_EPS), left + 1, res.width
        )
        bottom = _clamp(
            math.ceil((self.y + self.height) * res.height - _PIXEL_EDGE_EPS), top + 1, res.height
        )
        return Region(x=left, y=top, width=right - left, height=bottom - top)

    @classmethod
    def from_pixel_region(cls, region: Region, resolution: Resolution) -> NormalizedRegion:
        """Normalize a pixel region; parts outside ``resolution`` are clipped first.

        Raises ``ScenarioConfigError`` if the region lies completely outside the frame.
        """
        res = _require_resolution("resolution", resolution)
        if not isinstance(region, Region):
            raise ScenarioConfigError("region must be a Region")
        clipped = region.clip_to(res.width, res.height)
        if clipped is None:
            raise ScenarioConfigError(
                f"Region {region.to_dict()} lies outside resolution {res.width}x{res.height}"
            )
        x = clipped.x / res.width
        y = clipped.y / res.height
        return cls(
            x=x,
            y=y,
            width=min(clipped.width / res.width, 1.0 - x),
            height=min(clipped.height / res.height, 1.0 - y),
        )

    def to_dict(self) -> dict[str, float]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> NormalizedRegion:
        obj = _require_mapping(data, "NormalizedRegion", ("x", "y", "width", "height"))
        return cls(x=obj["x"], y=obj["y"], width=obj["width"], height=obj["height"])


def align_logical_size(logical: Resolution, screenshot: Resolution) -> Resolution:
    """Swap ``logical`` when its orientation is opposite to the screenshot's.

    Devices (e.g. iOS WDA) may report the logical window size in the natural
    portrait orientation while the captured screenshot is landscape, or vice versa.
    Square sizes are never swapped.
    """
    logical = _require_resolution("logical", logical)
    screenshot = _require_resolution("screenshot", screenshot)
    if (logical.is_landscape and screenshot.is_portrait) or (
        logical.is_portrait and screenshot.is_landscape
    ):
        return logical.swapped()
    return logical


def map_screenshot_point_to_logical(
    px: int, py: int, screenshot: Resolution, logical: Resolution
) -> tuple[int, int]:
    """Map a screenshot pixel (e.g. Retina px) to logical input coordinates (e.g. pt).

    ``logical`` is first aligned to the screenshot orientation, then the point is scaled
    proportionally and clamped to ``[0, w-1] x [0, h-1]`` of the aligned logical size.
    """
    px = _require_pixel_int("px", px)
    py = _require_pixel_int("py", py)
    screenshot = _require_resolution("screenshot", screenshot)
    aligned = align_logical_size(logical, screenshot)
    lx = _clamp(round(px * aligned.width / screenshot.width), 0, aligned.width - 1)
    ly = _clamp(round(py * aligned.height / screenshot.height), 0, aligned.height - 1)
    return lx, ly


def _require_scale_mode(value: Any) -> UiScaleMode:
    if not isinstance(value, UiScaleMode):
        raise ScenarioConfigError("scale_mode must be a UiScaleMode")
    return value


def scale_pixel_point(
    x: int,
    y: int,
    source: Resolution,
    target: Resolution,
    *,
    scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> tuple[int, int]:
    """Scale a pixel point between resolutions according to ``scale_mode`` (no orientation swap)."""
    mode = _require_scale_mode(scale_mode)
    if mode is UiScaleMode.STRETCH:
        return NormalizedPoint.from_pixels(x, y, source).to_pixels(target)
    px = _require_pixel_int("x", x)
    py = _require_pixel_int("y", y)
    source = _require_resolution("source", source)
    target = _require_resolution("target", target)
    scale = expected_ui_scale(source, target, mode)
    tx = (px - source.width / 2.0) * scale + target.width / 2.0
    ty = (py - source.height / 2.0) * scale + target.height / 2.0
    return (
        _clamp(round(tx), 0, target.width - 1),
        _clamp(round(ty), 0, target.height - 1),
    )


def scale_pixel_region(
    region: Region,
    source: Resolution,
    target: Resolution,
    *,
    scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> Region:
    """Scale a pixel region between resolutions according to ``scale_mode`` (no orientation swap)."""
    mode = _require_scale_mode(scale_mode)
    if mode is UiScaleMode.STRETCH:
        return NormalizedRegion.from_pixel_region(region, source).to_pixel_region(target)
    if not isinstance(region, Region):
        raise ScenarioConfigError("region must be a Region")
    source = _require_resolution("source", source)
    target = _require_resolution("target", target)
    clipped = region.clip_to(source.width, source.height)
    if clipped is None:
        raise ScenarioConfigError(
            f"Region {region.to_dict()} lies outside resolution {source.width}x{source.height}"
        )
    scale = expected_ui_scale(source, target, mode)
    half_sw = source.width / 2.0
    half_sh = source.height / 2.0
    half_tw = target.width / 2.0
    half_th = target.height / 2.0
    left_f = (clipped.x - half_sw) * scale + half_tw
    top_f = (clipped.y - half_sh) * scale + half_th
    right_f = (clipped.right - half_sw) * scale + half_tw
    bottom_f = (clipped.bottom - half_sh) * scale + half_th
    left = _clamp(math.floor(left_f + _PIXEL_EDGE_EPS), 0, target.width - 1)
    top = _clamp(math.floor(top_f + _PIXEL_EDGE_EPS), 0, target.height - 1)
    right = _clamp(math.ceil(right_f - _PIXEL_EDGE_EPS), left + 1, target.width)
    bottom = _clamp(math.ceil(bottom_f - _PIXEL_EDGE_EPS), top + 1, target.height)
    return Region(x=left, y=top, width=right - left, height=bottom - top)


def map_normalized_point(
    point: NormalizedPoint,
    target: Resolution,
    *,
    reference_resolution: Resolution | None = None,
    scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> tuple[int, int]:
    """Map a normalized point to ``target`` pixels, honoring ``scale_mode`` when reference is known."""
    mode = _require_scale_mode(scale_mode)
    target = _require_resolution("target", target)
    if mode is UiScaleMode.STRETCH or reference_resolution is None or reference_resolution == target:
        return point.to_pixels(target)
    source = _require_resolution("reference_resolution", reference_resolution)
    scale = expected_ui_scale(source, target, mode)
    tx = (point.x - 0.5) * source.width * scale + target.width / 2.0
    ty = (point.y - 0.5) * source.height * scale + target.height / 2.0
    return (
        _clamp(round(tx), 0, target.width - 1),
        _clamp(round(ty), 0, target.height - 1),
    )


def map_normalized_region(
    region: NormalizedRegion,
    target: Resolution,
    *,
    reference_resolution: Resolution | None = None,
    scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> Region:
    """Map a normalized region to ``target`` pixels, honoring ``scale_mode`` when reference is known."""
    mode = _require_scale_mode(scale_mode)
    target = _require_resolution("target", target)
    if mode is UiScaleMode.STRETCH or reference_resolution is None or reference_resolution == target:
        return region.to_pixel_region(target)
    source = _require_resolution("reference_resolution", reference_resolution)
    scale = expected_ui_scale(source, target, mode)
    half_tw = target.width / 2.0
    half_th = target.height / 2.0
    left_f = (region.x - 0.5) * source.width * scale + half_tw
    top_f = (region.y - 0.5) * source.height * scale + half_th
    right_f = (region.x + region.width - 0.5) * source.width * scale + half_tw
    bottom_f = (region.y + region.height - 0.5) * source.height * scale + half_th
    left = _clamp(math.floor(left_f + _PIXEL_EDGE_EPS), 0, target.width - 1)
    top = _clamp(math.floor(top_f + _PIXEL_EDGE_EPS), 0, target.height - 1)
    right = _clamp(math.ceil(right_f - _PIXEL_EDGE_EPS), left + 1, target.width)
    bottom = _clamp(math.ceil(bottom_f - _PIXEL_EDGE_EPS), top + 1, target.height)
    return Region(x=left, y=top, width=right - left, height=bottom - top)


__all__ = [
    "DEFAULT_ASPECT_RATIO_REL_TOL",
    "ExpectedOrientation",
    "NormalizedPoint",
    "NormalizedRegion",
    "Region",
    "Resolution",
    "UiScaleMode",
    "align_logical_size",
    "aspect_ratio_bucket",
    "aspect_ratios_compatible",
    "expected_ui_scale",
    "map_normalized_point",
    "map_normalized_region",
    "map_screenshot_point_to_logical",
    "scale_pixel_point",
    "scale_pixel_region",
]
