"""Phase 5 Recording Replayer validating states via bounded polling and recording failures (AC-P5-02)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time
from typing import Any
from uuid import UUID, uuid4

from ..adapters import DeviceAdapter, enforce_black_box_adapter
from ..core.errors import AdapterError, ScenarioConfigError
from ..core.models import ActionKind, Frame, InputAction, PollingPolicy, StateDetectionResult
from ..execution.checkpoint import (
    DebugContextWriter,
    assert_path_outside_spool,
    ensure_safe_directory_no_symlink,
)
from ..execution.runner import ClockFn, ScenarioRunner, WaitFn
from ..vision.detector import StateDetector
from .recorder import RecordingSessionRecord, atomic_write_json, load_recording


@dataclass(frozen=True)
class ReplayStepResult:
    """Outcome of replaying one recorded step with state validation."""

    step_index: int
    step_name: str
    action: InputAction
    success: bool
    expected_before_state: str | None
    actual_before_state: str | None
    expected_after_state: str | None
    actual_after_state: str | None
    attempts: int
    elapsed_s: float
    reason: str
    error: str | None = None
    debug_artifacts: tuple[Path, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "step_index": self.step_index,
            "step_name": self.step_name,
            "action": self.action.to_dict(),
            "success": self.success,
            "expected_before_state": self.expected_before_state,
            "actual_before_state": self.actual_before_state,
            "expected_after_state": self.expected_after_state,
            "actual_after_state": self.actual_after_state,
            "attempts": self.attempts,
            "elapsed_s": round(self.elapsed_s, 6),
            "reason": self.reason,
            "error": self.error,
            "debug_artifacts": [str(p) for p in self.debug_artifacts],
        }


@dataclass(frozen=True)
class ReplayReport:
    """Aggregated replay verification report."""

    replay_id: str
    recording_id: str
    recording_name: str
    device_id: str
    adapter_kind: str
    success: bool
    total_steps: int
    passed_steps: int
    failed_step: str | None
    steps: tuple[ReplayStepResult, ...]
    report_path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "replay_id": self.replay_id,
            "recording_id": self.recording_id,
            "recording_name": self.recording_name,
            "device_id": self.device_id,
            "adapter_kind": self.adapter_kind,
            "success": self.success,
            "total_steps": self.total_steps,
            "passed_steps": self.passed_steps,
            "failed_step": self.failed_step,
            "steps": [s.to_dict() for s in self.steps],
        }


# Public alias used by the Phase 5 package surface.
ReplayResult = ReplayReport


class RecordingReplayer:
    """Replays a persisted RecordingSessionRecord with bounded-polling state validation."""

    def __init__(
        self,
        adapter: DeviceAdapter,
        detector: StateDetector,
        *,
        polling: PollingPolicy | None = None,
        precondition_polling: PollingPolicy | None = None,
        failure_dir: str | Path | None = None,
        spool_root: str | Path | None = None,
        clock: ClockFn = time.monotonic,
        waiter: WaitFn = time.sleep,
        enforce_black_box: bool = True,
        stop_on_failure: bool = True,
    ) -> None:
        enforce_black_box_adapter(adapter, allow_non_black_box=not enforce_black_box)
        if failure_dir is not None and spool_root is not None:
            assert_path_outside_spool(failure_dir, spool_root, label="failure_dir")

        self._adapter = adapter
        self._detector = detector
        self._polling = polling or PollingPolicy()
        self._precondition_polling = precondition_polling
        self._clock = clock
        self._waiter = waiter
        self._stop_on_failure = stop_on_failure
        self._failure_dir = (
            ensure_safe_directory_no_symlink(Path(failure_dir), label="failure_dir")
            if failure_dir is not None
            else None
        )
        self._debug_writer = (
            DebugContextWriter(self._failure_dir, spool_root=spool_root)
            if self._failure_dir is not None
            else None
        )
        self._runner = ScenarioRunner(
            adapter,
            detector,
            clock=clock,
            waiter=waiter,
            enforce_black_box=enforce_black_box,
        )

    def _save_failure_artifacts(
        self,
        *,
        replay_id: str,
        recording_name: str,
        step_index: int,
        step_name: str,
        action: InputAction,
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
            run_id=replay_id,
            step_index=step_index,
            step_name=step_name,
            scenario_name=recording_name,
            device_id=self._adapter.adapter_id,
            action=action,
            reason=reason,
            attempts=attempts,
            elapsed_s=elapsed_s,
            frame=frame,
            detection=detection,
            error=error,
        )

    def replay(
        self,
        recording: RecordingSessionRecord | str | Path,
        *,
        replay_id: str | None = None,
        validate_before_state: bool = True,
        require_expected_after_state: bool = True,
    ) -> ReplayReport:
        """Execute all recorded steps, validating states and recording any failures.

        ``require_expected_after_state=True`` (default) fails a step that has no recorded
        ``after_state`` *before* any input action is sent to the device. With ``False`` the
        action is executed and the observed post-action state is recorded without failing for
        the missing label.
        """
        session = recording if isinstance(recording, RecordingSessionRecord) else load_recording(recording)
        if replay_id is None:
            resolved_replay_id = str(uuid4())
        else:
            try:
                resolved_replay_id = str(UUID(replay_id))
            except ValueError as exc:
                raise ScenarioConfigError(f"replay_id must be a valid UUID: {replay_id!r}") from exc

        results: list[ReplayStepResult] = []
        failed_step: str | None = None
        known_states = {s.name for s in self._detector.states}

        for step in session.steps:
            step_start = self._clock()
            attempts = 0
            actual_before: str | None = None
            actual_after: str | None = None
            last_frame: Frame | None = None
            last_det: StateDetectionResult | None = None

            def _record_failure(
                reason: str,
                *,
                error: str | None = None,
                expected_after: str | None = step.after_state,
            ) -> None:
                nonlocal failed_step
                elapsed = max(0.0, self._clock() - step_start)
                artifacts = self._save_failure_artifacts(
                    replay_id=resolved_replay_id,
                    recording_name=session.name,
                    step_index=step.index,
                    step_name=step.name,
                    action=step.action,
                    reason=reason,
                    attempts=attempts,
                    elapsed_s=elapsed,
                    frame=last_frame,
                    detection=last_det,
                    error=error,
                )
                results.append(
                    ReplayStepResult(
                        step_index=step.index,
                        step_name=step.name,
                        action=step.action,
                        success=False,
                        expected_before_state=step.before_state,
                        actual_before_state=actual_before,
                        expected_after_state=expected_after,
                        actual_after_state=actual_after,
                        attempts=attempts,
                        elapsed_s=elapsed,
                        reason=reason,
                        error=error,
                        debug_artifacts=artifacts,
                    )
                )
                if failed_step is None:
                    failed_step = step.name

            try:
                # Fail fast BEFORE touching the device when an after-state label is mandatory.
                if step.after_state is None and require_expected_after_state:
                    _record_failure("missing_expected_after_state", expected_after=None)
                    if self._stop_on_failure:
                        break
                    continue

                if validate_before_state and step.before_state is not None:
                    if step.before_state not in known_states:
                        raise ScenarioConfigError(
                            f"Recorded before_state '{step.before_state}' is not defined in StateDetector"
                        )
                    pre_policy = self._precondition_polling or PollingPolicy(
                        timeout_s=self._polling.timeout_s,
                        interval_s=self._polling.interval_s,
                        max_attempts=1,
                    )
                    pre = self._runner.poll_for_state((step.before_state,), pre_policy)
                    attempts += pre.attempts
                    last_frame = pre.last_frame
                    last_det = pre.last_detection
                    actual_before = last_det.state_name if last_det is not None else None
                    if not pre.matched:
                        _record_failure(f"before_state_mismatch:{pre.reason}")
                        if self._stop_on_failure:
                            break
                        continue

                if step.after_state is not None and step.after_state not in known_states:
                    raise ScenarioConfigError(
                        f"Recorded after_state '{step.after_state}' is not defined in StateDetector"
                    )

                if step.action.kind is not ActionKind.NOOP:
                    self._adapter.perform_action(step.action)

                if step.after_state is not None:
                    post = self._runner.poll_for_state((step.after_state,), self._polling)
                    attempts += post.attempts
                    last_frame = post.last_frame
                    last_det = post.last_detection
                    actual_after = last_det.state_name if last_det is not None else None
                    if not post.matched:
                        _record_failure(f"after_state_mismatch:{post.reason}")
                        if self._stop_on_failure:
                            break
                        continue
                    success_reason = "step_replayed"
                else:
                    # require_expected_after_state=False: observe and record the post-action state only.
                    last_frame = self._adapter.capture_screenshot()
                    last_det = self._detector.detect(last_frame)
                    attempts += 1
                    actual_after = last_det.state_name
                    success_reason = "step_replayed_unlabeled_after"

                results.append(
                    ReplayStepResult(
                        step_index=step.index,
                        step_name=step.name,
                        action=step.action,
                        success=True,
                        expected_before_state=step.before_state,
                        actual_before_state=actual_before,
                        expected_after_state=step.after_state,
                        actual_after_state=actual_after,
                        attempts=attempts,
                        elapsed_s=max(0.0, self._clock() - step_start),
                        reason=success_reason,
                    )
                )

            except (AdapterError, ScenarioConfigError) as exc:
                reason = "config_error" if isinstance(exc, ScenarioConfigError) else "adapter_error"
                _record_failure(reason, error=str(exc))
                if self._stop_on_failure:
                    break

        passed_steps = sum(1 for item in results if item.success)
        report = ReplayReport(
            replay_id=resolved_replay_id,
            recording_id=session.recording_id,
            recording_name=session.name,
            device_id=self._adapter.adapter_id,
            adapter_kind=self._adapter.capabilities.adapter_kind,
            success=(failed_step is None and len(results) == len(session.steps)),
            total_steps=len(session.steps),
            passed_steps=passed_steps,
            failed_step=failed_step,
            steps=tuple(results),
            report_path=None,
        )

        if self._failure_dir is not None:
            self._failure_dir.mkdir(parents=True, exist_ok=True)
            report_path = self._failure_dir / f"{resolved_replay_id}_replay_report.json"
            atomic_write_json(report_path, report.to_dict())
            report = ReplayReport(
                replay_id=report.replay_id,
                recording_id=report.recording_id,
                recording_name=report.recording_name,
                device_id=report.device_id,
                adapter_kind=report.adapter_kind,
                success=report.success,
                total_steps=report.total_steps,
                passed_steps=report.passed_steps,
                failed_step=report.failed_step,
                steps=report.steps,
                report_path=report_path,
            )

        return report
