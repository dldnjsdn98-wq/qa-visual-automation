"""Domain exceptions for Game Visual Automation (Phase 4)."""

from __future__ import annotations

from typing import Sequence


class VisualAutomationError(Exception):
    """Base exception for visual automation components."""


class BlackBoxPolicyError(VisualAutomationError):
    """Raised when an adapter or action violates the Black Box automation policy."""


class AdapterError(VisualAutomationError):
    """Raised when a device/input adapter fails to capture or execute an action."""


class AdbCommandError(AdapterError):
    """Raised when an allowed ADB command fails or times out."""

    def __init__(
        self,
        message: str,
        *,
        command: Sequence[str] = (),
        returncode: int | None = None,
        stderr: str = "",
    ) -> None:
        super().__init__(message)
        self.command = tuple(command)
        self.returncode = returncode
        self.stderr = stderr


class MatcherUnavailableError(VisualAutomationError):
    """Raised when a requested visual matcher backend (e.g. OpenCV) is not installed."""


class ScenarioConfigError(ValueError, VisualAutomationError):
    """Raised when scenario, state, anchor, or polling configuration is invalid."""


class CheckpointPublishError(VisualAutomationError):
    """Raised when saving a checkpoint to the uploader spool fails or is unsafe."""


class StateGraphError(VisualAutomationError):
    """Base exception for state graph definition and path search failures."""


class UnknownStateError(StateGraphError):
    """Raised when a start or target state is not registered in the StateGraph."""


class UnreachableStateError(StateGraphError):
    """Raised when no directed path exists from start_state to target_state."""

    def __init__(self, start_state: str, target_state: str) -> None:
        super().__init__(f"Target state '{target_state}' is unreachable from '{start_state}'")
        self.start_state = start_state
        self.target_state = target_state
