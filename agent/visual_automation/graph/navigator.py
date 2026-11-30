"""Phase 6 State Graph Navigator implementing goto_state with per-step validation and bounded recovery (AC-P6-02, AC-P6-03)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
import time
from typing import Any, Sequence
from uuid import UUID, uuid4

from ..adapters import DeviceAdapter, enforce_black_box_adapter
from ..core.errors import AdapterError, ScenarioConfigError, UnknownStateError, UnreachableStateError
from ..core.models import ActionKind, Frame, InputAction, PollingPolicy, StateDetectionResult, StateStatus
from ..execution.checkpoint import (
    _safe_filename_segment,
    assert_path_outside_spool,
    ensure_safe_directory_no_symlink,
)
from ..execution.runner import ClockFn, ScenarioRunner, WaitFn
from ..recording.recorder import atomic_write_bytes, atomic_write_json
from ..vision.detector import StateDetector
from .state_graph import StateGraph


@dataclass(frozen=True)
class TransitionExecutionRecord:
    """Outcome of executing and validating one graph transition during goto_state."""

    attempt_index: int
    from_state: str
    expected_to_state: str
    actual_state: str | None
    actual_status: str | None
    action: InputAction
    cost: float
    success: bool
    poll_attempts: int
    elapsed_s: float
    reason: str
    error: str | None = None
    debug_artifacts: tuple[Path, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "attempt_index": self.attempt_index,
            "from_state": self.from_state,
            "expected_to_state": self.expected_to_state,
            "actual_state": self.actual_state,
            "actual_status": self.actual_status,
            "action": self.action.to_dict(),
            "cost": self.cost,
            "success": self.success,
            "poll_attempts": self.poll_attempts,
            "elapsed_s": round(self.elapsed_s, 6),
            "reason": self.reason,
            "error": self.error,
            "debug_artifacts": [str(p) for p in self.debug_artifacts],
        }


@dataclass(frozen=True)
class RecoveryEvent:
    """Diagnostic record for one bounded recovery attempt during navigation."""

    recovery_index: int
    trigger_reason: str
    expected_state: str
    observed_state: str | None
    observed_status: str | None
    strategy: str
    recovery_action: InputAction | None = None
    new_path_states: tuple[str, ...] = ()
    debug_artifacts: tuple[Path, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "recovery_index": self.recovery_index,
            "trigger_reason": self.trigger_reason,
            "expected_state": self.expected_state,
            "observed_state": self.observed_state,
            "observed_status": self.observed_status,
            "strategy": self.strategy,
            "recovery_action": self.recovery_action.to_dict() if self.recovery_action else None,
            "new_path_states": list(self.new_path_states),
            "debug_artifacts": [str(p) for p in self.debug_artifacts],
        }


# Phase 6 spec name alias: recovery/navigation diagnostic event record.
NavigationEvent = RecoveryEvent


@dataclass(frozen=True)
class NavigationResult:
    """Final result of a StateNavigator.goto_state call."""

    navigation_id: str
    target_state: str
    start_state: str | None
    final_state: str | None
    success: bool
    reason: str
    transitions_executed: tuple[TransitionExecutionRecord, ...]
    recovery_events: tuple[RecoveryEvent, ...]
    total_cost: float
    total_elapsed_s: float
    debug_artifacts: tuple[Path, ...] = ()
    report_path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "navigation_id": self.navigation_id,
            "target_state": self.target_state,
            "start_state": self.start_state,
            "final_state": self.final_state,
            "success": self.success,
            "reason": self.reason,
            "total_cost": round(self.total_cost, 6),
            "total_elapsed_s": round(self.total_elapsed_s, 6),
            "transitions_executed": [t.to_dict() for t in self.transitions_executed],
            "recovery_events": [r.to_dict() for r in self.recovery_events],
            "debug_artifacts": [str(p) for p in self.debug_artifacts],
            "report_path": str(self.report_path) if self.report_path is not None else None,
        }


class StateNavigator:
    """Navigates to a target screen state using StateGraph shortest paths and bounded recovery."""

    def __init__(
        self,
        adapter: DeviceAdapter,
        detector: StateDetector,
        graph: StateGraph,
        *,
        polling: PollingPolicy | None = None,
        max_recovery_attempts: int = 3,
        max_total_transitions: int = 32,
        recovery_actions: Sequence[InputAction] = (),
        debug_dir: str | Path | None = None,
        spool_root: str | Path | None = None,
        clock: ClockFn = time.monotonic,
        waiter: WaitFn = time.sleep,
        enforce_black_box: bool = True,
    ) -> None:
        enforce_black_box_adapter(adapter, allow_non_black_box=not enforce_black_box)
        if type(max_recovery_attempts) is not int or max_recovery_attempts < 0:
            raise ScenarioConfigError("max_recovery_attempts must be a non-negative integer")
        if type(max_total_transitions) is not int or max_total_transitions < 1:
            raise ScenarioConfigError("max_total_transitions must be an integer >= 1")
        for action in recovery_actions:
            if not isinstance(action, InputAction):
                raise ScenarioConfigError("recovery_actions must contain InputAction instances")

        resolved_debug: Path | None = None
        if debug_dir is not None:
            if spool_root is not None:
                assert_path_outside_spool(debug_dir, spool_root, label="debug_dir")
            resolved_debug = ensure_safe_directory_no_symlink(Path(debug_dir), label="debug_dir")

        self._adapter = adapter
        self._detector = detector
        self._graph = graph
        self._polling = polling or PollingPolicy()
        self._max_recovery_attempts = max_recovery_attempts
        self._max_total_transitions = max_total_transitions
        self._recovery_actions = tuple(recovery_actions)
        self._debug_dir = resolved_debug
        self._clock = clock
        self._waiter = waiter
        self._runner = ScenarioRunner(
            adapter,
            detector,
            clock=clock,
            waiter=waiter,
            enforce_black_box=enforce_black_box,
        )

    def _write_diagnostic(
        self,
        *,
        navigation_id: str,
        event_seq: int,
        event_kind: str,
        target_state: str,
        expected_state: str | None,
        reason: str,
        frame: Frame | None,
        detection: StateDetectionResult | None,
        action: InputAction | None = None,
        extra: dict[str, Any] | None = None,
    ) -> tuple[Path, ...]:
        if self._debug_dir is None:
            return ()
        self._debug_dir.mkdir(parents=True, exist_ok=True)
        safe_nav = _safe_filename_segment(navigation_id, max_len=36)
        safe_kind = _safe_filename_segment(event_kind, max_len=40)
        prefix = f"{safe_nav}_ev{event_seq:02d}_{safe_kind}"

        artifacts: list[Path] = []
        image_name: str | None = None
        if frame is not None:
            ext = "jpg" if frame.media_type == "image/jpeg" else "png"
            img_path = self._debug_dir / f"{prefix}.{ext}"
            atomic_write_bytes(img_path, frame.image_bytes)
            image_name = img_path.name
            artifacts.append(img_path)

        payload: dict[str, Any] = {
            "navigation_id": navigation_id,
            "event_seq": event_seq,
            "event_kind": event_kind,
            "target_state": target_state,
            "expected_state": expected_state,
            "reason": reason,
            "device_id": self._adapter.adapter_id,
            "action": action.to_dict() if action is not None else None,
            "image_file": image_name,
            "detection": detection.to_dict() if detection is not None else None,
        }
        if extra:
            payload["extra"] = extra

        json_path = self._debug_dir / f"{prefix}.json"
        atomic_write_json(json_path, payload)
        artifacts.append(json_path)
        return tuple(artifacts)

    def _finalize_result(
        self,
        *,
        navigation_id: str,
        target_state: str,
        start_state: str | None,
        final_state: str | None,
        success: bool,
        reason: str,
        transitions_executed: list[TransitionExecutionRecord],
        recovery_events: list[RecoveryEvent],
        total_cost: float,
        start_time: float,
        debug_artifacts: list[Path],
    ) -> NavigationResult:
        elapsed = max(0.0, self._clock() - start_time)
        result = NavigationResult(
            navigation_id=navigation_id,
            target_state=target_state,
            start_state=start_state,
            final_state=final_state,
            success=success,
            reason=reason,
            transitions_executed=tuple(transitions_executed),
            recovery_events=tuple(recovery_events),
            total_cost=total_cost,
            total_elapsed_s=elapsed,
            debug_artifacts=tuple(debug_artifacts),
            report_path=None,
        )
        if self._debug_dir is not None:
            self._debug_dir.mkdir(parents=True, exist_ok=True)
            safe_nav = _safe_filename_segment(navigation_id, max_len=36)
            report_path = self._debug_dir / f"{safe_nav}_navigation_report.json"
            # Bind the final report path BEFORE serializing so the saved JSON and the
            # returned NavigationResult agree (no ``null`` report_path on disk).
            result = replace(result, report_path=report_path)
            atomic_write_json(report_path, result.to_dict())
        return result

    def _capture_and_detect(self) -> tuple[Frame, StateDetectionResult]:
        frame = self._adapter.capture_screenshot()
        return frame, self._detector.detect(frame)

    def goto_state(
        self,
        target_state: str,
        *,
        navigation_id: str | None = None,
    ) -> NavigationResult:
        """Navigate from the current detected state to ``target_state`` with bounded recovery."""
        if target_state not in self._graph.states:
            raise UnknownStateError(f"Target state '{target_state}' is not registered in StateGraph")

        if navigation_id is None:
            resolved_nav_id = str(uuid4())
        else:
            try:
                resolved_nav_id = str(UUID(navigation_id))
            except ValueError as exc:
                raise ScenarioConfigError(f"navigation_id must be a valid UUID: {navigation_id!r}") from exc

        nav_start = self._clock()
        transitions_executed: list[TransitionExecutionRecord] = []
        recovery_events: list[RecoveryEvent] = []
        all_artifacts: list[Path] = []
        event_seq = 0
        recovery_count = 0
        total_cost = 0.0

        def next_event_seq() -> int:
            nonlocal event_seq
            event_seq += 1
            return event_seq

        # Step 1: Detect initial state (with bounded recovery if uncertain and recovery_actions exist)
        try:
            current_frame, current_det = self._capture_and_detect()
        except AdapterError as exc:
            arts = self._write_diagnostic(
                navigation_id=resolved_nav_id,
                event_seq=next_event_seq(),
                event_kind="initial_adapter_error",
                target_state=target_state,
                expected_state=None,
                reason="adapter_error",
                frame=None,
                detection=None,
                extra={"error": str(exc)},
            )
            all_artifacts.extend(arts)
            return self._finalize_result(
                navigation_id=resolved_nav_id,
                target_state=target_state,
                start_state=None,
                final_state=None,
                success=False,
                reason="adapter_error",
                transitions_executed=transitions_executed,
                recovery_events=recovery_events,
                total_cost=total_cost,
                start_time=nav_start,
                debug_artifacts=all_artifacts,
            )

        current_state: str | None = (
            current_det.state_name
            if current_det.status is StateStatus.MATCHED and current_det.state_name in self._graph.states
            else None
        )

        while current_state is None:
            trigger = (
                "initial_state_uncertain"
                if current_det.status is StateStatus.UNCERTAIN
                else "initial_state_not_in_graph"
            )
            if not self._recovery_actions or recovery_count >= self._max_recovery_attempts:
                arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind=trigger,
                    target_state=target_state,
                    expected_state=target_state,
                    reason=trigger if recovery_count == 0 else "recovery_budget_exceeded",
                    frame=current_frame,
                    detection=current_det,
                )
                all_artifacts.extend(arts)
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=None,
                    final_state=current_det.state_name,
                    success=False,
                    reason=trigger if recovery_count == 0 else "recovery_budget_exceeded",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            recovery_count += 1
            rec_action = self._recovery_actions[(recovery_count - 1) % len(self._recovery_actions)]
            arts = self._write_diagnostic(
                navigation_id=resolved_nav_id,
                event_seq=next_event_seq(),
                event_kind=f"recovery_{recovery_count}_initial",
                target_state=target_state,
                expected_state=target_state,
                reason=trigger,
                frame=current_frame,
                detection=current_det,
                action=rec_action,
            )
            all_artifacts.extend(arts)
            recovery_events.append(
                RecoveryEvent(
                    recovery_index=recovery_count,
                    trigger_reason=trigger,
                    expected_state=target_state,
                    observed_state=current_det.state_name,
                    observed_status=current_det.status.value,
                    strategy="recovery_action",
                    recovery_action=rec_action,
                    debug_artifacts=arts,
                )
            )
            try:
                if rec_action.kind is not ActionKind.NOOP:
                    self._adapter.perform_action(rec_action)
                current_frame, current_det = self._capture_and_detect()
            except AdapterError as exc:
                err_arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind="recovery_adapter_error",
                    target_state=target_state,
                    expected_state=target_state,
                    reason="adapter_error",
                    frame=current_frame,
                    detection=current_det,
                    action=rec_action,
                    extra={"error": str(exc)},
                )
                all_artifacts.extend(err_arts)
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=None,
                    final_state=current_det.state_name,
                    success=False,
                    reason="adapter_error",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )
            if current_det.status is StateStatus.MATCHED and current_det.state_name in self._graph.states:
                current_state = current_det.state_name

        start_state = current_state

        # Step 2: Execute graph transitions with per-step validation and bounded recovery
        while current_state != target_state:
            if len(transitions_executed) >= self._max_total_transitions:
                arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind="max_transitions_exceeded",
                    target_state=target_state,
                    expected_state=target_state,
                    reason="max_transitions_exceeded",
                    frame=current_frame,
                    detection=current_det,
                )
                all_artifacts.extend(arts)
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=start_state,
                    final_state=current_state,
                    success=False,
                    reason="max_transitions_exceeded",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            try:
                plan = self._graph.find_path(current_state, target_state)
            except UnreachableStateError:
                arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind="target_unreachable",
                    target_state=target_state,
                    expected_state=target_state,
                    reason="target_unreachable",
                    frame=current_frame,
                    detection=current_det,
                    extra={"current_state": current_state},
                )
                all_artifacts.extend(arts)
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=start_state,
                    final_state=current_state,
                    success=False,
                    reason="target_unreachable",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            edge = plan.transitions[0]
            edge_start = self._clock()
            attempt_index = len(transitions_executed) + 1

            try:
                if edge.action.kind is not ActionKind.NOOP:
                    self._adapter.perform_action(edge.action)
                poll_outcome = self._runner.poll_for_state(
                    (edge.to_state,),
                    edge.polling or self._polling,
                )
            except AdapterError as exc:
                edge_elapsed = max(0.0, self._clock() - edge_start)
                arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind=f"transition_{attempt_index}_adapter_error",
                    target_state=target_state,
                    expected_state=edge.to_state,
                    reason="adapter_error",
                    frame=current_frame,
                    detection=current_det,
                    action=edge.action,
                    extra={"error": str(exc)},
                )
                all_artifacts.extend(arts)
                transitions_executed.append(
                    TransitionExecutionRecord(
                        attempt_index=attempt_index,
                        from_state=edge.from_state,
                        expected_to_state=edge.to_state,
                        actual_state=current_state,
                        actual_status=current_det.status.value,
                        action=edge.action,
                        cost=edge.cost,
                        success=False,
                        poll_attempts=0,
                        elapsed_s=edge_elapsed,
                        reason="adapter_error",
                        error=str(exc),
                        debug_artifacts=arts,
                    )
                )
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=start_state,
                    final_state=current_state,
                    success=False,
                    reason="adapter_error",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            edge_elapsed = max(0.0, self._clock() - edge_start)
            if poll_outcome.last_frame is not None:
                current_frame = poll_outcome.last_frame
            if poll_outcome.last_detection is not None:
                current_det = poll_outcome.last_detection

            if poll_outcome.matched:
                total_cost += edge.cost
                current_state = edge.to_state
                transitions_executed.append(
                    TransitionExecutionRecord(
                        attempt_index=attempt_index,
                        from_state=edge.from_state,
                        expected_to_state=edge.to_state,
                        actual_state=edge.to_state,
                        actual_status=StateStatus.MATCHED.value,
                        action=edge.action,
                        cost=edge.cost,
                        success=True,
                        poll_attempts=poll_outcome.attempts,
                        elapsed_s=edge_elapsed,
                        reason="transition_validated",
                    )
                )
                continue

            # Transition validation failed: unexpected known state or uncertain state
            observed_state = current_det.state_name if current_det.status is StateStatus.MATCHED else None
            observed_status = current_det.status.value
            trigger_reason = (
                f"unexpected_state:{observed_state}"
                if observed_state is not None
                else f"uncertain_state:{current_det.reason}"
            )

            fail_arts = self._write_diagnostic(
                navigation_id=resolved_nav_id,
                event_seq=next_event_seq(),
                event_kind=f"transition_{attempt_index}_mismatch",
                target_state=target_state,
                expected_state=edge.to_state,
                reason=f"{trigger_reason} ({poll_outcome.reason})",
                frame=current_frame,
                detection=current_det,
                action=edge.action,
                extra={
                    "from_state": edge.from_state,
                    "poll_attempts": poll_outcome.attempts,
                    "poll_reason": poll_outcome.reason,
                },
            )
            all_artifacts.extend(fail_arts)
            transitions_executed.append(
                TransitionExecutionRecord(
                    attempt_index=attempt_index,
                    from_state=edge.from_state,
                    expected_to_state=edge.to_state,
                    actual_state=observed_state,
                    actual_status=observed_status,
                    action=edge.action,
                    cost=edge.cost,
                    success=False,
                    poll_attempts=poll_outcome.attempts,
                    elapsed_s=edge_elapsed,
                    reason=f"{trigger_reason}:{poll_outcome.reason}",
                    debug_artifacts=fail_arts,
                )
            )

            if recovery_count >= self._max_recovery_attempts:
                abort_arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind="recovery_budget_exceeded",
                    target_state=target_state,
                    expected_state=edge.to_state,
                    reason="recovery_budget_exceeded",
                    frame=current_frame,
                    detection=current_det,
                    extra={"max_recovery_attempts": self._max_recovery_attempts},
                )
                all_artifacts.extend(abort_arts)
                recovery_events.append(
                    RecoveryEvent(
                        recovery_index=recovery_count + 1,
                        trigger_reason=trigger_reason,
                        expected_state=edge.to_state,
                        observed_state=observed_state,
                        observed_status=observed_status,
                        strategy="abort_unrecoverable",
                        debug_artifacts=abort_arts,
                    )
                )
                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=start_state,
                    final_state=observed_state,
                    success=False,
                    reason="recovery_budget_exceeded",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            recovery_count += 1

            # Recovery Strategy 1: If we landed on a known state in the graph, replan from it!
            if observed_state is not None and observed_state in self._graph.states:
                if observed_state == target_state:
                    recovery_events.append(
                        RecoveryEvent(
                            recovery_index=recovery_count,
                            trigger_reason=trigger_reason,
                            expected_state=edge.to_state,
                            observed_state=observed_state,
                            observed_status=observed_status,
                            strategy="replan_from_observed_state",
                            new_path_states=(target_state,),
                            debug_artifacts=fail_arts,
                        )
                    )
                    current_state = target_state
                    break
                try:
                    replan = self._graph.find_path(observed_state, target_state)
                except UnreachableStateError:
                    replan = None

                if replan is not None:
                    replan_arts = self._write_diagnostic(
                        navigation_id=resolved_nav_id,
                        event_seq=next_event_seq(),
                        event_kind=f"recovery_{recovery_count}_replan",
                        target_state=target_state,
                        expected_state=edge.to_state,
                        reason="replan_from_observed_state",
                        frame=current_frame,
                        detection=current_det,
                        extra={"new_path_states": list(replan.states)},
                    )
                    all_artifacts.extend(replan_arts)
                    recovery_events.append(
                        RecoveryEvent(
                            recovery_index=recovery_count,
                            trigger_reason=trigger_reason,
                            expected_state=edge.to_state,
                            observed_state=observed_state,
                            observed_status=observed_status,
                            strategy="replan_from_observed_state",
                            new_path_states=replan.states,
                            debug_artifacts=replan_arts,
                        )
                    )
                    current_state = observed_state
                    continue

            # Recovery Strategy 2: Execute configured recovery action (e.g. KEYCODE_BACK)
            if self._recovery_actions:
                rec_action = self._recovery_actions[(recovery_count - 1) % len(self._recovery_actions)]
                try:
                    if rec_action.kind is not ActionKind.NOOP:
                        self._adapter.perform_action(rec_action)
                    current_frame, current_det = self._capture_and_detect()
                except AdapterError as exc:
                    err_arts = self._write_diagnostic(
                        navigation_id=resolved_nav_id,
                        event_seq=next_event_seq(),
                        event_kind=f"recovery_{recovery_count}_adapter_error",
                        target_state=target_state,
                        expected_state=edge.to_state,
                        reason="adapter_error",
                        frame=current_frame,
                        detection=current_det,
                        action=rec_action,
                        extra={"error": str(exc)},
                    )
                    all_artifacts.extend(err_arts)
                    return self._finalize_result(
                        navigation_id=resolved_nav_id,
                        target_state=target_state,
                        start_state=start_state,
                        final_state=observed_state,
                        success=False,
                        reason="adapter_error",
                        transitions_executed=transitions_executed,
                        recovery_events=recovery_events,
                        total_cost=total_cost,
                        start_time=nav_start,
                        debug_artifacts=all_artifacts,
                    )

                after_rec_state = (
                    current_det.state_name
                    if current_det.status is StateStatus.MATCHED and current_det.state_name in self._graph.states
                    else None
                )
                rec_arts = self._write_diagnostic(
                    navigation_id=resolved_nav_id,
                    event_seq=next_event_seq(),
                    event_kind=f"recovery_{recovery_count}_action",
                    target_state=target_state,
                    expected_state=edge.to_state,
                    reason=trigger_reason,
                    frame=current_frame,
                    detection=current_det,
                    action=rec_action,
                    extra={"recovered_state": after_rec_state},
                )
                all_artifacts.extend(rec_arts)
                recovery_events.append(
                    RecoveryEvent(
                        recovery_index=recovery_count,
                        trigger_reason=trigger_reason,
                        expected_state=edge.to_state,
                        observed_state=observed_state,
                        observed_status=observed_status,
                        strategy="recovery_action",
                        recovery_action=rec_action,
                        debug_artifacts=rec_arts,
                    )
                )
                if after_rec_state is not None:
                    current_state = after_rec_state
                    continue

                # Still uncertain after recovery action: check if more recovery budget remains
                while after_rec_state is None and recovery_count < self._max_recovery_attempts:
                    recovery_count += 1
                    next_action = self._recovery_actions[(recovery_count - 1) % len(self._recovery_actions)]
                    try:
                        if next_action.kind is not ActionKind.NOOP:
                            self._adapter.perform_action(next_action)
                        current_frame, current_det = self._capture_and_detect()
                    except AdapterError as exc:
                        err_arts = self._write_diagnostic(
                            navigation_id=resolved_nav_id,
                            event_seq=next_event_seq(),
                            event_kind=f"recovery_{recovery_count}_adapter_error",
                            target_state=target_state,
                            expected_state=edge.to_state,
                            reason="adapter_error",
                            frame=current_frame,
                            detection=current_det,
                            action=next_action,
                            extra={"error": str(exc)},
                        )
                        all_artifacts.extend(err_arts)
                        return self._finalize_result(
                            navigation_id=resolved_nav_id,
                            target_state=target_state,
                            start_state=start_state,
                            final_state=current_det.state_name,
                            success=False,
                            reason="adapter_error",
                            transitions_executed=transitions_executed,
                            recovery_events=recovery_events,
                            total_cost=total_cost,
                            start_time=nav_start,
                            debug_artifacts=all_artifacts,
                        )
                    after_rec_state = (
                        current_det.state_name
                        if current_det.status is StateStatus.MATCHED and current_det.state_name in self._graph.states
                        else None
                    )
                    step_arts = self._write_diagnostic(
                        navigation_id=resolved_nav_id,
                        event_seq=next_event_seq(),
                        event_kind=f"recovery_{recovery_count}_action",
                        target_state=target_state,
                        expected_state=edge.to_state,
                        reason="still_uncertain_after_recovery",
                        frame=current_frame,
                        detection=current_det,
                        action=next_action,
                        extra={"recovered_state": after_rec_state},
                    )
                    all_artifacts.extend(step_arts)
                    recovery_events.append(
                        RecoveryEvent(
                            recovery_index=recovery_count,
                            trigger_reason="still_uncertain_after_recovery",
                            expected_state=edge.to_state,
                            observed_state=current_det.state_name,
                            observed_status=current_det.status.value,
                            strategy="recovery_action",
                            recovery_action=next_action,
                            debug_artifacts=step_arts,
                        )
                    )
                if after_rec_state is not None:
                    current_state = after_rec_state
                    continue

                return self._finalize_result(
                    navigation_id=resolved_nav_id,
                    target_state=target_state,
                    start_state=start_state,
                    final_state=current_det.state_name,
                    success=False,
                    reason="recovery_budget_exceeded",
                    transitions_executed=transitions_executed,
                    recovery_events=recovery_events,
                    total_cost=total_cost,
                    start_time=nav_start,
                    debug_artifacts=all_artifacts,
                )

            # No recovery action available and cannot replan
            abort_arts = self._write_diagnostic(
                navigation_id=resolved_nav_id,
                event_seq=next_event_seq(),
                event_kind="unrecoverable_state",
                target_state=target_state,
                expected_state=edge.to_state,
                reason="unrecoverable_state",
                frame=current_frame,
                detection=current_det,
            )
            all_artifacts.extend(abort_arts)
            recovery_events.append(
                RecoveryEvent(
                    recovery_index=recovery_count,
                    trigger_reason=trigger_reason,
                    expected_state=edge.to_state,
                    observed_state=observed_state,
                    observed_status=observed_status,
                    strategy="abort_unrecoverable",
                    debug_artifacts=abort_arts,
                )
            )
            return self._finalize_result(
                navigation_id=resolved_nav_id,
                target_state=target_state,
                start_state=start_state,
                final_state=observed_state,
                success=False,
                reason="unrecoverable_state",
                transitions_executed=transitions_executed,
                recovery_events=recovery_events,
                total_cost=total_cost,
                start_time=nav_start,
                debug_artifacts=all_artifacts,
            )

        return self._finalize_result(
            navigation_id=resolved_nav_id,
            target_state=target_state,
            start_state=start_state,
            final_state=current_state,
            success=True,
            reason="target_reached",
            transitions_executed=transitions_executed,
            recovery_events=recovery_events,
            total_cost=total_cost,
            start_time=nav_start,
            debug_artifacts=all_artifacts,
        )
