"""Bounded-polling scenario runner orchestrating capture, detection, actions, and checkpoints."""

from __future__ import annotations

from pathlib import Path
import time
from typing import Callable, Sequence
from uuid import UUID, uuid4

from ..adapters import DeviceAdapter, enforce_black_box_adapter
from ..core.errors import AdapterError, CheckpointPublishError, ScenarioConfigError
from ..core.models import (
    ActionKind,
    CheckpointRecord,
    Frame,
    PollOutcome,
    PollingPolicy,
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


ClockFn = Callable[[], float]
WaitFn = Callable[[float], None]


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
    ) -> None:
        enforce_black_box_adapter(adapter, allow_non_black_box=not enforce_black_box)
        self._adapter = adapter
        self._detector = detector
        self._checkpoint_sink = checkpoint_sink
        self._clock = clock
        self._waiter = waiter

        effective_spool: Path | None = Path(spool_root) if spool_root is not None else None
        if effective_spool is None and isinstance(checkpoint_sink, UploadSpoolCheckpointSink):
            effective_spool = checkpoint_sink.spool_root

        self._debug_writer: DebugContextWriter | None = None
        if debug_dir is not None:
            if effective_spool is not None:
                assert_debug_dir_outside_spool(debug_dir, effective_spool)
            self._debug_writer = DebugContextWriter(debug_dir, spool_root=effective_spool)

    def poll_for_state(
        self,
        expected_states: Sequence[str],
        policy: PollingPolicy,
    ) -> PollOutcome:
        """Poll capture -> detect until an expected state matches or time/attempt budget expires."""
        if not expected_states:
            raise ScenarioConfigError("poll_for_state requires at least one expected state")
        expected_set = frozenset(expected_states)
        start = self._clock()
        deadline = start + policy.timeout_s

        last_frame: Frame | None = None
        last_detection: StateDetectionResult | None = None
        detections: list[StateDetectionResult] = []

        for attempt in range(1, policy.max_attempts + 1):
            frame = self._adapter.capture_screenshot()
            detection = self._detector.detect(frame)
            last_frame = frame
            last_detection = detection
            detections.append(detection)

            elapsed = max(0.0, self._clock() - start)
            if detection.status is StateStatus.MATCHED and detection.state_name in expected_set:
                return PollOutcome(
                    matched=True,
                    attempts=attempt,
                    elapsed_s=elapsed,
                    reason="state_matched",
                    last_frame=last_frame,
                    last_detection=last_detection,
                    detections=tuple(detections),
                )

            if attempt >= policy.max_attempts:
                return PollOutcome(
                    matched=False,
                    attempts=attempt,
                    elapsed_s=elapsed,
                    reason="max_attempts_exceeded",
                    last_frame=last_frame,
                    last_detection=last_detection,
                    detections=tuple(detections),
                )

            remaining = deadline - self._clock()
            if remaining <= 0.0:
                return PollOutcome(
                    matched=False,
                    attempts=attempt,
                    elapsed_s=max(0.0, self._clock() - start),
                    reason="timeout",
                    last_frame=last_frame,
                    last_detection=last_detection,
                    detections=tuple(detections),
                )

            sleep_for = min(policy.interval_s, remaining)
            if sleep_for > 0.0:
                self._waiter(sleep_for)

        return PollOutcome(
            matched=False,
            attempts=policy.max_attempts,
            elapsed_s=max(0.0, self._clock() - start),
            reason="max_attempts_exceeded",
            last_frame=last_frame,
            last_detection=last_detection,
            detections=tuple(detections),
        )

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
    ) -> StepResult:
        step_start = self._clock()
        last_frame: Frame | None = None
        last_detection: StateDetectionResult | None = None
        total_attempts = 0

        try:
            if step.expected_before_states:
                pre_policy = step.precondition_polling or PollingPolicy(
                    timeout_s=step.polling.timeout_s,
                    interval_s=step.polling.interval_s,
                    max_attempts=1,
                )
                pre = self.poll_for_state(step.expected_before_states, pre_policy)
                total_attempts += pre.attempts
                last_frame = pre.last_frame
                last_detection = pre.last_detection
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
                    )

            if step.action.kind is not ActionKind.NOOP:
                self._adapter.perform_action(step.action)

            post = self.poll_for_state(step.expected_after_states, step.polling)
            total_attempts += post.attempts
            last_frame = post.last_frame
            last_detection = post.last_detection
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
            )

    def run(self, scenario: ScenarioSpec, *, run_id: str | None = None) -> ScenarioRunResult:
        """Execute all steps in a ScenarioSpec sequentially."""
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

        for idx, step in enumerate(scenario.steps, start=1):
            result = self._run_step(
                run_id=resolved_run_id,
                scenario_name=scenario.name,
                step_index=idx,
                step=step,
            )
            step_results.append(result)
            if result.checkpoint_record is not None:
                checkpoints.append(result.checkpoint_record)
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
            success=failed_step is None,
            steps=tuple(step_results),
            checkpoints=tuple(checkpoints),
            failed_step=failed_step,
        )
