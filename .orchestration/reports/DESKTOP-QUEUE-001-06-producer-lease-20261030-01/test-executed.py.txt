"""Only the stdlib lease core is loaded; no agent package/conftest imports."""

from __future__ import annotations

import ast
import builtins
import copy
from dataclasses import FrozenInstanceError, fields, replace
import importlib.util
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import pytest


SOURCE = Path(__file__).resolve().parents[2] / "agent" / "screenshot_upload" / "producer_lease_state.py"


def load_core(name):
    spec = importlib.util.spec_from_file_location(name, SOURCE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # Dataclass annotation resolution needs this exact module registration.
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


core = load_core("_producer_lease_state_unit_20261030")
ProducerLeaseState = core.ProducerLeaseState
MAX_EPOCH = (1 << 63) - 1


class IntSubclass(int):
    pass


INVALID_TYPES = [True, False, None, 0.0, 1.0, "1", object(), IntSubclass(1)]
INVALID_EPOCHS = [*INVALID_TYPES, -1, 1 << 63]


@pytest.mark.parametrize("epoch", INVALID_TYPES)
def test_constructor_requires_exact_integer_epoch(epoch):
    with pytest.raises(TypeError):
        ProducerLeaseState(epoch)


@pytest.mark.parametrize("epoch", [-1, 1 << 63])
def test_constructor_rejects_out_of_u63_range(epoch):
    with pytest.raises(ValueError):
        ProducerLeaseState(epoch)


@pytest.mark.parametrize("initially_open", [0, 1, None, "False", [], object()])
def test_constructor_requires_exact_bool_openness(initially_open):
    with pytest.raises(TypeError):
        ProducerLeaseState(7, initially_open=initially_open)


@pytest.mark.parametrize("epoch", [0, MAX_EPOCH])
def test_default_closed_and_epoch_boundaries(epoch):
    ledger = ProducerLeaseState(epoch)
    before = ledger.snapshot()
    assert not before.admission_open and before.active_count == 0
    with pytest.raises(core.ProducerLeaseError):
        ledger.acquire(epoch)
    ledger.close(epoch)
    ledger.close(epoch)
    assert ledger.snapshot() == before


@pytest.mark.parametrize("operation", ["acquire", "close"])
@pytest.mark.parametrize("epoch", [*INVALID_EPOCHS, 6, 8])
def test_invalid_or_stale_events_do_not_change_active_open_ledger(operation, epoch):
    ledger = ProducerLeaseState(7, initially_open=True)
    active = ledger.acquire(7)
    before = ledger.snapshot()
    with pytest.raises((TypeError, ValueError)):
        getattr(ledger, operation)(epoch)
    assert ledger.snapshot() == before
    # The original issued handle still works: invalid events did not discard it.
    ledger.release(active)
    assert ledger.snapshot().admission_open and ledger.snapshot().active_count == 0


def test_acquire_then_close_retains_every_handle_until_exact_release():
    ledger = ProducerLeaseState(7, initially_open=True)
    handles = [ledger.acquire(7) for _ in range(3)]
    assert len({id(handle) for handle in handles}) == 3
    assert ledger.snapshot().active_count == 3
    ledger.close(7)
    sealed = ledger.snapshot()
    assert not sealed.admission_open and sealed.active_count == 3
    for _ in range(3):
        ledger.close(7)
        with pytest.raises(core.ProducerLeaseError):
            ledger.acquire(7)
        assert ledger.snapshot() == sealed
    # Release out of acquisition order; close never consumes outstanding leases.
    for count, handle in zip([2, 1, 0], [handles[1], handles[0], handles[2]]):
        ledger.release(handle)
        assert ledger.snapshot().active_count == count
        assert not ledger.snapshot().admission_open
    with pytest.raises(core.ProducerLeaseError):
        ledger.acquire(7)


def test_close_before_acquire_is_irreversible_even_without_active_work():
    ledger = ProducerLeaseState(7, initially_open=True)
    ledger.close(7)
    for _ in range(3):
        with pytest.raises(core.ProducerLeaseError):
            ledger.acquire(7)
        ledger.close(7)
        assert ledger.snapshot() == core.ProducerLeaseSnapshot(False, 0)


@pytest.mark.parametrize("copy_handle", [copy.copy, copy.deepcopy, replace])
def test_copied_handle_is_not_the_exact_issued_object(copy_handle):
    ledger = ProducerLeaseState(7, initially_open=True)
    active = ledger.acquire(7)
    copied = copy_handle(active)
    assert copied is not active
    before = ledger.snapshot()
    with pytest.raises(core.ProducerLeaseError):
        ledger.release(copied)
    assert ledger.snapshot() == before
    ledger.release(active)
    assert ledger.snapshot().active_count == 0


@pytest.mark.parametrize("other_epoch", [6, 7, 8])
def test_foreign_issuer_or_epoch_handle_cannot_release_local_work(other_epoch):
    ledger = ProducerLeaseState(7, initially_open=True)
    other = ProducerLeaseState(other_epoch, initially_open=True)
    active, foreign = ledger.acquire(7), other.acquire(other_epoch)
    before, other_before = ledger.snapshot(), other.snapshot()
    with pytest.raises(core.ProducerLeaseError):
        ledger.release(foreign)
    assert ledger.snapshot() == before and other.snapshot() == other_before
    ledger.release(active)
    other.release(foreign)


@pytest.mark.parametrize("wrong", [None, True, 0, "handle", object()])
def test_non_handle_release_is_rejected_without_change(wrong):
    ledger = ProducerLeaseState(7, initially_open=True)
    active = ledger.acquire(7)
    before = ledger.snapshot()
    with pytest.raises(core.ProducerLeaseError):
        ledger.release(wrong)
    assert ledger.snapshot() == before
    ledger.release(active)


def test_matching_fields_and_stale_epoch_do_not_forge_object_identity():
    ledger = ProducerLeaseState(7, initially_open=True)
    active = ledger.acquire(7)
    for forged in (core.LeaseHandle(active._issuer, 7, active._serial),
                   replace(active, _epoch=6)):
        before = ledger.snapshot()
        with pytest.raises(core.ProducerLeaseError):
            ledger.release(forged)
        assert ledger.snapshot() == before
    ledger.release(active)


def test_release_once_does_not_consume_a_later_lease():
    ledger = ProducerLeaseState(7, initially_open=True)
    old = ledger.acquire(7)
    ledger.release(old)
    current = ledger.acquire(7)
    before = ledger.snapshot()
    with pytest.raises(core.ProducerLeaseError):
        ledger.release(old)
    assert ledger.snapshot() == before
    ledger.close(7)
    ledger.release(current)
    with pytest.raises(core.ProducerLeaseError):
        ledger.release(current)
    assert ledger.snapshot() == core.ProducerLeaseSnapshot(False, 0)


def test_fresh_ledger_cannot_adopt_or_clear_an_old_ledgers_handles():
    old = ProducerLeaseState(7, initially_open=True)
    active = old.acquire(7)
    old.close(7)
    fresh = ProducerLeaseState(7)
    before = old.snapshot(), fresh.snapshot()
    with pytest.raises(core.ProducerLeaseError):
        fresh.release(active)
    assert (old.snapshot(), fresh.snapshot()) == before
    assert old.snapshot().active_count == 1
    old.release(active)


def test_snapshot_is_detached_immutable_and_contains_only_local_observations():
    ledger = ProducerLeaseState(7, initially_open=True)
    first = ledger.snapshot()
    active = ledger.acquire(7)
    second = ledger.snapshot()
    ledger.close(7)
    assert first is not second
    assert first == core.ProducerLeaseSnapshot(True, 0)
    assert second == core.ProducerLeaseSnapshot(True, 1)
    assert [field.name for field in fields(second)] == ["admission_open", "active_count"]
    for field, value in (("admission_open", True), ("active_count", 0)):
        with pytest.raises(FrozenInstanceError):
            setattr(second, field, value)
    assert ledger.snapshot() == core.ProducerLeaseSnapshot(False, 1)
    ledger.release(active)
    assert second == core.ProducerLeaseSnapshot(True, 1)


def test_handle_fields_are_immutable_and_no_reopen_reset_or_expiry_api_exists():
    ledger = ProducerLeaseState(7, initially_open=True)
    active = ledger.acquire(7)
    with pytest.raises(FrozenInstanceError):
        active._epoch = 8
    for name in ("reopen", "reset", "set_epoch", "update_epoch", "expire", "auto_release"):
        assert not hasattr(ledger, name)
    ledger.close(7)
    for _ in range(10):
        assert ledger.snapshot() == core.ProducerLeaseSnapshot(False, 1)
    ledger.release(active)


def test_stdlib_only_source_and_effect_traps(monkeypatch):
    # Reading the exact source file is the explicit unit-loader allowance.
    source = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
    assert all(isinstance(node, ast.ImportFrom) and node.module in {"__future__", "dataclasses"}
               for node in imports)

    def forbidden(*args, **kwargs):
        raise AssertionError("lease bookkeeping attempted an external effect")

    # Traps apply only during core method calls, not pytest or source loading.
    with monkeypatch.context() as traps:
        traps.setattr(builtins, "open", forbidden)
        traps.setattr(os, "open", forbidden)
        traps.setattr(os, "mkdir", forbidden)
        traps.setattr(os, "stat", forbidden)
        traps.setattr(socket, "socket", forbidden)
        traps.setattr(socket, "create_connection", forbidden)
        traps.setattr(subprocess, "Popen", forbidden)
        traps.setattr(time, "time", forbidden)
        traps.setattr(time, "monotonic", forbidden)
        traps.setattr(time, "sleep", forbidden)
        ledger = ProducerLeaseState(7, initially_open=True)
        handle = ledger.acquire(7)
        ledger.close(7)
        ledger.release(handle)
        snapshot = ledger.snapshot()
    assert snapshot == core.ProducerLeaseSnapshot(False, 0)
