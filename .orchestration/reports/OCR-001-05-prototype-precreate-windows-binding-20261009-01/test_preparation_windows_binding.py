"""SOURCE + FAKE ONLY: narrow Windows PRE_CREATE method contract.

Revision prototype-precreate-windows-binding-20261009-01, OCR-001 /05.
Author execution: NOT_RUN. Parent owns source, sole runner and evidence.
No worker package import, DLL binding, process creation or real metadata query.
Fake COMPLETE is not full guard readiness or current Windows observation.
"""

import ast
import builtins
import importlib.util
import json
from pathlib import Path

import pytest


SOURCE_PATH = (Path(__file__).parents[2] / "worker" / "ocr" /
               "preparation_windows_binding.py")
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
R = B + "/prototype-native-runtime-candidate-cpython31210"
LAUNCHER = P + "/.venv/Scripts/python.exe"
PATHS = sorted([
    "C:/", "C:/Dev", P, P + "/.pytest_cache", B,
    P + "/.venv", P + "/.venv/Scripts", LAUNCHER,
])
CYCLE = "fake-windows-01"
SNAPSHOT = "fake-windows-binding:case01"
REF = SNAPSHOT + ":reader"


def load_isolated_module():
    # Load only the explicitly approved source; bypass worker/ocr/__init__.py.
    spec = importlib.util.spec_from_file_location(
        "_ocr001_fake_windows_binding", SOURCE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def binding():
    return load_isolated_module()


def fact(state, value=None, ref=REF):
    return {"state": state, "value": value, "source_ref": ref}


def node(subject, **changes):
    value = {
        "path": subject,
        "kind": "FILE" if subject == LAUNCHER else "DIRECTORY",
        "resolved_path": subject,
        "object_id": "fake-file-id:" + str((PATHS + [R]).index(subject)),
        "reparse": False,
        "hardlink_count": 1 if subject == LAUNCHER else None,
    }
    value.update(changes)
    return value


def winerror(code):
    error = OSError("injected fake Win32 failure")
    error.winerror = code
    return error


class FakeMetadataOps:
    """Integer handles and in-memory scripted outcomes, never native handles."""

    def __init__(self, scripted=None, close_result=True):
        self.scripted = {} if scripted is None else scripted
        self.close_result = close_result
        self.calls = []
        self.counts = {}
        self.handles = {}

    def open(self, path):
        self.calls.append(("open", path))
        ordinal = self.counts.get(path, 0)
        self.counts[path] = ordinal + 1
        if path in self.scripted:
            outcome = self.scripted[path][ordinal]
        elif path == R:
            outcome = winerror(2)
        else:
            outcome = node(path)
        if isinstance(outcome, BaseException):
            raise outcome
        handle = len(self.handles) + 100
        self.handles[handle] = outcome
        return handle

    def inspect(self, handle):
        self.calls.append(("inspect", handle))
        outcome = self.handles[handle]
        if isinstance(outcome, InspectFailure):
            raise outcome.error
        return outcome

    def close(self, handle):
        self.calls.append(("close", handle))
        if isinstance(self.close_result, BaseException):
            raise self.close_result
        return self.close_result


class InspectFailure:
    def __init__(self, error):
        self.error = error


def runtime_payload(**changes):
    value = {
        "executable": LAUNCHER, "implementation": "CPython",
        "version": "3.12.10", "system": "Windows", "machine": "AMD64",
        "pointer_bits": 64,
    }
    value.update(changes)
    return value


def encoded(payload):
    return json.dumps(payload, separators=(",", ":")).encode("ascii")


class FakeRunner:
    def __init__(self, response_changes=None, payload=None, error=None):
        self.response_changes = {} if response_changes is None else response_changes
        self.payload = runtime_payload() if payload is None else payload
        self.error = error
        self.calls = []

    def run(self, request):
        self.calls.append(json.loads(json.dumps(request)))
        if self.error is not None:
            raise self.error
        response = {
            "request": json.loads(json.dumps(request)),
            "stdout": encoded(self.payload), "exit_code": 0,
            "ownership": "CONFIRMED", "termination": "CONFIRMED",
            "output_complete": True, "elapsed_ms": 1, "error_code": None,
        }
        response.update(self.response_changes)
        return response


def collect(binding, ops=None, runner=None, cycle=CYCLE, snapshot=SNAPSHOT):
    ops = FakeMetadataOps() if ops is None else ops
    runner = FakeRunner() if runner is None else runner
    services = binding.FakeWindowsServices(
        binding.Win32MetadataReader(ops), binding.BoundedRuntimeReader(runner))
    result = binding.WindowsPrecreateBinding(services).collect(cycle, snapshot)
    return result, ops, runner


def assert_no_real_authority(result):
    assert set(result) == {
        "binding_id", "stage", "status", "provenance", "live_binding",
        "live_authority", "real_observations", "current_quiescence",
        "current_child_termination", "nodes", "target", "runtime",
        "diagnostics", "calls", "issues", "execute", "admission",
        "cleanup", "partial_candidate",
    }
    assert result["binding_id"] == "ocr31210-precreate-windows-binding-v1-20261009-01"
    assert result["stage"] == "PRE_CREATE"
    assert result["provenance"] == "FAKE_WINDOWS_API_TEST_ONLY"
    assert result["live_binding"] == "UNBOUND"
    assert result["live_authority"] is False
    assert result["real_observations"] is False
    assert result["current_quiescence"] == "UNKNOWN"
    assert result["current_child_termination"] == "UNKNOWN"
    assert result["execute"] is False
    assert result["admission"] is False
    assert result["cleanup"] == "NONE"
    assert result["partial_candidate"] == "KEEP_IF_PRESENT"


def test_default_binding_and_readers_are_inert(binding):
    result = binding.WindowsPrecreateBinding().collect()
    assert_no_real_authority(result)
    assert result["status"] == "DISABLED"
    assert result["calls"] == []
    for reader, arguments in [
        (binding.Win32MetadataReader(), (R, REF)),
        (binding.BoundedRuntimeReader(), (CYCLE, REF)),
    ]:
        outcome = reader.read(*arguments)
        assert outcome["fact"]["state"] == "UNKNOWN"
        assert outcome["fact"]["value"] is None


def test_explicit_fake_seam_construction_invokes_nothing(binding):
    ops, runner = FakeMetadataOps(), FakeRunner()
    metadata = binding.Win32MetadataReader(ops)
    runtime = binding.BoundedRuntimeReader(runner)
    services = binding.FakeWindowsServices(metadata, runtime)
    binding.WindowsPrecreateBinding(services)
    assert ops.calls == runner.calls == []


def test_finite_paths_and_exact_runtime_request(binding):
    assert binding.observation_paths() == PATHS
    assert len(PATHS) == len(set(PATHS)) == 8
    assert R not in binding.observation_paths()
    request = binding.runtime_request(CYCLE)
    assert request == {
        "request_id": "windows-precreate-runtime:" + CYCLE,
        "executable": LAUNCHER,
        "argv": [LAUNCHER, "-I", "-S", "-c", binding.PROBE_CODE],
        "cwd": P, "timeout_ms": 5000, "max_output_bytes": 4096,
    }
    # Mutating a returned list/request must not mutate future fixed requests.
    paths = binding.observation_paths()
    paths.append(R)
    request["argv"].append("--unexpected")
    assert binding.observation_paths() == PATHS
    assert len(binding.runtime_request(CYCLE)["argv"]) == 5


def test_fake_complete_exact_order_and_provenance(binding):
    result, ops, runner = collect(binding)
    assert_no_real_authority(result)
    assert result["status"] == "COMPLETE"
    assert result["issues"] == []
    assert result["nodes"] == [
        {"subject": path, "fact": fact("OBSERVED", node(path),
         SNAPSHOT + ":node-" + str(index))}
        for index, path in enumerate(PATHS)
    ]
    assert result["target"] == fact("MISSING", ref=SNAPSHOT + ":target")
    assert result["runtime"] == fact("OBSERVED", runtime_payload(),
                                     SNAPSHOT + ":runtime")
    expected = [
        *[{"operation": "NODE", "subject": path} for path in PATHS],
        {"operation": "TARGET", "subject": R},
        *[{"operation": "RECHECK_NODE", "subject": path} for path in PATHS],
        {"operation": "RECHECK_TARGET", "subject": R},
        {"operation": "RUNTIME", "subject": "launcher_runtime"},
    ]
    assert result["calls"] == expected
    assert [value for action, value in ops.calls if action == "open"] == (
        PATHS + [R] + PATHS + [R])
    assert len([call for call in ops.calls if call[0] == "close"]) == 16
    assert runner.calls == [binding.runtime_request(CYCLE)]
    assert all(item["fact"]["source_ref"].startswith("fake-windows-binding:")
               for item in result["nodes"])
    assert not any(item["fact"]["source_ref"].startswith("synthetic:")
                   for item in result["nodes"])


@pytest.mark.parametrize("code,state", [(2, "MISSING"), (5, "DENIED"),
                                        (3, "UNKNOWN"), (87, "UNKNOWN")])
def test_metadata_winerror_distinctions_no_retry(binding, code, state):
    ops = FakeMetadataOps({R: [winerror(code)]})
    outcome = binding.Win32MetadataReader(ops).read(R, REF)
    assert set(outcome) == {"fact", "issue"}
    assert outcome["fact"] == fact(state)
    assert ops.calls == [("open", R)]


@pytest.mark.parametrize("path", [
    B + "/windows-wheelhouse", P + "/worker/ocr/requirements-windows.lock",
    B + "/model-cache/official_models", R + "/Scripts/python.exe",
    P + "-lookalike", "C:/Elsewhere", P + "/../Elsewhere",
    P.replace("/", "\\"), "\\\\?\\C:\\Dev", None, 1,
])
def test_metadata_rejects_unapproved_paths_before_seam(binding, path):
    ops = FakeMetadataOps()
    outcome = binding.Win32MetadataReader(ops).read(path, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["issue"] is not None
    assert ops.calls == []


@pytest.mark.parametrize("ref", [None, "", "synthetic:fake", "live:claim",
                                      "fake-windows-binding:\n", "x" * 161])
def test_invalid_reader_provenance_never_invokes_seam(binding, ref):
    ops, runner = FakeMetadataOps(), FakeRunner()
    assert binding.Win32MetadataReader(ops).read(R, ref)["fact"]["state"] == "UNKNOWN"
    assert binding.BoundedRuntimeReader(runner).read(CYCLE, ref)["fact"]["state"] == "UNKNOWN"
    assert ops.calls == runner.calls == []


@pytest.mark.parametrize("change", [
    {"reparse": True}, {"resolved_path": "C:/Elsewhere"},
    {"path": "C:/Elsewhere"}, {"hardlink_count": 2},
])
def test_semantic_link_metadata_is_retained_without_alias_follow(binding, change):
    value = node(LAUNCHER, **change)
    ops = FakeMetadataOps({LAUNCHER: [value]})
    outcome = binding.Win32MetadataReader(ops).read(LAUNCHER, REF)
    assert outcome == {"fact": fact("OBSERVED", value), "issue": "LINK_OR_ALIAS"}
    assert [call for call in ops.calls if call[0] == "open"] == [("open", LAUNCHER)]
    assert ops.calls[-1][0] == "close"


def test_wrong_kind_is_observed_but_blocks(binding):
    value = node(PATHS[0], kind="FILE", hardlink_count=1)
    ops = FakeMetadataOps({PATHS[0]: [value]})
    outcome = binding.Win32MetadataReader(ops).read(PATHS[0], REF)
    assert outcome == {"fact": fact("OBSERVED", value), "issue": "NODE_KIND_MISMATCH"}


@pytest.mark.parametrize("change", [
    {"kind": "DEVICE"}, {"object_id": ""}, {"object_id": 123},
    {"object_id": "fake\nidentity"}, {"reparse": 0},
    {"hardlink_count": True}, {"hardlink_count": "1"},
    {"path": None}, {"resolved_path": 1}, {"extra": "trusted"},
])
def test_malformed_node_never_becomes_observed(binding, change):
    ops = FakeMetadataOps({LAUNCHER: [node(LAUNCHER, **change)]})
    outcome = binding.Win32MetadataReader(ops).read(LAUNCHER, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["fact"]["value"] is None
    assert outcome["issue"] is not None
    assert ops.calls[-1][0] == "close"


@pytest.mark.parametrize("value", [None, [], {}, "node", 1])
def test_non_node_payload_is_closed_and_unknown(binding, value):
    ops = FakeMetadataOps({R: [value]})
    outcome = binding.Win32MetadataReader(ops).read(R, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert ops.calls[-1][0] == "close"


@pytest.mark.parametrize("close_result", [False, 1, None, winerror(5)])
def test_close_failure_discards_otherwise_valid_observation(binding, close_result):
    ops = FakeMetadataOps(close_result=close_result)
    outcome = binding.Win32MetadataReader(ops).read(PATHS[0], REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["issue"] is not None
    assert [action for action, _ in ops.calls] == ["open", "inspect", "close"]


def test_inspect_failure_closes_once_never_proves_absence(binding):
    ops = FakeMetadataOps({R: [InspectFailure(winerror(2))]})
    outcome = binding.Win32MetadataReader(ops).read(R, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert [action for action, _ in ops.calls] == ["open", "inspect", "close"]


@pytest.mark.parametrize("code,state", [(2, "MISSING"), (5, "DENIED"), (3, "UNKNOWN")])
def test_parent_blocker_stops_before_target_and_runtime(binding, code, state):
    result, ops, runner = collect(binding, FakeMetadataOps({PATHS[0]: [winerror(code)]}))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["calls"] == [{"operation": "NODE", "subject": PATHS[0]}]
    assert result["nodes"][0]["fact"]["state"] == state
    assert result["target"]["state"] == "UNKNOWN"
    assert runner.calls == []
    assert ops.calls == [("open", PATHS[0])]


@pytest.mark.parametrize("kind,links", [("DIRECTORY", None), ("FILE", 1)])
def test_present_target_is_collision_even_if_regular(binding, kind, links):
    result, ops, runner = collect(binding, FakeMetadataOps({
        R: [node(R, kind=kind, hardlink_count=links)]}))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["target"]["state"] == "OBSERVED"
    assert result["issues"] == [{"code": "TARGET_COLLISION", "subject": R}]
    assert len([call for call in ops.calls if call[0] == "open"]) == 9
    assert runner.calls == []


@pytest.mark.parametrize("code,state", [(5, "DENIED"), (3, "UNKNOWN")])
def test_target_denial_or_path_not_found_is_never_absence(binding, code, state):
    result, ops, runner = collect(binding, FakeMetadataOps({R: [winerror(code)]}))
    assert result["status"] == "STOPPED"
    assert result["target"]["state"] == state
    assert len([call for call in ops.calls if call[0] == "open"]) == 9
    assert runner.calls == []


@pytest.mark.parametrize("change,issue", [
    ({"reparse": True}, "LINK_OR_ALIAS"),
    ({"resolved_path": "C:/Elsewhere"}, "LINK_OR_ALIAS"),
    ({"kind": "FILE", "hardlink_count": 1}, "NODE_KIND_MISMATCH"),
])
def test_first_ancestor_semantic_blocker_stops_deeper_reads(binding, change, issue):
    result, ops, runner = collect(binding, FakeMetadataOps({
        PATHS[0]: [node(PATHS[0], **change)]}))
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": issue, "subject": PATHS[0]}]
    assert ops.counts == {PATHS[0]: 1}
    assert runner.calls == []


def test_duplicate_file_identity_stops_before_deeper_metadata(binding):
    result, ops, runner = collect(binding, FakeMetadataOps({
        PATHS[1]: [node(PATHS[1], object_id=node(PATHS[0])["object_id"])]}))
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": "LINK_OR_ALIAS", "subject": PATHS[1]}]
    assert list(ops.counts) == PATHS[:2]
    assert runner.calls == []


@pytest.mark.parametrize("second,issue,recheck_state", [
    (node(PATHS[0], object_id="fake-file-id:replacement"), "IDENTITY_CHANGED", "OBSERVED"),
    (winerror(2), "IDENTITY_CHANGED", "MISSING"),
    (winerror(5), "EVIDENCE_DENIED", "DENIED"),
    (winerror(3), "EVIDENCE_UNKNOWN", "UNKNOWN"),
    (None, "METADATA_INVALID", "UNKNOWN"),
])
def test_second_pass_difference_or_uncertainty_preserves_distinctions(
        binding, second, issue, recheck_state):
    result, ops, runner = collect(binding, FakeMetadataOps({
        PATHS[0]: [node(PATHS[0]), second]}))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": issue, "subject": PATHS[0]}]
    recheck_ref = SNAPSHOT + ":recheck-0"
    assert result["nodes"][0]["fact"] == fact("UNKNOWN", ref=recheck_ref)
    assert result["diagnostics"] == [{
        "subject": PATHS[0],
        "prior_fact": fact("OBSERVED", node(PATHS[0]), SNAPSHOT + ":node-0"),
        "recheck_fact": fact(recheck_state, second if recheck_state == "OBSERVED" else None,
                             recheck_ref),
    }]
    assert ops.counts[PATHS[0]] == 2
    assert ops.counts[R] == 1
    assert len([call for call in ops.calls if call[0] == "open"]) == 10
    assert runner.calls == []


@pytest.mark.parametrize("change,issue", [
    ({"reparse": True}, "LINK_OR_ALIAS"),
    ({"resolved_path": "C:/Elsewhere"}, "LINK_OR_ALIAS"),
    ({"kind": "FILE", "hardlink_count": 1}, "NODE_KIND_MISMATCH"),
])
def test_recheck_link_or_kind_blocker_stops_before_deeper_metadata(binding, change, issue):
    result, ops, runner = collect(binding, FakeMetadataOps({
        PATHS[0]: [node(PATHS[0]), node(PATHS[0], **change)]}))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": issue, "subject": PATHS[0]}]
    recheck_ref = SNAPSHOT + ":recheck-0"
    assert result["nodes"][0]["fact"] == fact("UNKNOWN", ref=recheck_ref)
    assert result["diagnostics"] == [{
        "subject": PATHS[0],
        "prior_fact": fact("OBSERVED", node(PATHS[0]), SNAPSHOT + ":node-0"),
        "recheck_fact": fact("OBSERVED", node(PATHS[0], **change), recheck_ref),
    }]
    assert len([call for call in ops.calls if call[0] == "open"]) == 10
    assert runner.calls == []


@pytest.mark.parametrize("second,issue,recheck_state", [
    (node(R), "IDENTITY_CHANGED", "OBSERVED"),
    (winerror(5), "EVIDENCE_DENIED", "DENIED"),
    (winerror(3), "EVIDENCE_UNKNOWN", "UNKNOWN"),
    (None, "METADATA_INVALID", "UNKNOWN"),
])
def test_target_recheck_difference_or_uncertainty_blocks_runtime(
        binding, second, issue, recheck_state):
    result, ops, runner = collect(binding, FakeMetadataOps({R: [winerror(2), second]}))
    assert result["status"] == "STOPPED"
    assert_no_real_authority(result)
    assert result["issues"] == [{"code": issue, "subject": R}]
    recheck_ref = SNAPSHOT + ":recheck-target"
    assert result["target"] == fact("UNKNOWN", ref=recheck_ref)
    assert result["diagnostics"] == [{
        "subject": R,
        "prior_fact": fact("MISSING", ref=SNAPSHOT + ":target"),
        "recheck_fact": fact(recheck_state, second if recheck_state == "OBSERVED" else None,
                             recheck_ref),
    }]
    assert ops.counts[R] == 2
    assert runner.calls == []


def test_runtime_success_narrow_payload_and_one_bound_request(binding):
    runner = FakeRunner()
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert set(outcome) == {"fact", "issue", "diagnostic"}
    assert outcome["fact"] == fact("OBSERVED", runtime_payload())
    assert outcome["issue"] is None
    assert outcome["diagnostic"] in (None, runtime_payload())
    assert runner.calls == [binding.runtime_request(CYCLE)]
    assert set(outcome["fact"]["value"]) == set(runtime_payload())
    assert "prefix" not in outcome["fact"]["value"]
    assert "system_site_packages" not in outcome["fact"]["value"]


@pytest.mark.parametrize("change", [
    {"version": "3.12.14"}, {"implementation": "PyPy"},
    {"machine": "ARM64"}, {"pointer_bits": 32},
    {"system": "Linux"}, {"executable": P + "/other.exe"},
])
def test_typed_runtime_mismatch_retains_observation_and_blocks_wrapper(binding, change):
    payload = runtime_payload(**change)
    runner = FakeRunner(payload=payload)
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"] == fact("OBSERVED", payload)
    assert outcome["issue"] == "RUNTIME_MISMATCH"
    result, _, wrapper_runner = collect(binding, runner=FakeRunner(payload=payload))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": "RUNTIME_MISMATCH", "subject": "launcher_runtime"}]
    assert len(wrapper_runner.calls) == 1


@pytest.mark.parametrize("changes", [
    {"ownership": "UNKNOWN"}, {"termination": "UNKNOWN"},
    {"ownership": "UNKNOWN", "termination": "UNKNOWN"},
    {"output_complete": False}, {"exit_code": None}, {"exit_code": 1},
    {"elapsed_ms": 5001}, {"elapsed_ms": -1}, {"elapsed_ms": True},
    {"exit_code": False}, {"output_complete": 1}, {"error_code": True},
    {"ownership": "OWNED"}, {"termination": True}, {"error_code": 2},
    {"error_code": 87}, {"extra": "approved"},
])
def test_runtime_unproven_partial_or_malformed_result_is_unknown_no_retry(binding, changes):
    runner = FakeRunner(changes)
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["fact"]["value"] is None
    assert outcome["issue"] is not None
    assert len(runner.calls) == 1


def test_unknown_termination_diagnostic_never_becomes_live_fact(binding):
    result, _, runner = collect(binding, runner=FakeRunner({"termination": "UNKNOWN"}))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["runtime"]["state"] == "UNKNOWN"
    assert result["diagnostics"] == [runtime_payload()]
    assert len(runner.calls) == 1


@pytest.mark.parametrize("error", [winerror(5), winerror(2), winerror(3),
                                    RuntimeError("fake runner failure")])
def test_runner_exception_is_denied_or_unknown_never_missing(binding, error):
    runner = FakeRunner(error=error)
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    expected = "DENIED" if getattr(error, "winerror", None) == 5 else "UNKNOWN"
    assert outcome["fact"]["state"] == expected
    assert outcome["fact"]["value"] is None
    assert len(runner.calls) == 1


def test_response_error_five_remains_denied(binding):
    runner = FakeRunner({"error_code": 5})
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"]["state"] == "DENIED"
    assert len(runner.calls) == 1


@pytest.mark.parametrize("key,value", [
    ("request_id", "windows-precreate-runtime:other"),
    ("executable", P + "/other.exe"), ("argv", [LAUNCHER]),
    ("cwd", "C:/Dev"), ("timeout_ms", 5001),
    ("timeout_ms", True), ("max_output_bytes", 4097),
    ("extra", True),
])
def test_runtime_response_must_echo_exact_request(binding, key, value):
    echo = binding.runtime_request(CYCLE)
    echo[key] = value
    runner = FakeRunner({"request": echo})
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["issue"] is not None
    assert runner.calls == [binding.runtime_request(CYCLE)]


@pytest.mark.parametrize("stdout", [
    b"", b"{}", b"[]", b"null", b"not json", b"{\"a\":1}garbage",
    b"\xff", b"\xef\xbb\xbf{}", b"[" * 600 + b"0" + b"]" * 600,
    b"x" * 4097, "{}", bytearray(b"{}"),
    encoded(runtime_payload(pointer_bits=True)),
    encoded(runtime_payload(pointer_bits="64")),
    encoded(runtime_payload(version=None)),
    encoded(runtime_payload(implementation=["CPython"])),
    encoded(runtime_payload(extra="approved")),
    encoded(runtime_payload(version="3.12.10\n")),
    encoded(runtime_payload(executable=LAUNCHER.replace("/", "\\"))),
    b'{"executable":"' + LAUNCHER.encode("ascii") + b'","implementation":"CPython",'
    b'"version":"3.12.14","version":"3.12.10","system":"Windows",'
    b'"machine":"AMD64","pointer_bits":64}',
    encoded(runtime_payload())[:-1] + b',"pointer_bits":NaN}',
    encoded(runtime_payload()).replace(b"CPython", b"CPyth\\u00f6n"),
])
def test_untrusted_stdout_is_bounded_typed_ascii_unique_json(binding, stdout):
    runner = FakeRunner({"stdout": stdout})
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert outcome["fact"]["value"] is None
    assert outcome["issue"] is not None
    assert len(runner.calls) == 1


def test_exact_byte_and_time_limits_are_inclusive(binding):
    stdout = encoded(runtime_payload())
    padded = stdout + b" " * (4096 - len(stdout))
    runner = FakeRunner({"stdout": padded, "elapsed_ms": 5000})
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"] == fact("OBSERVED", runtime_payload())
    assert outcome["issue"] is None
    assert len(runner.calls) == 1


@pytest.mark.parametrize("cycle,snapshot", [
    (None, SNAPSHOT), ("", SNAPSHOT), ("UPPER", SNAPSHOT),
    ("x" * 65, SNAPSHOT), (True, SNAPSHOT), ("bad/cycle", SNAPSHOT),
    (CYCLE, None), (CYCLE, "synthetic:wrong"), (CYCLE, "win32-precreate:wrong"),
    (CYCLE, "fake-windows-binding:\n"),
    (CYCLE, "fake-windows-binding:" + "x" * 140),
])
def test_invalid_wrapper_labels_stop_before_any_seam(binding, cycle, snapshot):
    result, ops, runner = collect(binding, cycle=cycle, snapshot=snapshot)
    assert_no_real_authority(result)
    assert result["status"] == "INPUT_INVALID"
    assert result["calls"] == []
    assert ops.calls == runner.calls == []


def test_exact_service_type_only_no_duck_or_subclass_fallback(binding):
    class DuckServices:
        def __getattr__(self, name):
            raise AssertionError("unexpected foreign-service hook: " + name)

    class ServiceSubclass(binding.FakeWindowsServices):
        pass

    ops, runner = FakeMetadataOps(), FakeRunner()
    for services in [True, {}, DuckServices(), ServiceSubclass(
        binding.Win32MetadataReader(ops), binding.BoundedRuntimeReader(runner))]:
        result = binding.WindowsPrecreateBinding(services).collect(CYCLE, SNAPSHOT)
        assert_no_real_authority(result)
        assert result["status"] == "SERVICES_INVALID"
        assert result["calls"] == []
    assert ops.calls == runner.calls == []


def test_snapshot_local_140_bound_and_bare_prefix(binding):
    # Parent clarified140 as a local seam bound reserving derived-ref space.
    snapshot = "fake-windows-binding:" + "s" * 119
    assert len(snapshot) == 140
    result, ops, runner = collect(binding, snapshot=snapshot)
    assert_no_real_authority(result)
    assert result["status"] == "COMPLETE"
    refs = [item["fact"]["source_ref"] for item in result["nodes"]]
    refs += [result["target"]["source_ref"], result["runtime"]["source_ref"]]
    assert all(ref.startswith("fake-windows-binding:") and len(ref) <= 160 for ref in refs)
    assert ops.counts[R] == 2 and len(runner.calls) == 1
    result, ops, runner = collect(binding, snapshot=snapshot + "s")
    assert result["status"] == "INPUT_INVALID"
    assert ops.calls == runner.calls == []
    result, _, _ = collect(binding, snapshot="fake-windows-binding:")
    assert result["status"] == "COMPLETE"


@pytest.mark.parametrize("handle", [None, True, 0, -1, 2**32 - 1, 2**64 - 1, "fake-handle"])
def test_invalid_open_handle_has_no_inspect_or_close(binding, handle):
    class HandleOps:
        def __init__(self):
            self.calls = []

        def open(self, path):
            self.calls.append(("open", path))
            return handle

        def inspect(self, handle):
            raise AssertionError("invalid handle inspected")

        def close(self, handle):
            raise AssertionError("invalid handle closed")

    ops = HandleOps()
    outcome = binding.Win32MetadataReader(ops).read(R, REF)
    assert outcome == {"fact": fact("UNKNOWN"), "issue": "HANDLE_INVALID"}
    assert ops.calls == [("open", R)]


@pytest.mark.parametrize("key", list(node(LAUNCHER)))
def test_missing_node_key_is_unknown_and_closed(binding, key):
    value = node(LAUNCHER)
    del value[key]
    ops = FakeMetadataOps({LAUNCHER: [value]})
    outcome = binding.Win32MetadataReader(ops).read(LAUNCHER, REF)
    assert outcome == {"fact": fact("UNKNOWN"), "issue": "METADATA_INVALID"}
    assert [action for action, _ in ops.calls] == ["open", "inspect", "close"]


@pytest.mark.parametrize("key", ["request", "stdout", "exit_code", "ownership",
                                "termination", "output_complete", "elapsed_ms", "error_code"])
def test_missing_runtime_response_key_is_unknown(binding, key):
    class MissingFieldRunner(FakeRunner):
        def run(self, request):
            response = super().run(request)
            del response[key]
            return response

    runner = MissingFieldRunner()
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome == {"fact": fact("UNKNOWN"), "issue": "RESULT_INVALID", "diagnostic": None}
    assert len(runner.calls) == 1


def test_readers_copy_inert_payloads_without_retaining_mutable_aliases(binding):
    value = node(LAUNCHER)
    outcome = binding.Win32MetadataReader(FakeMetadataOps({LAUNCHER: [value]})).read(LAUNCHER, REF)
    value["object_id"] = "fake-file-id:mutated-after-read"
    assert outcome["fact"]["value"]["object_id"] == node(LAUNCHER)["object_id"]
    outcome = binding.BoundedRuntimeReader(FakeRunner()).read(CYCLE, REF)
    outcome["diagnostic"]["version"] = "3.12.14"
    assert outcome["fact"]["value"]["version"] == "3.12.10"


def test_wrapper_close_failure_stops_before_next_subject(binding):
    result, ops, runner = collect(binding, FakeMetadataOps(close_result=False))
    assert_no_real_authority(result)
    assert result["status"] == "STOPPED"
    assert result["issues"] == [{"code": "HANDLE_CLOSE_UNCONFIRMED", "subject": PATHS[0]}]
    assert result["nodes"][0]["fact"]["state"] == "UNKNOWN"
    assert len(result["calls"]) == 1
    assert ops.counts == {PATHS[0]: 1}
    assert runner.calls == []


def test_unclosed_fake_handle_blocks_later_reader_open(binding):
    ops = FakeMetadataOps(close_result=False)
    reader = binding.Win32MetadataReader(ops)
    first = reader.read(PATHS[0], REF)
    assert first["issue"] == "HANDLE_CLOSE_UNCONFIRMED"
    calls = list(ops.calls)
    second = reader.read(PATHS[1], REF)
    assert second["fact"]["state"] == "UNKNOWN"
    assert second["issue"] == "HANDLE_CLOSE_UNCONFIRMED"
    assert ops.calls == calls


def test_hostile_exception_attribute_is_unknown_without_follow_on(binding):
    class HostileError(Exception):
        def __getattribute__(self, name):
            if name == "winerror":
                raise RuntimeError("fake exception attribute failed")
            return super().__getattribute__(name)

    error = HostileError("fake failure")
    ops = FakeMetadataOps({R: [error]})
    outcome = binding.Win32MetadataReader(ops).read(R, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert ops.calls == [("open", R)]
    runner = FakeRunner(error=error)
    outcome = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert outcome["fact"]["state"] == "UNKNOWN"
    assert len(runner.calls) == 1


def test_ascii_path_case_is_not_a_new_object_identity(binding):
    # Accepted Node semantics compare paths case-insensitively. IDs remain
    # opaque and exact; changing only path spelling must not change identity.
    path = PATHS[1]
    second = node(path, path=path.lower(), resolved_path=path.lower())
    result, ops, runner = collect(binding, FakeMetadataOps({path: [node(path), second]}))
    assert_no_real_authority(result)
    assert result["status"] == "COMPLETE"
    assert result["issues"] == []
    assert ops.counts[path] == 2 and len(runner.calls) == 1


@pytest.mark.parametrize("change", [
    {"path": "C:\\Dev\\qa-visual-automation"},
    {"resolved_path": "C:/Dev/../Elsewhere"},
    {"resolved_path": "C:/CON/file"},
])
def test_noncanonical_node_path_is_metadata_invalid(binding, change):
    ops = FakeMetadataOps({LAUNCHER: [node(LAUNCHER, **change)]})
    result = binding.Win32MetadataReader(ops).read(LAUNCHER, REF)
    assert result == {"fact": fact("UNKNOWN"), "issue": "METADATA_INVALID"}
    assert ops.calls[-1][0] == "close"


@pytest.mark.parametrize("payload", [None, [], "reply", True])
def test_runtime_non_dict_response_is_unknown(binding, payload):
    class MalformedRunner(FakeRunner):
        def run(self, request):
            self.calls.append(request)
            return payload

    runner = MalformedRunner()
    result = binding.BoundedRuntimeReader(runner).read(CYCLE, REF)
    assert result == {"fact": fact("UNKNOWN"), "issue": "RESULT_INVALID", "diagnostic": None}
    assert len(runner.calls) == 1


@pytest.mark.parametrize("stdout,exit_code,seconds,eof_result,expected_complete", [
    (encoded(runtime_payload()), 0, 0.001, b"", True),
    (b"x" * 5000, None, 0.001, b"", False),
    (encoded(runtime_payload()), None, 5.0001, b"", True),
    (b"", 0, 0.001, None, False),
    (b"", 0, 0.001, False, False),
    (b"", 0, 0.001, 0, False),
    (b"", 0, 0.001, "", False),
    (b"", 0, 0.001, bytearray(b""), False),
    (b"", 0, 0.001, b"xx", False),
    (b"", 0, 0.001, b"", True),
])
def test_injected_popen_backend_is_bounded_unproven_and_latched(
        binding, stdout, exit_code, seconds, eof_result, expected_complete):
    # All dependencies below are in-memory stubs. Thread.start invokes a
    # callback synchronously; clock values are supplied literals, never time.
    class Stream:
        def __init__(self):
            self.index = 0
            self.read_sizes = []
            self.closed = False

        def read(self, size):
            self.read_sizes.append(size)
            if self.index >= len(stdout):
                return eof_result
            chunk = stdout[self.index:self.index + size]
            self.index += len(chunk)
            return chunk

        def close(self):
            self.closed = True

    class Child:
        def __init__(self):
            self.stdout = Stream()

        def poll(self):
            return exit_code

    class ProcessApi:
        DEVNULL, PIPE, STDOUT = "fake-devnull", "fake-pipe", "fake-stderr"

        def __init__(self):
            self.calls = []
            self.child = Child()

        def Popen(self, argv, **kwargs):
            self.calls.append((argv, kwargs))
            return self.child

    class ThreadApi:
        def __init__(self):
            self.joins = []
            self.creations = []

        def Thread(self, target, daemon):
            self.creations.append(daemon)
            outer = self

            class SynchronousCallback:
                def start(self):
                    target()

                def join(self, timeout):
                    outer.joins.append(timeout)

                def is_alive(self):
                    return False

            return SynchronousCallback()

    class ClockApi:
        def __init__(self):
            self.values = iter([0.0, 0.0, seconds])
            self.calls = 0

        def monotonic(self):
            self.calls += 1
            return next(self.values)

    process_api, thread_api, clock_api = ProcessApi(), ThreadApi(), ClockApi()
    backend = binding._PopenRuntimeOps(process_api, thread_api, clock_api)
    assert process_api.calls == [] and clock_api.calls == 0
    request = binding.runtime_request(CYCLE)
    response = backend.run(request)
    assert response["request"] == request
    assert response["ownership"] == response["termination"] == "UNKNOWN"
    assert response["stdout"] == stdout[:4097]
    assert response["output_complete"] is expected_complete
    assert len(response["stdout"]) <= 4097
    assert set(process_api.child.stdout.read_sizes) == {1}
    assert process_api.calls == [(request["argv"], {
        "executable": LAUNCHER, "cwd": P, "stdin": "fake-devnull",
        "stdout": "fake-pipe", "stderr": "fake-stderr", "shell": False,
        "close_fds": True, "creationflags": 0x08000000,
    })]
    assert thread_api.creations == [True]
    assert thread_api.joins == [5.0]
    if seconds > 5:
        assert response["elapsed_ms"] > 5000
    if len(stdout) > 4096:
        assert response["output_complete"] is False
    assert backend.pending is not None
    calls_before = clock_api.calls
    repeated = backend.run(request)
    assert repeated["ownership"] == repeated["termination"] == "UNKNOWN"
    assert len(process_api.calls) == 1 and clock_api.calls == calls_before
    assert repeated["stdout"] == b""


def test_pure_live_gate_always_raises_without_grant(binding):
    for packet in (None, False, True, {}, {"approved": True}, "caller-grant"):
        with pytest.raises(binding.LiveBindingUnbound):
            binding._require_live_packet(packet)


@pytest.mark.parametrize("failure_at", ["constructor", "start"])
def test_injected_thread_failure_retains_child_and_consumed_attempt(binding, failure_at):
    child = object()  # Pure identity token; no actual child or process handle.

    class ProcessApi:
        DEVNULL, PIPE, STDOUT = "fake-devnull", "fake-pipe", "fake-stderr"

        def __init__(self):
            self.calls = 0

        def Popen(self, *args, **kwargs):
            self.calls += 1
            return child

    class ClockApi:
        def monotonic(self):
            return 0.0

    class ThreadApi:
        def Thread(self, *args, **kwargs):
            if failure_at == "constructor":
                raise RuntimeError("fake thread construction failure")

            class FailedStart:
                def start(self):
                    raise RuntimeError("fake thread start failure")

            return FailedStart()

    process_api = ProcessApi()
    backend = binding._PopenRuntimeOps(process_api, ThreadApi(), ClockApi())
    request = binding.runtime_request(CYCLE)
    response = backend.run(request)
    assert response["ownership"] == response["termination"] == "UNKNOWN"
    assert response["output_complete"] is False
    assert response["exit_code"] is None
    assert backend.pending[0] is child
    assert backend.attempted is True
    backend.run(request)
    assert process_api.calls == 1


def test_foreign_reader_or_reader_subclass_has_no_wrapper_fallback(binding):
    class ForeignReader:
        def read(self, *args):
            raise AssertionError("foreign reader invoked")

    class MetadataSubclass(binding.Win32MetadataReader):
        def read(self, *args):
            raise AssertionError("reader subclass invoked")

    pairs = [
        (ForeignReader(), binding.BoundedRuntimeReader(FakeRunner())),
        (binding.Win32MetadataReader(FakeMetadataOps()), ForeignReader()),
        (MetadataSubclass(FakeMetadataOps()), binding.BoundedRuntimeReader(FakeRunner())),
    ]
    for metadata, runtime in pairs:
        services = binding.FakeWindowsServices(metadata, runtime)
        result = binding.WindowsPrecreateBinding(services).collect(CYCLE, SNAPSHOT)
        assert_no_real_authority(result)
        assert result["status"] == "SERVICES_INVALID"
        assert result["calls"] == []


def test_import_and_default_never_import_observation_dependencies(monkeypatch):
    original_import = builtins.__import__
    blocked = {"worker", "ctypes", "subprocess", "threading", "time", "os",
               "platform", "winreg", "multiprocessing", "socket"}

    def guarded_import(name, *args, **kwargs):
        if name.split(".")[0] in blocked:
            raise AssertionError("forbidden observation import: " + name)
        return original_import(name, *args, **kwargs)

    def forbidden_open(*args, **kwargs):
        raise AssertionError("unexpected source observation file open")

    # Source loading is the only file read; the tested module has only json
    # at module level. Guard intercepts even cached forbidden imports.
    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", guarded_import)
        patch.setattr(builtins, "open", forbidden_open)
        module = load_isolated_module()
        result = module.WindowsPrecreateBinding().collect()
        module.Win32MetadataReader().read(R, REF)
        module.BoundedRuntimeReader().read(CYCLE, REF)
        fake_result, _, _ = collect(module)
    assert_no_real_authority(result)
    assert result["status"] == "DISABLED"
    assert_no_real_authority(fake_result)
    assert fake_result["status"] == "COMPLETE"


def test_source_native_methods_exist_but_real_imports_are_gated():
    text = SOURCE_PATH.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports = [statement for statement in tree.body
               if isinstance(statement, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1
    assert isinstance(imports[0], ast.Import)
    assert [alias.name for alias in imports[0].names] == ["json"]
    classes = {statement.name: statement for statement in tree.body
               if isinstance(statement, ast.ClassDef)}
    assert "_CtypesWin32Ops" in classes
    assert "_PopenRuntimeOps" in classes
    constructor = next(item for item in classes["_CtypesWin32Ops"].body
                       if isinstance(item, ast.FunctionDef) and item.name == "__init__")
    prototypes = [item for item in constructor.body if isinstance(item, ast.Assign)
                  and any(isinstance(target, ast.Attribute) and target.attr in ("argtypes", "restype")
                          for target in item.targets)]
    assert prototypes
    first_prototype = min(item.lineno for item in prototypes)
    checked_sizes = {}
    for guard in (item for item in constructor.body if isinstance(item, ast.If)):
        if not any(isinstance(item, ast.Raise) for item in guard.body):
            continue
        for comparison in (item for item in ast.walk(guard.test) if isinstance(item, ast.Compare)):
            left = comparison.left
            if not (isinstance(left, ast.Call) and isinstance(left.func, ast.Attribute)
                    and left.func.attr == "sizeof" and len(left.args) == 1
                    and len(comparison.ops) == 1 and isinstance(comparison.ops[0], ast.NotEq)
                    and len(comparison.comparators) == 1):
                continue
            argument = left.args[0]
            name = argument.id if isinstance(argument, ast.Name) else (
                argument.attr if isinstance(argument, ast.Attribute) else None)
            checked_sizes[name] = ast.literal_eval(comparison.comparators[0])
            assert guard.lineno < first_prototype
    assert checked_sizes == {"c_void_p": 8, "FileInformation": 52, "FileIdInformation": 24}
    metadata_source = ast.get_source_segment(text, classes["_CtypesWin32Ops"])
    for method in ("CreateFileW", "GetFileInformationByHandle",
                   "GetFileInformationByHandleEx", "GetFinalPathNameByHandleW",
                   "CloseHandle", "FILE_ID_INFO"):
        assert method in metadata_source
    api_calls = [item for item in ast.walk(classes["_CtypesWin32Ops"])
                 if isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute)]
    assert {"CreateFileW", "GetFileInformationByHandle", "GetFileInformationByHandleEx",
            "GetFinalPathNameByHandleW", "CloseHandle"} <= {item.func.attr for item in api_calls}
    file_id_call = next(item for item in api_calls if item.func.attr == "GetFileInformationByHandleEx")
    assert ast.literal_eval(file_id_call.args[1]) == 18  # FileIdInfo, no legacy fallback.
    open_call = next(item for item in api_calls if item.func.attr == "CreateFileW")
    assert ast.literal_eval(open_call.args[1]) == 0x80  # FILE_READ_ATTRIBUTES.
    assert ast.literal_eval(open_call.args[4]) == 3  # OPEN_EXISTING, never CREATE.
    flags = open_call.args[5]
    assert isinstance(flags, ast.BinOp) and isinstance(flags.op, ast.BitOr)
    assert {ast.literal_eval(flags.left), ast.literal_eval(flags.right)} == {0x02000000, 0x00200000}
    runtime_source = ast.get_source_segment(text, classes["_PopenRuntimeOps"])
    assert "Popen" in runtime_source
    assert "UNKNOWN" in runtime_source
    gate = next(statement for statement in tree.body
                if isinstance(statement, ast.FunctionDef)
                and statement.name == "_require_live_packet")
    executable = [statement for statement in gate.body
                  if not (isinstance(statement, ast.Expr)
                          and isinstance(statement.value, ast.Constant)
                          and isinstance(statement.value.value, str))]
    assert len(executable) == 1 and isinstance(executable[0], ast.Raise)
    error = executable[0].exc
    assert ((isinstance(error, ast.Call) and isinstance(error.func, ast.Name)
             and error.func.id == "LiveBindingUnbound")
            or (isinstance(error, ast.Name) and error.id == "LiveBindingUnbound"))
    for function in (item for item in ast.walk(tree)
                     if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))):
        real_imports = [statement for statement in function.body
                        if isinstance(statement, ast.Import)
                        and any(alias.name in {"ctypes", "subprocess", "threading", "time"}
                                for alias in statement.names)]
        if real_imports:
            assert any(isinstance(statement, ast.Expr)
                       and isinstance(statement.value, ast.Call)
                       and isinstance(statement.value.func, ast.Name)
                       and statement.value.func.id == "_require_live_packet"
                       and statement.lineno < min(i.lineno for i in real_imports)
                       for statement in function.body)
    # Probe stays narrow, with no path discovery or creation/installation.
    probe_assignment = next(statement for statement in tree.body
                            if isinstance(statement, ast.Assign)
                            and any(isinstance(target, ast.Name) and target.id == "PROBE_CODE"
                                    for target in statement.targets))
    probe = ast.literal_eval(probe_assignment.value)
    assert "prefix" not in probe and "site_packages" not in probe
    assert not any(token in probe for token in ("pip", "venv", "walk(", "listdir("))
