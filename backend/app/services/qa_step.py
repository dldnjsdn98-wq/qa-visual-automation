"""Execution of one scenario step on a device, with cooperative cancellation.

Responsibility: precondition poll -> orientation wait -> action -> post-action poll for a
single step, mirroring ``ScenarioRunner._run_step``. No storage, diffing or reports.

Change here: per-step execution order, popup budget, cancellation points.
"""
from __future__ import annotations

import inspect
import time
from typing import Any, Callable

from agent.visual_automation.adapters import DeviceAdapter
from agent.visual_automation.core.coordinates import Resolution, UiScaleMode
from agent.visual_automation.core.models import (
    ActionKind,
    ExpectedOrientation,
    Frame,
    PollingPolicy,
    ScenarioStep,
)
from agent.visual_automation.execution.popups import MAX_POPUP_DISMISSALS_PER_STEP, PopupDismissalBudget
from agent.visual_automation.execution.runner import CANCELLED_REASON as RUNNER_CANCELLED_REASON
from agent.visual_automation.execution.runner import ORIENTATION_MISMATCH_REASON, ScenarioRunner

__all__ = [
    "CancelCheck",
    "RUNNER_CANCELLED_REASON",
    "_accepted_kwargs",
    "_execute_step",
    "_is_cancelled",
    "_sleep_cancellable",
]

CancelCheck = Callable[[], bool]


def _is_cancelled(cancel_check: CancelCheck | None) -> bool:
    return cancel_check is not None and bool(cancel_check())


def _accepted_kwargs(fn: Any, candidates: dict[str, Any]) -> dict[str, Any]:
    """Subset of ``candidates`` that ``fn`` explicitly declares (M4-1a forward-compat).

    Lets the backend forward ``cancel_check``/``dismiss_popups`` to a runner that
    supports them without breaking an older runner that does not. ``**kwargs``
    catch-alls are deliberately not treated as acceptance.
    """
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return {}
    return {
        k: v for k, v in candidates.items()
        if k in params and params[k].kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
    }


def _sleep_cancellable(
    seconds: float,
    cancel_check: Callable[[], bool] | None,
    *,
    slice_s: float = 0.05,
) -> bool:
    """Sleep up to ``seconds`` in short slices; return True if cancelled."""
    if _is_cancelled(cancel_check):
        return True
    remaining = max(0.0, float(seconds))
    if remaining <= 0.0:
        return False
    if cancel_check is None:
        time.sleep(remaining)
        return False
    deadline = time.monotonic() + remaining
    while True:
        if _is_cancelled(cancel_check):
            return True
        left = deadline - time.monotonic()
        if left <= 0.0:
            return False
        time.sleep(min(slice_s, left))


def _execute_step(
    runner: ScenarioRunner,
    adapter: DeviceAdapter,
    step: ScenarioStep,
    *,
    reference_resolution: Resolution | None = None,
    ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    expected_orientation: ExpectedOrientation = ExpectedOrientation.ANY,
    poll_kwargs: dict[str, Any] | None = None,
    dismiss_popups: tuple[Any, ...] = (),
    cancel_check: Callable[[], bool] | None = None,
    settle_s: float = 0.0,
) -> tuple[dict[str, Any], Frame | None]:
    """Run one step mirroring ``ScenarioRunner._run_step`` semantics (M2-2c / M4-1a).

    - ``reference_resolution`` and ``ui_scale_mode`` are forwarded to both state polls
      and shared ``runner.resolve_step_action`` (Find-then-Tap + coordinate fallback).
    - ``dismiss_popups`` (sequence of ``DismissPopupSpec``) shares one per-step
      ``PopupDismissalBudget(MAX_POPUP_DISMISSALS_PER_STEP)`` across precondition and
      post-action polls so the <= 3 per-step cap is always enforced.
    - ``cancel_check`` is checked before sleep, orientation wait, action dispatch, and
      fallback capture so cancellation stops promptly without extra device input.
    - ``settle_s`` waits after the action, for steps whose expected screen was already
      showing before it: the first poll would otherwise match before the UI reacts.
    """
    start = time.monotonic()
    extra = dict(poll_kwargs or {})
    step_budget = PopupDismissalBudget(MAX_POPUP_DISMISSALS_PER_STEP)
    popup_poll_kwargs = _accepted_kwargs(
        runner.poll_for_state,
        {
            "dismiss_popups": dismiss_popups,
            "popup_budget": step_budget,
            "ui_scale_mode": ui_scale_mode,
        },
    )
    extra.update(popup_poll_kwargs)
    attempts = 0
    frame: Frame | None = None
    detection = None
    success = False
    reason = "unknown"
    error: str | None = None
    cancelled_step = False
    tap_mode: str | None = None
    tap_target_score: float | None = None
    try:
        if _is_cancelled(cancel_check):
            cancelled_step = True
            reason = RUNNER_CANCELLED_REASON
        elif getattr(step, "delay_before_s", 0.0) and step.delay_before_s > 0.0:
            if _sleep_cancellable(min(float(step.delay_before_s), 60.0), cancel_check):
                cancelled_step = True
                reason = RUNNER_CANCELLED_REASON
        precondition_ok = not cancelled_step
        if precondition_ok and step.expected_before_states:
            pre_policy = step.precondition_polling or PollingPolicy(
                timeout_s=step.polling.timeout_s, interval_s=step.polling.interval_s, max_attempts=1
            )
            pre = runner.poll_for_state(
                step.expected_before_states, pre_policy, reference_resolution=reference_resolution, **extra
            )
            attempts += pre.attempts
            frame, detection = pre.last_frame, pre.last_detection
            if pre.reason == RUNNER_CANCELLED_REASON or _is_cancelled(cancel_check):
                cancelled_step = True
                precondition_ok = False
                reason = RUNNER_CANCELLED_REASON
            elif not pre.matched:
                precondition_ok = False
                reason = f"precondition_failed:{pre.reason}"
        orientation_ok = not cancelled_step
        if precondition_ok and orientation_ok and step.action.kind is not ActionKind.NOOP:
            action_frame = frame
            if expected_orientation is not ExpectedOrientation.ANY:
                action_frame, captures, oriented = runner._await_orientation(
                    expected_orientation, step.polling, action_frame
                )
                attempts += captures
                if action_frame is not None:
                    frame = action_frame
                if _is_cancelled(cancel_check):
                    cancelled_step = True
                    orientation_ok = False
                    reason = RUNNER_CANCELLED_REASON
                elif not oriented:
                    orientation_ok = False
                    actual = (
                        Resolution(action_frame.width, action_frame.height).orientation
                        if action_frame is not None
                        else "unknown"
                    )
                    reason = ORIENTATION_MISMATCH_REASON
                    error = (
                        f"expected {expected_orientation.value} orientation before "
                        f"dispatching {step.action.kind.value}, live frame is {actual}"
                    )
            if orientation_ok and not cancelled_step:
                if _is_cancelled(cancel_check):
                    cancelled_step = True
                    orientation_ok = False
                    reason = RUNNER_CANCELLED_REASON
                else:
                    resolved, action_frame, extra_captures = runner.resolve_step_action(
                        step,
                        action_frame,
                        reference_resolution=reference_resolution,
                        ui_scale_mode=ui_scale_mode,
                    )
                    attempts += extra_captures
                    if action_frame is not None:
                        frame = action_frame
                    tap_mode = resolved.tap_mode
                    tap_target_score = resolved.tap_target_score
                    if _is_cancelled(cancel_check):
                        cancelled_step = True
                        orientation_ok = False
                        reason = RUNNER_CANCELLED_REASON
                    if not cancelled_step:
                        adapter.perform_action(resolved.action)
                        if settle_s > 0.0 and _sleep_cancellable(settle_s, cancel_check):
                            cancelled_step = True
                            reason = RUNNER_CANCELLED_REASON
        if precondition_ok and orientation_ok and not cancelled_step:
            post = runner.poll_for_state(
                step.expected_after_states, step.polling, reference_resolution=reference_resolution, **extra,
                **_accepted_kwargs(runner.poll_for_state, {"tie_states": step.tie_states}),
            )
            attempts += post.attempts
            frame, detection = post.last_frame or frame, post.last_detection or detection
            if post.reason == RUNNER_CANCELLED_REASON or (not post.matched and _is_cancelled(cancel_check)):
                cancelled_step = True
                success = False
                reason = RUNNER_CANCELLED_REASON
            else:
                success = bool(post.matched)
                reason = "step_succeeded" if success else post.reason
    except Exception as exc:  # adapter/ADB failure must not crash the run
        success, reason, error = False, "adapter_error", f"{type(exc).__name__}: {exc}"[:500]
    if frame is None and not cancelled_step and not _is_cancelled(cancel_check):
        try:
            frame = adapter.capture_screenshot()
        except Exception:
            frame = None
    record = {
        "success": success,
        "reason": reason,
        "error": error,
        "attempts": attempts,
        "elapsed_s": round(max(0.0, time.monotonic() - start), 3),
        "detected_state": detection.state_name if detection else None,
        "detection_confidence": round(detection.confidence, 6) if detection else None,
        "checkpoint_skipped": step.checkpoint is not None,
        "popup_dismissals": list(step_budget.history),
        "tap_mode": tap_mode,
        "tap_target_score": round(tap_target_score, 6) if tap_target_score is not None else None,
    }
    return record, frame
