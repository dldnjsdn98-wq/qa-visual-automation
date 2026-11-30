"""Device/game adapter contracts and Black Box policy enforcement.

Boundary design (Phase 4 / AUTO-001):
- Shared screenshot processing, anchor detection, bounded polling, and checkpoint
  delivery depend only on the ``DeviceAdapter`` interface.
- ``ExternalGameAdapterBase`` provides a clean extension boundary for future
  optional source-available game adapters without duplicating shared processing,
  while ``enforce_black_box_adapter`` blocks non-black-box adapters by default.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from ..core.errors import BlackBoxPolicyError
from ..core.models import AdapterCapabilities, DeviceInfo, Frame, InputAction


@runtime_checkable
class DeviceAdapter(Protocol):
    """Minimal adapter contract consumed by StateDetector / ScenarioRunner."""

    @property
    def adapter_id(self) -> str:
        """Identifier recorded in checkpoint metadata (e.g. device serial)."""

    @property
    def capabilities(self) -> AdapterCapabilities:
        """Declared capabilities and Black Box compliance status."""

    def list_devices(self) -> list[DeviceInfo]:
        """Return currently reachable target devices."""

    def capture_screenshot(self) -> Frame:
        """Capture one unmodified screenshot frame."""

    def perform_action(self, action: InputAction) -> None:
        """Execute one allowed input action."""


class ExternalGameAdapterBase(ABC):
    """Extension base class for optional future source-available game adapters.

    Implementing this interface allows plugging a game-specific connection
    adapter into the shared visual state detection, bounded polling, and
    checkpoint upload pipeline without duplicating core logic.

    By default ``ScenarioRunner`` enforces ``capabilities.black_box_only == True``;
    any adapter requiring non-black-box integration must declare
    ``black_box_only=False`` and be explicitly authorized at the runner boundary.
    """

    @property
    @abstractmethod
    def adapter_id(self) -> str:
        raise NotImplementedError

    @property
    @abstractmethod
    def capabilities(self) -> AdapterCapabilities:
        raise NotImplementedError

    @abstractmethod
    def list_devices(self) -> list[DeviceInfo]:
        raise NotImplementedError

    @abstractmethod
    def capture_screenshot(self) -> Frame:
        raise NotImplementedError

    @abstractmethod
    def perform_action(self, action: InputAction) -> None:
        raise NotImplementedError


def enforce_black_box_adapter(
    adapter: DeviceAdapter,
    *,
    allow_non_black_box: bool = False,
) -> None:
    """Validate that an adapter adheres to Black Box policy unless explicitly opted out."""
    caps = adapter.capabilities
    if not isinstance(caps, AdapterCapabilities):
        raise BlackBoxPolicyError("Adapter must expose AdapterCapabilities")
    if not caps.black_box_only and not allow_non_black_box:
        raise BlackBoxPolicyError(
            f"Adapter '{caps.adapter_kind}' is not marked black_box_only and requires explicit authorization"
        )
