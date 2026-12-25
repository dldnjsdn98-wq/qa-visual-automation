"""Repeat one device's input on another device that shows the same app.

A tap goes to the same button on the other screen, wherever it is there. When that button is not
certain the plan has no action: pressing something else would be worse than asking the user.
"""

from __future__ import annotations

from dataclasses import dataclass
import io
import math

from PIL import Image, ImageStat

from ..core.models import ActionKind, InputAction
from ..vision.counterpart import find_counterpart


# A drag starts near the same share of the screen; browser bars moved buttons by up to 0.126.
_MAX_DRIFT = 0.13
_PROBES = 3


@dataclass(frozen=True)
class MirrorPlan:
    """``action`` for the other device, or ``None`` with the ``reason`` the user has to act there."""

    action: InputAction | None
    reason: str


def _size(png: bytes) -> tuple[int, int]:
    with Image.open(io.BytesIO(png)) as raw:
        return raw.size


def _slide(start: float, distance: float, limit: int) -> tuple[int, int]:
    """Start and end of a move inside ``0..limit-1``, keeping its distance when it fits at all."""
    distance = max(-(limit - 1.0), min(limit - 1.0, distance))
    low, high = max(0.0, -distance), min(limit - 1.0, limit - 1.0 - distance)
    start = min(max(start, low), high)
    return round(start), min(max(round(start + distance), 0), limit - 1)


def _same_screen(source_png: bytes, target_png: bytes) -> bool:
    """Whether something of the source screen is on the target screen, tried at its most detailed places."""
    with Image.open(io.BytesIO(source_png)) as raw:
        gray = raw.convert("L")
    cell_w, cell_h = gray.width // 8, gray.height // 8
    cells = [(column * cell_w, row * cell_h) for row in range(1, 7) for column in range(1, 7)]
    cells.sort(key=lambda c: ImageStat.Stat(gray.crop((*c, c[0] + cell_w, c[1] + cell_h))).stddev[0], reverse=True)
    return any(
        find_counterpart(source_png, (x + cell_w // 2, y + cell_h // 2), target_png).found for x, y in cells[:_PROBES]
    )


def plan_mirrored_action(source_png: bytes, target_png: bytes, action: InputAction) -> MirrorPlan:
    """Turn an input on the source screen (pixels) into the same input on the target screen."""
    if action.kind is ActionKind.TAP:
        spot = find_counterpart(source_png, (action.x, action.y), target_png)
        if not spot.found:
            return MirrorPlan(None, spot.reason)
        return MirrorPlan(InputAction(kind=ActionKind.TAP, x=spot.x, y=spot.y), "found")
    if action.kind is not ActionKind.SWIPE:
        return MirrorPlan(action, "same_key")

    (sw, sh), (tw, th) = _size(source_png), _size(target_png)
    ratio = min(tw, th) / min(sw, sh)
    dx, dy = action.x2 - action.x, action.y2 - action.y
    middle = (action.x + dx // 2, action.y + dy // 2)
    zoom, start_x, start_y = ratio, action.x / sw * tw, action.y / sh * th
    wrong: str | None = None
    empty = 0
    for x, y in ((action.x, action.y), (action.x2, action.y2), middle):
        spot = find_counterpart(source_png, (x, y), target_png)
        if spot.found:
            wrong = None
            # A far match is another cell of a repeating list: it proves the screen, not the place.
            near = math.hypot(spot.x - start_x, spot.y - start_y) <= _MAX_DRIFT * min(tw, th)
            if (x, y) == (action.x, action.y) and near:
                zoom, start_x, start_y = ratio * (spot.scale or 1.0), spot.x, spot.y
            break
        if spot.reason not in ("plain_area", "ambiguous"):
            wrong = wrong or spot.reason
        empty += spot.reason == "plain_area"
    # Dragging an empty or repeating area is the same anywhere near; a different screen is not.
    if wrong is not None:
        return MirrorPlan(None, wrong)
    if empty == 3 and not _same_screen(source_png, target_png):
        return MirrorPlan(None, "not_similar")
    x1, x2 = _slide(start_x, dx * zoom, tw)
    y1, y2 = _slide(start_y, dy * zoom, th)
    return MirrorPlan(
        InputAction(kind=ActionKind.SWIPE, x=x1, y=y1, x2=x2, y2=y2, duration_ms=action.duration_ms), "found"
    )
