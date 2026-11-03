"""Pure intake boundary only: never prepare/build/sign/load a product image."""
from __future__ import annotations

import copy
import ctypes
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import socket
import subprocess
import sys
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "desktop/bootstrap/build_bootstrap.py"
FIXED_LOCK = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-cpython-members-20261031-01/candidate-verification-lock-selection-correction.json"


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


def wheel_payloads(builder, packages):
    return {p["filename"]: (builder.WHEELHOUSE / p["filename"]).read_bytes() for p in packages}


@pytest.mark.parametrize("distribution", ["tuf", "securesystemslib", "cryptography", "cffi",
                                        "pycparser", "urllib3", "rfc8785"])
def test_real_pinned_wheel_complete_member_mapping(builder, distribution):
    lock, _ = builder.load_build_lock()
    package = next(p for p in lock["packages"] if p["distribution"] == distribution)
    payloads = wheel_payloads(builder, [package])
    mapping, = builder.package_members([package], payloads, verify_declared=True)
    with builder.checked_zip(payloads[package["filename"]]) as archive:
        assert {p["member"] for group in mapping.values() for p in group} == set(archive.namelist())
        for row in mapping["archive_members"] + mapping["native_members"]:
            assert builder.member_bytes(archive, row) == archive.read(row["member"])
    assert all(p["archive_path"] == p["member"] and not p["member"].endswith(".pyd")
               for p in mapping["archive_members"])
    assert any(p["member"].endswith(".dist-info/METADATA") for p in mapping["archive_members"])
    assert all(p["signature_binding"] is None and p["publisher_sha256"] is None
               and p["path"] == "runtime/" + p["member"] for p in mapping["native_members"])


@pytest.mark.parametrize("alteration", ["pure_missing", "native_missing", "path", "digest", "signature"])
def test_declared_mapping_missing_tampered_or_promoted_is_rejected(builder, alteration):
    lock, _ = builder.load_build_lock()
    package = copy.deepcopy(next(p for p in lock["packages"] if p["distribution"] == "cffi"))
    if alteration == "pure_missing":
        package["archive_members"].pop()
    elif alteration == "native_missing":
        package["native_members"].clear()
    elif alteration == "path":
        package["archive_members"][0]["archive_path"] = "backend/__init__.py"
    elif alteration == "digest":
        package["archive_members"][0]["sha256"] = "0" * 64
    else:
        package["native_members"][0]["signature_binding"] = "signed-host-resource-manifest"
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_MAPPING_BINDING$"):
        builder.package_members([package], wheel_payloads(builder, [package]), verify_declared=True)


def synthetic_wheel(filename, members):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, data in members:
            info = zipfile.ZipInfo(name)
            info.filename = name  # Write raw adversarial names, including Windows backslashes.
            archive.writestr(info, data)
    data = stream.getvalue()
    return {"filename": filename, "sha256": hashlib.sha256(data).hexdigest(), "length": len(data)}, data


@pytest.mark.parametrize("name,reason", [("../escape.py", "RELATIVE_PATH"),
                                        ("/escape.py", "RELATIVE_PATH"),
                                        ("pkg\\escape.py", "RELATIVE_PATH"),
                                        ("CON.py", "RELATIVE_PATH"),
                                        ("startup.pth", "PACKAGE_MEMBER_KIND"),
                                        ("cached.pyc", "PACKAGE_MEMBER_KIND"),
                                        ("foreign.so", "PACKAGE_MEMBER_KIND"),
                                        ("wheel.data/purelib/pkg.py", "WHEEL_RELOCATION_UNRESOLVED")])
def test_unsafe_zip_paths_or_loader_effects_are_rejected(builder, name, reason):
    pin, data = synthetic_wheel("unsafe.whl", [(name, b"content")])
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.package_members([pin], {pin["filename"]: data})


@pytest.mark.parametrize("members", [[("pkg.py", b"a"), ("PKG.py", b"b")],
                                    [("pkg", b"a"), ("pkg/a.py", b"b")],
                                    [("backend/__init__.py", b"collision")]])
def test_case_prefix_or_source_collisions_are_rejected(builder, members):
    pin, data = synthetic_wheel("collision.whl", members)
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_MEMBER_COLLISION$"):
        builder.package_members([pin], {pin["filename"]: data})


def test_cross_package_collision_and_payload_omission_are_rejected(builder):
    first, a = synthetic_wheel("first.whl", [("shared.py", b"a")])
    second, b = synthetic_wheel("second.whl", [("shared.py", b"b")])
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_MEMBER_COLLISION$"):
        builder.package_members([first, second], {"first.whl": a, "second.whl": b})
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_SUPPLY_SET$"):
        builder.package_members([first, second], {"first.whl": a})


def test_whole_wheel_tamper_is_rejected_before_member_observation(builder):
    pin, data = synthetic_wheel("changed.whl", [("pkg.py", b"content")])
    with pytest.raises(builder.BuildBlocked, match="^INPUT_HASH_OR_LENGTH$"):
        builder.package_members([pin], {pin["filename"]: data + b"tampered"})


def test_empty_member_is_valid_but_native_bytes_cannot_enter_pure_archive(builder):
    pin, data = synthetic_wheel("empty.whl", [("pkg/__init__.py", b"")])
    mapping, = builder.package_members([pin], {pin["filename"]: data})
    with builder.checked_zip(data) as archive:
        assert builder.member_bytes(archive, mapping["archive_members"][0]) == b""
    binary, raw = synthetic_wheel("binary.whl", [("disguised.bin", b"MZpayload")])
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_NATIVE_MEMBER_KIND$"):
        builder.package_members([binary], {binary["filename"]: raw})


def test_observed_native_members_do_not_satisfy_runtime_signature_gate(builder):
    lock, _ = builder.load_build_lock()
    assert sum(len(p["native_members"]) for p in lock["packages"]) == 2
    assert lock["runtime_files"] is None
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_NATIVE_RUNTIME_UNRESOLVED$"):
        builder.package_runtime_bindings(lock["packages"], lock["runtime_files"])
    unsigned = [row for p in lock["packages"] for row in p["native_members"]]
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_NATIVE_RUNTIME_UNRESOLVED$"):
        builder.package_runtime_bindings(lock["packages"], unsigned)


def cpython_fixture(outer_extra=(), inner_members=(("encodings/__init__.pyc", b"bytes-not-executed"),)):
    _, stdlib = synthetic_wheel("stdlib.zip", inner_members)
    pin, data = synthetic_wheel("python-embed.zip", [("python312.dll", b"MZobservation"),
                                                    ("python312.zip", stdlib), *outer_extra])
    return {"distribution_artifact": pin, "dll_path": "runtime/python312.dll",
            "stdlib_zip_path": "runtime/python312.zip"}, data


def test_cpython_real_exact_supply_and_both_member_levels_are_observed(builder):
    lock, _ = builder.load_build_lock()
    config = lock["cpython"]
    mapping = builder.cpython_members(config, builder.CPYTHON_ARCHIVE.read_bytes(), verify_declared=True)
    assert len(mapping["runtime_members"]) == 31 and len(mapping["excluded_members"]) == 4
    assert len(mapping["stdlib_members"]) == 599 and mapping["archive_members"] == []
    assert sum(p["kind"] == "DLL" for p in mapping["runtime_members"]) == 8
    assert sum(p["kind"] == "PYD" for p in mapping["runtime_members"]) == 21
    assert all(p["signature_binding"] is None and p["publisher_sha256"] is None
               and p["module"] is None for p in mapping["runtime_members"])
    assert {p["member"] for p in mapping["excluded_members"]} == {
        "python.exe", "pythonw.exe", "python312._pth", "python.cat"}
    assert all(p["path"] is None and p["allowed_use"] == "OBSERVATION_ONLY"
               for p in mapping["excluded_members"])
    with builder.checked_zip(builder.CPYTHON_ARCHIVE.read_bytes()) as archive:
        assert {p["member"] for p in mapping["runtime_members"] + mapping["excluded_members"]} == set(archive.namelist())
        std = next(p for p in mapping["runtime_members"] if p["kind"] == "STDLIB_ZIP")
        with builder.checked_zip(builder.member_bytes(archive, std)) as inner:
            assert {p["member"] for p in mapping["stdlib_members"]} == set(inner.namelist())
            for p in mapping["stdlib_members"]:
                assert builder.member_bytes(inner, p) == inner.read(p["member"])
    assert lock["runtime_files"] is None


@pytest.mark.parametrize("field", ["runtime_members", "excluded_members", "stdlib_members"])
def test_cpython_declared_member_omission_is_rejected(builder, field):
    lock, _ = builder.load_build_lock()
    config = copy.deepcopy(lock["cpython"])
    config["distribution_artifact"][field].pop()
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_MEMBER_BINDING$"):
        builder.cpython_members(config, builder.CPYTHON_ARCHIVE.read_bytes(), verify_declared=True)


def test_cpython_archive_tamper_is_rejected_before_mapping(builder):
    config, data = cpython_fixture()
    with pytest.raises(builder.BuildBlocked, match="^INPUT_HASH_OR_LENGTH$"):
        builder.cpython_members(config, data + b"tampered")


@pytest.mark.parametrize("name,reason", [("../escape.pyc", "RELATIVE_PATH"),
                                        ("pkg\\escape.pyc", "RELATIVE_PATH"),
                                        ("module.pyd", "CPYTHON_STDLIB_KIND"),
                                        ("startup.pth", "CPYTHON_STDLIB_KIND"),
                                        ("sitecustomize.pyc", "CPYTHON_STDLIB_KIND")])
def test_cpython_nested_stdlib_paths_native_and_startup_effects_are_rejected(builder, name, reason):
    config, data = cpython_fixture(inner_members=[(name, b"observation")])
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.cpython_members(config, data)


def test_cpython_nested_case_collision_is_rejected(builder):
    config, data = cpython_fixture(inner_members=[("a.pyc", b"a"), ("A.pyc", b"b")])
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_STDLIB_COLLISION$"):
        builder.cpython_members(config, data)


@pytest.mark.parametrize("missing", ["python312.dll", "python312.zip"])
def test_cpython_missing_required_runtime_observation_is_rejected(builder, missing):
    config, data = cpython_fixture()
    with builder.checked_zip(data) as archive:
        rows = [(name, archive.read(name)) for name in archive.namelist() if name != missing]
    pin, data = synthetic_wheel("python-embed.zip", rows)
    config["distribution_artifact"] = pin
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_REQUIRED_MEMBER_MISSING$"):
        builder.cpython_members(config, data)


@pytest.mark.parametrize("member", ["python.exe", "pythonw.exe", "python312._pth", "python.cat"])
def test_cpython_executable_startup_and_catalog_observations_cannot_be_selected(builder, member):
    lock, _ = builder.load_build_lock()
    pin = lock["cpython"]["distribution_artifact"]
    selected = [p for p in pin["excluded_members"] if p["member"] == member]
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_EXCLUDED_MEMBER_SELECTION$"):
        builder.cpython_runtime_bindings(lock["cpython"], selected)


def test_cpython_observation_is_not_signature_or_import_closure_qualification(builder):
    lock, _ = builder.load_build_lock()
    config = lock["cpython"]
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_RUNTIME_SELECTION_UNRESOLVED$"):
        builder.cpython_runtime_bindings(config, lock["runtime_files"])
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_NATIVE_RUNTIME_UNRESOLVED$"):
        builder.cpython_runtime_bindings(config, config["distribution_artifact"]["runtime_members"])
    nested = config["distribution_artifact"]["stdlib_members"][-1]
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_UNOBSERVED_RUNTIME_SELECTION$"):
        builder.cpython_runtime_bindings(config, [{"artifact": config["distribution_artifact"]["filename"],
                                                  "member": nested["member"]}])


def cpython_selection_fixture(builder):
    """Structural validation-only selections: no actual signer/runtime grant."""
    lock, _ = builder.load_build_lock()
    config = lock["cpython"]
    selected = copy.deepcopy(config["distribution_artifact"]["runtime_members"])
    for row in selected:
        if row["kind"] in {"DLL", "PYD"}:
            row["signature_binding"] = "signed-host-resource-manifest"
        if row["kind"] == "PYD":
            row["module"] = row["module_basename"]
    return config, selected


@pytest.mark.parametrize("foreign", [False, True])
def test_cpython_selection_correction_exact31_structural_rows_pass(builder, foreign):
    config, selected = cpython_selection_fixture(builder)
    assert len(selected) == 31
    if foreign:
        selected.append({"artifact": "other-artifact.whl", "member": "unrelated"})
    builder.cpython_runtime_bindings(config, selected)
    assert config["distribution_artifact"]["runtime_members"][0]["signature_binding"] is None


@pytest.mark.parametrize("edit", ["extra_alias", "extra_duplicate", "replace_alias", "module",
                                 "digest", "missing", "duplicate_after_omission"])
def test_cpython_selection_correction_unconsumed_alias_duplicate_or_mismatch_rejected(builder, edit):
    config, selected = cpython_selection_fixture(builder)
    ssl = next(row for row in selected if row["member"] == "_ssl.pyd")
    if edit == "extra_alias":
        alias = dict(ssl, path="runtime/alias.pyd", module="alias")
        selected.append(alias)  # Review counterexample: keep all31 normal rows.
    elif edit == "extra_duplicate":
        selected.append(copy.deepcopy(ssl))
    elif edit == "replace_alias":
        ssl.update(path="runtime/alias.pyd", module="alias")
    elif edit == "module":
        ssl["module"] = "alias"
    elif edit == "digest":
        ssl["sha256"] = "0" * 64
    elif edit == "missing":
        selected.remove(ssl)
    else:
        selected.remove(next(row for row in selected if row["member"] == "_socket.pyd"))
        selected.append(copy.deepcopy(ssl))
    reason = "CPYTHON_IMPORT_SELECTION_UNRESOLVED" if edit == "module" else "CPYTHON_RUNTIME_SELECTION_UNRESOLVED"
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.cpython_runtime_bindings(config, selected)
