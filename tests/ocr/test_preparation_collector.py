"""Independent PRE_CREATE replay tests; synthetic data only, author NOT_RUN.

Revision prototype-precreate-collector-20261009-01. Requested
gpt-6.1-sol/high; actual unverified. Parent owns the sole test cycle.
Only this NEW test file is claimed. No worker/native package import occurs.
"""

import ast
import builtins
from copy import deepcopy
import importlib.util
import io
from pathlib import Path
import sys
import types

import pytest


ROOT = Path(__file__).parents[2]
GUARD_FILE = ROOT / "worker" / "ocr" / "preparation_guard.py"
COLLECTOR_FILE = ROOT / "worker" / "ocr" / "preparation_collector.py"
PACKAGE = "_synthetic_ocr31210_precreate_tests"
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
R = B + "/prototype-native-runtime-candidate-cpython31210"
CYCLE = "synthetic-collector.01"
SNAPSHOT = "synthetic:collector-pre"
COLLECTOR_ID = "ocr31210-precreate-collector-v1-20261009-01"
CONTRACT_ID = "ocr31210-preparation-guard-v1-20261009-01"
CANDIDATE_ID = "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1"
SCOPE = "SYNTHETIC_TRANSPORT_REPLAY_ONLY"
PATHS = {
    "project": P, "candidate": R, "launcher": P + "/.venv/Scripts/python.exe",
    "candidate_python": R + "/Scripts/python.exe",
    "wheelhouse": B + "/windows-wheelhouse",
    "lock": P + "/worker/ocr/requirements-windows.lock",
    "wheel_manifest": B + "/windows-wheel-manifest.json",
    "model_root": B + "/model-cache/official_models",
    "paddlex_cache": R + "/cache/paddlex", "paddle_cache": R + "/cache/paddle",
    "scratch": R + "/scratch",
}
BASELINE = {
    "profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
    "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
    "qualification_platform": "Windows-AMD64-CPython3.12.14",
}
LOCK = {
    "sha256": "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6",
    "byte_size": 7299, "requirement_count": 74,
}
WHEEL = {
    "manifest_sha256": "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61",
    "artifact_count": 74, "aggregate_bytes": 220256232, "comparison_mismatches": [],
}


def finite_nodes():
    """Section4 oracle; never take subjects/constants from the implementation."""
    nodes = {}
    # wheel_manifest's parent is B; lock's parent is P/worker/ocr.
    for directory in (B, P + "/.venv/Scripts", B + "/windows-wheelhouse", P + "/worker/ocr"):
        nodes["C:/"] = "DIRECTORY"
        components = directory[3:].split("/")
        for count in range(1, len(components) + 1):
            nodes["C:/" + "/".join(components[:count])] = "DIRECTORY"
    for path in (PATHS["launcher"], PATHS["lock"], PATHS["wheel_manifest"]):
        nodes[path] = "FILE"
    return dict(sorted(nodes.items()))


NODES = finite_nodes()
SUBJECTS = [("TARGET", R)] + [("NODE", path) for path in NODES] + [
    ("LAUNCHER_RUNTIME", "pre.launcher_runtime"), ("QUIESCENCE", "pre.quiescence"),
    ("LOCK_PIN", "pre.lock_pin"), ("WHEEL_PIN", "pre.wheel_pin"),
]


def requests(cycle=CYCLE, snapshot=SNAPSHOT):
    return [{
        "collector_id": COLLECTOR_ID, "evidence_scope": SCOPE,
        "contract_id": CONTRACT_ID, "candidate_id": CANDIDATE_ID,
        "cycle_id": cycle, "snapshot_ref": snapshot, "ordinal": i,
        "operation": operation, "subject": subject,
    } for i, (operation, subject) in enumerate(SUBJECTS)]


def unknown():
    return {"state": "UNKNOWN", "value": None, "source_ref": None}


def absent(state="MISSING", ref="synthetic:absence"):
    return {"state": state, "value": None, "source_ref": ref}


def observed(value, ref="synthetic:observation"):
    return {"state": "OBSERVED", "value": deepcopy(value), "source_ref": ref}


def node(path, kind, identity):
    return {"path": path, "kind": kind, "resolved_path": path,
            "object_id": identity, "reparse": False,
            "hardlink_count": 1 if kind == "FILE" else None}


def transcript(cycle=CYCLE, snapshot=SNAPSHOT):
    values = {"TARGET": absent(), "LAUNCHER_RUNTIME": observed({
        "executable": PATHS["launcher"], "implementation": "CPython",
        "version": "3.12.10", "system": "Windows", "machine": "AMD64",
        "pointer_bits": 64, "prefix": P + "/.venv",
        "base_prefix": "C:/Synthetic/Python31210", "system_site_packages": False,
    }), "QUIESCENCE": observed(True), "LOCK_PIN": observed(LOCK), "WHEEL_PIN": observed(WHEEL)}
    result = []
    for request in requests(cycle, snapshot):
        if request["operation"] == "NODE":
            fact = observed(node(request["subject"], NODES[request["subject"]],
                                 "fake-node-%02d" % request["ordinal"]))
        else:
            fact = deepcopy(values[request["operation"]])
        result.append({"request": request, "fact": fact})
    return result


def expected_facts(accepted, cycle=CYCLE, snapshot=SNAPSHOT):
    data = {
        "contract_id": CONTRACT_ID, "candidate_id": CANDIDATE_ID, "cycle_id": cycle,
        "paths": deepcopy(PATHS), "baseline": deepcopy(BASELINE),
        "pre": {"cycle_id": cycle, "snapshot_ref": snapshot,
                "nodes": [{"subject": path, "fact": unknown()} for path in NODES],
                "target": unknown(), "launcher_runtime": unknown(), "quiescence": unknown(),
                "lock_pin": unknown(), "wheel_pin": unknown()},
        "created": None, "installed": None,
    }
    for response in accepted:
        request = response["request"]
        if request["operation"] == "NODE":
            for record in data["pre"]["nodes"]:
                if record["subject"] == request["subject"]:
                    record["fact"] = deepcopy(response["fact"])
        else:
            field = "target" if request["operation"] == "TARGET" else request["subject"][4:]
            data["pre"][field] = deepcopy(response["fact"])
    return data


def load_file(name, path, monkeypatch):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    # Direct source execution avoids package __init__ and bytecode/cache writes.
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), module.__dict__)
    return module


@pytest.fixture
def modules(monkeypatch):
    before = {name: value for name, value in sys.modules.items()
              if name == "worker" or name.startswith("worker.")}
    package = types.ModuleType(PACKAGE)
    package.__path__ = []
    monkeypatch.setitem(sys.modules, PACKAGE, package)
    guard = load_file(PACKAGE + ".preparation_guard", GUARD_FILE, monkeypatch)
    collector = load_file(PACKAGE + ".preparation_collector", COLLECTOR_FILE, monkeypatch)
    after = {name: value for name, value in sys.modules.items()
             if name == "worker" or name.startswith("worker.")}
    assert after == before
    assert collector.evaluate_preparation is guard.evaluate_preparation
    return collector, guard


def collect(module, responses, cycle=CYCLE, snapshot=SNAPSHOT):
    return module.collect_precreate(cycle, snapshot, transport=module.SyntheticTransport(responses))


def assert_result(result, guard, status, mode="SYNTHETIC_ONLY", issue=None):
    assert set(result) == {
        "collector_id", "stage", "mode", "status", "evidence_scope", "live_binding",
        "live_authority", "real_observations", "current_quiescence", "current_child_termination",
        "facts", "plan", "requests", "responses", "issues",
    }
    assert result["collector_id"] == COLLECTOR_ID
    assert result["stage"] == "PRE_CREATE"
    assert result["status"] == status
    assert result["mode"] == mode
    assert result["evidence_scope"] == SCOPE
    assert result["live_binding"] == "UNBOUND"
    assert result["live_authority"] is False
    assert result["real_observations"] is False
    assert result["current_quiescence"] == "UNKNOWN"
    assert result["current_child_termination"] == "UNKNOWN"
    assert result["issues"] == ([] if issue is None else [{"code": issue[0], "subject": issue[1]}])
    before = deepcopy(result["facts"])
    assert result["plan"] == guard.evaluate_preparation("PRE_CREATE", result["facts"])
    assert result["facts"] == before
    for field in ("execute", "registered", "qualified", "available", "admission"):
        assert result["plan"][field] is False
    assert result["plan"]["cleanup"] == "NONE"
    assert result["plan"]["partial_candidate"] == "KEEP_IF_PRESENT"


def index_of(subject):
    return next(i for i, (_, path) in enumerate(SUBJECTS) if path == subject)


def test_exact_independent_finite_requests_and_fresh_copies(modules):
    module, _ = modules
    want = requests()
    assert len(want) == 18
    assert module.precreate_requests(CYCLE, SNAPSHOT) == want
    assert list(NODES) == sorted(NODES)
    assert PATHS["model_root"] not in [item["subject"] for item in want]
    actual = module.precreate_requests(CYCLE, SNAPSHOT)
    actual[0]["subject"] = "synthetic:tampered"
    actual.pop()
    assert module.precreate_requests(CYCLE, SNAPSHOT) == want


def test_complete_replay_exact_facts_and_literal_plan(modules):
    module, guard = modules
    evidence = transcript()
    result = collect(module, evidence)
    assert_result(result, guard, "COMPLETE")
    assert result["facts"] == expected_facts(evidence)
    assert result["requests"] == requests()
    assert result["responses"] == evidence
    assert result["facts"]["pre"]["quiescence"]["value"] is True
    assert result["facts"]["created"] is None and result["facts"]["installed"] is None
    assert result["plan"] == {
        "contract_id": CONTRACT_ID, "candidate_id": CANDIDATE_ID, "stage": "PRE_CREATE",
        "verdict": "PLAN_CREATE", "reasons": [],
        "next_step": "CREATE_REQUIRES_SEPARATE_PACKET",
        "evidence_scope": "CALLER_SUPPLIED_CONSISTENCY_ONLY", "execute": False,
        "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT", "registered": False,
        "qualified": False, "available": False, "admission": False,
    }


def test_defaults_missing_transport_and_construction_do_not_evaluate(modules, monkeypatch):
    module, guard = modules
    def forbidden(*args, **kwargs):
        raise AssertionError("Construction must be inert")
    with monkeypatch.context() as context:
        context.setattr(module, "evaluate_preparation", forbidden)
        default = module.PreCreateCollector()
        fake = module.SyntheticTransport(transcript())
        enabled = module.PreCreateCollector(fake)
    for result in (default.collect(), module.collect_precreate(),
                   module.collect_precreate(CYCLE, SNAPSHOT)):
        assert_result(result, guard, "DISABLED", "DISABLED", ("TRANSPORT_REQUIRED", "transport"))
        assert result["requests"] == result["responses"] == []
        assert result["facts"] is None
    assert enabled.collect(CYCLE, SNAPSHOT) == module.collect_precreate(CYCLE, SNAPSHOT, transport=fake)


class Hostile:
    def __getattribute__(self, name):
        raise AssertionError("Caller attribute hook reached")
    def __bool__(self):
        raise AssertionError("Caller boolean hook reached")
    def __iter__(self):
        raise AssertionError("Caller iteration hook reached")
    def __len__(self):
        raise AssertionError("Caller length hook reached")
    def __eq__(self, other):
        raise AssertionError("Caller comparison hook reached")
    def __call__(self, *args, **kwargs):
        raise AssertionError("Caller callable reached")
    def __deepcopy__(self, memo):
        raise AssertionError("Caller copy hook reached")


def test_bad_transport_duck_callable_bool_and_subclass_never_accessed(modules):
    module, guard = modules
    class FakeSubclass(module.SyntheticTransport):
        def __getattribute__(self, name):
            raise AssertionError("Transport subclass accessed")
    class Duck:
        def collect(self, *args, **kwargs):
            raise AssertionError("Duck callback invoked")
        def send(self, *args, **kwargs):
            raise AssertionError("Duck callback invoked")
    for transport in (True, False, 1, [], {}, Hostile(), Duck(), FakeSubclass([])):
        result = module.collect_precreate(CYCLE, SNAPSHOT, transport=transport)
        assert_result(result, guard, "TRANSPORT_INVALID", "DISABLED", ("TRANSPORT_INVALID", "transport"))
        assert result["requests"] == result["responses"] == []
        assert result["facts"] is None


@pytest.mark.parametrize("cycle,snapshot", [
    (None, SNAPSHOT), (False, SNAPSHOT), (1, SNAPSHOT), ([], SNAPSHOT),
    ("", SNAPSHOT), ("Bad", SNAPSHOT), ("_bad", SNAPSHOT), ("a" * 65, SNAPSHOT),
    ("a/b", SNAPSHOT), ("a\n", SNAPSHOT), (CYCLE, None), (CYCLE, False),
    (CYCLE, ""), (CYCLE, "host:pre"), (CYCLE, "Synthetic:pre"),
    (CYCLE, "synthetic:" + "x" * 151), (CYCLE, "synthetic:\u2603"),
], ids=["bad-label-%02d" % i for i in range(17)])
def test_invalid_labels_no_requests(modules, cycle, snapshot):
    module, guard = modules
    assert module.precreate_requests(cycle, snapshot) is None
    result = collect(module, [], cycle, snapshot)
    assert_result(result, guard, "INPUT_INVALID", issue=("INPUT_INVALID", "input"))
    assert result["facts"] is None
    assert result["requests"] == result["responses"] == []


def test_hostile_labels_do_not_trigger_hooks(modules):
    module, guard = modules
    for cycle, snapshot in ((Hostile(), SNAPSHOT), (CYCLE, Hostile())):
        assert module.precreate_requests(cycle, snapshot) is None
        assert_result(collect(module, [], cycle, snapshot), guard, "INPUT_INVALID",
                      issue=("INPUT_INVALID", "input"))


@pytest.mark.parametrize("cycle,snapshot", [
    ("0", "synthetic:pre"), ("a" + "._-09" * 12 + "abc", "synthetic:" + "x" * 150),
    (CYCLE, "synthetic:"),
])
def test_valid_label_boundaries_follow_agreed_prefix_contract(modules, cycle, snapshot):
    module, guard = modules
    assert module.precreate_requests(cycle, snapshot) == requests(cycle, snapshot)
    evidence = transcript(cycle, snapshot)
    result = collect(module, evidence, cycle, snapshot)
    assert_result(result, guard, "COMPLETE")
    assert result["facts"] == expected_facts(evidence, cycle, snapshot)


@pytest.mark.parametrize("length", range(len(SUBJECTS)))
def test_every_short_prefix_preserves_unknown_rest_and_attempted_missing_request(modules, length):
    module, guard = modules
    evidence = transcript()[:length]
    result = collect(module, evidence)
    assert_result(result, guard, "PARTIAL", issue=("RESPONSE_MISSING", SUBJECTS[length][1]))
    assert result["requests"] == requests()[:length + 1]
    assert result["responses"] == evidence
    assert result["facts"] == expected_facts(evidence)
    assert result["plan"]["verdict"] == "BLOCKED"
    assert {reason["code"] for reason in result["plan"]["reasons"]} == {"EVIDENCE_UNKNOWN"}


@pytest.mark.parametrize("subject,state,code", [
    (R, "DENIED", "EVIDENCE_DENIED"), (R, "UNKNOWN", "EVIDENCE_UNKNOWN"),
    ("C:/Dev", "DENIED", "EVIDENCE_DENIED"), ("C:/Dev", "UNKNOWN", "EVIDENCE_UNKNOWN"),
    ("C:/Dev", "MISSING", "EVIDENCE_MISSING"),
    ("pre.wheel_pin", "UNKNOWN", "EVIDENCE_UNKNOWN"),
    ("pre.launcher_runtime", "MISSING", "EVIDENCE_MISSING"),
])
def test_semantic_states_stop_and_preserve_accepted_blocker(modules, subject, state, code):
    module, guard = modules
    evidence = transcript()
    index = index_of(subject)
    evidence[index]["fact"] = absent(state, None if state in ("UNKNOWN", "DENIED") else "synthetic:missing")
    result = collect(module, evidence)
    assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", subject))
    assert result["requests"] == requests()[:index + 1]
    assert result["responses"] == evidence[:index + 1]
    assert result["facts"] == expected_facts(evidence[:index + 1])
    reason_subject = "pre.target" if subject == R else subject
    assert {"code": code, "subject": reason_subject} in result["plan"]["reasons"]


def test_target_observed_is_collision_not_missing(modules):
    module, guard = modules
    evidence = transcript()
    evidence[0]["fact"] = observed(node(R, "DIRECTORY", "fake-collision"))
    result = collect(module, evidence)
    assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", R))
    assert result["facts"] == expected_facts(evidence[:1])
    assert {"code": "TARGET_COLLISION", "subject": "pre.target"} in result["plan"]["reasons"]
    assert len(result["requests"]) == len(result["responses"]) == 1


@pytest.mark.parametrize("field,value", [
    ("collector_id", "wrong"), ("evidence_scope", "LIVE"), ("contract_id", "wrong"),
    ("candidate_id", BASELINE["profile_id"]), ("cycle_id", "other"),
    ("snapshot_ref", "synthetic:other"), ("ordinal", 1), ("ordinal", False),
    ("operation", "NODE"), ("subject", R.upper()), ("subject", PATHS["model_root"]),
])
def test_exact_request_bindings_not_casefolded_or_bool_equal(modules, field, value):
    module, guard = modules
    evidence = transcript()
    evidence[0]["request"][field] = value
    result = collect(module, evidence)
    assert_result(result, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", R))
    assert result["requests"] == requests()[:1]
    assert result["responses"] == evidence[:1]
    assert result["facts"] == expected_facts([])


@pytest.mark.parametrize("edit", ["extra-envelope", "missing-fact", "extra-request", "missing-request-key",
                                      "extra-fact", "empty-state", "nonenum-state", "null-missing-ref",
                                      "missing-value", "bad-ref", "empty-ref", "unknown-with-value"])
def test_malformed_response_retained_but_not_adopted(modules, edit):
    module, guard = modules
    evidence = transcript()
    index = index_of("C:/Dev")
    response = evidence[index]
    if edit == "extra-envelope":
        response["trusted"] = True
    elif edit == "missing-fact":
        del response["fact"]
    elif edit == "extra-request":
        response["request"]["live_authority"] = True
    elif edit == "missing-request-key":
        del response["request"]["contract_id"]
    elif edit == "extra-fact":
        response["fact"]["verified"] = True
    elif edit == "empty-state":
        response["fact"]["state"] = ""
    elif edit == "nonenum-state":
        response["fact"]["state"] = ["OBSERVED"]
    elif edit == "null-missing-ref":
        response["fact"] = absent(ref=None)
    elif edit == "missing-value":
        del response["fact"]["value"]
    elif edit == "bad-ref":
        response["fact"]["source_ref"] = "real:receipt"
    elif edit == "empty-ref":
        response["fact"]["source_ref"] = ""
    else:
        response["fact"]["state"] = "UNKNOWN"
    result = collect(module, evidence)
    assert_result(result, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", "C:/Dev"))
    assert result["requests"] == requests()[:index + 1]
    assert result["responses"] == evidence[:index + 1]
    assert result["facts"] == expected_facts(evidence[:index])


@pytest.mark.parametrize("subject,field,value", [
    ("C:/Dev", "reparse", 0), ("C:/Dev", "object_id", ""),
    (PATHS["lock"], "hardlink_count", True),
    ("pre.launcher_runtime", "pointer_bits", True),
    ("pre.launcher_runtime", "system_site_packages", 0),
    ("pre.lock_pin", "byte_size", False),
    ("pre.wheel_pin", "comparison_mismatches", [None]),
])
def test_guard_input_invalid_rejects_incoming_fact_preserves_prefix(modules, subject, field, value):
    module, guard = modules
    evidence = transcript()
    index = index_of(subject)
    evidence[index]["fact"]["value"][field] = value
    result = collect(module, evidence)
    assert_result(result, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", subject))
    assert result["facts"] == expected_facts(evidence[:index])
    assert result["responses"] == evidence[:index + 1]


@pytest.mark.parametrize("subject,field,value,code,reason_subject", [
    ("C:/Dev", "resolved_path", "C:/Synthetic/Alias", "LINK_OR_ALIAS", "C:/Dev"),
    ("C:/Dev", "path", "C:/Dev/../Alias", "PATH_INVALID", "C:/Dev"),
    ("C:/Dev", "reparse", True, "LINK_OR_ALIAS", "C:/Dev"),
    ("C:/Dev", "kind", "FILE", "NODE_SET_MISMATCH", "pre.nodes"),
    (PATHS["lock"], "hardlink_count", 2, "LINK_OR_ALIAS", PATHS["lock"]),
    ("pre.launcher_runtime", "version", "3.12.14", "RUNTIME_MISMATCH", "pre.launcher_runtime"),
    ("pre.launcher_runtime", "machine", "ARM64", "RUNTIME_MISMATCH", "pre.launcher_runtime"),
    ("pre.launcher_runtime", "base_prefix", P + "/.venv", "RUNTIME_MISMATCH", "pre.launcher_runtime"),
    ("pre.lock_pin", "sha256", "0" * 64, "LOCK_PIN_MISMATCH", "pre.lock_pin"),
    ("pre.wheel_pin", "artifact_count", 73, "WHEEL_PIN_MISMATCH", "pre.wheel_pin"),
])
def test_semantic_link_path_runtime_pin_blockers_preserved(modules, subject, field, value, code, reason_subject):
    module, guard = modules
    evidence = transcript()
    index = index_of(subject)
    evidence[index]["fact"]["value"][field] = value
    result = collect(module, evidence)
    assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", subject))
    assert result["facts"] == expected_facts(evidence[:index + 1])
    assert result["responses"] == evidence[:index + 1]
    assert {"code": code, "subject": reason_subject} in result["plan"]["reasons"]


def test_identity_alias_and_false_quiescence_stop(modules):
    module, guard = modules
    for subject in ("C:/Dev", "pre.quiescence"):
        evidence = transcript()
        index = index_of(subject)
        if subject == "C:/Dev":
            evidence[index]["fact"]["value"]["object_id"] = evidence[index_of("C:/")]["fact"]["value"]["object_id"]
            reason = {"code": "LINK_OR_ALIAS", "subject": "pre.nodes"}
        else:
            evidence[index]["fact"]["value"] = False
            reason = {"code": "OVERLAP_UNRESOLVED", "subject": "pre.quiescence"}
        result = collect(module, evidence)
        assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", subject))
        assert result["facts"] == expected_facts(evidence[:index + 1])
        assert reason in result["plan"]["reasons"]


def test_case_variant_node_values_and_opaque_ids_are_preserved(modules):
    module, guard = modules
    evidence = transcript()
    for response in evidence:
        if response["request"]["operation"] == "NODE":
            for field in ("path", "resolved_path"):
                response["fact"]["value"][field] = response["fact"]["value"][field].upper()
    evidence[index_of("C:/")]["fact"]["value"]["object_id"] = "Fake-Identity"
    evidence[index_of("C:/Dev")]["fact"]["value"]["object_id"] = "fake-identity"
    result = collect(module, evidence)
    assert_result(result, guard, "COMPLETE")
    assert result["facts"] == expected_facts(evidence)


def test_synthetic_prefix_only_source_refs_are_valid_per_agreement(modules):
    module, guard = modules
    evidence = transcript()
    for response in evidence:
        response["fact"]["source_ref"] = "synthetic:"
    assert_result(collect(module, evidence), guard, "COMPLETE")


def test_unknown_denied_non_synthetic_optional_refs_still_follow_guard_shape(modules):
    module, guard = modules
    for state in ("UNKNOWN", "DENIED"):
        evidence = transcript()
        evidence[0]["fact"] = absent(state, "caller:inert-label")
        result = collect(module, evidence)
        assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", R))
        assert result["facts"]["pre"]["target"] == evidence[0]["fact"]


def test_terminal_stops_before_later_envelope_validation_or_guard_evaluation(modules, monkeypatch):
    module, guard = modules
    evidence = transcript()
    evidence[0]["fact"] = absent("DENIED", None)
    evidence[1] = {"unexpected-later-envelope": {"sentinel": "synthetic:never-evaluated"}}
    reached = []
    def record(stage, data):
        reached.append(deepcopy(data))
        assert data == expected_facts(evidence[:1])
        return guard.evaluate_preparation(stage, data)
    with monkeypatch.context() as context:
        context.setattr(module, "evaluate_preparation", record)
        result = collect(module, evidence)
    assert_result(result, guard, "STOPPED", issue=("PRECONDITION_BLOCKED", R))
    assert reached and all(item == expected_facts(evidence[:1]) for item in reached)
    assert result["requests"] == requests()[:1]
    assert result["responses"] == evidence[:1]


def bounded_bad_data(kind):
    if kind == "depth":
        data = None
        for _ in range(14):
            data = [data]
        return [data]
    if kind == "budget":
        return [[None] * 64 for _ in range(64)]
    if kind == "list-width":
        return [[None] * 65]
    if kind == "dict-width":
        return [{"k%d" % i: None for i in range(65)}]
    if kind == "key-length":
        return [{"k" * 161: None}]
    if kind == "key-type":
        return [{1: None}]
    if kind == "string-length":
        return ["x" * 513]
    if kind == "nonascii":
        return ["\u2603"]
    if kind == "control":
        return ["x\n"]
    if kind == "positive-int":
        return [2 ** 63]
    if kind == "negative-int":
        return [-(2 ** 63) - 1]
    if kind == "tuple":
        return [()]
    return [0.5]


@pytest.mark.parametrize("kind", ["depth", "budget", "list-width", "dict-width", "key-length", "key-type",
                                  "string-length", "nonascii", "control", "positive-int", "negative-int",
                                  "tuple", "float"])
def test_global_primitive_copy_limits_fail_before_any_request(modules, kind):
    module, guard = modules
    result = collect(module, bounded_bad_data(kind))
    assert_result(result, guard, "TRANSPORT_INVALID", issue=("TRANSPORT_INVALID", "transport"))
    assert result["facts"] is None
    assert result["requests"] == result["responses"] == []


def test_global_clone_still_rejects_later_hostile_data_after_terminal(modules):
    module, guard = modules
    evidence = transcript()
    evidence[0]["fact"] = absent("DENIED", None)
    evidence[-1] = Hostile()
    result = collect(module, evidence)
    assert_result(result, guard, "TRANSPORT_INVALID", issue=("TRANSPORT_INVALID", "transport"))
    assert result["requests"] == result["responses"] == []


def test_exact_builtin_list_and_nested_containers_only(modules):
    module, guard = modules
    class EvilList(list):
        def __iter__(self):
            raise AssertionError("List subclass iterated")
    class EvilDict(dict):
        def items(self):
            raise AssertionError("Dict subclass accessed")
    for data in (None, False, (), {}, Hostile(), EvilList(), [EvilDict()], [Hostile()]):
        result = collect(module, data)
        assert_result(result, guard, "TRANSPORT_INVALID", issue=("TRANSPORT_INVALID", "transport"))
        assert result["requests"] == result["responses"] == []


@pytest.mark.parametrize("data", [[None], [False], [-(2 ** 63)], [2 ** 63 - 1], [""], ["x" * 512],
                                  [{"k" * 160: None}]])
def test_bounded_primitives_survive_clone_but_fail_reached_envelope_shape(modules, data):
    module, guard = modules
    result = collect(module, data)
    assert_result(result, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", R))
    assert result["responses"] == data
    assert result["facts"] == expected_facts([])


def test_extra_transcript_count_and_reordered_duplicate_unexpected_responses(modules):
    module, guard = modules
    evidence = transcript()
    result = collect(module, evidence + [deepcopy(evidence[-1])])
    assert_result(result, guard, "TRANSPORT_INVALID", issue=("TRANSPORT_INVALID", "transport"))
    assert result["requests"] == result["responses"] == []
    for replacement in (deepcopy(evidence[2]), deepcopy(evidence[0])):
        changed = deepcopy(evidence)
        changed[1] = replacement
        result = collect(module, changed)
        assert_result(result, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", "C:/"))
        assert result["facts"] == expected_facts(evidence[:1])


def test_input_snapshot_output_isolation_and_deterministic_replay(modules):
    module, guard = modules
    original = transcript()
    before = deepcopy(original)
    fake = module.SyntheticTransport(original)
    instance = module.PreCreateCollector(fake)
    first = instance.collect(CYCLE, SNAPSHOT)
    assert original == before
    original[0]["fact"]["state"] = "UNKNOWN"
    original[-1]["fact"]["value"]["comparison_mismatches"].append("synthetic:tampered")
    baseline = deepcopy(first)
    assert instance.collect(CYCLE, SNAPSHOT) == baseline
    first["facts"]["pre"]["nodes"][0]["fact"]["value"]["object_id"] = "fake-tampered"
    first["responses"][0]["request"]["subject"] = "synthetic:tampered"
    first["requests"].clear()
    first["plan"]["execute"] = True
    assert instance.collect(CYCLE, SNAPSHOT) == baseline
    assert_result(instance.collect(CYCLE, SNAPSHOT), guard, "COMPLETE")
    rebound = module.collect_precreate("other-cycle", SNAPSHOT, transport=fake)
    assert_result(rebound, guard, "RESPONSE_INVALID", issue=("RESPONSE_INVALID", R))
    assert instance.collect(CYCLE, SNAPSHOT) == baseline


def test_collector_static_import_and_no_host_action_boundary():
    tree = ast.parse(COLLECTOR_FILE.read_text(encoding="utf-8"))
    imports = [item for item in ast.walk(tree) if isinstance(item, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1
    statement = imports[0]
    assert isinstance(statement, ast.ImportFrom)
    assert statement.level == 1 and statement.module == "preparation_guard"
    assert [(item.name, item.asname) for item in statement.names] == [("evaluate_preparation", None)]
    forbidden_calls = {"open", "eval", "exec", "compile", "__import__", "input", "breakpoint"}
    forbidden_attributes = {
        "stat", "lstat", "resolve", "exists", "is_file", "is_dir", "read_text", "read_bytes",
        "write_text", "write_bytes", "mkdir", "unlink", "rmdir", "glob", "rglob", "walk",
        "listdir", "scandir", "getenv", "environ", "system", "popen", "spawn", "Popen", "run",
        "check_call", "check_output", "sleep", "time", "now", "utcnow", "urlopen", "connect",
        "CDLL", "WinDLL", "import_module", "exec_module",
    }
    for item in ast.walk(tree):
        if isinstance(item, ast.Call) and isinstance(item.func, ast.Name):
            assert item.func.id not in forbidden_calls
        if isinstance(item, ast.Attribute):
            assert item.attr not in forbidden_attributes
        if isinstance(item, ast.Name):
            assert item.id not in {"__builtins__", "__loader__"}


def test_import_and_collection_purity_traps_use_already_loaded_guard(modules, monkeypatch):
    module, guard = modules
    evidence = transcript()
    before = deepcopy(evidence)
    source = compile(COLLECTOR_FILE.read_text(encoding="utf-8"), str(COLLECTOR_FILE), "exec")
    namespace = {"__name__": PACKAGE + ".fresh_collector", "__package__": PACKAGE}
    real_import = builtins.__import__
    def forbidden(*args, **kwargs):
        raise AssertionError("Collector attempted file access or unexpected import")
    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "preparation_guard" and level == 1 and tuple(fromlist) == ("evaluate_preparation",):
            assert globals["__package__"] == PACKAGE
            return real_import(name, globals, locals, fromlist, level)
        return forbidden()
    with monkeypatch.context() as context:
        context.setattr(builtins, "open", forbidden)
        context.setattr(io, "open", forbidden)
        context.setattr(builtins, "__import__", guarded_import)  # Last: pytest imports inspect.
        exec(source, namespace)
        fresh_fake = namespace["SyntheticTransport"](evidence)
        fresh_result = namespace["collect_precreate"](CYCLE, SNAPSHOT, transport=fresh_fake)
        result = module.PreCreateCollector(module.SyntheticTransport(evidence)).collect(CYCLE, SNAPSHOT)
        disabled = module.collect_precreate()
    assert_result(fresh_result, guard, "COMPLETE")
    assert fresh_result == result
    assert_result(disabled, guard, "DISABLED", "DISABLED", ("TRANSPORT_REQUIRED", "transport"))
    assert evidence == before
