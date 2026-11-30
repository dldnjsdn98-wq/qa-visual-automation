"""Anchor-based visual state detector with required/optional/forbidden and uncertain handling."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Callable, Sequence

from ..core.errors import ScenarioConfigError
from ..core.models import (
    AnchorKind,
    AnchorMatch,
    AnchorRole,
    AnchorSpec,
    Frame,
    StateDetectionResult,
    StateScore,
    StateSpec,
    StateStatus,
)
from .matching import OcrHook, TemplateMatcher, clamp_unit_score, create_default_matcher


TemplateLoader = Callable[[Path], bytes]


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

    def _evaluate_template_anchor(self, frame: Frame, anchor: AnchorSpec) -> AnchorMatch:
        try:
            template_bytes = self._load_template(anchor)
        except Exception as exc:
            return AnchorMatch(
                anchor_name=anchor.name,
                role=anchor.role,
                kind=anchor.kind,
                matched=False,
                score=0.0,
                threshold=anchor.threshold,
                backend=self._matcher.backend_name,
                error=f"template_load_error: {exc}",
            )
        result = self._matcher.match(
            frame.image_bytes,
            template_bytes,
            threshold=anchor.threshold,
            region=anchor.region,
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

    def _evaluate_ocr_anchor(self, frame: Frame, anchor: AnchorSpec) -> AnchorMatch:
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
            hits = self._ocr_hook.extract_text(frame, region=anchor.region)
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

    def _evaluate_state(self, frame: Frame, state: StateSpec) -> tuple[StateScore, bool]:
        matches: list[AnchorMatch] = []
        required_pairs: list[tuple[AnchorSpec, AnchorMatch]] = []
        optional_pairs: list[tuple[AnchorSpec, AnchorMatch]] = []
        forbidden_matched = 0

        for anchor in state.anchors:
            if anchor.kind is AnchorKind.TEMPLATE:
                match = self._evaluate_template_anchor(frame, anchor)
            else:
                match = self._evaluate_ocr_anchor(frame, anchor)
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

    def detect(self, frame: Frame) -> StateDetectionResult:
        """Detect the current screen state or report explicit UNCERTAIN status."""
        evaluated: list[tuple[StateScore, bool]] = [
            self._evaluate_state(frame, state) for state in self._states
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
        )
