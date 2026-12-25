"""Anchor-based visual state detector with required/optional/forbidden and uncertain handling."""

from __future__ import annotations

import inspect
from io import BytesIO
import math
from pathlib import Path
import re
import struct
from typing import Callable, Sequence

from PIL import Image

from ..core.coordinates import UiScaleMode, expected_ui_scale
from ..core.errors import ScenarioConfigError
from ..core.models import (
    AnchorKind,
    AnchorMatch,
    AnchorRole,
    AnchorSpec,
    Frame,
    Region,
    Resolution,
    StateDetectionResult,
    StateScore,
    StateSpec,
    StateStatus,
)
from .matching import OcrHook, TemplateMatcher, clamp_unit_score, create_default_matcher


TemplateLoader = Callable[[Path], bytes]


def _read_image_size(data: bytes) -> tuple[int, int] | None:
    """Fast-path image dimension reader (PNG IHDR header first, Pillow fallback)."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        if width > 0 and height > 0:
            return int(width), int(height)
    try:
        with Image.open(BytesIO(data)) as img:
            w, h = img.size
            return (int(w), int(h)) if w > 0 and h > 0 else None
    except Exception:
        return None


def _matcher_accepts_scale_hint(matcher: TemplateMatcher) -> bool:
    try:
        sig = inspect.signature(matcher.match)
    except (TypeError, ValueError):
        return False
    for param in sig.parameters.values():
        if param.kind is inspect.Parameter.VAR_KEYWORD or param.name == "scale_hint":
            return True
    return False


def _expand_cross_resolution_region(
    region: Region,
    *,
    frame_width: int,
    frame_height: int,
    template_size: tuple[int, int],
    reference_resolution: Resolution,
    scale_hint: float,
    ui_scale_mode: UiScaleMode,
) -> Region:
    """Ensure a cross-resolution search ROI can fit the scaled template with margin.

    When a narrow ROI authored on e.g. 16:10 (1904x3040) is mapped to 20:9 (1080x2400),
    anisotropic scaling can shrink the search width below the match-height scaled template
    width, causing matchTemplate to immediately return None. Expanding around the ROI center
    (clamped to the frame) prevents false misses while keeping the search localized.
    """
    sx = frame_width / reference_resolution.width
    sy = frame_height / reference_resolution.height
    # If the template is larger than reference_resolution (e.g. synthetic dummy ref),
    # it was not cropped from reference_resolution — leave search_region untouched.
    if template_size[0] > reference_resolution.width or template_size[1] > reference_resolution.height:
        return region
    cover_scale = max(scale_hint, sx, sy) if ui_scale_mode is UiScaleMode.STRETCH else scale_hint
    cover_scale = max(0.35, min(2.0, cover_scale))
    min_w = min(frame_width, max(region.width, int(math.ceil(template_size[0] * cover_scale * 1.15))))
    min_h = min(frame_height, max(region.height, int(math.ceil(template_size[1] * cover_scale * 1.15))))
    if min_w <= region.width and min_h <= region.height:
        return region
    cx = region.x + region.width / 2.0
    cy = region.y + region.height / 2.0
    x1 = max(0, min(frame_width - min_w, int(round(cx - min_w / 2.0))))
    y1 = max(0, min(frame_height - min_h, int(round(cy - min_h / 2.0))))
    return Region(x=x1, y=y1, width=min_w, height=min_h)


class StateDetector:
    """Evaluates Screen States from visual template anchors and optional OCR anchors."""

    def __init__(
        self,
        states: Sequence[StateSpec],
        *,
        template_matcher: TemplateMatcher | None = None,
        ocr_hook: OcrHook | None = None,
        template_loader: TemplateLoader | None = None,
        ambiguity_margin: float = 0.05,
    ) -> None:
        if not states:
            raise ScenarioConfigError("StateDetector requires at least one StateSpec")
        if not 0.0 <= ambiguity_margin <= 1.0:
            raise ScenarioConfigError("ambiguity_margin must be in [0.0, 1.0]")
        self._states = tuple(states)
        self._matcher = template_matcher or create_default_matcher()
        self._ocr_hook = ocr_hook
        self._template_loader = template_loader or (lambda path: path.read_bytes())
        self._ambiguity_margin = float(ambiguity_margin)
        self._template_cache: dict[Path, bytes] = {}
        self._template_size_cache: dict[Path, tuple[int, int] | None] = {}
        self._matcher_supports_scale_hint = _matcher_accepts_scale_hint(self._matcher)

    @property
    def states(self) -> tuple[StateSpec, ...]:
        return self._states

    @property
    def matcher_backend(self) -> str:
        return self._matcher.backend_name

    def _load_template(self, anchor: AnchorSpec) -> bytes:
        if anchor.template_bytes is not None:
            return anchor.template_bytes
        assert anchor.template_path is not None
        cached = self._template_cache.get(anchor.template_path)
        if cached is not None:
            return cached
        data = self._template_loader(anchor.template_path)
        if not data:
            raise OSError(f"Template file is empty: {anchor.template_path}")
        self._template_cache[anchor.template_path] = data
        return data

    @staticmethod
    def _error_match(anchor: AnchorSpec, backend: str, error: str) -> AnchorMatch:
        return AnchorMatch(
            anchor_name=anchor.name,
            role=anchor.role,
            kind=anchor.kind,
            matched=False,
            score=0.0,
            threshold=anchor.threshold,
            backend=backend,
            error=error,
        )

    @staticmethod
    def _search_region(
        frame: Frame,
        anchor: AnchorSpec,
        reference_resolution: Resolution | None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> Region | None:
        """Resolve the anchor ROI (pixel or normalized) in live-frame pixels.

        Raises ``ScenarioConfigError`` when a pixel region cannot be scaled (e.g. it lies
        entirely outside ``reference_resolution``); callers turn that into a non-match
        instead of silently widening the search to the whole frame.
        """
        return anchor.resolve_region(
            Resolution(frame.width, frame.height),
            reference_resolution,
            ui_scale_mode=ui_scale_mode,
        )

    def _get_template_size(self, anchor: AnchorSpec, template_bytes: bytes) -> tuple[int, int] | None:
        if anchor.template_path is not None:
            if anchor.template_path in self._template_size_cache:
                return self._template_size_cache[anchor.template_path]
            size = _read_image_size(template_bytes)
            self._template_size_cache[anchor.template_path] = size
            return size
        return _read_image_size(template_bytes)

    def _evaluate_template_anchor(
        self,
        frame: Frame,
        anchor: AnchorSpec,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> AnchorMatch:
        try:
            search_region = self._search_region(
                frame, anchor, reference_resolution, ui_scale_mode=ui_scale_mode
            )
        except ScenarioConfigError as exc:
            return self._error_match(anchor, self._matcher.backend_name, f"region_error: {exc}")
        try:
            template_bytes = self._load_template(anchor)
        except Exception as exc:
            return self._error_match(
                anchor, self._matcher.backend_name, f"template_load_error: {exc}"
            )

        live_res = Resolution(frame.width, frame.height)
        scale_hint: float | None = None
        if reference_resolution is not None and reference_resolution != live_res:
            scale_hint = expected_ui_scale(reference_resolution, live_res, ui_scale_mode)
            if search_region is not None:
                tmpl_size = self._get_template_size(anchor, template_bytes)
                if tmpl_size is not None:
                    search_region = _expand_cross_resolution_region(
                        search_region,
                        frame_width=frame.width,
                        frame_height=frame.height,
                        template_size=tmpl_size,
                        reference_resolution=reference_resolution,
                        scale_hint=scale_hint,
                        ui_scale_mode=ui_scale_mode,
                    )

        if scale_hint is not None and self._matcher_supports_scale_hint:
            result = self._matcher.match(
                frame.image_bytes,
                template_bytes,
                threshold=anchor.threshold,
                region=search_region,
                scale_hint=scale_hint,  # type: ignore[call-arg]
            )
        else:
            result = self._matcher.match(
                frame.image_bytes,
                template_bytes,
                threshold=anchor.threshold,
                region=search_region,
            )
        score = clamp_unit_score(result.score)
        return AnchorMatch(
            anchor_name=anchor.name,
            role=anchor.role,
            kind=anchor.kind,
            matched=bool(result.matched) and score >= anchor.threshold,
            score=score,
            threshold=anchor.threshold,
            bbox=result.bbox,
            backend=result.backend,
        )

    def _evaluate_ocr_anchor(
        self,
        frame: Frame,
        anchor: AnchorSpec,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> AnchorMatch:
        if self._ocr_hook is None:
            return AnchorMatch(
                anchor_name=anchor.name,
                role=anchor.role,
                kind=anchor.kind,
                matched=False,
                score=0.0,
                threshold=anchor.threshold,
                backend="ocr_unavailable",
                error="ocr_hook is not configured",
            )
        try:
            search_region = self._search_region(
                frame, anchor, reference_resolution, ui_scale_mode=ui_scale_mode
            )
        except ScenarioConfigError as exc:
            return self._error_match(anchor, "ocr_hook", f"region_error: {exc}")
        try:
            hits = self._ocr_hook.extract_text(frame, region=search_region)
        except Exception as exc:
            return AnchorMatch(
                anchor_name=anchor.name,
                role=anchor.role,
                kind=anchor.kind,
                matched=False,
                score=0.0,
                threshold=anchor.threshold,
                backend="ocr_hook",
                error=f"ocr_hook_error: {exc}",
            )

        flags = 0 if anchor.ocr_case_sensitive else re.IGNORECASE
        regex = re.compile(anchor.ocr_regex, flags) if anchor.ocr_regex is not None else None
        needle = anchor.ocr_text if anchor.ocr_case_sensitive else (anchor.ocr_text or "").lower()

        best_score = 0.0
        best_text: str | None = None
        best_bbox = None
        for hit in hits:
            haystack = hit.text if anchor.ocr_case_sensitive else hit.text.lower()
            text_ok = False
            if regex is not None:
                text_ok = regex.search(hit.text) is not None
            elif anchor.ocr_text is not None:
                text_ok = needle in haystack
            if text_ok:
                conf = clamp_unit_score(hit.confidence)
                if conf >= best_score:
                    best_score = conf
                    best_text = hit.text
                    best_bbox = hit.bbox

        matched = best_text is not None and best_score >= anchor.threshold
        return AnchorMatch(
            anchor_name=anchor.name,
            role=anchor.role,
            kind=anchor.kind,
            matched=matched,
            score=best_score,
            threshold=anchor.threshold,
            bbox=best_bbox,
            backend="ocr_hook",
            matched_text=best_text,
        )

    def evaluate_anchor(
        self,
        frame: Frame,
        anchor: AnchorSpec,
        *,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> AnchorMatch:
        """Evaluate one template/OCR anchor against ``frame`` (pure pixel/OCR, Black-Box).

        Used by state scoring, Find-then-Tap visual targeting, and popup dismissal.
        The returned ``bbox`` is in live-frame pixel coordinates.
        """
        if not isinstance(ui_scale_mode, UiScaleMode):
            raise ScenarioConfigError("ui_scale_mode must be a UiScaleMode")
        if anchor.kind is AnchorKind.TEMPLATE:
            return self._evaluate_template_anchor(
                frame, anchor, reference_resolution, ui_scale_mode=ui_scale_mode
            )
        return self._evaluate_ocr_anchor(
            frame, anchor, reference_resolution, ui_scale_mode=ui_scale_mode
        )

    def _evaluate_state(
        self,
        frame: Frame,
        state: StateSpec,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> tuple[StateScore, bool]:
        matches: list[AnchorMatch] = []
        required_pairs: list[tuple[AnchorSpec, AnchorMatch]] = []
        optional_pairs: list[tuple[AnchorSpec, AnchorMatch]] = []
        forbidden_matched = 0

        for anchor in state.anchors:
            match = self.evaluate_anchor(
                frame,
                anchor,
                reference_resolution=reference_resolution,
                ui_scale_mode=ui_scale_mode,
            )
            matches.append(match)
            if anchor.role is AnchorRole.REQUIRED:
                required_pairs.append((anchor, match))
            elif anchor.role is AnchorRole.OPTIONAL:
                optional_pairs.append((anchor, match))
            elif anchor.role is AnchorRole.FORBIDDEN and match.matched:
                forbidden_matched += 1

        required_total = len(required_pairs)
        required_matched = sum(1 for _, m in required_pairs if m.matched)
        optional_total = len(optional_pairs)
        optional_matched = sum(1 for _, m in optional_pairs if m.matched)

        min_optional = max(state.min_optional_matches, 1 if required_total == 0 else 0)
        positive_satisfied = (required_matched == required_total) and (optional_matched >= min_optional)
        vetoed = forbidden_matched > 0
        matched = positive_satisfied and not vetoed

        if vetoed:
            score = 0.0
        elif matched:
            contributing = list(required_pairs) + [(a, m) for a, m in optional_pairs if m.matched]
            total_weight = sum(a.weight for a, _ in contributing)
            score = (
                sum(m.score * a.weight for a, m in contributing) / total_weight
                if total_weight > 0
                else 0.0
            )
        else:
            basis = required_pairs if required_pairs else optional_pairs
            total_weight = sum(a.weight for a, _ in basis)
            score = (
                sum(m.score * a.weight for a, m in basis) / total_weight
                if total_weight > 0
                else 0.0
            )

        state_score = StateScore(
            state_name=state.name,
            matched=matched,
            vetoed_by_forbidden=vetoed,
            score=clamp_unit_score(score),
            required_total=required_total,
            required_matched=required_matched,
            optional_total=optional_total,
            optional_matched=optional_matched,
            forbidden_matched=forbidden_matched,
            anchor_matches=tuple(matches),
        )
        return state_score, (positive_satisfied and vetoed)

    def detect(
        self,
        frame: Frame,
        *,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> StateDetectionResult:
        """Detect the current screen state or report explicit UNCERTAIN status.

        ``reference_resolution`` is the resolution pixel anchor regions were authored
        against; pixel regions are scaled to the live frame when it differs, and
        ``normalized_region`` anchors resolve against the live frame size (honoring
        ``ui_scale_mode`` when non-stretch).
        """
        if reference_resolution is not None and not isinstance(reference_resolution, Resolution):
            raise ScenarioConfigError("reference_resolution must be a Resolution or None")
        if not isinstance(ui_scale_mode, UiScaleMode):
            raise ScenarioConfigError("ui_scale_mode must be a UiScaleMode")
        evaluated: list[tuple[StateScore, bool]] = [
            self._evaluate_state(frame, state, reference_resolution, ui_scale_mode=ui_scale_mode)
            for state in self._states
        ]
        scores = tuple(item[0] for item in evaluated)
        matched_candidates = sorted(
            (score for score in scores if score.matched),
            key=lambda item: item.score,
            reverse=True,
        )

        if not matched_candidates:
            any_vetoed = any(was_vetoed for _, was_vetoed in evaluated)
            reason = "forbidden_veto" if any_vetoed else "no_state_matched"
            best_partial = max((s.score for s in scores), default=0.0)
            return StateDetectionResult(
                status=StateStatus.UNCERTAIN,
                state_name=None,
                confidence=best_partial,
                reason=reason,
                scores=scores,
            )

        if len(matched_candidates) == 1:
            winner = matched_candidates[0]
            return StateDetectionResult(
                status=StateStatus.MATCHED,
                state_name=winner.state_name,
                confidence=winner.score,
                reason="single_state_matched",
                scores=scores,
            )

        winner = matched_candidates[0]
        runner_up = matched_candidates[1]
        candidate_names = tuple(c.state_name for c in matched_candidates)
        if (winner.score - runner_up.score) >= self._ambiguity_margin:
            return StateDetectionResult(
                status=StateStatus.MATCHED,
                state_name=winner.state_name,
                confidence=winner.score,
                reason="highest_confidence_state",
                scores=scores,
                ambiguous_candidates=candidate_names,
            )

        return StateDetectionResult(
            status=StateStatus.UNCERTAIN,
            state_name=None,
            confidence=winner.score,
            reason="ambiguous_states",
            scores=scores,
            ambiguous_candidates=candidate_names,
            tied_candidates=tuple(
                c.state_name
                for c in matched_candidates
                if (winner.score - c.score) < self._ambiguity_margin
            ),
        )
