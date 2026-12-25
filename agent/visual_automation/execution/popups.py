"""Isolated Black-Box popup dismissal (PLAN-GAP-05).

Kept separate from :mod:`.runner` so popup rules and fixes never touch the core state
polling loop. The runner only calls :func:`try_dismiss_popups` on frames that did not
match an expected state, passing a per-step :class:`PopupDismissalBudget`.

Detection is strictly visual (template matcher / OCR via the detector's
``evaluate_anchor``); no accessibility tree or app internals are consulted. Taps are
dispatched through the black-box adapter's ``perform_action``.
"""

from __future__ import annotations

from typing import Protocol, Sequence

from ..core.coordinates import UiScaleMode
from ..core.errors import ScenarioConfigError
from ..core.models import (
    MAX_POPUP_DISMISS_ATTEMPTS,
    AnchorMatch,
    AnchorSpec,
    DismissPopupSpec,
    Frame,
    InputAction,
    Region,
    Resolution,
)


MAX_POPUP_DISMISSALS_PER_STEP = MAX_POPUP_DISMISS_ATTEMPTS
"""Hard cap on popup dismissal taps per scenario step, across all popup rules."""


class AnchorEvaluator(Protocol):
    """Minimal detector surface needed for popup probing (``StateDetector`` satisfies it)."""

    def evaluate_anchor(
        self,
        frame: Frame,
        anchor: AnchorSpec,
        *,
        reference_resolution: Resolution | None = None,
    ) -> AnchorMatch: ...


class ActionDispatcher(Protocol):
    def perform_action(self, action: InputAction) -> None: ...


def validate_max_popup_dismissals(value: int) -> int:
    """Validate a per-step popup dismissal cap (0 disables dismissal, max 3)."""
    if type(value) is not int or not 0 <= value <= MAX_POPUP_DISMISSALS_PER_STEP:
        raise ScenarioConfigError(
            f"max_popup_dismissals must be an integer in [0, {MAX_POPUP_DISMISSALS_PER_STEP}]"
        )
    return value


class PopupDismissalBudget:
    """Tracks popup dismissal taps within one step.

    Enforces both each rule's ``max_attempts`` and the total per-step cap (<= 3).
    """

    def __init__(self, max_total: int = MAX_POPUP_DISMISSALS_PER_STEP) -> None:
        self._max_total = validate_max_popup_dismissals(max_total)
        self._per_popup: dict[str, int] = {}
        self._history: list[str] = []

    @property
    def max_total(self) -> int:
        return self._max_total

    @property
    def total_used(self) -> int:
        return len(self._history)

    @property
    def remaining(self) -> int:
        return self._max_total - len(self._history)

    @property
    def exhausted(self) -> bool:
        return self.remaining <= 0

    @property
    def history(self) -> tuple[str, ...]:
        """Popup names in dismissal order."""
        return tuple(self._history)

    def used_for(self, popup_name: str) -> int:
        return self._per_popup.get(popup_name, 0)

    def can_dismiss(self, popup: DismissPopupSpec) -> bool:
        return not self.exhausted and self.used_for(popup.name) < popup.max_attempts

    def consume(self, popup: DismissPopupSpec) -> None:
        if not self.can_dismiss(popup):
            raise RuntimeError(f"popup dismissal budget exceeded for '{popup.name}'")
        self._per_popup[popup.name] = self.used_for(popup.name) + 1
        self._history.append(popup.name)


def _center_tap(region: Region, resolution: Resolution) -> InputAction:
    cx = region.x + region.width // 2
    cy = region.y + region.height // 2
    cx = min(max(cx, 0), resolution.width - 1)
    cy = min(max(cy, 0), resolution.height - 1)
    return InputAction.tap(cx, cy)


def resolve_popup_tap(
    popup: DismissPopupSpec,
    match: AnchorMatch,
    resolution: Resolution,
    reference_resolution: Resolution | None = None,
    *,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> InputAction | None:
    """Resolve the pixel TAP for a matched popup on a frame of ``resolution``.

    Priority: explicit ``tap_action`` (normalized or reference-scaled pixel) -> center of
    the matched bbox -> center of the resolved anchor region. Returns ``None`` when no
    target can be determined (whole-frame anchor without a bbox): tapping an arbitrary
    point would be unsafe, so the popup is left alone.
    """
    if popup.tap_action is not None:
        return popup.tap_action.resolve_for_resolution(
            resolution, reference_resolution, ui_scale_mode=ui_scale_mode
        )
    if match.bbox is not None:
        return _center_tap(match.bbox, resolution)
    try:
        region = popup.anchor.resolve_region(
            resolution, reference_resolution, ui_scale_mode=ui_scale_mode
        )
    except ScenarioConfigError:
        return None
    if region is None:
        return None
    clipped = region.clip_to(resolution.width, resolution.height)
    return _center_tap(clipped, resolution) if clipped is not None else None


def try_dismiss_popups(
    frame: Frame,
    dismiss_popups: Sequence[DismissPopupSpec],
    *,
    detector: AnchorEvaluator,
    adapter: ActionDispatcher,
    budget: PopupDismissalBudget,
    reference_resolution: Resolution | None = None,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
) -> tuple[bool, str | None]:
    """Probe ``frame`` for popup anchors and tap the first matched popup within budget.

    Returns ``(True, popup_name)`` when a dismissal tap was dispatched, else
    ``(False, None)``. At most one tap is dispatched per call.
    """
    if not dismiss_popups or budget.exhausted:
        return False, None
    if not callable(getattr(detector, "evaluate_anchor", None)):
        raise ScenarioConfigError(
            "dismiss_popups requires a detector exposing evaluate_anchor(frame, anchor, ...)"
        )
    resolution = Resolution(frame.width, frame.height)
    for popup in dismiss_popups:
        if not budget.can_dismiss(popup):
            continue
        if ui_scale_mode is UiScaleMode.STRETCH:
            match = detector.evaluate_anchor(
                frame, popup.anchor, reference_resolution=reference_resolution
            )
        else:
            match = detector.evaluate_anchor(
                frame,
                popup.anchor,
                reference_resolution=reference_resolution,
                ui_scale_mode=ui_scale_mode,  # type: ignore[call-arg]
            )
        if not match.matched:
            continue
        tap = resolve_popup_tap(
            popup, match, resolution, reference_resolution, ui_scale_mode=ui_scale_mode
        )
        if tap is None:
            continue
        # Count before dispatch so a tap that raises can never be retried past the cap.
        budget.consume(popup)
        adapter.perform_action(tap)
        return True, popup.name
    return False, None


__all__ = [
    "MAX_POPUP_DISMISSALS_PER_STEP",
    "PopupDismissalBudget",
    "resolve_popup_tap",
    "try_dismiss_popups",
    "validate_max_popup_dismissals",
]
