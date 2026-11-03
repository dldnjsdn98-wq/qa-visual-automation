"""Caller-serialized local lease bookkeeping for one externally supplied epoch.

This object issues no admission authority. Its count does not prove producer
exit or global quiescence. The caller must serialize all method calls and supply
genuine completion notifications; no lease expires or releases itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class ProducerLeaseError(ValueError):
    """The requested local transition is not valid for this ledger."""


def _validate_epoch(epoch: int) -> None:
    if type(epoch) is not int:
        raise TypeError("epoch must be an exact int, excluding bool")
    if not 0 <= epoch <= (1 << 63) - 1:
        raise ValueError("epoch must be in 0..2^63-1")


@dataclass(frozen=True, slots=True, eq=False)
class LeaseHandle:
    """Opaque local identity, not a token or permission to produce captures."""

    _issuer: object = field(repr=False)
    _epoch: int = field(repr=False)
    _serial: int = field(repr=False)


@dataclass(frozen=True, slots=True)
class ProducerLeaseSnapshot:
    """Detached local observations only; never a global readiness assertion."""

    admission_open: bool
    active_count: int


class ProducerLeaseState:
    """One fixed epoch with an irreversible local admission close.

    Initial openness is caller-supplied bookkeeping, not evidence that B has
    granted admission. Constructing another ledger cannot reset or recover an
    unresolved old ledger. This class provides no thread/process atomicity.
    """

    __slots__ = ("__epoch", "__open", "__issuer", "__next_serial", "__active")

    def __init__(self, epoch: int, initially_open: bool = False):
        _validate_epoch(epoch)
        if type(initially_open) is not bool:
            raise TypeError("initially_open must be an exact bool")
        self.__epoch = epoch
        self.__open = initially_open
        self.__issuer = object()
        self.__next_serial = 0
        self.__active: dict[int, LeaseHandle] = {}

    def _require_epoch(self, epoch: int) -> None:
        _validate_epoch(epoch)
        if epoch != self.__epoch:
            raise ProducerLeaseError("epoch does not match this ledger")

    def acquire(self, epoch: int) -> LeaseHandle:
        self._require_epoch(epoch)
        if not self.__open:
            raise ProducerLeaseError("local producer admission is closed")
        serial = self.__next_serial
        handle = LeaseHandle(self.__issuer, self.__epoch, serial)
        self.__active[serial] = handle
        self.__next_serial += 1
        return handle

    def close(self, epoch: int) -> None:
        self._require_epoch(epoch)
        self.__open = False

    def release(self, handle: LeaseHandle) -> None:
        if (
            type(handle) is not LeaseHandle
            or handle._issuer is not self.__issuer
            or handle._epoch != self.__epoch
            or self.__active.get(handle._serial) is not handle
        ):
            raise ProducerLeaseError("handle is not an active lease issued by this ledger")
        del self.__active[handle._serial]

    def snapshot(self) -> ProducerLeaseSnapshot:
        return ProducerLeaseSnapshot(self.__open, len(self.__active))
