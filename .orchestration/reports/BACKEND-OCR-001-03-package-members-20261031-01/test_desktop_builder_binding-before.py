"""Pure intake boundary only: never prepare/build/sign/load a product image."""
from __future__ import annotations

import copy
import ctypes
import hashlib
import importlib.util
import os
from pathlib import Path
import socket
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "desktop/bootstrap/build_bootstrap.py"
FIXED_LOCK = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-builder-binding-20261031-01/candidate-verification-lock.json"


@pytest.fixture
def builder(monkeypatch):
    active = True

    def forbidden(*args, **kwargs):
        raise AssertionError("BUILDER_TEST_REAL_EFFECT")

    def deny_socket(event, args):
        if active and event.startswith("socket."):
            forbidden()

    sys.addaudithook(deny_socket)
    for owner, names in ((subprocess, ("Popen", "run")), (os, ("system",)),
                         (ctypes, ("WinDLL", "CDLL"))):
        for name in names:
            monkeypatch.setattr(owner, name, forbidden, raising=False)
    monkeypatch.setattr(socket.socket, "__new__", staticmethod(forbidden))
    try:
        spec = importlib.util.spec_from_file_location("_qa_builder_binding_test", SOURCE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name in ("prepare", "pin_host", "output_file", "collect", "native_build_inputs", "authenticode"):
            monkeypatch.setattr(module, name, forbidden)
        yield module
    finally:
        active = False


def test_actual_fixed_derivative_loads_current_builder_pin_and_preserves_history(builder):
    historical = builder.HISTORICAL_LOCK.read_bytes()
    lock, raw = builder.load_build_lock()
    assert builder.LOCK == FIXED_LOCK and builder.LOCK != builder.HISTORICAL_LOCK
    assert raw == builder.canonical(lock) + b"\n"
    pin = next(p for p in lock["native_build"]["source_files"] if p["path"] == "desktop/bootstrap/build_bootstrap.py")
    assert builder.pinned_bytes(SOURCE, pin) == SOURCE.read_bytes()
    assert hashlib.sha256(historical).hexdigest() == "73021aaa1dbed8a68ea1c4836965bb7abcdfd3236e666e72bf77fff8e42f4e4d"
    assert builder.HISTORICAL_LOCK.read_bytes() == historical
    assert lock["preparation_binding"]["derivative_basis_sha256"] == builder.DERIVATIVE_BASIS_SHA256


@pytest.mark.parametrize("key", ["QA_BOOTSTRAP_LOCK", "VERIFICATION_LOCK"])
def test_environment_cannot_select_a_lock(builder, monkeypatch, key):
    monkeypatch.setenv(key, str(builder.HISTORICAL_LOCK))
    _, raw = builder.load_build_lock()
    assert raw == FIXED_LOCK.read_bytes()


@pytest.mark.parametrize("option", ["--lock", "--verification-lock"])
def test_cli_lock_override_is_rejected_before_any_action(builder, monkeypatch, option):
    monkeypatch.setattr(sys, "argv", [str(SOURCE), "--prepare", option, str(builder.HISTORICAL_LOCK)])
    with pytest.raises(SystemExit) as error:
        builder.main()
    assert error.value.code == 2


@pytest.mark.parametrize("field", ["closure", "source", "selector", "qualification"])
def test_candidate_tampering_cannot_promote_or_rebind_inputs(builder, monkeypatch, field):
    lock, _ = builder.load_build_lock()
    altered = copy.deepcopy(lock)
    if field == "closure":
        altered["closure_review_status"] = "PINNED_REVIEWED"
    elif field == "source":
        altered["native_build"]["source_files"][1]["sha256"] = "0" * 64
    elif field == "selector":
        altered["fresh_provision"]["seed_target"] = "unreviewed/seed.json"
    else:
        altered["namespace_durability_qualification"] = {"qualification_status": "REVIEWED_QUALIFIED"}
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        builder.canonical(altered) + b"\n" if path == builder.LOCK else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^DERIVATIVE_LOCK_BINDING$"):
        builder.load_build_lock()


@pytest.mark.parametrize("target,reason", [("basis", "DERIVATIVE_BASIS_PIN"),
                                         ("builder", "DERIVATIVE_LOCK_BINDING"),
                                         ("candidate", "DERIVATIVE_LOCK_BINDING")])
def test_changed_basis_builder_or_noncanonical_candidate_is_rejected(builder, monkeypatch, target, reason):
    selected = {"basis": builder.DERIVATIVE_BASIS, "builder": SOURCE, "candidate": builder.LOCK}[target]
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        original(path, limit) + b" " if path == selected else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.load_build_lock()


def test_missing_derivative_never_falls_back_to_historical_lock(builder, monkeypatch):
    original = builder.read_local
    observed = []

    def read(path, limit=builder.MAX_FILE):
        observed.append(path)
        if path == builder.LOCK:
            raise builder.BuildBlocked("INPUT_FILE_MISSING")
        return original(path, limit)

    monkeypatch.setattr(builder, "read_local", read)
    with pytest.raises(builder.BuildBlocked, match="^INPUT_FILE_MISSING$"):
        builder.load_build_lock()
    assert builder.HISTORICAL_LOCK not in observed


@pytest.mark.parametrize("stage,reason", [("closure", "CLOSURE_UNREVIEWED"),
                                        ("toolchain", "NATIVE_TOOLCHAIN_UNRESOLVED"),
                                        ("headers", "NATIVE_BUILD_INPUT_UNRESOLVED")])
def test_unknown_inputs_still_block_before_supply_or_output(builder, monkeypatch, stage, reason):
    lock, _ = builder.load_build_lock()
    assert lock["runtime_files"] is None and lock["namespace_durability_qualification"] is None
    if stage != "closure":
        lock["closure_review_status"] = "PINNED_REVIEWED"  # Validation-only negative fixture.
    if stage == "headers":
        lock["native_build"]["review_status"] = "PINNED_REVIEWED"
    monkeypatch.setattr(builder, "pinned_bytes", lambda *args: pytest.fail("UNEXPECTED_SUPPLY_READ"))
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.explicit_lock(lock)


def test_unconfigured_real_policy_is_not_promoted_by_binding(builder):
    lock, _ = builder.load_build_lock()
    policy, _ = builder.read_json(builder.POLICY)
    with pytest.raises(builder.BuildBlocked, match="^TRUST_POLICY_UNCONFIGURED$"):
        builder.configured_policy(policy, lock)
