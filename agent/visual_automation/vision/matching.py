"""Visual template matchers (OpenCV + Pillow fallback) and optional OCR hook boundary."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import importlib.util
import math
from typing import Protocol, Sequence, runtime_checkable

from PIL import Image, ImageChops

from ..core.errors import MatcherUnavailableError
from ..core.models import Frame, Region


def clamp_unit_score(value: float) -> float:
    """Clamp a similarity/confidence score to [0.0, 1.0], mapping NaN/inf to 0.0."""
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(numeric):
        return 0.0
    if numeric <= 0.0:
        return 0.0
    if numeric >= 1.0:
        return 1.0
    return numeric


@dataclass(frozen=True)
class TemplateMatchResult:
    """Result of matching a template image against a frame (or ROI)."""

    matched: bool
    score: float
    bbox: Region | None
    backend: str


@dataclass(frozen=True)
class OcrTextMatch:
    """Normalized OCR text hit returned by an optional OcrHook."""

    text: str
    confidence: float
    bbox: Region | None = None


@runtime_checkable
class TemplateMatcher(Protocol):
    """Protocol for visual template matchers."""

    @property
    def backend_name(self) -> str:
        """Identifier of the active matching backend."""

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
    ) -> TemplateMatchResult:
        """Return best template match score and bounding box in frame coordinates."""


@runtime_checkable
class OcrHook(Protocol):
    """Optional OCR assistance hook for OCR anchors."""

    def extract_text(
        self,
        frame: Frame,
        *,
        region: Region | None = None,
    ) -> Sequence[OcrTextMatch]:
        """Extract recognized text spans from the frame (optionally restricted to region)."""


def opencv_available() -> bool:
    """Return True when both cv2 and numpy can be imported."""
    return (
        importlib.util.find_spec("cv2") is not None
        and importlib.util.find_spec("numpy") is not None
    )


class OpenCvTemplateMatcher:
    """OpenCV template matcher using TM_CCOEFF_NORMED (with flat-template fallback)."""

    def __init__(self) -> None:
        if not opencv_available():
            raise MatcherUnavailableError(
                "OpenCV template matcher requires 'cv2' and 'numpy' to be installed"
            )
        import cv2  # type: ignore[import-not-found]
        import numpy as np  # type: ignore[import-not-found]

        self._cv2 = cv2
        self._np = np

    @property
    def backend_name(self) -> str:
        return "opencv"

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
    ) -> TemplateMatchResult:
        cv2 = self._cv2
        np = self._np

        frame_arr = np.frombuffer(frame_bytes, dtype=np.uint8)
        tmpl_arr = np.frombuffer(template_bytes, dtype=np.uint8)
        frame_img = cv2.imdecode(frame_arr, cv2.IMREAD_COLOR)
        tmpl_img = cv2.imdecode(tmpl_arr, cv2.IMREAD_COLOR)
        if frame_img is None or tmpl_img is None:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)

        frame_h, frame_w = frame_img.shape[:2]
        offset_x = 0
        offset_y = 0
        search_img = frame_img
        if region is not None:
            clipped = region.clip_to(frame_w, frame_h)
            if clipped is None:
                return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)
            offset_x = clipped.x
            offset_y = clipped.y
            search_img = frame_img[clipped.y : clipped.bottom, clipped.x : clipped.right]

        search_h, search_w = search_img.shape[:2]
        tmpl_h, tmpl_w = tmpl_img.shape[:2]
        if tmpl_w > search_w or tmpl_h > search_h or tmpl_w <= 0 or tmpl_h <= 0:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)

        # Detect flat/solid-color templates per channel (not across all 3 channels,
        # which would report non-zero std for chromatic solid colors like (220, 60, 40)).
        channel_stds = np.std(tmpl_img.astype(np.float64), axis=(0, 1))
        if float(np.max(channel_stds)) < 1e-6:
            # Use unnormalized TM_SQDIFF normalized by max possible squared error
            # so pure-black (0, 0, 0) templates never hit 0/0 division.
            result = cv2.matchTemplate(search_img, tmpl_img, cv2.TM_SQDIFF)
            min_val, _, min_loc, _ = cv2.minMaxLoc(result)
            max_sqdiff = (255.0 * 255.0) * float(tmpl_h * tmpl_w * 3)
            if not math.isfinite(float(min_val)) or max_sqdiff <= 0.0:
                score = 0.0
            else:
                norm_rmse = math.sqrt(max(0.0, float(min_val)) / max_sqdiff)
                score = clamp_unit_score(1.0 - norm_rmse)
            best_x, best_y = int(min_loc[0]), int(min_loc[1])
        else:
            result = cv2.matchTemplate(search_img, tmpl_img, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)
            score = clamp_unit_score(float(max_val))
            best_x, best_y = int(max_loc[0]), int(max_loc[1])

        bbox = Region(
            x=offset_x + best_x,
            y=offset_y + best_y,
            width=int(tmpl_w),
            height=int(tmpl_h),
        )
        return TemplateMatchResult(
            matched=score >= threshold,
            score=score,
            bbox=bbox,
            backend=self.backend_name,
        )


def _rgb_patch_similarity(patch: Image.Image, template: Image.Image, denom: float) -> float:
    """Compute normalized [0, 1] RGB similarity using Pillow's C difference + histogram."""
    diff = ImageChops.difference(patch, template)
    hist = diff.histogram()
    # RGB histogram has 3 * 256 buckets: [R0..R255, G0..G255, B0..B255]
    sad = 0
    for channel_offset in (0, 256, 512):
        for intensity in range(1, 256):
            count = hist[channel_offset + intensity]
            if count:
                sad += intensity * count
    return max(0.0, min(1.0, 1.0 - (sad / denom)))


def _find_exact_row_candidates(
    search_rgb: Image.Image,
    tmpl_rgb: Image.Image,
    *,
    max_candidates: int = 8,
) -> list[tuple[int, int]]:
    """Fast exact-match shortcut locating occurrences of the template's first row."""
    sw, sh = search_rgb.size
    tw, th = tmpl_rgb.size
    row_stride = sw * 3
    tmpl_row0 = tmpl_rgb.crop((0, 0, tw, 1)).tobytes()
    search_bytes = search_rgb.tobytes()

    candidates: list[tuple[int, int]] = []
    start = 0
    max_y = sh - th
    max_x = sw - tw
    while len(candidates) < max_candidates:
        idx = search_bytes.find(tmpl_row0, start)
        if idx < 0:
            break
        if idx % 3 == 0:
            y = idx // row_stride
            x = (idx % row_stride) // 3
            if 0 <= x <= max_x and 0 <= y <= max_y:
                candidates.append((x, y))
        start = idx + (3 - (idx % 3))
    return candidates


class PillowTemplateMatcher:
    """Pure-Python + Pillow template matcher fallback when OpenCV is unavailable."""

    def __init__(self, *, top_k_refine: int = 6) -> None:
        self._top_k_refine = max(1, int(top_k_refine))

    @property
    def backend_name(self) -> str:
        return "pillow_fallback"

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
    ) -> TemplateMatchResult:
        try:
            with Image.open(BytesIO(frame_bytes)) as raw_frame:
                frame_rgb = raw_frame.convert("RGB")
            with Image.open(BytesIO(template_bytes)) as raw_tmpl:
                tmpl_rgb = raw_tmpl.convert("RGB")
        except Exception:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)

        frame_w, frame_h = frame_rgb.size
        offset_x = 0
        offset_y = 0
        search_rgb = frame_rgb
        if region is not None:
            clipped = region.clip_to(frame_w, frame_h)
            if clipped is None:
                return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)
            offset_x = clipped.x
            offset_y = clipped.y
            search_rgb = frame_rgb.crop((clipped.x, clipped.y, clipped.right, clipped.bottom))

        sw, sh = search_rgb.size
        tw, th = tmpl_rgb.size
        if tw > sw or th > sh or tw <= 0 or th <= 0:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)

        denom = float(255 * tw * th * 3)
        max_x = sw - tw
        max_y = sh - th

        # Exact-size ROI shortcut
        if max_x == 0 and max_y == 0:
            score = _rgb_patch_similarity(search_rgb, tmpl_rgb, denom)
            return TemplateMatchResult(
                matched=score >= threshold,
                score=score,
                bbox=Region(x=offset_x, y=offset_y, width=tw, height=th),
                backend=self.backend_name,
            )

        best_score = -1.0
        best_pos = (0, 0)

        # Fast path: check exact first-row matches first
        for cx, cy in _find_exact_row_candidates(search_rgb, tmpl_rgb):
            patch = search_rgb.crop((cx, cy, cx + tw, cy + th))
            score = _rgb_patch_similarity(patch, tmpl_rgb, denom)
            if score > best_score:
                best_score = score
                best_pos = (cx, cy)
            if score >= 0.999999:
                return TemplateMatchResult(
                    matched=score >= threshold,
                    score=score,
                    bbox=Region(x=offset_x + cx, y=offset_y + cy, width=tw, height=th),
                    backend=self.backend_name,
                )

        # Coarse-to-fine search over RGB patches
        step = max(1, min(8, min(tw, th) // 4))
        xs = list(range(0, max_x + 1, step))
        if xs[-1] != max_x:
            xs.append(max_x)
        ys = list(range(0, max_y + 1, step))
        if ys[-1] != max_y:
            ys.append(max_y)

        coarse_hits: list[tuple[float, int, int]] = []
        for y in ys:
            for x in xs:
                patch = search_rgb.crop((x, y, x + tw, y + th))
                score = _rgb_patch_similarity(patch, tmpl_rgb, denom)
                coarse_hits.append((score, x, y))
                if score > best_score:
                    best_score = score
                    best_pos = (x, y)

        if step > 1:
            coarse_hits.sort(key=lambda item: item[0], reverse=True)
            visited: set[tuple[int, int]] = {(x, y) for _, x, y in coarse_hits}
            for _, cx, cy in coarse_hits[: self._top_k_refine]:
                x_lo = max(0, cx - step)
                x_hi = min(max_x, cx + step)
                y_lo = max(0, cy - step)
                y_hi = min(max_y, cy + step)
                for y in range(y_lo, y_hi + 1):
                    for x in range(x_lo, x_hi + 1):
                        if (x, y) in visited:
                            continue
                        visited.add((x, y))
                        patch = search_rgb.crop((x, y, x + tw, y + th))
                        score = _rgb_patch_similarity(patch, tmpl_rgb, denom)
                        if score > best_score:
                            best_score = score
                            best_pos = (x, y)

        final_score = max(0.0, best_score)
        return TemplateMatchResult(
            matched=final_score >= threshold,
            score=final_score,
            bbox=Region(x=offset_x + best_pos[0], y=offset_y + best_pos[1], width=tw, height=th),
            backend=self.backend_name,
        )


def create_default_matcher(*, prefer_opencv: bool = True) -> TemplateMatcher:
    """Create OpenCV matcher when available, else fall back cleanly to Pillow."""
    if prefer_opencv and opencv_available():
        return OpenCvTemplateMatcher()
    return PillowTemplateMatcher()
