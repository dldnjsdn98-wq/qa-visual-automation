"""Visual template matchers (OpenCV + Pillow fallback) and optional OCR hook boundary."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
import importlib.util
import math
from operator import mul
from typing import Callable, Iterable, Protocol, Sequence, runtime_checkable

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
    # Which strategy produced the score: "direct", "multi_scale" or "feature".
    method: str = "direct"
    # Template scale factor of the winning candidate (1.0 for direct matches).
    scale: float = 1.0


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


# Airtest-style multi-scale search factors (applied to the template). Only tried when
# the direct 1.0-scale score is below threshold, so exact matches keep their speed.
DEFAULT_TEMPLATE_SCALES: tuple[float, ...] = (0.75, 0.85, 0.92, 1.0, 1.08, 1.15, 1.25)
# Cross-device dynamic scale search bounds (covers e.g. 1904px tablet -> 720px phone).
MIN_DYNAMIC_TEMPLATE_SCALE = 0.35
MAX_DYNAMIC_TEMPLATE_SCALE = 2.0
# Guard against false-positive matches when downscaling a template below usable detail.
MIN_SCALED_TEMPLATE_SIDE = 16
# Relative multipliers explored around ``scale_hint`` (closest first, covering both
# match-width and match-height offsets even when ``ui_scale_mode`` is default ``stretch``).
_HINT_SCALE_FACTORS: tuple[float, ...] = (1.0, 0.95, 1.05, 0.90, 1.10, 0.85, 1.18, 0.78, 1.26)
# Feature (AKAZE/ORB) fallback requires a template at least this large on both sides.
FEATURE_MATCH_MIN_TEMPLATE_SIDE = 24
# Minimum RANSAC inliers before a homography is trusted at all.
FEATURE_MATCH_MIN_INLIERS = 8
# Lowe ratio test for k=2 descriptor matches.
_FEATURE_RATIO_TEST = 0.75
_RANSAC_REPROJ_THRESHOLD = 5.0
# Accepted projected-bbox size relative to the template (guards degenerate homographies).
_FEATURE_MIN_SCALE = 0.35
_FEATURE_MAX_SCALE = 2.0


def build_scale_candidates(
    scale_hint: float | None,
    base_scales: Sequence[float] = DEFAULT_TEMPLATE_SCALES,
) -> tuple[float, ...]:
    """Return deduplicated multi-scale candidates centered around ``scale_hint``.

    When ``scale_hint`` is ``None`` (same-resolution or legacy calls), returns ``base_scales``
    verbatim so default behavior is unchanged.
    """
    if scale_hint is None or not math.isfinite(scale_hint) or scale_hint <= 0.0:
        return tuple(float(s) for s in base_scales)

    hint = max(MIN_DYNAMIC_TEMPLATE_SCALE, min(MAX_DYNAMIC_TEMPLATE_SCALE, float(scale_hint)))
    ordered: list[float] = []

    def _add(candidate: float) -> None:
        if not math.isfinite(candidate) or candidate <= 0.0:
            return
        clamped = round(max(MIN_DYNAMIC_TEMPLATE_SCALE, min(MAX_DYNAMIC_TEMPLATE_SCALE, candidate)), 4)
        if any(abs(existing - clamped) < 0.015 for existing in ordered):
            return
        ordered.append(clamped)

    for factor in _HINT_SCALE_FACTORS:
        _add(hint * factor)
    for item in base_scales:
        _add(float(item))
    return tuple(ordered)


@dataclass(frozen=True)
class _ScaleCandidate:
    score: float
    x: int
    y: int
    width: int
    height: int
    scale: float


def select_best_scale_candidate(
    evaluate: Callable[[float], _ScaleCandidate | None],
    scales: Sequence[float],
) -> _ScaleCandidate | None:
    """Evaluate every non-1.0 scale and return the highest-scoring candidate.

    ``evaluate`` returns None for scales that cannot be tried (template smaller than
    1px or larger than the search area). The 1.0 scale is skipped because the caller
    has already evaluated it directly.
    """
    best: _ScaleCandidate | None = None
    for scale in scales:
        if not math.isfinite(scale) or scale <= 0.0 or math.isclose(scale, 1.0):
            continue
        candidate = evaluate(scale)
        if candidate is None:
            continue
        if best is None or candidate.score > best.score:
            best = candidate
    return best


class OpenCvTemplateMatcher:
    """OpenCV template matcher using TM_CCOEFF_NORMED (with flat-template fallback).

    Search order (each stage only runs if the previous best score is below threshold):

    1. Direct 1.0-scale template match (unchanged fast path).
    2. Multi-scale template match over ``scales`` (Airtest pattern).
    3. AKAZE (ORB fallback) feature matching + RANSAC homography for templates of at
       least ``FEATURE_MATCH_MIN_TEMPLATE_SIDE`` px; score = inliers / template keypoints.
       Degrades to "no feature result" on insufficient keypoints/matches or cv2 errors.
    """

    def __init__(
        self,
        *,
        scales: Sequence[float] = DEFAULT_TEMPLATE_SCALES,
        enable_multi_scale: bool = True,
        enable_feature_fallback: bool = True,
    ) -> None:
        if not opencv_available():
            raise MatcherUnavailableError(
                "OpenCV template matcher requires 'cv2' and 'numpy' to be installed"
            )
        import cv2  # type: ignore[import-not-found]
        import numpy as np  # type: ignore[import-not-found]

        self._cv2 = cv2
        self._np = np
        self._scales = tuple(float(item) for item in scales)
        self._enable_multi_scale = bool(enable_multi_scale)
        self._enable_feature_fallback = bool(enable_feature_fallback)

    @property
    def backend_name(self) -> str:
        return "opencv"

    def _score_template(self, search_img, tmpl_img) -> tuple[float, int, int] | None:
        """Best (score, x, y) of ``tmpl_img`` inside ``search_img``; None if it does not fit."""
        cv2 = self._cv2
        np = self._np
        search_h, search_w = search_img.shape[:2]
        tmpl_h, tmpl_w = tmpl_img.shape[:2]
        if tmpl_w > search_w or tmpl_h > search_h or tmpl_w <= 0 or tmpl_h <= 0:
            return None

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
            return score, int(min_loc[0]), int(min_loc[1])

        result = cv2.matchTemplate(search_img, tmpl_img, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        return clamp_unit_score(float(max_val)), int(max_loc[0]), int(max_loc[1])

    def _evaluate_scale(
        self, search_img, tmpl_img, scale: float, *, enforce_min_side: bool = False
    ) -> _ScaleCandidate | None:
        cv2 = self._cv2
        tmpl_h, tmpl_w = tmpl_img.shape[:2]
        new_w = int(round(tmpl_w * scale))
        new_h = int(round(tmpl_h * scale))
        search_h, search_w = search_img.shape[:2]
        if new_w < 1 or new_h < 1 or new_w > search_w or new_h > search_h:
            return None
        if (
            enforce_min_side
            and scale < 1.0
            and min(tmpl_w, tmpl_h) >= MIN_SCALED_TEMPLATE_SIDE
            and min(new_w, new_h) < MIN_SCALED_TEMPLATE_SIDE
        ):
            return None
        interpolation = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
        resized = cv2.resize(tmpl_img, (new_w, new_h), interpolation=interpolation)
        scored = self._score_template(search_img, resized)
        if scored is None:
            return None
        score, x, y = scored
        return _ScaleCandidate(score=score, x=x, y=y, width=new_w, height=new_h, scale=scale)

    def _create_feature_detector(self):
        cv2 = self._cv2
        akaze_factory = getattr(cv2, "AKAZE_create", None)
        if akaze_factory is not None:
            try:
                return akaze_factory()
            except cv2.error:
                pass
        orb_factory = getattr(cv2, "ORB_create", None)
        if orb_factory is not None:
            try:
                return orb_factory(nfeatures=1000)
            except cv2.error:
                pass
        return None

    def _feature_match(self, search_img, tmpl_img) -> _ScaleCandidate | None:
        """AKAZE/ORB + RANSAC homography; returns None when evidence is insufficient."""
        cv2 = self._cv2
        np = self._np
        try:
            detector = self._create_feature_detector()
            if detector is None:
                return None
            search_gray = cv2.cvtColor(search_img, cv2.COLOR_BGR2GRAY)
            tmpl_gray = cv2.cvtColor(tmpl_img, cv2.COLOR_BGR2GRAY)
            kp_t, des_t = detector.detectAndCompute(tmpl_gray, None)
            kp_s, des_s = detector.detectAndCompute(search_gray, None)
            if (
                des_t is None
                or des_s is None
                or len(kp_t) < FEATURE_MATCH_MIN_INLIERS
                or len(kp_s) < FEATURE_MATCH_MIN_INLIERS
            ):
                return None

            matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
            knn = matcher.knnMatch(des_t, des_s, k=2)
            good = [
                pair[0]
                for pair in knn
                if len(pair) == 2 and pair[0].distance < _FEATURE_RATIO_TEST * pair[1].distance
            ]
            if len(good) < FEATURE_MATCH_MIN_INLIERS:
                return None

            src = np.float32([kp_t[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
            dst = np.float32([kp_s[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
            homography, mask = cv2.findHomography(src, dst, cv2.RANSAC, _RANSAC_REPROJ_THRESHOLD)
            if homography is None or mask is None:
                return None
            if not bool(np.all(np.isfinite(homography))):
                return None
            inliers = int(mask.ravel().sum())
            if inliers < FEATURE_MATCH_MIN_INLIERS:
                return None

            tmpl_h, tmpl_w = tmpl_img.shape[:2]
            corners = np.float32(
                [[0, 0], [tmpl_w - 1, 0], [tmpl_w - 1, tmpl_h - 1], [0, tmpl_h - 1]]
            ).reshape(-1, 1, 2)
            projected = cv2.perspectiveTransform(corners, homography).reshape(-1, 2)
            if not bool(np.all(np.isfinite(projected))):
                return None
            if not cv2.isContourConvex(projected.astype(np.float32).reshape(-1, 1, 2)):
                return None

            search_h, search_w = search_img.shape[:2]
            x1 = max(0, int(math.floor(float(projected[:, 0].min()))))
            y1 = max(0, int(math.floor(float(projected[:, 1].min()))))
            x2 = min(search_w, int(math.ceil(float(projected[:, 0].max()))) + 1)
            y2 = min(search_h, int(math.ceil(float(projected[:, 1].max()))) + 1)
            width = x2 - x1
            height = y2 - y1
            if width <= 0 or height <= 0:
                return None
            scale_w = width / float(tmpl_w)
            scale_h = height / float(tmpl_h)
            if not (
                _FEATURE_MIN_SCALE <= scale_w <= _FEATURE_MAX_SCALE
                and _FEATURE_MIN_SCALE <= scale_h <= _FEATURE_MAX_SCALE
            ):
                return None

            score = clamp_unit_score(inliers / float(max(len(kp_t), 1)))
            return _ScaleCandidate(
                score=score,
                x=x1,
                y=y1,
                width=width,
                height=height,
                scale=(scale_w + scale_h) / 2.0,
            )
        except (cv2.error, ValueError, TypeError, IndexError):
            return None

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
        scale_hint: float | None = None,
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

        tmpl_h, tmpl_w = tmpl_img.shape[:2]
        best: _ScaleCandidate | None = None
        method = "direct"
        direct = self._score_template(search_img, tmpl_img)
        if direct is not None:
            score, x, y = direct
            best = _ScaleCandidate(score=score, x=x, y=y, width=int(tmpl_w), height=int(tmpl_h), scale=1.0)
            if score >= threshold:
                return self._result(best, threshold, offset_x, offset_y, method)

        if self._enable_multi_scale:
            scales = build_scale_candidates(scale_hint, self._scales)
            enforce_min = scale_hint is not None
            scaled = select_best_scale_candidate(
                lambda s: self._evaluate_scale(search_img, tmpl_img, s, enforce_min_side=enforce_min),
                scales,
            )
            if scaled is not None and (best is None or scaled.score > best.score):
                best = scaled
                method = "multi_scale"
            if best is not None and best.score >= threshold:
                return self._result(best, threshold, offset_x, offset_y, method)

        if (
            self._enable_feature_fallback
            and tmpl_w >= FEATURE_MATCH_MIN_TEMPLATE_SIDE
            and tmpl_h >= FEATURE_MATCH_MIN_TEMPLATE_SIDE
        ):
            feature = self._feature_match(search_img, tmpl_img)
            if feature is not None and (best is None or feature.score > best.score):
                best = feature
                method = "feature"

        if best is None:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)
        return self._result(best, threshold, offset_x, offset_y, method)

    def _result(
        self,
        candidate: _ScaleCandidate,
        threshold: float,
        offset_x: int,
        offset_y: int,
        method: str,
    ) -> TemplateMatchResult:
        bbox = Region(
            x=offset_x + int(candidate.x),
            y=offset_y + int(candidate.y),
            width=int(candidate.width),
            height=int(candidate.height),
        )
        return TemplateMatchResult(
            matched=candidate.score >= threshold,
            score=candidate.score,
            bbox=bbox,
            backend=self.backend_name,
            method=method,
            scale=candidate.scale,
        )


# RGB histogram has 3 * 256 buckets: [R0..R255, G0..G255, B0..B255]
_RGB_INTENSITIES = tuple(range(256)) * 3


def _rgb_patch_similarity(patch: Image.Image, template: Image.Image, denom: float) -> float:
    """Compute normalized [0, 1] RGB similarity using Pillow's C difference + histogram."""
    diff = ImageChops.difference(patch, template)
    hist = diff.histogram()
    sad = sum(map(mul, hist, _RGB_INTENSITIES))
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


# Below this the reduced copies keep too little detail to rank positions.
_PYRAMID_MIN_SIDE = 64
# Up to this many quarter-size positions every one is tried; beyond (a whole screen) every other one.
_PYRAMID_DENSE_POSITIONS = 20_000


class PillowTemplateMatcher:
    """Pure-Python + Pillow template matcher fallback when OpenCV is unavailable."""

    def __init__(self, *, top_k_refine: int = 6) -> None:
        self._top_k_refine = max(1, int(top_k_refine))
        # One detection matches many templates against the same frame: decode it once.
        self._last_frame: tuple[bytes, Image.Image] | None = None

    def _decode_frame(self, frame_bytes: bytes) -> Image.Image:
        cached = self._last_frame
        if cached is not None and cached[0] is frame_bytes:
            return cached[1]
        with Image.open(BytesIO(frame_bytes)) as raw_frame:
            frame_rgb = raw_frame.convert("RGB")
        self._last_frame = (frame_bytes, frame_rgb)
        return frame_rgb

    def _pyramid_positions(self, search_rgb: Image.Image, tmpl_rgb: Image.Image) -> list[tuple[int, int]]:
        """Best full-size offsets for a large template, found on 1/4 and 1/2 size copies."""

        def ranked(factor: int, positions: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
            small, tmpl = search_rgb.reduce(factor), tmpl_rgb.reduce(factor)
            tw, th = tmpl.size
            denom = float(255 * tw * th * 3)
            max_x, max_y = small.width - tw, small.height - th
            inside = {(x, y) for x, y in positions if 0 <= x <= max_x and 0 <= y <= max_y}
            scored = [
                (_rgb_patch_similarity(small.crop((x, y, x + tw, y + th)), tmpl, denom), x, y)
                for x, y in sorted(inside)
            ]
            scored.sort(key=lambda item: item[0], reverse=True)
            return [(x * factor, y * factor) for _, x, y in scored[: self._top_k_refine]]

        max_x, max_y = search_rgb.width - tmpl_rgb.width, search_rgb.height - tmpl_rgb.height
        cols, rows = max_x // 4 + 1, max_y // 4 + 1
        # Skipping positions can miss a few letters on a plain background, where every wrong place scores alike.
        step = 1 if cols * rows <= _PYRAMID_DENSE_POSITIONS else 2
        coarse = ranked(4, ((x, y) for y in range(0, rows, step) for x in range(0, cols, step)))
        return ranked(
            2, ((cx // 2 + dx, cy // 2 + dy) for cx, cy in coarse for dy in range(-5, 6) for dx in range(-5, 6))
        )

    @property
    def backend_name(self) -> str:
        return "pillow_fallback"

    def _match_single(
        self,
        search_rgb: Image.Image,
        tmpl_rgb: Image.Image,
        *,
        threshold: float,
        offset_x: int,
        offset_y: int,
        scale: float = 1.0,
        method: str = "direct",
    ) -> TemplateMatchResult | None:
        sw, sh = search_rgb.size
        tw, th = tmpl_rgb.size
        if tw > sw or th > sh or tw <= 0 or th <= 0:
            return None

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
                method=method,
                scale=scale,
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
                    method=method,
                    scale=scale,
                )

        if min(tw, th) >= _PYRAMID_MIN_SIDE:
            tried: set[tuple[int, int]] = set()
            for cx, cy in self._pyramid_positions(search_rgb, tmpl_rgb):
                for y in range(max(0, cy - 2), min(max_y, cy + 2) + 1):
                    for x in range(max(0, cx - 2), min(max_x, cx + 2) + 1):
                        if (x, y) in tried:
                            continue
                        tried.add((x, y))
                        score = _rgb_patch_similarity(search_rgb.crop((x, y, x + tw, y + th)), tmpl_rgb, denom)
                        if score > best_score:
                            best_score = score
                            best_pos = (x, y)
            return TemplateMatchResult(
                matched=best_score >= threshold,
                score=max(0.0, best_score),
                bbox=Region(x=offset_x + best_pos[0], y=offset_y + best_pos[1], width=tw, height=th),
                backend=self.backend_name,
                method=method,
                scale=scale,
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
            method=method,
            scale=scale,
        )

    def match(
        self,
        frame_bytes: bytes,
        template_bytes: bytes,
        *,
        threshold: float = 0.85,
        region: Region | None = None,
        scale_hint: float | None = None,
    ) -> TemplateMatchResult:
        try:
            frame_rgb = self._decode_frame(frame_bytes)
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

        best = self._match_single(
            search_rgb,
            tmpl_rgb,
            threshold=threshold,
            offset_x=offset_x,
            offset_y=offset_y,
            scale=1.0,
            method="direct",
        )
        if best is not None and best.matched:
            return best

        if (
            scale_hint is not None
            and math.isfinite(scale_hint)
            and scale_hint > 0.0
            and not math.isclose(scale_hint, 1.0, abs_tol=0.01)
        ):
            orig_w, orig_h = tmpl_rgb.size
            # Keep Pillow fallback bounded to 5 high-value scales (hint + match-width/height + neighbors).
            pillow_factors = (1.0, 0.85, 1.18, 0.94, 1.06)
            hint = max(MIN_DYNAMIC_TEMPLATE_SCALE, min(MAX_DYNAMIC_TEMPLATE_SCALE, float(scale_hint)))
            pillow_scales: list[float] = []
            for factor in pillow_factors:
                cand = round(max(MIN_DYNAMIC_TEMPLATE_SCALE, min(MAX_DYNAMIC_TEMPLATE_SCALE, hint * factor)), 4)
                if math.isclose(cand, 1.0, abs_tol=0.01):
                    continue
                if any(abs(existing - cand) < 0.015 for existing in pillow_scales):
                    continue
                pillow_scales.append(cand)
            for candidate_scale in pillow_scales:
                new_w = int(round(orig_w * candidate_scale))
                new_h = int(round(orig_h * candidate_scale))
                allow_resize = new_w >= 1 and new_h >= 1 and (
                    candidate_scale >= 1.0
                    or min(orig_w, orig_h) < MIN_SCALED_TEMPLATE_SIDE
                    or min(new_w, new_h) >= MIN_SCALED_TEMPLATE_SIDE
                )
                if not allow_resize:
                    continue
                resized = tmpl_rgb.resize((new_w, new_h), Image.Resampling.BILINEAR)
                scaled_res = self._match_single(
                    search_rgb,
                    resized,
                    threshold=threshold,
                    offset_x=offset_x,
                    offset_y=offset_y,
                    scale=candidate_scale,
                    method="multi_scale",
                )
                if scaled_res is not None and (best is None or scaled_res.score > best.score):
                    best = scaled_res
                    if best.matched:
                        return best

        if best is None:
            return TemplateMatchResult(matched=False, score=0.0, bbox=None, backend=self.backend_name)
        return best


def create_default_matcher(*, prefer_opencv: bool = True) -> TemplateMatcher:
    """Create OpenCV matcher when available, else fall back cleanly to Pillow."""
    if prefer_opencv and opencv_available():
        return OpenCvTemplateMatcher()
    return PillowTemplateMatcher()
