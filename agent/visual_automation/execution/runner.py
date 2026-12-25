"""Bounded-polling scenario runner orchestrating capture, detection, actions, and checkpoints."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
import time
from typing import Callable, Sequence
from uuid import UUID, uuid4

from ..adapters import DeviceAdapter, enforce_black_box_adapter
from ..core.coordinates import UiScaleMode
from ..core.errors import AdapterError, CheckpointPublishError, ScenarioConfigError
from ..core.models import (
    ActionKind,
    CheckpointRecord,
    DismissPopupSpec,
    ExpectedOrientation,
    Frame,
    InputAction,
    PollOutcome,
    PollingPolicy,
    Region,
    Resolution,
    ScenarioRunResult,
    ScenarioSpec,
    ScenarioStep,
    StateDetectionResult,
    StateStatus,
    StepResult,
)
from ..vision import StateDetector
from .checkpoint import (
    CheckpointSink,
    DebugContextWriter,
    UploadSpoolCheckpointSink,
    assert_debug_dir_outside_spool,
)
from .popups import (
    MAX_POPUP_DISMISSALS_PER_STEP,
    PopupDismissalBudget,
    try_dismiss_popups,
    validate_max_popup_dismissals,
)


ClockFn = Callable[[], float]
WaitFn = Callable[[float], None]
CancelCheck = Callable[[], bool]

ORIENTATION_MISMATCH_REASON = "ORIENTATION_MISMATCH"
CANCELLED_REASON = "CANCELLED"


def _frame_resolution(frame: Frame) -> Resolution:
    return Resolution(frame.width, frame.height)


@dataclass(frozen=True)
class ResolvedStepAction:
    """Resolved input action ready for black-box dispatch, with Find-then-Tap telemetry."""

    action: InputAction
    tap_mode: str | None = None
    tap_target_score: float | None = None
    tap_target_bbox: Region | None = None


def _resolve_expected_tie(
    detection: StateDetectionResult, expected_states: Sequence[str], tie_states: Sequence[str]
) -> StateDetectionResult:
    """Accept an ambiguous detection when an expected state is in the tie and the rest are known lookalikes.

    ``tie_states`` only excuse a tie: one of them matching alone (e.g. the previous screen
    after a missed tap) never passes. A tie with any other state stays UNCERTAIN.
    """
    tied = set(detection.tied_candidates)
    if detection.status is StateStatus.MATCHED or not tied <= {*expected_states, *tie_states}:
        return detection
    name = next((state for state in expected_states if state in tied), None)
    if name is None:
        return detection
    return replace(detection, status=StateStatus.MATCHED, state_name=name, reason="ambiguous_within_expected")


class ScenarioRunner:
    """Executes visual automation scenarios with bounded state-transition polling."""

    def __init__(
        self,
        adapter: DeviceAdapter,
        detector: StateDetector,
        *,
        checkpoint_sink: CheckpointSink | None = None,
        debug_dir: str | Path | None = None,
        spool_root: str | Path | None = None,
        clock: ClockFn = time.monotonic,
        waiter: WaitFn = time.sleep,
        enforce_black_box: bool = True,
        cancel_check: CancelCheck | None = None,
    ) -> None:
        enforce_black_box_adapter(adapter, allow_non_black_box=not enforce_black_box)
        if cancel_check is not None and not callable(cancel_check):
            raise ScenarioConfigError("cancel_check must be a callable returning bool")
        self._adapter = adapter
        self._detector = detector
        self._checkpoint_sink = checkpoint_sink
        self._clock = clock
        self._waiter = waiter
        self._cancel_check = cancel_check

        effective_spool: Path | None = Path(spool_root) if spool_root is not None else None
        if effective_spool is None and isinstance(checkpoint_sink, UploadSpoolCheckpointSink):
            effective_spool = checkpoint_sink.spool_root

        self._debug_writer: DebugContextWriter | None = None
        if debug_dir is not None:
            if effective_spool is not None:
                assert_debug_dir_outside_spool(debug_dir, effective_spool)
            self._debug_writer = DebugContextWriter(debug_dir, spool_root=effective_spool)

    def _resolve_cancel_check(self, override: CancelCheck | None) -> CancelCheck | None:
        if override is not None:
            if not callable(override):
                raise ScenarioConfigError("cancel_check must be a callable returning bool")
            return override
        return self._cancel_check

    @staticmethod
    def _is_cancelled(cancel_check: CancelCheck | None) -> bool:
        return cancel_check is not None and bool(cancel_check())

    def poll_for_state(
        self,
        expected_states: Sequence[str],
        policy: PollingPolicy,
        *,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
        cancel_check: CancelCheck | None = None,
        dismiss_popups: Sequence[DismissPopupSpec] = (),
        max_popup_dismissals: int = MAX_POPUP_DISMISSALS_PER_STEP,
        popup_budget: PopupDismissalBudget | None = None,
        tie_states: Sequence[str] = (),
    ) -> PollOutcome:
        """Poll capture -> detect until an expected state matches or time/attempt budget expires.

        ``reference_resolution`` is forwarded to the detector so pixel anchor regions are
        scaled to (and normalized regions resolved against) the live frame size.

        ``cancel_check`` (defaults to the runner-level one) is consulted before every
        capture, before any popup dismissal and before every sleep; when it returns True
        polling stops immediately with ``reason=CANCELLED_REASON``.

        On frames that do not match an expected state, ``dismiss_popups`` rules are
        delegated to :func:`.popups.try_dismiss_popups`. ``popup_budget`` lets a caller
        share one per-step budget across several polls; otherwise a fresh budget capped at
        ``max_popup_dismissals`` (0..3) is used. A dismissal tap grants one extra capture
        so the post-dismissal frame is always inspected; this is bounded by the <= 3 cap
        and the timeout still applies.

        ``tie_states`` are known lookalikes: they excuse a tie with an expected state but
        never match on their own.
        """
        if not expected_states:
            raise ScenarioConfigError("poll_for_state requires at least one expected state")
        effective_cancel = self._resolve_cancel_check(cancel_check)
        popups = tuple(dismiss_popups)
        budget = popup_budget
        if budget is None:
            budget = PopupDismissalBudget(validate_max_popup_dismissals(max_popup_dismissals))
        expected_set = frozenset(expected_states)
        start = self._clock()
        deadline = start + policy.timeout_s

        last_frame: Frame | None = None
        last_detection: StateDetectionResult | None = None
        detections: list[StateDetectionResult] = []
        dismissed: list[str] = []
        attempt = 0
        allowed_attempts = policy.max_attempts

        def outcome(matched: bool, reason: str) -> PollOutcome:
            return PollOutcome(
                matched=matched,
                attempts=attempt,
                elapsed_s=max(0.0, self._clock() - start),
                reason=reason,
                last_frame=last_frame,
                last_detection=last_detection,
                detections=tuple(detections),
                popup_dismissals=tuple(dismissed),
            )

        while attempt < allowed_attempts:
            if self._is_cancelled(effective_cancel):
                return outcome(False, CANCELLED_REASON)
            frame = self._adapter.capture_screenshot()
            attempt += 1
            if ui_scale_mode is UiScaleMode.STRETCH:
                detection = self._detector.detect(frame, reference_resolution=reference_resolution)
            else:
                detection = self._detector.detect(
                    frame,
                    reference_resolution=reference_resolution,
                    ui_scale_mode=ui_scale_mode,
                )
            detection = _resolve_expected_tie(detection, expected_states, tie_states)
            last_frame = frame
            last_detection = detection
            detections.append(detection)

            if detection.status is StateStatus.MATCHED and detection.state_name in expected_set:
                return outcome(True, "state_matched")

            if popups and not budget.exhausted:
                # Cancel may flip during detection; never probe/tap a popup after it.
                if self._is_cancelled(effective_cancel):
                    return outcome(False, CANCELLED_REASON)
                tapped, popup_name = try_dismiss_popups(
                    frame,
                    popups,
                    detector=self._detector,
                    adapter=self._adapter,
                    budget=budget,
                    reference_resolution=reference_resolution,
                    ui_scale_mode=ui_scale_mode,
                )
                if tapped and popup_name is not None:
                    dismissed.append(popup_name)
                    allowed_attempts += 1

            if attempt >= allowed_attempts:
                return outcome(False, "max_attempts_exceeded")

            remaining = deadline - self._clock()
            if remaining <= 0.0:
                return outcome(False, "timeout")

            if self._is_cancelled(effective_cancel):
                return outcome(False, CANCELLED_REASON)
            sleep_for = min(policy.interval_s, remaining)
            if sleep_for > 0.0:
                self._waiter(sleep_for)

        return outcome(False, "max_attempts_exceeded")

    def _await_orientation(
        self,
        expected: ExpectedOrientation,
        policy: PollingPolicy,
        initial_frame: Frame | None,
        *,
        cancel_check: CancelCheck | None = None,
    ) -> tuple[Frame | None, int, bool]:
        """Wait (within ``policy``) for a frame whose orientation matches ``expected``.

        Returns ``(last_frame, fresh_captures, matched)``. ``initial_frame`` (e.g. the
        precondition capture) is checked first without consuming a capture attempt.
        ``cancel_check`` (defaults to the runner-level one) is consulted before each sleep
        and capture; on cancellation it returns ``matched=False`` early and callers
        re-check the (sticky) cancel signal to tell it apart from a real mismatch.
        """
        effective_cancel = self._resolve_cancel_check(cancel_check)
        frame = initial_frame
        if frame is not None and _frame_resolution(frame).matches_orientation(expected):
            return frame, 0, True
        start = self._clock()
        deadline = start + policy.timeout_s
        captures = 0
        for attempt in range(1, policy.max_attempts + 1):
            if self._is_cancelled(effective_cancel):
                break
            if frame is not None:
                remaining = deadline - self._clock()
                if remaining <= 0.0:
                    break
                sleep_for = min(policy.interval_s, remaining)
                if sleep_for > 0.0:
                    self._waiter(sleep_for)
                if self._is_cancelled(effective_cancel):
                    break
            frame = self._adapter.capture_screenshot()
            captures = attempt
            if _frame_resolution(frame).matches_orientation(expected):
                return frame, captures, True
        return frame, captures, False

    @staticmethod
    def _action_needs_live_resolution(
        action: InputAction, reference_resolution: Resolution | None
    ) -> bool:
        if action.kind not in (ActionKind.TAP, ActionKind.SWIPE):
            return False
        return action.is_normalized or reference_resolution is not None

    def resolve_step_action(
        self,
        step: ScenarioStep,
        frame: Frame | None,
        *,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
    ) -> tuple[ResolvedStepAction, Frame | None, int]:
        """Resolve a step's action against a live frame (Find-then-Tap + coordinate fallback).

        Shared by both :class:`ScenarioRunner` and backend ``qa_runner`` so visual targeting
        and cross-device scale modes behave identically everywhere.
        """
        extra_captures = 0
        if step.action.kind is ActionKind.NOOP:
            return ResolvedStepAction(action=step.action), frame, 0

        if step.tap_target is not None and step.action.kind is ActionKind.TAP:
            if frame is None:
                frame = self._adapter.capture_screenshot()
                extra_captures = 1
            live_res = _frame_resolution(frame)
            if callable(getattr(self._detector, "evaluate_anchor", None)):
                if ui_scale_mode is UiScaleMode.STRETCH:
                    match = self._detector.evaluate_anchor(
                        frame, step.tap_target, reference_resolution=reference_resolution
                    )
                else:
                    match = self._detector.evaluate_anchor(
                        frame,
                        step.tap_target,
                        reference_resolution=reference_resolution,
                        ui_scale_mode=ui_scale_mode,
                    )
                if match.matched and match.bbox is not None:
                    cx = min(max(match.bbox.x + match.bbox.width // 2, 0), live_res.width - 1)
                    cy = min(max(match.bbox.y + match.bbox.height // 2, 0), live_res.height - 1)
                    return (
                        ResolvedStepAction(
                            action=InputAction.tap(cx, cy),
                            tap_mode="visual_target",
                            tap_target_score=match.score,
                            tap_target_bbox=match.bbox,
                        ),
                        frame,
                        extra_captures,
                    )
                fallback = step.action.resolve_for_resolution(
                    live_res, reference_resolution, ui_scale_mode=ui_scale_mode
                )
                return (
                    ResolvedStepAction(
                        action=fallback,
                        tap_mode="coordinate_fallback",
                        tap_target_score=match.score,
                        tap_target_bbox=match.bbox,
                    ),
                    frame,
                    extra_captures,
                )
            fallback = step.action.resolve_for_resolution(
                live_res, reference_resolution, ui_scale_mode=ui_scale_mode
            )
            return (
                ResolvedStepAction(action=fallback, tap_mode="coordinate_fallback"),
                frame,
                extra_captures,
            )

        resolved_action = step.action
        if self._action_needs_live_resolution(step.action, reference_resolution):
            if frame is None:
                frame = self._adapter.capture_screenshot()
                extra_captures = 1
            resolved_action = step.action.resolve_for_resolution(
                _frame_resolution(frame), reference_resolution, ui_scale_mode=ui_scale_mode
            )
        tap_mode = "coordinate" if step.action.kind is ActionKind.TAP else None
        return ResolvedStepAction(action=resolved_action, tap_mode=tap_mode), frame, extra_captures

    def _write_debug_if_configured(
        self,
        *,
        run_id: str,
        step_index: int,
        step: ScenarioStep,
        scenario_name: str,
        reason: str,
        attempts: int,
        elapsed_s: float,
        frame: Frame | None,
        detection: StateDetectionResult | None,
        error: str | None = None,
    ) -> tuple[Path, ...]:
        if self._debug_writer is None:
            return ()
        return self._debug_writer.write_failure_context(
            run_id=run_id,
            step_index=step_index,
            step_name=step.name,
            scenario_name=scenario_name,
            device_id=self._adapter.adapter_id,
            action=step.action,
            reason=reason,
            attempts=attempts,
            elapsed_s=elapsed_s,
            frame=frame,
            detection=detection,
            error=error,
        )

    def _run_step(
        self,
        *,
        run_id: str,
        scenario_name: str,
        step_index: int,
        step: ScenarioStep,
        reference_resolution: Resolution | None = None,
        ui_scale_mode: UiScaleMode = UiScaleMode.STRETCH,
        expected_orientation: ExpectedOrientation = ExpectedOrientation.ANY,
        cancel_check: CancelCheck | None = None,
        dismiss_popups: Sequence[DismissPopupSpec] = (),
    ) -> StepResult:
        cancel_check = self._resolve_cancel_check(cancel_check)
        step_start = self._clock()
        last_frame: Frame | None = None
        last_detection: StateDetectionResult | None = None
        total_attempts = 0
        tap_mode: str | None = None
        tap_target_score: float | None = None
        # One budget per step, shared by the precondition and post-action polls.
        popup_budget = PopupDismissalBudget(MAX_POPUP_DISMISSALS_PER_STEP)

        def cancelled_result() -> StepResult:
            return StepResult(
                step_name=step.name,
                success=False,
                attempts=total_attempts,
                elapsed_s=max(0.0, self._clock() - step_start),
                detected_state=last_detection.state_name if last_detection else None,
                reason=CANCELLED_REASON,
                last_detection=last_detection,
                popup_dismissals=popup_budget.history,
                tap_mode=tap_mode,
                tap_target_score=tap_target_score,
            )

        try:
            if step.expected_before_states:
                pre_policy = step.precondition_polling or PollingPolicy(
                    timeout_s=step.polling.timeout_s,
                    interval_s=step.polling.interval_s,
                    max_attempts=1,
                )
                pre = self.poll_for_state(
                    step.expected_before_states,
                    pre_policy,
                    reference_resolution=reference_resolution,
                    ui_scale_mode=ui_scale_mode,
                    cancel_check=cancel_check,
                    dismiss_popups=dismiss_popups,
                    popup_budget=popup_budget,
                )
                total_attempts += pre.attempts
                last_frame = pre.last_frame
                last_detection = pre.last_detection
                if pre.reason == CANCELLED_REASON:
                    return cancelled_result()
                if not pre.matched:
                    elapsed = max(0.0, self._clock() - step_start)
                    reason = f"precondition_failed:{pre.reason}"
                    artifacts = self._write_debug_if_configured(
                        run_id=run_id,
                        step_index=step_index,
                        step=step,
                        scenario_name=scenario_name,
                        reason=reason,
                        attempts=total_attempts,
                        elapsed_s=elapsed,
                        frame=last_frame,
                        detection=last_detection,
                    )
                    return StepResult(
                        step_name=step.name,
                        success=False,
                        attempts=total_attempts,
                        elapsed_s=elapsed,
                        detected_state=last_detection.state_name if last_detection else None,
                        reason=reason,
                        debug_artifacts=artifacts,
                        last_detection=last_detection,
                        popup_dismissals=popup_budget.history,
                    )

            if step.action.kind is not ActionKind.NOOP:
                action_frame = last_frame
                if expected_orientation is not ExpectedOrientation.ANY:
                    action_frame, captures, oriented = self._await_orientation(
                        expected_orientation,
                        step.polling,
                        action_frame,
                        cancel_check=cancel_check,
                    )
                    total_attempts += captures
                    if action_frame is not None:
                        last_frame = action_frame
                    if not oriented and self._is_cancelled(cancel_check):
                        return cancelled_result()
                    if not oriented:
                        elapsed = max(0.0, self._clock() - step_start)
                        actual = (
                            _frame_resolution(action_frame).orientation
                            if action_frame is not None
                            else "unknown"
                        )
                        error = (
                            f"expected {expected_orientation.value} orientation before "
                            f"dispatching {step.action.kind.value}, live frame is {actual}"
                        )
                        artifacts = self._write_debug_if_configured(
                            run_id=run_id,
                            step_index=step_index,
                            step=step,
                            scenario_name=scenario_name,
                            reason=ORIENTATION_MISMATCH_REASON,
                            attempts=total_attempts,
                            elapsed_s=elapsed,
                            frame=last_frame,
                            detection=last_detection,
                            error=error,
                        )
                        return StepResult(
                            step_name=step.name,
                            success=False,
                            attempts=total_attempts,
                            elapsed_s=elapsed,
                            detected_state=last_detection.state_name if last_detection else None,
                            reason=ORIENTATION_MISMATCH_REASON,
                            debug_artifacts=artifacts,
                            error=error,
                            last_detection=last_detection,
                            popup_dismissals=popup_budget.history,
                        )

                resolved, action_frame, extra_captures = self.resolve_step_action(
                    step,
                    action_frame,
                    reference_resolution=reference_resolution,
                    ui_scale_mode=ui_scale_mode,
                )
                total_attempts += extra_captures
                if action_frame is not None:
                    last_frame = action_frame
                tap_mode = resolved.tap_mode
                tap_target_score = resolved.tap_target_score
                if self._is_cancelled(cancel_check):
                    return cancelled_result()
                self._adapter.perform_action(resolved.action)

            post = self.poll_for_state(
                step.expected_after_states,
                step.polling,
                reference_resolution=reference_resolution,
                ui_scale_mode=ui_scale_mode,
                cancel_check=cancel_check,
                dismiss_popups=dismiss_popups,
                popup_budget=popup_budget,
                tie_states=step.tie_states,
            )
            total_attempts += post.attempts
            last_frame = post.last_frame
            last_detection = post.last_detection
            if post.reason == CANCELLED_REASON:
                return cancelled_result()
            elapsed = max(0.0, self._clock() - step_start)

            if not post.matched or post.last_frame is None or post.last_detection is None:
                artifacts = self._write_debug_if_configured(
                    run_id=run_id,
                    step_index=step_index,
                    step=step,
                    scenario_name=scenario_name,
                    reason=post.reason,
                    attempts=total_attempts,
                    elapsed_s=elapsed,
                    frame=last_frame,
                    detection=last_detection,
                )
                return StepResult(
                    step_name=step.name,
                    success=False,
                    attempts=total_attempts,
                    elapsed_s=elapsed,
                    detected_state=last_detection.state_name if last_detection else None,
                    reason=post.reason,
                    debug_artifacts=artifacts,
                    last_detection=last_detection,
                    popup_dismissals=popup_budget.history,
                    tap_mode=tap_mode,
                    tap_target_score=tap_target_score,
                )

            detected_state = post.last_detection.state_name
            assert detected_state is not None

            checkpoint_record: CheckpointRecord | None = None
            if step.checkpoint is not None:
                if self._checkpoint_sink is None:
                    raise CheckpointPublishError(
                        f"Step '{step.name}' defines checkpoint '{step.checkpoint.name}' "
                        "but no checkpoint_sink is configured"
                    )
                checkpoint_record = self._checkpoint_sink.save_checkpoint(
                    post.last_frame,
                    step.checkpoint,
                    scenario_name=scenario_name,
                    screen_state=detected_state,
                    run_id=run_id,
                    device_id=self._adapter.adapter_id,
                )

            return StepResult(
                step_name=step.name,
                success=True,
                attempts=total_attempts,
                elapsed_s=elapsed,
                detected_state=detected_state,
                reason="step_succeeded",
                checkpoint_record=checkpoint_record,
                last_detection=post.last_detection,
                popup_dismissals=popup_budget.history,
                tap_mode=tap_mode,
                tap_target_score=tap_target_score,
            )

        except (AdapterError, CheckpointPublishError) as exc:
            elapsed = max(0.0, self._clock() - step_start)
            reason = (
                "checkpoint_publish_error"
                if isinstance(exc, CheckpointPublishError)
                else "adapter_error"
            )
            artifacts = self._write_debug_if_configured(
                run_id=run_id,
                step_index=step_index,
                step=step,
                scenario_name=scenario_name,
                reason=reason,
                attempts=total_attempts,
                elapsed_s=elapsed,
                frame=last_frame,
                detection=last_detection,
                error=str(exc),
            )
            return StepResult(
                step_name=step.name,
                success=False,
                attempts=total_attempts,
                elapsed_s=elapsed,
                detected_state=last_detection.state_name if last_detection else None,
                reason=reason,
                debug_artifacts=artifacts,
                error=str(exc),
                last_detection=last_detection,
                popup_dismissals=popup_budget.history,
                tap_mode=tap_mode,
                tap_target_score=tap_target_score,
            )

    @staticmethod
    def _skipped_step_result(step: ScenarioStep) -> StepResult:
        return StepResult(
            step_name=step.name,
            success=False,
            attempts=0,
            elapsed_s=0.0,
            detected_state=None,
            reason=CANCELLED_REASON,
            skipped=True,
        )

    def run(
        self,
        scenario: ScenarioSpec,
        *,
        run_id: str | None = None,
        cancel_check: CancelCheck | None = None,
    ) -> ScenarioRunResult:
        """Execute all steps in a ScenarioSpec sequentially.

        ``cancel_check`` (defaults to the runner-level one) is checked before each step
        and inside polling. On cancellation the in-flight step reports
        ``reason=CANCELLED_REASON``, every remaining step is reported with
        ``skipped=True`` and the same reason, and the result has ``cancelled=True`` and
        ``success=False``. Cancellation alone does not set ``failed_step``.
        """
        effective_cancel = self._resolve_cancel_check(cancel_check)
        if run_id is None:
            resolved_run_id = str(uuid4())
        else:
            try:
                parsed = UUID(run_id)
            except ValueError as exc:
                raise ScenarioConfigError(f"run_id must be a valid UUID: {run_id!r}") from exc
            resolved_run_id = str(parsed)

        step_results: list[StepResult] = []
        checkpoints: list[CheckpointRecord] = []
        failed_step: str | None = None
        cancelled = False
        steps = scenario.steps

        for idx, step in enumerate(steps, start=1):
            if self._is_cancelled(effective_cancel):
                cancelled = True
                step_results.extend(self._skipped_step_result(item) for item in steps[idx - 1 :])
                break
            result = self._run_step(
                run_id=resolved_run_id,
                scenario_name=scenario.name,
                step_index=idx,
                step=step,
                reference_resolution=scenario.reference_resolution,
                ui_scale_mode=scenario.ui_scale_mode,
                expected_orientation=scenario.expected_orientation,
                cancel_check=effective_cancel,
                dismiss_popups=scenario.dismiss_popups,
            )
            step_results.append(result)
            if result.checkpoint_record is not None:
                checkpoints.append(result.checkpoint_record)
            if result.reason == CANCELLED_REASON:
                cancelled = True
                step_results.extend(self._skipped_step_result(item) for item in steps[idx:])
                break
            if not result.success:
                if failed_step is None:
                    failed_step = step.name
                if not step.continue_on_failure:
                    break

        return ScenarioRunResult(
            run_id=resolved_run_id,
            scenario_name=scenario.name,
            device_id=self._adapter.adapter_id,
            adapter_kind=self._adapter.capabilities.adapter_kind,
            success=failed_step is None and not cancelled,
            steps=tuple(step_results),
            checkpoints=tuple(checkpoints),
            failed_step=failed_step,
            cancelled=cancelled,
        )

    def run_scenario(
        self,
        scenario: ScenarioSpec,
        *,
        run_id: str | None = None,
        cancel_check: CancelCheck | None = None,
    ) -> ScenarioRunResult:
        """Alias of :meth:`run` (M4 job-manager entry point)."""
        return self.run(scenario, run_id=run_id, cancel_check=cancel_check)
