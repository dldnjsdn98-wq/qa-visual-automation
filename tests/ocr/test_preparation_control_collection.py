"""New composed flow tests; accepted source modules, virtual bytes, fake FFI.

Only constant/class utility AST nodes from the pinned provider test are reused.
No old test function, fixture, import or suite is compiled/collected/executed.
All default host/native effects and unexpected FFI/kernel accesses are audited.
"""

import ast
import builtins
import hashlib
import json
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).parents[2]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


@pytest.fixture
def modules():
    denied, environments = [], []

    def forbidden(*args, **kwargs):
        denied.append(args)
        raise AssertionError("Default host/native/old-open effect forbidden")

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
        ("preparation_control_reader", 9228, "4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3"),
        ("preparation_control_os_provider", 13475, "8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8"),
        ("preparation_control_collection", None, None)):
        raw = (ROOT / "worker" / "ocr" / (name + ".py")).read_bytes()
        if sha:
            assert len(raw) == size and digest(raw) == sha
        module = ModuleType("isolated_" + name)
        module.__dict__["__builtins__"] = dict(safe)
        exec(compile(raw, name + ".py", "exec"), module.__dict__)
        loaded.append(module)
    entry, binding, reader, provider, collection = loaded
    binding._CtypesWin32Ops.open = forbidden
    entry.OwnedPrecreateRead.collect = forbidden
    entry.OwnedPrecreateRead.collect_fake = forbidden
    for module in (entry, binding):
        for name in ("_native_services_from_reviewed_packet", "native_services_from_reviewed_packet", "_require_live_packet"):
            if hasattr(module, name):
                setattr(module, name, forbidden)
    helper_raw = (ROOT / "tests/ocr/test_preparation_control_os_provider.py").read_bytes()
    assert len(helper_raw) == 28262 and digest(helper_raw) == "bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064"
    constants = {"P", "PACKET", "SOURCES", "REVIEWS", "PATHS", "CAPS", "APIS"}
    classes = {"ScalarMeta", "Scalar", "Structure", "Ref", "Buffer", "UnicodeBuffer", "FakeFFI", "Function", "FakeKernel"}
    selected = []
    for node in ast.parse(helper_raw).body:
        if type(node) is ast.ClassDef and node.name in classes:
            selected.append(node)
        elif type(node) is ast.Assign and len(node.targets) == 1 and type(node.targets[0]) is ast.Name and node.targets[0].id in constants:
            selected.append(node)
    assert len(selected) == 16 and not any(type(node) is ast.FunctionDef for node in selected)
    helper = ModuleType("confined_provider_utility_definitions_only")
    helper.__dict__["__builtins__"] = dict(safe)
    exec(compile(ast.Module(body=selected, type_ignores=[]), "provider_utility_definitions_only", "exec"), helper.__dict__)
    result = SimpleNamespace(e=entry, b=binding, r=reader, p=provider, c=collection, u=helper, environments=environments)
    yield result
    assert denied == []
    for ffi, kernel in environments:
        assert not ffi.violations and not kernel.violations


def virtual_input(modules):
    e, u = modules.e, modules.u
    files = {path: b"composed-virtual-control-" + str(index).encode("ascii")
             for index, path in enumerate(u.SOURCES + u.REVIEWS)}
    pins = lambda paths: [{"path": path, "bytes": len(files[path]), "sha256": digest(files[path])} for path in paths]
    command, environment = e.launch_buffers("C:\\FixtureWindows")
    packet = {"issuer": "PM", "task": "OCR-001", "owner": "05", "scope": "PRE_CREATE_READ_ONLY",
              "cycle_id": "collection-fixture", "attempt_id": "composed-attempt", "nonce": "composed-nonce",
              "sources": pins(u.SOURCES), "reviews": pins(u.REVIEWS), "operation_set": ["control-preparation"],
              "contents": [{"path": e.L, "bytes": 1, "sha256": "a" * 64},
                           {"path": e.CFG, "bytes": 1, "sha256": "b" * 64},
                           {"path": e.LOCK, "bytes": 7299, "sha256": e.LOCK_SHA},
                           {"path": e.MANIFEST, "bytes": 1, "sha256": e.MANIFEST_SHA}],
              "request": e.runtime_request("collection-fixture"), "code_sha256": digest(e.CODE8.encode("ascii")),
              "system_root": "C:\\FixtureWindows", "command_pin": {"bytes": len(command), "sha256": digest(command)},
              "environment_pin": {"bytes": len(environment), "sha256": digest(environment)},
              "claim_path": e.P + "/.orchestration/reports/collection-fixture-claim.json",
              "result_path": e.P + "/.orchestration/reports/collection-fixture-result.json",
              "cancel_authorized": False, "counts": dict(e.COUNTS)}
    files[u.PACKET] = encode(packet)
    activation = {key: packet[key] for key in ("sources", "reviews", "cycle_id", "attempt_id", "nonce", "operation_set")}
    activation["packet_sha256"] = digest(files[u.PACKET])
    # Detach expected data from fixture packet before independently mutating either.
    return files, json.loads(encode(activation)), packet


def case(modules):
    files, activation, packet = virtual_input(modules)
    ffi = modules.u.FakeFFI()
    kernel = modules.u.FakeKernel(ffi, files)
    modules.environments.append((ffi, kernel))
    facade = modules.c.ControlCollection(modules.e, modules.b, modules.r, modules.p,
                                         modules.e.StrictCodec(json), digest, ffi, kernel)
    return SimpleNamespace(facade=facade, ffi=ffi, kernel=kernel, activation=activation, packet=packet, files=files)


def run(case):
    return case.facade.collect(encode(case.activation))


def test_composed_valid_expected_observed_lifetime_and_budgets(modules, record_testsuite_property):
    value = case(modules)
    assert value.kernel.calls == [] and value.ffi.trace == [] and value.facade.last_result is None
    result = run(value)
    summary = result.summary
    assert summary["preparation_complete"] is True and summary["observed_consistent"] is True
    assert summary["stage"] == "COMPLETE" and summary["reason"] == "PREPARATION_CONSISTENT_UNQUALIFIED"
    assert summary["lifetime"] == "CLOSED_INJECTED"
    assert summary["native_status"] == "NOT_READY" and summary["execute"] is summary["authority"] is False
    assert summary["expected"]["activation_sha256"] == digest(encode(value.activation))
    assert summary["expected"]["packet_sha256"] == summary["reader"]["packet_sha256"] == digest(value.files[modules.u.PACKET])
    expected_scope = [{"path": modules.u.PACKET, "cap": 32768}] + [
        {"path": pin["path"], "cap": pin["bytes"]} for pin in value.activation["sources"] + value.activation["reviews"]]
    assert summary.as_dict()["expected"]["scope"] == expected_scope
    total = sum(map(len, value.files.values()))
    assert summary["reader"]["counts"].as_dict() == {"open": 8, "inspect": 16, "read": 16, "close": 8,
                                                      "data_bytes": total, "eof_request_bytes": 8}
    assert summary["provider"]["api_counts"].as_dict() == {"CreateFileW": 8, "GetFileInformationByHandle": 16,
        "GetFileInformationByHandleEx": 16, "GetFinalPathNameByHandleW": 16, "GetFileSizeEx": 16, "ReadFile": 16, "CloseHandle": 8}
    assert len(value.kernel.calls) == 96
    assert summary["provider"]["requested_bytes"] == total + 8 and summary["provider"]["returned_bytes"] == total
    assert result.reader_result is result.reader.last_result and result.session is result.reader.io
    assert all(port["handle"] is lease for port, lease in zip(result.reader_result.leases, result.session.leases))
    assert not result.session.unresolved_leases and not result.reader_result.unresolved_leases and not value.kernel.handles
    assert len(summary["external_guarantees"]) == 6
    record_testsuite_property("new_composed_virtual_input", encode({
        "activation_sha256": digest(encode(value.activation)),
        "files": [{"path": path, "bytes": len(raw), "sha256": digest(raw)} for path, raw in value.files.items()],
        "summary": summary.as_dict(), "provenance": "FAKE_FFI_KERNEL_ONLY"}).decode("ascii"))


@pytest.mark.parametrize("raw", [b"", b"x" * 16385, b"[]", b'{"a":1,"a":2}', b'{"a":1.5}', b"\xff", "not-bytes"])
def test_malformed_expected_before_any_provider_io(modules, raw):
    value = case(modules)
    result = value.facade.collect(raw)
    assert result.summary["stage"] == "EXPECTED_INPUT" and not result.summary["preparation_complete"]
    assert result.summary["lifetime"] == "NO_SESSION" and result.session is None
    assert value.kernel.calls == [] and value.ffi.trace == []


@pytest.mark.parametrize("kind", ["extra-key", "missing-record", "foreign-source", "source-order", "foreign-review",
                                 "traversal", "device", "duplicate-review", "bool-bytes", "oversize", "bad-sha", "duplicate-operations"])
def test_expected_scope_rejected_before_ffi_session(modules, kind):
    value = case(modules)
    activation = value.activation
    if kind == "extra-key": activation["scope_override"] = []
    elif kind == "missing-record": activation["sources"].pop()
    elif kind == "foreign-source": activation["sources"][0]["path"] = modules.e.L
    elif kind == "source-order": activation["sources"].reverse()
    elif kind == "foreign-review": activation["reviews"][0]["path"] = "C:/foreign/review.md"
    elif kind == "traversal": activation["reviews"][0]["path"] = modules.e.P + "/.orchestration/../a.md"
    elif kind == "device": activation["reviews"][0]["path"] = modules.e.P + "/.orchestration/NUL.md"
    elif kind == "duplicate-review": activation["reviews"][1]["path"] = activation["reviews"][0]["path"]
    elif kind == "bool-bytes": activation["sources"][0]["bytes"] = True
    elif kind == "oversize": activation["reviews"][0]["bytes"] = 131073
    elif kind == "bad-sha": activation["packet_sha256"] = "g" * 64
    else: activation["operation_set"] = ["same", "same"]
    result = run(value)
    assert result.summary["stage"] == "EXPECTED_INPUT" and result.session is None
    assert value.kernel.calls == [] and value.ffi.trace == []


@pytest.mark.parametrize("kind", ["packet", "source", "review", "expected-nonce", "packet-review-pin"])
def test_observed_mismatch_retains_precise_stage_closed_partial_flow(modules, kind):
    value = case(modules)
    if kind == "packet": value.kernel.files[modules.u.PACKET] += b" "
    elif kind in ("source", "review"):
        path = modules.u.SOURCES[0] if kind == "source" else modules.u.REVIEWS[0]
        value.kernel.files[path] = b"z" * len(value.kernel.files[path])
    elif kind == "expected-nonce": value.activation["nonce"] = "different-expected-nonce"
    else:
        value.packet["reviews"][0]["sha256"] = "c" * 64
        value.kernel.files[modules.u.PACKET] = encode(value.packet)
        value.activation["packet_sha256"] = digest(value.kernel.files[modules.u.PACKET])
    result = run(value)
    assert not result.summary["preparation_complete"] and not result.summary["observed_consistent"]
    assert result.summary["stage"] == "READER_COLLECTION" and result.summary["lifetime"] == "CLOSED_INJECTED"
    assert result.summary["reason"] == ("CONTENT_MISMATCH" if kind in ("source", "review") else "PACKET_REJECTED")
    assert result.session.counts["CreateFileW"] == (2 if kind == "source" else 7 if kind == "review" else 1)
    assert not result.session.unresolved_leases and not value.kernel.handles


@pytest.mark.parametrize("operation", ["GetFileInformationByHandleEx", "ReadFile", "CloseHandle"])
def test_real_composition_api_failure_and_lifetime_evidence(modules, operation):
    value = case(modules)
    value.kernel.fail = operation
    if operation == "ReadFile":
        value.kernel.read_hook = lambda record, buffer, count, received: setattr(received, "value", 4)
    result = run(value)
    assert not result.summary["preparation_complete"] and result.summary["stage"] == "READER_COLLECTION"
    assert result.summary["reason"] == {"GetFileInformationByHandleEx": "INSPECT_EXCEPTION", "ReadFile": "READ_EXCEPTION", "CloseHandle": "CLOSE_UNCONFIRMED"}[operation]
    assert result.session.counts["CreateFileW"] == result.session.counts["CloseHandle"] == 1
    assert result.summary["lifetime"] == ("UNCONFIRMED" if operation == "CloseHandle" else "CLOSED_INJECTED")
    assert result.summary["provider"]["errors"][0]["operation"] == operation
    if operation == "ReadFile":
        assert result.session.leases[0].reads[0]["raw"] == value.kernel.files[modules.u.PACKET][:4]
        assert not result.session.leases[0].reads[0]["confirmed"]
        assert result.reader_result.observations[0]["raw"] == b""


def test_observed_consistency_boolean_does_not_hide_provider_close_uncertainty(modules):
    value = case(modules)
    value.kernel.fail = "CloseHandle"
    original = modules.r.ControlReader.collect

    def corrupted_consistency(reader, raw):
        observed = original(reader, raw)
        observed.consistent = True  # Fault in the flag only; real close evidence stays uncertain.
        return observed

    modules.r.ControlReader.collect = corrupted_consistency
    result = run(value)
    assert result.summary["observed_consistent"] is True and result.summary["preparation_complete"] is False
    assert result.summary["stage"] == "RECONCILIATION" and result.summary["reason"] == "LIFETIME_UNCONFIRMED"
    assert result.summary["lifetime"] == "UNCONFIRMED" and result.session.unresolved_leases
    assert result.session.counts["CloseHandle"] == 1 and result.summary["native_status"] == "NOT_READY"


def test_incoherent_api_logical_evidence_does_not_pass(modules):
    value = case(modules)
    original = modules.r.ControlReader.collect

    def corrupted_counter(reader, raw):
        observed = original(reader, raw)
        reader.io.counts["ReadFile"] += 1
        return observed

    modules.r.ControlReader.collect = corrupted_counter
    result = run(value)
    assert result.summary["observed_consistent"] and not result.summary["preparation_complete"]
    assert result.summary["lifetime"] == "CLOSED_INJECTED" and result.summary["reason"] == "EVIDENCE_INCOHERENT"


def test_partial_acquisition_exception_no_guess_close_or_reopen(modules):
    value = case(modules)
    value.kernel.after_open_raise = True
    result = run(value)
    assert result.summary["stage"] == "READER_COLLECTION" and result.summary["reason"] == "OPEN_EXCEPTION"
    assert result.summary["lifetime"] == "UNCONFIRMED" and result.reader_result.unconfirmed_open
    assert len(result.session.unresolved_leases) == 1
    assert result.session.unresolved_leases[0].handle is None and 100 in value.kernel.handles
    assert result.session.counts["CreateFileW"] == 1 and result.session.counts["CloseHandle"] == 0


def test_exception_after_partial_reader_result_keeps_both_live_evidence_objects(modules):
    value = case(modules)
    value.kernel.fail = "CloseHandle"
    original = modules.r.ControlReader.collect

    def fail_after_read(reader, raw):
        original(reader, raw)
        raise RuntimeError("injected exception after partial flow")

    modules.r.ControlReader.collect = fail_after_read
    result = run(value)
    assert result.summary["reason"] == "COLLECTION_EXCEPTION" and result.summary["exception_type"] == "RuntimeError"
    assert result.summary["stage"] == "READER_COLLECTION" and result.summary["lifetime"] == "UNCONFIRMED"
    assert result.reader_result is result.reader.last_result and result.session is result.reader.io
    assert result.session.unresolved_leases[0].close_attempted and result.session.counts["CloseHandle"] == 1


@pytest.mark.parametrize("stage", ["provider", "reader"])
def test_construction_exception_retains_created_session_without_io(modules, stage):
    value = case(modules)
    if stage == "provider":
        value.ffi.size_override["c_void_p"] = 4
    else:
        def fail_constructor(*args): raise ValueError("injected reader constructor failure")
        modules.r.ControlReader = fail_constructor
    result = run(value)
    assert result.summary["reason"] == "COLLECTION_EXCEPTION" and result.summary["exception_type"] == "ValueError"
    assert result.summary["stage"] == ("PROVIDER_CONSTRUCTION" if stage == "provider" else "READER_CONSTRUCTION")
    assert result.summary["lifetime"] == ("NO_SESSION" if stage == "provider" else "NO_ACQUISITIONS")
    assert (result.session is None) is (stage == "provider")
    assert value.kernel.calls == []


def test_single_use_fresh_owner_and_no_retry_after_rejection(modules):
    first, second = case(modules), case(modules)
    one, two = run(first), run(second)
    assert one.session._owner is not two.session._owner and one.session is not two.session
    before = len(first.kernel.calls)
    with pytest.raises(ValueError, match="single-use"): run(first)
    assert first.facade.last_result is one and len(first.kernel.calls) == before
    invalid = case(modules)
    failed = invalid.facade.collect(b"bad json")
    with pytest.raises(ValueError, match="single-use"): run(invalid)
    assert invalid.facade.last_result is failed and invalid.kernel.calls == []


def test_summary_readonly_detached_from_input_live_evidence_and_intake_copy(modules):
    value = case(modules)
    result = run(value)
    original = result.summary.as_dict()
    with pytest.raises(TypeError): result.summary["authority"] = True
    with pytest.raises(TypeError): result.summary["reader"]["counts"]["open"] = 999
    with pytest.raises(AttributeError): result.summary = None
    with pytest.raises(AttributeError): result.summary._items = ()
    intake = result.summary.as_dict()
    intake["expected"]["activation"]["reviews"][0]["path"] = "changed"
    intake["provider"]["api_counts"]["CreateFileW"] = 999
    value.activation["nonce"] = "changed"
    result.reader_result.counts["open"] = 999
    result.session.errors.append({"reason": "post-result caller mutation"})
    assert result.summary.as_dict() == original
    assert json.loads(encode(original)) == original  # Intake representation remains JSON-shaped.


@pytest.mark.parametrize("kind", ["exception", "invalid-digest"])
def test_expected_hash_port_failure_is_pre_io(modules, kind):
    value = case(modules)
    def broken(raw):
        if kind == "exception": raise ValueError("injected hash fault")
        return "not-a-sha256"
    value.facade.sha256 = broken
    result = run(value)
    assert result.summary["stage"] == "EXPECTED_INPUT" and result.session is None
    assert result.summary["reason"] == ("COLLECTION_EXCEPTION" if kind == "exception" else "EXPECTED_DIGEST_INVALID")
    assert value.kernel.calls == [] and value.ffi.trace == []
