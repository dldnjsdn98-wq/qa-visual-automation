"""Find the same button on another device's screen.

Two devices show one app with different sizes, spacing, fonts and browser bars, so the tapped
point cannot simply be scaled, and one screen often repeats a button ("Buy" on every card).
The search therefore works in two steps on small gray copies:

1. places that look like the tapped area, at several scales;
2. for each place, whether the surroundings are laid out like those of the tapped point.

A place counts only when its surroundings fit and no other place fits nearly as well. When the source
screen itself repeats the button, the place must also read like the tapped row or card and not like
one of the others: the tapped one may be missing on the other device. Pure Pillow, no device I/O.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import io
import math
from operator import mul
from statistics import fmean, median
from typing import Sequence

from PIL import Image

# Work sizes: the source's short side in pixels. At the first, buttons keep 6-12 px high text, enough to
# tell them apart. The next ones see more around a tap in the empty middle of a large card.
_WORK_SHORTS = (270, 135, 80)
_SCALES = (0.7, 0.78, 0.86, 0.95, 1.05, 1.16, 1.28, 1.42)
_TAP_W, _TAP_H = 30, 15
_PART_W, _PART_H = 22, 12
_REACH_X, _REACH_Y = 0.16, 0.3
_MAX_PLACES = 14
_MAX_PARTS = 18
_MIN_TWIN = 0.8
_MAX_TWINS = 6
_TELLING_PARTS = 5
_MIN_STD = 5.0
MIN_SCORE = 0.66
MIN_LEAD = 0.05
# The nearest windows that tell two twins apart: right places led by 0.06 or more, or simply fitted well;
# places in the wrong row or card stayed under 0.03.
MIN_TWIN_LEAD = 0.045
GOOD_FIT = 0.8
# A button behind a popup looks the same but darker. The same button on both devices stayed within 0.77-1.24.
_MAX_BRIGHTNESS_RATIO = 1.7


@dataclass(frozen=True)
class CounterpartResult:
    """Where the tapped point lies on the other screen; ``x``/``y`` are ``None`` when it is not certain."""

    x: int | None
    y: int | None
    score: float
    runner_up: float
    reason: str  # "found" | "not_similar" | "ambiguous" | "covered" | "plain_area"
    scale: float | None = None

    @property
    def found(self) -> bool:
        return self.x is not None


@dataclass(frozen=True)
class _Place:
    """A place on the shrunk target screen (corner of the button window) with its score."""

    score: float
    shrink: float
    x: int
    y: int
    image: Image.Image


class _Window:
    """Zero-mean pixels of one source window, to be looked for on the other screen."""

    __slots__ = ("values", "norm", "mean", "w", "h")

    def __init__(self, image: Image.Image, x: int, y: int, w: int, h: int) -> None:
        raw = image.crop((x, y, x + w, y + h)).tobytes()
        self.mean = sum(raw) / len(raw)
        self.values = [v - self.mean for v in raw]
        self.norm = math.sqrt(sum(map(mul, self.values, self.values)))
        self.w, self.h = w, h

    @property
    def std(self) -> float:
        return self.norm / math.sqrt(self.w * self.h)

    def similarity(self, image: Image.Image, x: int, y: int) -> float:
        raw = image.crop((x, y, x + self.w, y + self.h)).tobytes()
        total = sum(raw)
        spread = sum(map(mul, raw, raw)) - total * total / len(raw)
        if spread < 1.0 or self.norm < 1e-6:
            return 0.0
        return sum(map(mul, self.values, raw)) / (self.norm * math.sqrt(spread))


def _gray(png: bytes) -> Image.Image:
    with Image.open(io.BytesIO(png)) as raw:
        return raw.convert("L")


def _resized(image: Image.Image, factor: float) -> Image.Image:
    size = (max(8, round(image.width * factor)), max(8, round(image.height * factor)))
    return image.resize(size, Image.Resampling.BOX, reducing_gap=2.0)


def _best_near(window: _Window, image: Image.Image, x: float, y: float, slack_x: int, slack_y: int, step: int) -> float:
    best = -1.0
    max_x, max_y = image.width - window.w, image.height - window.h
    for ny in range(max(0, round(y) - slack_y), min(max_y, round(y) + slack_y) + 1, step):
        for nx in range(max(0, round(x) - slack_x), min(max_x, round(x) + slack_x) + 1, step):
            best = max(best, window.similarity(image, nx, ny))
    return best


def _parts(image: Image.Image, tap_x: int, tap_y: int) -> list[tuple[_Window, int, int, float]]:
    """Detailed windows around the tapped point with their offset from it and weight (near counts more)."""
    found = []
    for row in range(-9, 10):
        for column in range(-6, 7):
            dx, dy = column * _PART_W, row * _PART_H
            x, y = tap_x + dx - _PART_W // 2, tap_y + dy - _PART_H // 2
            if (row, column) == (0, 0) or x < 0 or y < 0 or x + _PART_W > image.width or y + _PART_H > image.height:
                continue
            window = _Window(image, x, y, _PART_W, _PART_H)
            if window.std < _MIN_STD:
                continue
            weight = 1.0 / (1.0 + math.hypot(dx, dy) / 60.0)
            found.append((window, dx, dy, weight))
    found.sort(key=lambda part: part[3] * min(part[0].std, 30.0), reverse=True)
    return found[:_MAX_PARTS]


def _twins(button: _Window, source: Image.Image, left: int, top: int) -> list[tuple[int, int]]:
    """Offsets to other places on the source screen that look like the tapped button."""
    reach_x, reach_y = round(source.width * 2 * _REACH_X), round(source.height * 2 * _REACH_Y)
    max_x, max_y = source.width - button.w, source.height - button.h
    hits = []
    for y in range(max(0, top - reach_y), min(max_y, top + reach_y) + 1, 2):
        for x in range(max(0, left - reach_x), min(max_x, left + reach_x) + 1):
            if abs(x - left) > 8 or abs(y - top) > 8:
                score = button.similarity(source, x, y)
                if score >= 0.35:
                    hits.append((score, x, y))
    hits.sort(reverse=True)
    seen: list[tuple[int, int]] = []
    twins = []
    for _, x, y in hits:
        if len(seen) == 2 * _MAX_TWINS or len(twins) == _MAX_TWINS:
            break
        if any(abs(x - sx) <= 6 and abs(y - sy) <= 5 for sx, sy in seen):
            continue
        seen.append((x, y))
        score, y = max((button.similarity(source, x, ny), ny) for ny in range(max(0, y - 1), min(max_y, y + 1) + 1))
        if score >= _MIN_TWIN:
            twins.append((x - left, y - top))
    return twins


def _telling_parts(
    source: Image.Image, tap_x: int, tap_y: int, twin: tuple[int, int]
) -> list[tuple[_Window, _Window, int, int]]:
    """The nearest windows that differ between the tapped button and its twin, from both, with their offset.

    Only windows on the tapped side of the middle between the two count: the rest belongs to the twin.
    """
    middle = (twin[0] ** 2 + twin[1] ** 2) / 2
    offsets = [
        (column * _PART_W, row * _PART_H)
        for row in range(-9, 10) for column in range(-20, 21)
        if (row, column) != (0, 0) and abs(column * _PART_W * twin[0] + row * _PART_H * twin[1]) <= middle
    ]
    found = []
    for dx, dy in sorted(offsets, key=lambda offset: math.hypot(*offset)):
        x, y = tap_x + dx - _PART_W // 2, tap_y + dy - _PART_H // 2
        there_x, there_y = x + twin[0], y + twin[1]
        if (
            min(x, there_x) < 0 or max(x, there_x) + _PART_W > source.width
            or min(y, there_y) < 0 or max(y, there_y) + _PART_H > source.height
        ):
            continue
        here = _Window(source, x, y, _PART_W, _PART_H)
        if here.std < _MIN_STD or _best_near(here, source, there_x, there_y, 2, 1, 1) >= 0.7:
            continue
        found.append((here, _Window(source, there_x, there_y, _PART_W, _PART_H), dx, dy))
        if len(found) == _TELLING_PARTS:
            break
    return found


def _reads_like_tapped(place: _Place, corner: tuple[int, int], telling: list[tuple[_Window, _Window, int, int]]) -> bool:
    """Whether the place shows the tapped row or card rather than the twin's."""
    if not telling:
        return False
    fits, leads = [], []
    for here, there, dx, dy in telling:
        x, y = place.x + corner[0] + dx - _PART_W // 2, place.y + corner[1] + dy - _PART_H // 2
        slack = (3 + round(abs(dx) * 0.15), 2 + round(abs(dy) * 0.12), 1)
        fits.append(max(0.0, _best_near(here, place.image, x, y, *slack)))
        other = max(0.0, _best_near(there, place.image, x, y, *slack)) if there.std >= _MIN_STD else 0.0
        leads.append(fits[-1] - other)
    return median(leads) >= MIN_TWIN_LEAD or fmean(fits) >= GOOD_FIT


def find_counterpart(
    source_png: bytes, tap: tuple[int, int], target_png: bytes, *, scales: Sequence[float] = _SCALES
) -> CounterpartResult:
    """Locate the element at ``tap`` (source pixels) on the target screen.

    ``scales`` are target element sizes relative to the source, on top of the ratio of the short sides.
    """
    source_full, target_full = _gray(source_png), _gray(target_png)
    for work_short in _WORK_SHORTS:
        factor = work_short / min(source_full.size)
        source = _resized(source_full, factor)
        tx, ty = round(tap[0] * factor), round(tap[1] * factor)
        left = min(max(0, tx - _TAP_W // 2), source.width - _TAP_W)
        top = min(max(0, ty - _TAP_H // 2), source.height - _TAP_H)
        button = _Window(source, left, top, _TAP_W, _TAP_H)
        if button.std >= _MIN_STD:
            break
    else:
        return CounterpartResult(None, None, 0.0, 0.0, "plain_area")
    parts = _parts(source, tx, ty)
    base = min(source_full.size) / min(target_full.size)

    # 1. Places that look like the tapped area.
    places: list[_Place] = []
    for scale in scales:
        shrink = factor * base / scale  # after this the target's elements are as large as the source's
        target = _resized(target_full, shrink)
        ex = tap[0] / source_full.width * target.width - (tx - left)
        ey = tap[1] / source_full.height * target.height - (ty - top)
        rx, ry = round(target.width * _REACH_X), round(target.height * _REACH_Y)
        hits = []
        for y in range(max(0, round(ey) - ry), min(target.height - _TAP_H, round(ey) + ry) + 1, 2):
            for x in range(max(0, round(ex) - rx), min(target.width - _TAP_W, round(ex) + rx) + 1, 2):
                hits.append((button.similarity(target, x, y), x, y))
        hits.sort(reverse=True)
        kept: list[tuple[float, int, int]] = []
        for score, x, y in hits[:400]:
            if score < 0.35 or len(kept) >= 6:
                break
            if all(abs(x - kx) > 6 or abs(y - ky) > 5 for _, kx, ky in kept):
                kept.append((score, x, y))
        for _, x, y in kept:
            score, x, y = max(
                (button.similarity(target, nx, ny), nx, ny)
                for ny in range(max(0, y - 1), min(target.height - _TAP_H, y + 1) + 1)
                for nx in range(max(0, x - 1), min(target.width - _TAP_W, x + 1) + 1)
            )
            places.append(_Place(score, shrink, x, y, target))
    places.sort(key=lambda place: place.score, reverse=True)

    # 2. Do the surroundings fit?
    total_weight = sum(part[3] for part in parts)
    corner = (tx - left, ty - top)
    judged: list[_Place] = []
    for place in places[:_MAX_PLACES]:
        px, py = place.x + corner[0], place.y + corner[1]
        fit = 0.0
        for window, dx, dy, weight in parts:
            slack_x, slack_y = 2 + round(abs(dx) * 0.12), 2 + round(abs(dy) * 0.12)
            fit += weight * max(0.0, _best_near(
                window, place.image, px + dx - _PART_W // 2, py + dy - _PART_H // 2, slack_x, slack_y, 2
            ))
        around = fit / total_weight if total_weight else place.score
        judged.append(replace(place, score=0.45 * place.score + 0.55 * around))
    if not judged:
        return CounterpartResult(None, None, 0.0, 0.0, "not_similar")
    judged.sort(key=lambda place: place.score, reverse=True)

    def spot(place: _Place) -> tuple[float, float]:
        return (place.x + corner[0]) / place.shrink, (place.y + corner[1]) / place.shrink

    # One entry per real place: the same button is often found at several scales.
    apart = 0.03 * min(target_full.size)
    distinct: list[_Place] = []
    for place in judged:
        if all(math.dist(spot(place), spot(other)) > apart for other in distinct):
            distinct.append(place)
    best = distinct[0]
    runner_up = distinct[1].score if len(distinct) > 1 else 0.0
    if best.score < MIN_SCORE:
        return CounterpartResult(None, None, best.score, runner_up, "not_similar", factor * base / best.shrink)
    rivals = [place for place in distinct if place.score >= MIN_SCORE and best.score - place.score < MIN_LEAD]
    for twin in _twins(button, source, left, top):
        telling = _telling_parts(source, tx, ty, twin)
        if not telling and abs(twin[0]) < _TAP_W and abs(twin[1]) < 1.5 * _TAP_H:
            continue  # the edge of the same button once more
        rivals = [place for place in rivals if _reads_like_tapped(place, corner, telling)]
    if len(rivals) != 1:
        return CounterpartResult(None, None, best.score, runner_up, "ambiguous", factor * base / best.shrink)
    best = rivals[0]
    scale = factor * base / best.shrink
    brightness = _Window(best.image, best.x, best.y, _TAP_W, _TAP_H).mean
    if not 1 / _MAX_BRIGHTNESS_RATIO <= (button.mean + 8.0) / (brightness + 8.0) <= _MAX_BRIGHTNESS_RATIO:
        return CounterpartResult(None, None, best.score, runner_up, "covered", scale)
    x, y = spot(best)
    return CounterpartResult(
        min(max(round(x), 0), target_full.width - 1), min(max(round(y), 0), target_full.height - 1),
        best.score, runner_up, "found", scale,
    )
