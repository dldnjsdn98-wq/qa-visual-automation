"""New fixture-harness pure orchestration tests; native branch never executed.

Pinned old fake utility class definitions only, no old tests/fixtures/imports.
Virtual fixture/missing paths, actual accepted provider, no real files/processes.
The prepared parent wrapper/manifest are inspected as data, never invoked.
"""

import ast
import base64
import builtins
import hashlib
import json
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).parents[2]
REPORT = ROOT / ".orchestration/reports/OCR-001-05-control-native-fixture-20261030-01"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


@pytest.fixture
def modules():
    denied, environments = [], []

    def forbidden(*args, **kwargs):
        denied.append(args)
        raise AssertionError("Host/native/old-open effect forbidden")

    def imports(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "json" and not fromlist and level == 0:
            return json
        return forbidden(name)

    safe = dict(vars(builtins))
    safe["__import__"] = imports
    for key in ("open", "input", "exec", "eval", "compile", "breakpoint"):
        safe[key] = forbidden
    loaded = []
    for name, size, sha in (
        ("preparation_native_entry", 48646, "f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e"),
        ("preparation_windows_binding", 27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"),
        ("preparation_control_os_provider", 13475, "8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8"),
        ("preparation_control_native_fixture", None, None)):
        raw = (ROOT / "worker/ocr" / (name + ".py")).read_bytes()
        if sha:
            assert len(raw) == size and digest(raw) == sha
        module = ModuleType("isolated_" + name)
        module.__dict__["__builtins__"] = dict(safe)
        exec(compile(raw, name + ".py", "exec"), module.__dict__)
        loaded.append(module)
    entry, binding, provider, harness = loaded
    binding._CtypesWin32Ops.open = forbidden
    entry.OwnedPrecreateRead.collect = entry.OwnedPrecreateRead.collect_fake = forbidden
    for module in (entry, binding):
        for name in ("_native_services_from_reviewed_packet", "native_services_from_reviewed_packet", "_require_live_packet"):
            if hasattr(module, name): setattr(module, name, forbidden)
    utility_raw = (ROOT / "tests/ocr/test_preparation_control_os_provider.py").read_bytes()
    assert len(utility_raw) == 28262 and digest(utility_raw) == "bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064"
    constants = {"P", "PACKET", "SOURCES", "REVIEWS", "PATHS", "CAPS", "APIS"}
    classes = {"ScalarMeta", "Scalar", "Structure", "Ref", "Buffer", "UnicodeBuffer", "FakeFFI", "Function", "FakeKernel"}
    selected = [node for node in ast.parse(utility_raw).body if
                type(node) is ast.ClassDef and node.name in classes or
                type(node) is ast.Assign and len(node.targets) == 1 and type(node.targets[0]) is ast.Name and node.targets[0].id in constants]
    assert len(selected) == 16
    utility = ModuleType("confined_fixture_utility_classes")
    utility.__dict__["__builtins__"] = dict(safe)
    exec(compile(ast.Module(body=selected, type_ignores=[]), "fake_utility_classes_only", "exec"), utility.__dict__)
    utility.PATHS = [harness.FIXTURE, harness.MISSING]
    result = SimpleNamespace(e=entry, b=binding, p=provider, h=harness, u=utility, environments=environments)
    yield result
    assert denied == []
    for ffi, kernel in environments:
        assert ffi.violations == [] and kernel.violations == []


def case(modules):
    h, u = modules.h, modules.u

    class FixtureKernel(u.FakeKernel):
        negative_mode = "missing2"

        def create(self, path, access, share, security, disposition, flags, template):
            canonical = path.replace("\\", "/")
            assert canonical in (h.FIXTURE, h.MISSING), "Only two exact review fixture names"
            assert (access, share, security, disposition, flags, template) == (0x80000080, 1, None, 3, 0x00200000, None)
            if canonical == h.MISSING:
                if self.negative_mode == "exists":
                    self.files[h.MISSING] = b"not-read"
                    return super().create(path, access, share, security, disposition, flags, template)
                if self.negative_mode == "exception":
                    self.ffi.error = 87
                    raise OSError("injected negative API exception")
                self.ffi.error = {"missing2": 2, "denied5": 5, "path3": 3, "null2": 2, "stale0": 0}[self.negative_mode]
                return None if self.negative_mode == "null2" else 2**64 - 1
            return super().create(path, access, share, security, disposition, flags, template)

    ffi = u.FakeFFI()
    kernel = FixtureKernel(ffi, {h.FIXTURE: h.BODY})
    modules.environments.append((ffi, kernel))
    harness = h.FixtureHarness(modules.e, modules.b, modules.p, ffi, kernel, digest)
    return SimpleNamespace(ffi=ffi, kernel=kernel, harness=harness)


def test_default_disabled_import_construction_and_argument_gate(modules):
    value = case(modules)
    assert value.kernel.calls == [] and value.ffi.trace == [] and value.harness.session is None
    code, text = modules.h.main()
    assert code == 0 and json.loads(text)["status"] == "NATIVE_DISABLED"
    for args in ([], ("--native",), (modules.h.NATIVE_FLAG, "extra")):
        code, text = modules.h.main(args)
        assert code == 2 and json.loads(text)["authority"] is False
    assert value.kernel.calls == [] and value.ffi.trace == []


def test_positive_seven_api_mapping_and_explicit_negative_evidence(modules, record_testsuite_property):
    value = case(modules)
    result = value.harness.collect_injected()
    assert result["mapping_match"] and result["status"] == "OBSERVED_FIXTURE_MAPPING_ONLY"
    assert result["provenance"] == "INJECTED_FFI_UNQUALIFIED"
    assert result["native_status"] == "NOT_READY" and result["execute"] is result["authority"] is False
    assert result["counts"] == {"CreateFileW": 2, "GetFileInformationByHandle": 2,
        "GetFileInformationByHandleEx": 2, "GetFinalPathNameByHandleW": 2, "GetFileSizeEx": 2, "ReadFile": 2, "CloseHandle": 1}
    assert len(value.kernel.calls) == 13
    assert [call[1][0].replace("\\", "/") for call in value.kernel.calls if call[0] == "CreateFileW"] == [modules.h.FIXTURE, modules.h.MISSING]
    assert result["before"] == result["after"] and result["positive"]["exact_body"] and result["positive"]["closed"]
    assert result["positive"]["sha256"] == digest(modules.h.BODY) == result["fixture"]["sha256"]
    assert result["abi"] == {"pointer_bytes": 8, "wchar_bytes": 2, "information_bytes": 52, "identity_bytes": 24}
    assert set(result["signatures"]) == set(modules.u.APIS)
    assert result["negative"] == {"expected_file_not_found": True, "winerror": 2,
        "returned_handle": 2**64 - 1, "acquisition": "UNCERTAIN", "uncertainty_retained": True, "close_attempted": False}
    assert result["unresolved_leases"] == 1 and value.harness.session.stopped
    assert value.harness.session.unresolved_leases[0].path == modules.h.MISSING
    assert not value.kernel.handles and value.ffi.trace[-2:] == ["CreateFileW", "get_last_error"]
    assert json.loads(json.dumps(result)) == result
    record_testsuite_property("fixture_harness_virtual_observation", json.dumps(result, sort_keys=True))


@pytest.mark.parametrize("mode", ["denied5", "path3", "null2", "stale0", "exception", "exists"])
def test_negative_failure_classification_never_substitutes_expected_pass(modules, mode):
    value = case(modules)
    value.kernel.negative_mode = mode
    result = value.harness.collect_injected()
    assert not result["mapping_match"] and result["stage"] == "NEGATIVE_OPEN"
    assert result["positive"]["closed"] and not result["negative"]["expected_file_not_found"]
    assert result["counts"]["CreateFileW"] == 2
    if mode == "exists":
        assert result["negative"]["unexpected_owned"] and result["negative"]["closed"]
        assert result["counts"]["CloseHandle"] == 2 and not value.kernel.handles
        assert len(value.kernel.calls) == 14
        assert not any(call[0] == "ReadFile" and call[1][0] == 101 for call in value.kernel.calls)
    else:
        assert result["unresolved_leases"] == 1 and result["counts"]["CloseHandle"] == 1


@pytest.mark.parametrize("kind", ["body", "short-size", "identity", "eof"])
def test_positive_mismatch_stops_before_negative_and_closes_once(modules, kind):
    value = case(modules)
    if kind == "body": value.kernel.files[modules.h.FIXTURE] = b"z" * len(modules.h.BODY)
    elif kind == "short-size": value.kernel.files[modules.h.FIXTURE] = modules.h.BODY[:-1]
    elif kind == "identity":
        def metadata(record):
            if record["position"] >= len(modules.h.BODY): record["id"] = 99
        value.kernel.metadata = metadata
    else:
        def read(record, buffer, count, received):
            if count == 1: buffer.raw, received.value = b"x", 1
        value.kernel.read_hook = read
    result = value.harness.collect_injected()
    assert not result["mapping_match"] and result["negative"] is None
    assert result["counts"]["CreateFileW"] == result["counts"]["CloseHandle"] == 1
    assert result["leases"][0]["closed"] and not value.kernel.handles


@pytest.mark.parametrize("operation", ["GetFileInformationByHandleEx", "ReadFile", "CloseHandle"])
def test_failure_partial_bytes_last_error_and_at_most_once_closure(modules, operation):
    value = case(modules)
    value.kernel.fail = operation
    if operation == "ReadFile":
        value.kernel.read_hook = lambda record, buffer, count, received: setattr(received, "value", 4)
    result = value.harness.collect_injected()
    assert not result["mapping_match"] and result["negative"] is None
    assert result["counts"]["CreateFileW"] == result["counts"]["CloseHandle"] == 1
    assert result["errors"][0]["operation"] == operation
    if operation == "CloseHandle":
        assert result["unresolved_leases"] == 1 and not result["leases"][0]["closed"]
    elif operation == "ReadFile":
        partial = result["leases"][0]["reads"][0]
        assert partial["raw_hex"] == modules.h.BODY[:4].hex() and not partial["confirmed"]
        assert result["errors"][0]["winerror"] == 123


def test_partial_acquisition_exception_and_single_use_do_not_guess_cleanup(modules):
    value = case(modules)
    value.kernel.after_open_raise = True
    result = value.harness.collect_injected()
    assert not result["mapping_match"] and result["stage"] == "POSITIVE_OPEN"
    assert result["unresolved_leases"] == 1 and result["leases"][0]["handle"] is None
    assert result["counts"]["CloseHandle"] == 0 and 100 in value.kernel.handles
    before = len(value.kernel.calls)
    with pytest.raises(ValueError, match="single-use"): value.harness.collect_injected()
    assert len(value.kernel.calls) == before and value.harness.last_result is result


def test_scope_or_digest_fault_has_no_api_access(modules):
    value = case(modules)
    modules.e.P = "C:/foreign"
    result = value.harness.collect_injected()
    assert result["stage"] == "SCOPE" and not result["mapping_match"] and value.kernel.calls == []
    modules.e.P = modules.h.P
    value = case(modules)
    value.harness.sha256 = lambda raw: "invalid"
    assert not value.harness.collect_injected()["mapping_match"] and value.kernel.calls == []


def test_prepared_manifest_exact_bytes_sources_and_disabled_wrapper_static(modules):
    manifest = json.loads((REPORT / "native-candidate01.json").read_bytes())
    wrapper = (REPORT / "run-native01.ps1").read_text(encoding="utf-8")
    assert manifest["status"] == "PREPARED_NOT_AUTHORIZED"
    assert manifest["fixture"]["path"] == modules.h.FIXTURE and manifest["negative"]["path"] == modules.h.MISSING
    assert base64.b64decode(manifest["fixture"]["base64"]) == modules.h.BODY
    assert manifest["fixture"]["bytes"] == len(modules.h.BODY) and manifest["fixture"]["sha256"] == digest(modules.h.BODY)
    for pin in manifest["inputs"]:
        raw = Path(pin["path"]).read_bytes()
        assert len(raw) == pin["bytes"] and digest(raw) == pin["sha256"]
    assert manifest["child"]["arguments"][-1] == modules.h.NATIVE_FLAG
    assert manifest["proposed_attempts"] == 1 and manifest["cycle_maximum"] == 2
    assert manifest["expected_api_counts"] == modules.h.CALL_BUDGET
    assert manifest["failure_api_maximum"]["CloseHandle"] == 2
    assert wrapper.index("if (-not $ActivateNativeFixture)") < wrapper.index("[IO.File]::ReadAllText") < wrapper.index("Start-Process")
    for literal in ("[IO.FileMode]::CreateNew", "-WindowStyle Hidden -PassThru", "$owned.Handle", "$owned.Id", ".WaitForExit(10000)",
                    "'UNKNOWN'", "$owned.Dispose()", "Read-Host", "'-I','-S','-B'", "native-verification01.json"):
        assert literal in wrapper
    for forbidden in ("Stop-Process", ".Kill(", "Get-Process", "Remove-Item", "Set-Acl", "Win32_Process"):
        assert forbidden not in wrapper
    # Exact guard precedes the sole explicit DLL load in production source.
    raw_source = (ROOT / "worker/ocr/preparation_control_native_fixture.py").read_text(encoding="utf-8")
    assert 'ctypes.WinDLL("kernel32.dll", use_last_error=True)' in raw_source
    assert "if args == ():" in raw_source and "args != (NATIVE_FLAG,)" in raw_source
