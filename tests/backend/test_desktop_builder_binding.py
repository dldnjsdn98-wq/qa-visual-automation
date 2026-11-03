"""Pure intake boundary only: never prepare/build/sign/load a product image."""
from __future__ import annotations

import copy
import ctypes
import hashlib
import importlib.util
import io
import os
import re
import stat
from pathlib import Path
import socket
import subprocess
import struct
import sys
from types import SimpleNamespace
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "desktop/bootstrap/build_bootstrap.py"
FIXED_LOCK = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-compile-only-20261101-01/resource-wide-fix-1/candidate-verification-lock.json"
OBSERVED_ONLY_LOCK = ROOT / ".orchestration/reports/BACKEND-OCR-001-03-native-imports-20261031-01/candidate-verification-lock.json"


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
        module._binding_real_prepare = module.prepare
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
    assert len(lock["runtime_files"]) == 33 and lock["namespace_durability_qualification"] is None
    if stage != "closure":
        lock["closure_review_status"] = "PINNED_REVIEWED"  # Validation-only negative fixture.
    if stage == "headers":
        lock["native_build"]["review_status"] = "PINNED_REVIEWED"
        lock["native_build"]["headers_artifact"] = None  # Negative schema fixture, never a build grant.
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
    historical, _ = builder.read_json(OBSERVED_ONLY_LOCK)
    assert historical["runtime_files"] is None
    with pytest.raises(builder.BuildBlocked, match="^PACKAGE_NATIVE_RUNTIME_UNRESOLVED$"):
        builder.package_runtime_bindings(lock["packages"], historical["runtime_files"])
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
    assert len(lock["runtime_files"]) == 33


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
    historical, _ = builder.read_json(OBSERVED_ONLY_LOCK)
    with pytest.raises(builder.BuildBlocked, match="^CPYTHON_RUNTIME_SELECTION_UNRESOLVED$"):
        builder.cpython_runtime_bindings(config, historical["runtime_files"])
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
        selected.append({"artifact": "other-artifact.whl", "member": "unrelated.pyd",
                         "path": "runtime/unrelated.pyd"})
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


def pe_imports_fixture(*, normal=True, delayed=False):
    """Synthetic byte layout for static parsing only, never a loadable fixture."""
    data = bytearray(0x1200)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 0x80)
    data[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", data, 0x84, 0x8664, 1, 0, 0, 0, 240, 0x2022)
    struct.pack_into("<H", data, 0x98, 0x20B)
    struct.pack_into("<Q", data, 0x98 + 24, 0x180000000)
    struct.pack_into("<IIII", data, 0x98 + 32, 0x1000, 0x200, 0, 0)
    struct.pack_into("<II", data, 0x98 + 56, 0x2000, 0x200)
    struct.pack_into("<I", data, 0x98 + 108, 16)
    data[0x188:0x190] = b".rdata\0\0"
    struct.pack_into("<IIII", data, 0x190, 0x1000, 0x1000, 0x1000, 0x200)
    struct.pack_into("<I", data, 0x188 + 36, 0x40000040)

    def put(rva, raw):
        offset = 0x200 + rva - 0x1000
        data[offset:offset + len(raw)] = raw

    if normal:
        struct.pack_into("<II", data, 0x98 + 120, 0x1000, 40)
        put(0x1000, struct.pack("<IIIII", 0x1200, 0, 0, 0x1280, 0x1240))
        put(0x1200, struct.pack("<QQQ", 0x12C0, (1 << 63) | 7, 0))
        put(0x1240, struct.pack("<QQQ", 0x12C0, (1 << 63) | 7, 0))
        put(0x1280, b"KERNEL32.dll\0")
        put(0x12C0, b"\0\0CreateFileW\0")
    if delayed:
        struct.pack_into("<II", data, 0x98 + 216, 0x1100, 64)
        put(0x1100, struct.pack("<IIIIIIII", 1, 0x1380, 0x13C0, 0x1300, 0x1340, 0, 0, 0))
        put(0x1300, struct.pack("<QQ", 0x180001500, 0))
        put(0x1340, struct.pack("<QQ", 0x1400, 0))
        put(0x1380, b"DELAY.dll\0")
        put(0x1400, b"\1\0DelayedCall\0")
    return data


def test_pe_imports_named_ordinal_and_rva_delay_are_observed_without_resolution(builder):
    value = builder.pe_imports(bytes(pe_imports_fixture(delayed=True)))
    assert value["normal_imports"] == [{"dll": "KERNEL32.dll", "symbols": [
        {"name": "CreateFileW", "hint": 0}, {"ordinal": 7}],
        "api_set_name": False, "resolution": "UNKNOWN"}]
    assert value["delay_imports"][0]["symbols"] == [{"name": "DelayedCall", "hint": 1}]
    assert value["dynamic_load_library"] == value["api_set_mapping"] == value["os_target"] == "UNKNOWN"


def test_pe_imports_absent_static_directories_do_not_qualify_closure(builder):
    value = builder.pe_imports(bytes(pe_imports_fixture(normal=False)))
    assert value["normal_imports"] == value["delay_imports"] == []
    assert value["closure_qualification"] == "UNKNOWN"


@pytest.mark.parametrize("kind", ["reserved_zero", "bound", "bad_end", "unbound_partial"])
def test_pe_imports_delay_bound_table_reserved_zero_and_termination(builder, kind):
    data = pe_imports_fixture(delayed=True)
    struct.pack_into("<I", data, 0x300 + 20, 0x1500)
    if kind != "reserved_zero":
        struct.pack_into("<Q", data, 0x700, 0x180001700)
    if kind in {"bound", "bad_end"}:
        struct.pack_into("<I", data, 0x300 + 28, 1)
    if kind == "bad_end":
        struct.pack_into("<Q", data, 0x708, 1)
    if kind in {"bad_end", "unbound_partial"}:
        reason = "PE_IAT_TERMINATOR" if kind == "bad_end" else "PE_DELAY_BOUND_TABLE"
        with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
            builder.pe_imports(bytes(data))
    else:
        value = builder.pe_imports(bytes(data))
        assert value["delay_imports"][0]["symbols"] == [{"name": "DelayedCall", "hint": 1}]
        assert value["closure_qualification"] == "UNKNOWN"


def test_pe_imports_delay_handle_virtual_zero_fill_is_never_dereferenced(builder):
    data = pe_imports_fixture(delayed=True)
    struct.pack_into("<I", data, 0x188 + 16, 0x800)
    struct.pack_into("<I", data, 0x300 + 8, 0x1FF8)
    value = builder.pe_imports(bytes(data[:0xA00]))
    assert value["delay_imports"][0]["dll"] == "DELAY.dll"


@pytest.mark.parametrize("cut", [0, 63, 0x96, 0x198, 0x11FF])
def test_pe_imports_truncated_bytes_are_bounded_failures(builder, cut):
    with pytest.raises(builder.BuildBlocked, match="^PE_"):
        builder.pe_imports(bytes(pe_imports_fixture()[:cut]))


@pytest.mark.parametrize("edit,reason", [
    ("dos", "PE_DOS_SIGNATURE"), ("signature", "PE_SIGNATURE"),
    ("machine", "PE_FORMAT_UNSUPPORTED"), ("magic", "PE_FORMAT_UNSUPPORTED"),
    ("header_pointer", "PE_HEADER_BOUND"), ("sections", "PE_HEADER_BOUND"),
    ("directory_count", "PE_DIRECTORY_BOUND"), ("raw_range", "PE_SECTION_RANGE"),
    ("virtual_range", "PE_SECTION_RANGE"), ("virtual_overlap", "PE_SECTION_OVERLAP"),
    ("raw_overlap", "PE_SECTION_OVERLAP"), ("directory_partial", "PE_DIRECTORY_BOUND"),
    ("no_descriptor_end", "PE_DESCRIPTOR_TERMINATOR"), ("duplicate_dll", "PE_DUPLICATE_DLL"),
    ("duplicate_symbol", "PE_DUPLICATE_IMPORT"), ("ordinal_bits", "PE_ORDINAL_BITS"),
    ("string_end", "PE_STRING_TERMINATOR"), ("iat_end", "PE_IAT_TERMINATOR"),
    ("delay_format", "PE_DELAY_FORMAT_UNSUPPORTED"), ("delay_end", "PE_DESCRIPTOR_TERMINATOR"),
    ("delay_lookup", "PE_DELAY_DESCRIPTOR"), ("unbacked_name", "PE_RVA_UNBACKED"),
    ("thunk_end", "PE_RVA_RANGE")])
def test_pe_imports_malformed_sections_tables_and_termination_are_rejected(builder, edit, reason):
    data = pe_imports_fixture(delayed=edit.startswith("delay_"))
    put = lambda offset, value: struct.pack_into("<I", data, offset, value)
    if edit == "dos":
        data[:2] = b"NO"
    elif edit == "signature":
        data[0x80:0x84] = b"NOPE"
    elif edit == "machine":
        struct.pack_into("<H", data, 0x84, 0x14C)
    elif edit == "magic":
        struct.pack_into("<H", data, 0x98, 0x10B)
    elif edit == "header_pointer":
        put(60, 0xFFFFFFFF)
    elif edit == "sections":
        struct.pack_into("<H", data, 0x86, 0)
    elif edit == "directory_count":
        put(0x98 + 108, 17)
    elif edit == "raw_range":
        put(0x188 + 16, 0x2000)
    elif edit == "virtual_range":
        put(0x188 + 8, 0x2000)
    elif edit in {"virtual_overlap", "raw_overlap"}:
        struct.pack_into("<H", data, 0x86, 2)
        data[0x1B0:0x1D8] = data[0x188:0x1B0]
        if edit == "raw_overlap":
            put(0x98 + 56, 0x3000)
            put(0x1B0 + 12, 0x2000)
    elif edit == "directory_partial":
        put(0x98 + 120, 0)
    elif edit == "no_descriptor_end":
        put(0x98 + 124, 20)
    elif edit == "duplicate_dll":
        put(0x98 + 124, 60)
        data[0x214:0x228] = data[0x200:0x214]
    elif edit == "duplicate_symbol":
        struct.pack_into("<Q", data, 0x408, 0x12C0)
    elif edit == "ordinal_bits":
        struct.pack_into("<Q", data, 0x400, (1 << 63) | (1 << 20) | 7)
    elif edit == "string_end":
        data[0x480:] = b"A" * (len(data) - 0x480)
    elif edit == "iat_end":
        struct.pack_into("<Q", data, 0x450, 1)
    elif edit == "delay_format":
        put(0x300, 0)
    elif edit == "delay_end":
        put(0x98 + 220, 32)
    elif edit == "delay_lookup":
        put(0x310, 0)
    elif edit == "unbacked_name":
        put(0x188 + 16, 0x200)
    else:
        put(0x200, 0x1800)
        for i in range(256):
            struct.pack_into("<Q", data, 0xA00 + i * 8, (1 << 63) | (i + 1))
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.pe_imports(bytes(data))


@pytest.mark.parametrize("member", ["python312.dll", "_ssl.pyd", "_wmi.pyd",
                                    "cryptography/hazmat/bindings/_rust.pyd"])
def test_pe_imports_real_fixed_native_bytes_are_observed_and_bound(builder, member):
    lock, _ = builder.load_build_lock()
    rows = lock["native_import_observations"]
    assert len(rows) == 31
    row = next(p for p in rows if p["member"] == member)
    if row["artifact"] == lock["cpython"]["distribution_artifact"]["filename"]:
        payload = builder.CPYTHON_ARCHIVE.read_bytes()
    else:
        payload = (builder.WHEELHOUSE / row["artifact"]).read_bytes()
    with builder.checked_zip(payload) as archive:
        data = builder.member_bytes(archive, row)
    assert row["imports"] == builder.pe_imports(data)
    assert row["static_imports_sha256"] == hashlib.sha256(builder.canonical(row["imports"])).hexdigest()
    assert row["imports"]["normal_imports"] and row["imports"]["closure_qualification"] == "UNKNOWN"
    if member == "_wmi.pyd":
        assert row["imports"]["delay_imports"]


@pytest.mark.parametrize("data_row", [False, True])
def test_pe_imports_exact_native_input_metadata_binding_is_structural_only(builder, data_row):
    lock, _ = builder.load_build_lock()
    rows = lock["native_import_observations"]
    selected = [copy.deepcopy(p) for p in lock["runtime_files"] if "static_imports_sha256" in p]
    if data_row:
        selected.append(next(p for p in lock["runtime_files"] if p["member"] == "python312.zip"))
    builder.native_import_bindings(rows, selected)
    assert len(lock["runtime_files"]) == 33


@pytest.mark.parametrize("edit", ["metadata", "bytes", "missing", "extra_alias", "duplicate", "replace_alias"])
def test_pe_imports_selected_input_mismatch_missing_or_alias_is_rejected(builder, edit):
    lock, _ = builder.load_build_lock()
    rows = lock["native_import_observations"]
    selected = [copy.deepcopy(p) for p in lock["runtime_files"] if "static_imports_sha256" in p]
    if edit == "metadata":
        selected[0]["static_imports_sha256"] = "0" * 64
    elif edit == "bytes":
        selected[0]["sha256"] = "0" * 64
    elif edit == "missing":
        selected.pop()
    elif edit == "extra_alias":
        selected.append(dict(selected[0], path="runtime/alias.pyd"))
    elif edit == "duplicate":
        selected.append(copy.deepcopy(selected[0]))
    else:
        selected[0]["path"] = "runtime/alias.pyd"
    reason = "RUNTIME_SELECTION_COLLISION" if edit in {"duplicate", "extra_alias"} else "NATIVE_IMPORT_SELECTION_UNRESOLVED"
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.native_import_bindings(rows, selected)


def test_pe_imports_unselected_runtime_is_not_dependency_closure_approval(builder):
    lock, _ = builder.load_build_lock()
    historical, _ = builder.read_json(OBSERVED_ONLY_LOCK)
    with pytest.raises(builder.BuildBlocked, match="^NATIVE_IMPORT_SELECTION_UNRESOLVED$"):
        builder.native_import_bindings(lock["native_import_observations"], historical["runtime_files"])


def test_runtime_selection_slice_fixed33_connect_all_bindings_preserving_observations(builder):
    basis_bytes = builder.DERIVATIVE_BASIS.read_bytes()
    basis, _ = builder.read_json(builder.DERIVATIVE_BASIS)
    lock, raw = builder.load_build_lock()
    selected = lock["runtime_files"]
    assert len(selected) == 33 and sum("static_imports_sha256" in p for p in selected) == 31
    cp = lock["cpython"]["distribution_artifact"]
    assert sum(p["artifact"] == cp["filename"] for p in selected) == 31
    assert selected == sorted(selected, key=lambda row: (row["artifact"], row["member"]))
    assert raw == builder.canonical(lock) + b"\n" and builder.LOCK == FIXED_LOCK
    builder.cpython_runtime_bindings(lock["cpython"], selected)
    builder.package_runtime_bindings(lock["packages"], selected)
    builder.native_import_bindings(lock["native_import_observations"], selected)
    by_member = {(p["artifact"], p["member"]): p for p in selected}
    for observed in lock["native_import_observations"]:
        row = by_member[(observed["artifact"], observed["member"])]
        assert all(row[k] == observed[k] for k in ("path", "length", "sha256", "static_imports_sha256"))
        assert row["signature_binding"] == "signed-host-resource-manifest"
        assert row["publisher_sha256"] is None
        assert observed["imports"]["closure_qualification"] == "UNKNOWN"
    for row in selected:
        if "static_imports_sha256" not in row:
            assert row["member"] in {"LICENSE.txt", "python312.zip"}
            assert row["module"] is row["signature_binding"] is row["publisher_sha256"] is None
    assert {p["module"] for p in selected if p["artifact"] != cp["filename"]} == {
        "cryptography.hazmat.bindings._rust", "_cffi_backend"}
    for key in ("cpython", "packages", "native_import_observations", "closure_review_status",
                "namespace_durability_qualification", "host_publisher_sha256"):
        # Only the explanatory unresolved message changes inside cpython.
        if key == "cpython":
            assert lock[key]["distribution_artifact"] == basis[key]["distribution_artifact"]
        else:
            assert lock[key] == basis[key]
    assert basis["runtime_files"] == selected and builder.DERIVATIVE_BASIS.read_bytes() == basis_bytes
    assert hashlib.sha256(basis_bytes).hexdigest() == builder.DERIVATIVE_BASIS_SHA256
    assert hashlib.sha256(builder.HISTORICAL_LOCK.read_bytes()).hexdigest() == (
        "73021aaa1dbed8a68ea1c4836965bb7abcdfd3236e666e72bf77fff8e42f4e4d")
    source_pin = next(p for p in lock["native_build"]["source_files"] if p["path"] == "desktop/bootstrap/build_bootstrap.py")
    assert builder.pinned_bytes(SOURCE, source_pin) == SOURCE.read_bytes()


@pytest.mark.parametrize("edit,reason", [
    ("missing_native", "CPYTHON_RUNTIME_SELECTION_UNRESOLVED"),
    ("missing_data", "CPYTHON_RUNTIME_SELECTION_UNRESOLVED"),
    ("missing_wheel", "PACKAGE_NATIVE_RUNTIME_UNRESOLVED"),
    ("duplicate", "CPYTHON_RUNTIME_SELECTION_UNRESOLVED"),
    ("extra_alias", "NATIVE_IMPORT_SELECTION_UNRESOLVED"),
    ("extra_data", "CPYTHON_UNOBSERVED_RUNTIME_SELECTION"),
    ("cp_module", "CPYTHON_IMPORT_SELECTION_UNRESOLVED"),
    ("wheel_module", "PACKAGE_NATIVE_RUNTIME_UNRESOLVED"),
    ("bytes", "CPYTHON_RUNTIME_SELECTION_UNRESOLVED"),
    ("member", "CPYTHON_UNOBSERVED_RUNTIME_SELECTION"),
    ("import_digest", "NATIVE_IMPORT_SELECTION_UNRESOLVED"),
    ("publisher", "RUNTIME_SELECTION_SIGNATURE"),
    ("signature", "RUNTIME_SELECTION_SIGNATURE"),
    ("data_signature", "RUNTIME_SELECTION_SIGNATURE"),
    ("data_module", "RUNTIME_SELECTION_MODULE"),
    ("extra_field", "RUNTIME_SELECTION_SCHEMA")])
def test_runtime_selection_slice_tamper_omission_duplicate_or_extra_rejected(builder, edit, reason):
    lock, _ = builder.load_build_lock()
    selected = copy.deepcopy(lock["runtime_files"])
    cp = next(p for p in selected if p["member"] == "_ssl.pyd")
    wheel = next(p for p in selected if p["module"] == "_cffi_backend")
    data = next(p for p in selected if p["member"] == "LICENSE.txt")
    if edit.startswith("missing_"):
        selected.remove({"missing_native": cp, "missing_data": data, "missing_wheel": wheel}[edit])
    elif edit == "duplicate":
        selected.append(copy.deepcopy(cp))
    elif edit == "extra_alias":
        selected.append(dict(wheel, path="runtime/alias.pyd", module="alias"))
    elif edit == "extra_data":
        selected.append(dict(data, artifact="unregistered.zip", path="runtime/extra.txt"))
    elif edit == "cp_module":
        cp["module"] = "alias"
    elif edit == "wheel_module":
        wheel["module"] = "alias"
    elif edit == "bytes":
        cp["sha256"] = "0" * 64
    elif edit == "member":
        cp["member"] = "unobserved.pyd"
    elif edit == "import_digest":
        cp["static_imports_sha256"] = "0" * 64
    elif edit == "publisher":
        cp["publisher_sha256"] = "0" * 64
    elif edit == "signature":
        cp["signature_binding"] = "authenticode"
    elif edit == "data_signature":
        data["signature_binding"] = "signed-host-resource-manifest"
    elif edit == "data_module":
        data["module"] = "alias"
    else:
        cp["qualification"] = "APPROVED"
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.cpython_runtime_bindings(lock["cpython"], selected)
        builder.package_runtime_bindings(lock["packages"], selected)
        builder.native_import_bindings(lock["native_import_observations"], selected)


@pytest.mark.parametrize("collision", ["path_case", "module_case", "dll_basename_case", "path_prefix"])
def test_runtime_selection_slice_case_and_prefix_collisions_rejected_before_matching(builder, collision):
    lock, _ = builder.load_build_lock()
    selected = copy.deepcopy(lock["runtime_files"])
    native = [p for p in selected if p["path"].endswith(".pyd")]
    if collision == "path_case":
        native[1]["path"] = "runtime/" + native[0]["path"][8:].upper()
    elif collision == "module_case":
        native[1]["module"] = native[0]["module"].upper()
    elif collision == "dll_basename_case":
        dll = [p for p in selected if p["path"].endswith(".dll")]
        dll[0]["path"], dll[1]["path"] = "runtime/a/Same.dll", "runtime/b/SAME.DLL"
    else:
        native[1]["path"] = native[0]["path"] + "/child.pyd"
    with pytest.raises(builder.BuildBlocked, match="^RUNTIME_SELECTION_COLLISION$"):
        builder.native_import_bindings(lock["native_import_observations"], selected)


def test_runtime_selection_slice_candidate_selection_tampering_cannot_rebind(builder, monkeypatch):
    lock, _ = builder.load_build_lock()
    lock["runtime_files"][0]["publisher_sha256"] = "0" * 64
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        builder.canonical(lock) + b"\n" if path == builder.LOCK else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^DERIVATIVE_LOCK_BINDING$"):
        builder.load_build_lock()


def test_native_supply_binding_slice_exact214_and1_feed_existing_fields_without_reobservation(builder, monkeypatch):
    original = builder.read_local

    def guarded_read(path, limit=builder.MAX_FILE):
        assert path.suffix != ".nupkg" and builder.INPUTS not in path.parents, "UNEXPECTED_SUPPLY_OR_STAGING_READ"
        return original(path, limit)

    monkeypatch.setattr(builder, "read_local", guarded_read)
    basis, basis_raw = builder.read_json(builder.DERIVATIVE_BASIS)
    receipt, receipt_raw = builder.read_json(builder.NATIVE_SUPPLY_RECEIPT)
    lock, raw = builder.load_build_lock()
    build = lock["native_build"]
    assert builder.LOCK == FIXED_LOCK and raw == builder.canonical(lock) + b"\n"
    assert hashlib.sha256(receipt_raw).hexdigest() == builder.NATIVE_SUPPLY_RECEIPT_SHA256
    for key, count in (("headers_artifact", 214), ("import_library_artifact", 1)):
        artifact = build[key]
        assert artifact == receipt[key] and len(artifact["files"]) == count
        assert {k: artifact[k] for k in ("filename", "length", "sha256")} == receipt["package"]
        assert artifact["files"] == sorted(artifact["files"], key=lambda p: p["member"])
    header_paths = {p["path"] for p in build["headers_artifact"]["files"]}
    assert {"build/include/Python.h", "build/include/pyconfig.h", "build/include/patchlevel.h"} <= header_paths
    assert any(p.startswith("build/include/cpython/") for p in header_paths)
    assert any(p.startswith("build/include/internal/") for p in header_paths)
    assert build["import_library_artifact"]["files"][0]["path"] == "build/lib/python312.lib"
    assert build["compiler_version"] is build["windows_sdk_version"] is None
    assert build["review_status"] == basis["native_build"]["review_status"] == "UNRESOLVED_NOT_QUALIFIED"
    assert build["crt"] == "MT" and build["delay_load"] == ["python312.dll"]
    for key in ("runtime_files", "packages", "native_import_observations", "closure_review_status",
                "namespace_durability_qualification", "host_publisher_sha256"):
        assert lock[key] == basis[key]
    assert basis["native_build"]["headers_artifact"] is basis["native_build"]["import_library_artifact"] is None
    assert original(builder.DERIVATIVE_BASIS) == basis_raw
    assert hashlib.sha256(basis_raw).hexdigest() == builder.DERIVATIVE_BASIS_SHA256
    assert original(builder.NATIVE_SUPPLY_RECEIPT) == receipt_raw
    assert hashlib.sha256(builder.HISTORICAL_LOCK.read_bytes()).hexdigest() == (
        "73021aaa1dbed8a68ea1c4836965bb7abcdfd3236e666e72bf77fff8e42f4e4d")
    pin = next(p for p in build["source_files"] if p["path"] == "desktop/bootstrap/build_bootstrap.py")
    assert builder.pinned_bytes(SOURCE, pin) == SOURCE.read_bytes()


@pytest.mark.parametrize("edit", ["missing_header", "duplicate_header", "duplicate_after_omit",
                                 "extra_header", "path_alias", "member_alias", "header_length",
                                 "header_digest", "header_order", "package_name", "package_digest",
                                 "package_length", "missing_lib", "duplicate_lib", "lib_alias",
                                 "lib_digest", "role_swap"])
def test_native_supply_binding_slice_candidate_omission_alias_or_tampering_rejected(builder, monkeypatch, edit):
    lock, _ = builder.load_build_lock()
    build = lock["native_build"]
    header, lib = build["headers_artifact"], build["import_library_artifact"]
    if edit == "missing_header":
        header["files"].pop()
    elif edit == "duplicate_header":
        header["files"].append(copy.deepcopy(header["files"][0]))
    elif edit == "duplicate_after_omit":
        header["files"].pop()
        header["files"].append(copy.deepcopy(header["files"][0]))
    elif edit == "extra_header":
        header["files"].append(dict(header["files"][0], member="tools/include/extra.h", path="build/include/extra.h"))
    elif edit == "path_alias":
        header["files"][0]["path"] = "build/include/alias.h"
    elif edit == "member_alias":
        header["files"][0]["member"] = "tools/include/alias.h"
    elif edit == "header_length":
        header["files"][0]["length"] += 1
    elif edit == "header_digest":
        header["files"][0]["sha256"] = "0" * 64
    elif edit == "header_order":
        header["files"].reverse()
    elif edit == "package_name":
        header["filename"] = "unregistered.nupkg"
    elif edit == "package_digest":
        lib["sha256"] = "0" * 64
    elif edit == "package_length":
        lib["length"] += 1
    elif edit == "missing_lib":
        lib["files"].clear()
    elif edit == "duplicate_lib":
        lib["files"].append(copy.deepcopy(lib["files"][0]))
    elif edit == "lib_alias":
        lib["files"][0]["path"] = "build/lib/python3.lib"
    elif edit == "lib_digest":
        lib["files"][0]["sha256"] = "0" * 64
    else:
        build["headers_artifact"], build["import_library_artifact"] = lib, header
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        builder.canonical(lock) + b"\n" if path == builder.LOCK else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^DERIVATIVE_LOCK_BINDING$"):
        builder.load_build_lock()


@pytest.mark.parametrize("edit", ["metadata", "trailing"])
def test_native_supply_binding_slice_receipt_bytes_cannot_be_rebound(builder, monkeypatch, edit):
    original = builder.read_local
    receipt, raw = builder.read_json(builder.NATIVE_SUPPLY_RECEIPT)
    receipt["headers_artifact"]["files"].pop()
    altered = builder.canonical(receipt) + b"\n" if edit == "metadata" else raw + b" "
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        altered if path == builder.NATIVE_SUPPLY_RECEIPT else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^NATIVE_SUPPLY_RECEIPT_PIN$"):
        builder.load_build_lock()


def test_compile_only_slice_two_source_pins_and_canonical_intake(builder):
    lock, raw = builder.load_build_lock()
    assert builder.LOCK == FIXED_LOCK and raw == builder.canonical(lock) + b"\n"
    pins = lock["native_build"]["source_files"]
    assert tuple(p["path"] for p in pins) == (
        "desktop/bootstrap/b_host_win.cc", "desktop/bootstrap/build_bootstrap.py")
    assert pins[0] == builder.COMPILE_ONLY_B_PIN
    for pin in pins:
        assert builder.pinned_bytes(ROOT / pin["path"], pin) == (ROOT / pin["path"]).read_bytes()
    assert lock["closure_review_status"] == "DERIVATIVE_CANDIDATE_UNRESOLVED_NOT_BUILDABLE"
    assert lock["native_build"]["review_status"] == "UNRESOLVED_NOT_QUALIFIED"
    assert lock["host_publisher_sha256"] is lock["native_build"]["compiler_version"] is None
    assert lock["native_build"]["windows_sdk_version"] is None


@pytest.mark.parametrize("source,reason", [
    ("desktop/bootstrap/b_host_win.cc", "INPUT_HASH_OR_LENGTH"),
    ("desktop/bootstrap/build_bootstrap.py", "DERIVATIVE_LOCK_BINDING")])
def test_compile_only_slice_individual_source_tamper_rejected(builder, monkeypatch, source, reason):
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        original(path, limit) + b" " if path == ROOT / source else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^" + reason + "$"):
        builder.load_build_lock()


@pytest.mark.parametrize("index", [0, 1])
def test_compile_only_slice_candidate_cannot_rebind_either_source(builder, monkeypatch, index):
    lock, _ = builder.read_json(builder.LOCK)
    lock["native_build"]["source_files"][index]["sha256"] = "0" * 64
    original = builder.read_local
    monkeypatch.setattr(builder, "read_local", lambda path, limit=builder.MAX_FILE:
                        builder.canonical(lock) + b"\n" if path == builder.LOCK else original(path, limit))
    with pytest.raises(builder.BuildBlocked, match="^DERIVATIVE_LOCK_BINDING$"):
        builder.load_build_lock()


def test_compile_only_slice_normal_main_passes_real_intake_then_unconfigured(builder, monkeypatch, capsys):
    # Restore the real prepare body, not a forbidden prepare replacement. Only
    # effect seams stay forbidden; actual fixed intake and actual policy run.
    monkeypatch.setattr(builder, "prepare", builder._binding_real_prepare)
    original = builder.load_build_lock
    seen = []

    def intake():
        lock, raw = original()
        assert raw == FIXED_LOCK.read_bytes()
        seen.append(tuple((p["path"], p["length"], p["sha256"])
                          for p in lock["native_build"]["source_files"]))
        return lock, raw

    monkeypatch.setattr(builder, "load_build_lock", intake)
    monkeypatch.setattr(builder, "prepare_compile_only_declarations",
                        lambda: pytest.fail("DIAGNOSTIC_FALLBACK"))
    monkeypatch.setattr(sys, "argv", [str(SOURCE), "--prepare"])
    assert builder.main() == 78
    assert len(seen) == 1 and len(seen[0]) == 2
    assert "TRUST_POLICY_UNCONFIGURED" in capsys.readouterr().err


def test_compile_only_slice_extern_types_extent_and_no_values(builder):
    text = builder.compile_only_declarations().decode("ascii")
    source = (ROOT / "desktop/bootstrap/b_host_win.cc").read_text(encoding="utf-8")
    assert text.startswith("// Diagnostic declarations only;")
    assert "#if !defined(QA_B_COMPILE_ONLY) || QA_B_COMPILE_ONLY != 1" in text
    assert "namespace qa_b_compile_only {" in text
    assert all(row in text for row in builder.MANIFEST_STRUCTS)
    declarations = re.findall(r"^extern const ([^;]+);$", text, re.M)
    assert len(declarations) == 25 and all("=" not in row for row in declarations)
    names = {re.search(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[\d*\])?$", row)[1]
             for row in declarations}
    assert names == set(re.findall(r"qa_sealed::([A-Za-z_][A-Za-z0-9_]*)", source))
    for kind, name in (("char* const", "host_publishers"), ("File", "files"),
                       ("Extension", "extensions"), ("char* const", "dll_directories"),
                       ("DirectoryEntry", "directory_entries")):
        assert f"extern const {kind} {name}[1];" in text
    assert sum("[1]" in row for row in declarations) == 5
    for name in ("namespace_os_build", "namespace_filesystem_flags", "namespace_volume_serial"):
        assert f"extern const std::uint64_t {name};" in text
    assert "extern const unsigned bootstrap_version;" in text
    assert "constexpr" not in text and "inline " not in text
    assert "namespace_build_binding_sha256" not in names  # Not consumed by B.
    product = SOURCE.read_text(encoding="utf-8")
    for index in range(3):
        assert f"MANIFEST_STRUCTS[{index}]" in product
    assert "inline constexpr const char* host_publishers[]" in product
    assert "inline constexpr const char* dll_directories[]" in product


def test_compile_only_slice_b_exact_mode_entry_and_unresolved_sentinel(builder):
    text = (ROOT / "desktop/bootstrap/b_host_win.cc").read_text(encoding="utf-8")
    branch = text[text.index("#if defined(QA_B_COMPILE_ONLY)"):text.index("static_assert(sizeof(void*)")]
    assert "#if QA_B_COMPILE_ONLY != 1\n#error" in branch
    assert "#include <qa_b_compile_contract.hpp>" in branch
    assert "namespace qa_sealed = qa_b_compile_only;" in branch
    assert '#else\n#include "generated/qa_bootstrap_manifest.h"\n#endif' in branch
    name = "qa_b_compile_only_unresolved_link_sentinel"
    assert f'extern "C" void {name}();' in branch
    assert f'#pragma comment(linker, "/include:{name}")' in branch
    assert text.count(name) == 2 and "/alternatename" not in text
    prefix = ("#if defined(QA_B_COMPILE_ONLY)\n"
              "int qa_b_compile_only_entry(int argc, wchar_t** argv) {\n#else\n"
              "int wmain(int argc, wchar_t** argv) {\n#endif\n")
    assert text.count(prefix) == 1
    body = text.split(prefix)[1]
    assert "verify_closure();" in body and "restrict_loader();" in body and "return run_python();" in body
    assert "QA_B_COMPILE_ONLY" not in body  # No guarded-out trust/entry body.
    assert "#define wmain" not in text


@pytest.fixture
def compile_only_target(builder, monkeypatch, tmp_path):
    # All test-created files stay below the PM-selected own basetemp.
    base = tmp_path / builder.COMPILE_ONLY_RELATIVE
    base.mkdir(parents=True)
    for relative in ("desktop/bootstrap/b_host_win.cc", "desktop/bootstrap/build_bootstrap.py"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / relative).read_bytes())
    monkeypatch.setattr(builder, "ROOT", tmp_path)
    monkeypatch.setattr(builder, "COMPILE_ONLY_OUTPUT", base / "declarations-1")
    return base / "declarations-1"


def test_compile_only_slice_writer_cli_allowlist_and_history(builder, compile_only_target, monkeypatch):
    target = compile_only_target
    preserved = [builder.HISTORICAL_LOCK, builder.POLICY, SOURCE,
                 ROOT / "desktop/bootstrap/b_host_win.cc",
                 ROOT / ".orchestration/reports/BACKEND-OCR-001-03-native-supply-binding-20261031-01/candidate-verification-lock.json"]
    before = {p: p.read_bytes() for p in preserved}
    for name in ("configured_policy", "explicit_lock", "load_build_lock", "expected_build_lock"):
        monkeypatch.setattr(builder, name, lambda *a, **k: pytest.fail("PRODUCTION_OR_SUPPLY_CALL"))
    allowed_reads = {builder.LOCK, builder.ROOT / "desktop/bootstrap/build_bootstrap.py",
                     builder.ROOT / "desktop/bootstrap/b_host_win.cc"}
    original = builder.read_local

    def read(path, limit=builder.MAX_FILE):
        assert path in allowed_reads
        return original(path, limit)

    monkeypatch.setattr(builder, "read_local", read)
    modes = []
    original_open = Path.open

    def opening(path, mode="r", *args, **kwargs):
        if path.parent == target:
            modes.append(mode)
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opening)
    monkeypatch.setenv("QA_B_COMPILE_ONLY_OUTPUT", str(builder.OUT))
    monkeypatch.setenv("QA_BOOTSTRAP_LOCK", str(builder.HISTORICAL_LOCK))
    monkeypatch.setattr(sys, "argv", [str(SOURCE), "--prepare-compile-only-declarations"])
    assert builder.main() == 0
    assert set(p.name for p in target.iterdir()) == {"qa_b_compile_contract.hpp", "diagnostic-receipt.json"}
    assert modes == ["xb", "xb"]
    header = (target / "qa_b_compile_contract.hpp").read_bytes()
    # Read the receipt without weakening the source-only read allowlist.
    import json
    receipt = json.loads((target / "diagnostic-receipt.json").read_bytes())
    assert receipt["header"] == {"path": "qa_b_compile_contract.hpp", "length": len(header),
                                 "sha256": hashlib.sha256(header).hexdigest()}
    assert receipt["qualification"] == "NOT_ESTABLISHED" and receipt["definitions"] == 0
    assert receipt["production_inputs"] is False and receipt["synthetic_range_extent"] == 1
    assert {p: p.read_bytes() for p in preserved} == before
    with pytest.raises(builder.BuildBlocked, match="COMPILE_ONLY_OUTPUT_EXISTS_OR_PARENT"):
        builder.prepare_compile_only_declarations()
    assert {p: p.read_bytes() for p in preserved} == before


@pytest.mark.parametrize("mode", ["escape", "production", "sibling", "existing_file", "existing_directory"])
def test_compile_only_slice_fixed_path_and_collision_preserve(builder, compile_only_target, monkeypatch, mode):
    target = compile_only_target
    if mode in ("escape", "production", "sibling"):
        wrong = {"escape": target.parent / ".." / "outside", "production": builder.OUT,
                 "sibling": target.parent / "arbitrary"}[mode]
        monkeypatch.setattr(builder, "COMPILE_ONLY_OUTPUT", wrong)
        reason = "COMPILE_ONLY_FIXED_OUTPUT"
    else:
        if mode == "existing_file":
            target.write_bytes(b"preserve")
        else:
            target.mkdir()
            (target / "trust-policy.json").write_bytes(b"preserve")
        reason = "COMPILE_ONLY_OUTPUT_EXISTS_OR_PARENT"
    with pytest.raises(builder.BuildBlocked, match=reason):
        builder.prepare_compile_only_declarations()
    if mode == "existing_file":
        assert target.read_bytes() == b"preserve"
    elif mode == "existing_directory":
        assert {p.name for p in target.iterdir()} == {"trust-policy.json"}
        assert (target / "trust-policy.json").read_bytes() == b"preserve"
    else:
        assert not target.exists()


@pytest.mark.parametrize("kind", ["symlink", "reparse", "dangling_target"])
def test_compile_only_slice_reparse_before_mutation(builder, compile_only_target, monkeypatch, kind):
    target = compile_only_target
    original = Path.lstat

    def lstat(path, *args, **kwargs):
        if path == (target if kind == "dangling_target" else target.parent):
            link = kind != "reparse"
            return SimpleNamespace(st_mode=stat.S_IFLNK if link else stat.S_IFDIR,
                                   st_file_attributes=0 if link else 0x400)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "lstat", lstat)
    with pytest.raises(builder.BuildBlocked, match="COMPILE_ONLY_REPARSE"):
        builder.prepare_compile_only_declarations()
    assert not target.exists()


@pytest.mark.parametrize("source", ["desktop/bootstrap/b_host_win.cc",
                                  "desktop/bootstrap/build_bootstrap.py"])
def test_compile_only_slice_writer_checks_both_sources_before_output(builder, compile_only_target, source):
    path = builder.ROOT / source  # Only this test's new temporary copy.
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(builder.BuildBlocked, match="INPUT_HASH_OR_LENGTH"):
        builder.prepare_compile_only_declarations()
    assert not compile_only_target.exists()


def test_compile_only_slice_partial_write_is_preserved_without_overwrite(builder, compile_only_target, monkeypatch):
    target = compile_only_target
    original = Path.open

    def opening(path, mode="r", *args, **kwargs):
        if path == target / "diagnostic-receipt.json" and mode == "xb":
            raise OSError("SYNTHETIC_TEST_WRITE_FAILURE")
        return original(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", opening)
    with pytest.raises(OSError, match="SYNTHETIC_TEST_WRITE_FAILURE"):
        builder.prepare_compile_only_declarations()
    assert {p.name for p in target.iterdir()} == {"qa_b_compile_contract.hpp"}
    before = (target / "qa_b_compile_contract.hpp").read_bytes()
    with pytest.raises(builder.BuildBlocked, match="COMPILE_ONLY_OUTPUT_EXISTS_OR_PARENT"):
        builder.prepare_compile_only_declarations()
    assert (target / "qa_b_compile_contract.hpp").read_bytes() == before


def test_compile_only_slice_oversized_header_stops_before_output(builder, compile_only_target, monkeypatch):
    monkeypatch.setattr(builder, "compile_only_declarations", lambda: b"x" * 65537)
    with pytest.raises(builder.BuildBlocked, match="COMPILE_ONLY_BOUND"):
        builder.prepare_compile_only_declarations()
    assert not compile_only_target.exists()


@pytest.mark.parametrize("arguments", [
    ["--prepare-compile-only-declarations", "--prepare"],
    ["--prepare-compile-only-declarations", "--pin-host", "anything.exe"],
    ["--prepare-compile-only-declarations", "--output", "elsewhere"],
    ["--prepare-compile-only-declarations", "--trust-any"],
    ["--prepare-compile-only-declarations", "--lock", "elsewhere"]])
def test_compile_only_slice_cli_rejects_ambiguous_or_arbitrary_selection(builder, monkeypatch, arguments):
    monkeypatch.setattr(builder, "prepare_compile_only_declarations",
                        lambda: pytest.fail("ACTION_BEFORE_ARG_VALIDATION"))
    monkeypatch.setattr(sys, "argv", [str(SOURCE), *arguments])
    with pytest.raises(SystemExit) as error:
        builder.main()
    assert error.value.code == 2
