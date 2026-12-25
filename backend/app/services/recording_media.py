"""Recording media helpers: PNG crops, state-anchor selection and animated WebP replay.

Extracted from ``backend.app.services.recorder``; file access goes through the shared
``qa_run_store`` primitives (no symlink traversal, atomic writes).
"""
from __future__ import annotations

import io
import math
from operator import mul
from pathlib import Path
from typing import Any, Sequence

from PIL import Image, ImageChops, ImageDraw

from agent.visual_automation.core.models import Region
from backend.app.services.qa_run_store import atomic_write as _atomic_write, regular_file as _regular_file

__all__ = ["MAX_WEBP_WIDTH", "_build_animated_webp", "_choose_anchor_region", "_crop_png", "distinct_anchor_regions"]

MAX_WEBP_WIDTH = 960

# Anchor windows are compared as small gray patches of this size.
_PATCH_W, _PATCH_H = 36, 18
_SAME_SCREEN_SHARE = 0.03  # frames differing less than this show one screen (a toast, a counter)
_STEADY_SHARE = 0.01
_PATCH_DISTINCT = 0.60
_PATCH_MIN_STD = 8.0
_EDGE_STEP = 12
_ANCHOR_CANDIDATES = 12
_SEARCH_REACH = 10  # replay looks for an anchor this many patch pixels around its place


def _crop_png(png_bytes: bytes, region: Region) -> tuple[bytes, Region] | None:
    with Image.open(io.BytesIO(png_bytes)) as raw:
        img = raw.convert("RGB")
    clipped = region.clip_to(img.width, img.height)
    if clipped is None:
        return None
    crop = img.crop((clipped.x, clipped.y, clipped.right, clipped.bottom))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return buf.getvalue(), clipped


def _choose_anchor_region(png_bytes: bytes, width: int, height: int) -> Region:
    """Pick a high-contrast visual patch on the screen as a resilient state anchor."""
    w, h = _anchor_size(width, height)
    candidates = [
        (max(0, (width - w) // 2), max(0, int(height * 0.14))),
        (max(0, int(width * 0.12)), max(0, int(height * 0.12))),
        (max(0, (width - w) // 2), max(0, (height - h) // 2)),
        (max(0, int(width * 0.12)), max(0, int(height * 0.72))),
    ]
    best_region = Region(x=candidates[0][0], y=candidates[0][1], width=w, height=h)
    best_score = -1.0
    try:
        with Image.open(io.BytesIO(png_bytes)) as raw:
            gray = raw.convert("L")
            for cx, cy in candidates:
                cand = Region(x=cx, y=cy, width=w, height=h).clip_to(gray.width, gray.height)
                if cand is None:
                    continue
                patch = gray.crop((cand.x, cand.y, cand.right, cand.bottom))
                # Downsample to compute fast contrast variance
                small = patch.resize((32, 16))
                vals = small.tobytes()
                mean = sum(vals) / len(vals)
                var = sum((v - mean) ** 2 for v in vals) / len(vals)
                if var > best_score:
                    best_score = var
                    best_region = cand
    except Exception:
        pass
    return best_region


def _anchor_size(width: int, height: int) -> tuple[int, int]:
    return max(32, min(360, width // 4)), max(32, min(180, height // 5))


def _patch(small: Image.Image, x: int, y: int) -> tuple[list[float], float]:
    """Zero-mean pixels of one window and their norm."""
    raw = small.crop((x, y, x + _PATCH_W, y + _PATCH_H)).tobytes()
    mean = sum(raw) / len(raw)
    values = [v - mean for v in raw]
    return values, math.sqrt(sum(map(mul, values, values)))


def _similarity(a: tuple[list[float], float], b: tuple[list[float], float]) -> float:
    if a[1] < 1e-6 or b[1] < 1e-6:
        return 0.0
    return sum(map(mul, a[0], b[0])) / (a[1] * b[1])


def _changed_share(diff: Image.Image) -> float:
    return sum(diff.histogram()[11:]) / (diff.width * diff.height)


def _edge_map(small: Image.Image) -> Image.Image:
    """White where a pixel differs clearly from its left or upper neighbour."""
    size = (small.width, small.height)
    left = small.crop((-1, 0, size[0] - 1, size[1]))
    up = small.crop((0, -1, size[0], size[1] - 1))
    edges = ImageChops.lighter(ImageChops.difference(small, left), ImageChops.difference(small, up))
    edges.paste(0, (0, 0, size[0], 1))
    edges.paste(0, (0, 0, 1, size[1]))
    return edges.point(lambda v: 255 if v > _EDGE_STEP else 0)


def _detail(edges: Image.Image, box: tuple[int, int, int, int]) -> float:
    """Share of edge pixels: high for text and icons, low for one bold outline such as a dialog corner."""
    return edges.crop(box).histogram()[255] / (_PATCH_W * _PATCH_H)


def _closest_match(
    here: tuple[list[float], float], frames: Sequence[Image.Image], x: int, y: int, stop_at: float
) -> float:
    """Highest similarity of a window to anything near its place on ``frames``; gives up at ``stop_at``."""
    worst = -1.0
    for frame in frames:
        for ny in range(max(0, y - _SEARCH_REACH), min(frame.height - _PATCH_H, y + _SEARCH_REACH) + 1, 2):
            for nx in range(max(0, x - _SEARCH_REACH), min(frame.width - _PATCH_W, x + _SEARCH_REACH) + 1, 2):
                worst = max(worst, _similarity(here, _patch(frame, nx, ny)))
                if worst >= stop_at:
                    return worst
    return worst


def _is_same_screen(a: Image.Image, b: Image.Image) -> bool:
    return _changed_share(ImageChops.difference(a, b)) <= _SAME_SCREEN_SHARE


def distinct_anchor_regions(
    screens: Sequence[Path | None], later_views: Sequence[Sequence[Path]]
) -> dict[int, Region]:
    """Anchor windows that tell each recorded screen apart from the others, by screen index.

    ``_choose_anchor_region`` sees one screenshot, so in an app with a fixed header it picks that
    header on every screen and replay cannot tell the screens apart. ``later_views[i]`` are captures
    taken before the next action; windows that already changed there (clock, animation, toast) are avoided.
    Among the most detailed of the rest, the one least like anything near its place on the other screens
    wins: a dialog corner or a card border has contrast but looks the same everywhere.
    Screens without a clearly distinct, steady window are left out.
    """
    size: tuple[int, int] | None = None

    def load(path: Path | None) -> Image.Image | None:
        nonlocal size
        if path is None or _regular_file(path) is None:
            return None
        try:
            with Image.open(path) as raw:
                size = size or raw.size
                if raw.size != size:
                    return None
                w, h = _anchor_size(*size)
                small = (max(_PATCH_W, round(size[0] * _PATCH_W / w)), max(_PATCH_H, round(size[1] * _PATCH_H / h)))
                return raw.convert("L").resize(small, Image.Resampling.BOX)
        except Exception:
            return None

    frames = [load(path) for path in screens]
    later = [[load(path) for path in views] for views in later_views]
    out: dict[int, Region] = {}
    for index, frame in enumerate(frames):
        if frame is None or size is None:
            continue
        same = [f for f in later[index] if f is not None and _is_same_screen(frame, f)]
        others = []
        for other, view in enumerate(frames):
            if other != index and view is not None:
                (same if _is_same_screen(frame, view) else others).append(view)
        if not others:
            continue
        changes = [ImageChops.difference(frame, f) for f in same]
        edges = _edge_map(frame)
        candidates: list[tuple[float, int, int]] = []
        for y in range(0, frame.height - _PATCH_H + 1, _PATCH_H // 2):
            for x in range(0, frame.width - _PATCH_W + 1, _PATCH_W // 2):
                box = (x, y, x + _PATCH_W, y + _PATCH_H)
                detail = _detail(edges, box)
                if len(candidates) == _ANCHOR_CANDIDATES and detail <= candidates[-1][0]:
                    continue
                here = _patch(frame, x, y)
                if here[1] / math.sqrt(_PATCH_W * _PATCH_H) < _PATCH_MIN_STD:
                    continue
                if any(_similarity(here, _patch(f, x, y)) >= _PATCH_DISTINCT for f in others):
                    continue
                if any(_changed_share(diff.crop(box)) > _STEADY_SHARE for diff in changes):
                    continue
                candidates = sorted([*candidates, (detail, x, y)], reverse=True)[:_ANCHOR_CANDIDATES]
        best: tuple[float, int, int] | None = None
        for _, x, y in candidates:
            closest = _closest_match(_patch(frame, x, y), others, x, y, best[0] if best else math.inf)
            if best is None or closest < best[0]:
                best = (closest, x, y)
        if best is None:
            continue
        w, h = _anchor_size(*size)
        region = Region(
            x=min(size[0] - w, round(best[1] * size[0] / frame.width)),
            y=min(size[1] - h, round(best[2] * size[1] / frame.height)),
            width=w,
            height=h,
        )
        out[index] = region
    return out


def _build_animated_webp(rec_dir: Path, frames: list[dict[str, Any]], *, max_width: int = MAX_WEBP_WIDTH) -> str | None:
    """Assemble captured frames into an animated WebP replay with tap markers."""
    pil_frames: list[Image.Image] = []
    durations: list[int] = []
    target_size: tuple[int, int] | None = None

    valid_entries = [f for f in frames if isinstance(f.get("filename"), str) and _regular_file(rec_dir / f["filename"]) is not None]
    if not valid_entries:
        return None

    for idx, entry in enumerate(valid_entries):
        path = rec_dir / entry["filename"]
        try:
            with Image.open(path) as raw:
                img = raw.convert("RGB")
        except Exception:
            continue
        orig_w, orig_h = img.size
        if target_size is None:
            if orig_w > max_width:
                scale = max_width / float(orig_w)
                target_size = (max_width, max(1, int(round(orig_h * scale))))
            else:
                target_size = (orig_w, orig_h)
        if img.size != target_size:
            img = img.resize(target_size, Image.Resampling.BILINEAR)

        marker = entry.get("action_marker")
        if isinstance(marker, dict) and orig_w > 0 and orig_h > 0:
            sx = target_size[0] / float(orig_w)
            sy = target_size[1] / float(orig_h)
            draw = ImageDraw.Draw(img)
            if marker.get("kind") == "tap" and isinstance(marker.get("x"), (int, float)) and isinstance(marker.get("y"), (int, float)):
                cx = int(round(marker["x"] * sx))
                cy = int(round(marker["y"] * sy))
                r = max(12, int(round(target_size[0] * 0.02)))
                draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 59, 92), width=4)
                draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(0, 229, 255))
            elif marker.get("kind") == "swipe" and all(isinstance(marker.get(k), (int, float)) for k in ("x", "y", "x2", "y2")):
                p1 = (int(round(marker["x"] * sx)), int(round(marker["y"] * sy)))
                p2 = (int(round(marker["x2"] * sx)), int(round(marker["y2"] * sy)))
                draw.line([p1, p2], fill=(255, 59, 92), width=5)
                draw.ellipse((p1[0] - 8, p1[1] - 8, p1[0] + 8, p1[1] + 8), fill=(0, 229, 255))
                draw.ellipse((p2[0] - 10, p2[1] - 10, p2[0] + 10, p2[1] + 10), outline=(255, 59, 92), width=4)

        pil_frames.append(img)
        if idx + 1 < len(valid_entries):
            delta = int(valid_entries[idx + 1].get("timestamp_ms", 0)) - int(entry.get("timestamp_ms", 0))
            durations.append(max(180, min(3000, delta if delta > 0 else 600)))
        else:
            durations.append(1000)

    if not pil_frames:
        return None

    buf = io.BytesIO()
    if len(pil_frames) == 1:
        pil_frames[0].save(buf, format="WEBP", quality=82)
    else:
        pil_frames[0].save(
            buf,
            format="WEBP",
            save_all=True,
            append_images=pil_frames[1:],
            duration=durations,
            loop=0,
            quality=78,
            method=4,
        )
    filename = "recording.webp"
    _atomic_write(rec_dir / filename, buf.getvalue())
    return filename
