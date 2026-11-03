"""NEW OCR-001 /05 composition oracles; support authoring is STATIC_ONLY.

prototype-precreate-composition-20261013-01: HIGH, requested gpt-6.1-sol/high,
actual unverified. Only the parent may run this focused suite under its recorded
fixed-purpose necessary1/max2 cycle. No historical test module is imported or
executed. No native observation, installation or readiness is demonstrated.

Six exact source files are evaluated only during that parent-run test. The
collector's sole relative guard import and binding's sole json import are
mapped explicitly; all other imports and native/factory/lifecycle paths trap.
This inert source harness is trusted test setup, not a hostile-code sandbox.
"""

import builtins
import hashlib
import json
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).parents[2]
P = "C:/Dev/qa-visual-automation"
B = P + "/.pytest_cache/phase3-ocr-05"
R = B + "/prototype-native-runtime-candidate-cpython31210"
LAUNCHER = P + "/.venv/Scripts/python.exe"
REF = "synthetic:composition:c1:pre"
FACT_REF = "synthetic:composition:c1:fact"
CONTRACT = "ocr31210-preparation-guard-v1-20261009-01"
CANDIDATE = "paddleocr-unified-medium-windows-amd64-cpython31210-candidate-v1"
COLLECTOR = "ocr31210-precreate-collector-v1-20261009-01"
PROBE_TAG = "FAKE_PROBE_RECEIPT_ADAPTER_TEST_ONLY"
SETUP = ["create_job", "create_suspended", "assign", "resume"]
NORMAL = ["probe.collect_fake", "collector.collect", "guard.validate_synthetic",
          "guard.evaluate_current"]
SUBJECTS = sorted([
    "C:/", "C:/Dev", P, P + "/.pytest_cache", B, B + "/windows-wheelhouse",
    P + "/.venv", P + "/.venv/Scripts", LAUNCHER, P + "/worker",
    P + "/worker/ocr", P + "/worker/ocr/requirements-windows.lock",
    B + "/windows-wheel-manifest.json",
])
FILES = {LAUNCHER, P + "/worker/ocr/requirements-windows.lock",
         B + "/windows-wheel-manifest.json"}
FIELDS = ("target", "launcher_runtime", "quiescence", "lock_pin", "wheel_pin")
PROBE_CODE = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8},ensure_ascii=True))"
)
J = (b'{"executable":"C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",'
     b'"implementation":"CPython","version":"3.12.10","system":"Windows",'
     b'"machine":"AMD64","pointer_bits":64}')


def _copy(value):
    # Fixture copies only. Neither expectations nor copying call production.
    if type(value) is dict:
        return {key: _copy(item) for key, item in value.items()}
    if type(value) is list:
        return [_copy(item) for item in value]
    return value


def _exact(actual, expected):
    assert type(actual) is type(expected)
    if type(expected) is dict:
        assert set(actual) == set(expected)
        assert all(type(key) is str for key in actual)
        for key in expected:
            _exact(actual[key], expected[key])
    elif type(expected) in (list, tuple):
        assert len(actual) == len(expected)
        for item, oracle in zip(actual, expected):
            _exact(item, oracle)
    elif expected is None or type(expected) is bool:
        assert actual is expected
    else:
        assert actual == expected


def _unknown():
    return {"state": "UNKNOWN", "value": None, "source_ref": None}


def _observed(value):
    return {"state": "OBSERVED", "value": value, "source_ref": FACT_REF}


def _plan(reasons, verdict="BLOCKED"):
    return {
        "contract_id": CONTRACT, "candidate_id": CANDIDATE, "stage": "PRE_CREATE",
        "verdict": verdict, "reasons": reasons,
        "next_step": "NONE" if verdict == "BLOCKED" else "CREATE_REQUIRES_SEPARATE_PACKET",
        "evidence_scope": "CALLER_SUPPLIED_CONSISTENCY_ONLY", "execute": False,
        "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT", "registered": False,
        "qualified": False, "available": False, "admission": False,
    }


def _unknown_plan():
    return _plan([{"code": "EVIDENCE_UNKNOWN", "subject": subject} for subject in
                  sorted(SUBJECTS + ["pre." + field for field in FIELDS])])


def _facts(complete=False):
    data = {
        "contract_id": CONTRACT, "candidate_id": CANDIDATE, "cycle_id": "c1",
        "paths": {
            "project": P, "candidate": R, "launcher": LAUNCHER,
            "candidate_python": R + "/Scripts/python.exe",
            "wheelhouse": B + "/windows-wheelhouse",
            "lock": P + "/worker/ocr/requirements-windows.lock",
            "wheel_manifest": B + "/windows-wheel-manifest.json",
            "model_root": B + "/model-cache/official_models",
            "paddlex_cache": R + "/cache/paddlex", "paddle_cache": R + "/cache/paddle",
            "scratch": R + "/scratch",
        },
        "baseline": {
            "profile_id": "paddleocr-unified-medium-windows-amd64-cpython312-v1",
            "canonical_digest": "39917d5bf35cd7b538ecd38db6f5c26604cda8370faae0069aa1acc1d2bde916",
            "qualification_platform": "Windows-AMD64-CPython3.12.14",
        },
        "pre": {"cycle_id": "c1", "snapshot_ref": REF,
                "nodes": [{"subject": subject, "fact": _unknown()} for subject in SUBJECTS],
                **{field: _unknown() for field in FIELDS}},
        "created": None, "installed": None,
    }
    if complete:
        for index, record in enumerate(data["pre"]["nodes"]):
            subject = record["subject"]
            record["fact"] = _observed({
                "path": subject, "kind": "FILE" if subject in FILES else "DIRECTORY",
                "resolved_path": subject, "object_id": "synthetic-node-" + str(index),
                "reparse": False, "hardlink_count": 1 if subject in FILES else None,
            })
        data["pre"].update({
            "target": {"state": "MISSING", "value": None, "source_ref": FACT_REF},
            "launcher_runtime": _observed({
                "executable": LAUNCHER, "implementation": "CPython", "version": "3.12.10",
                "system": "Windows", "machine": "AMD64", "pointer_bits": 64,
                "prefix": P + "/.venv", "base_prefix": "C:/synthetic-python31210",
                "system_site_packages": False,
            }),
            "quiescence": _observed(True),
            "lock_pin": _observed({
                "sha256": "b51a4c325caf2bcfb6be89efa20168b77ae60d36ec9db11a2bee383ca67d4da6",
                "byte_size": 7299, "requirement_count": 74,
            }),
            "wheel_pin": _observed({
                "manifest_sha256": "c3f263a6155e635379d118ea3d5b4c622d092f727967060d909a4f4c26f50c61",
                "artifact_count": 74, "aggregate_bytes": 220256232,
                "comparison_mismatches": [],
            }),
        })
    return data


def _requests():
    pairs = [("TARGET", R)] + [("NODE", subject) for subject in SUBJECTS] + [
        ("LAUNCHER_RUNTIME", "pre.launcher_runtime"), ("QUIESCENCE", "pre.quiescence"),
        ("LOCK_PIN", "pre.lock_pin"), ("WHEEL_PIN", "pre.wheel_pin"),
    ]
    return [{"collector_id": COLLECTOR, "evidence_scope": "SYNTHETIC_TRANSPORT_REPLAY_ONLY",
             "contract_id": CONTRACT, "candidate_id": CANDIDATE, "cycle_id": "c1",
             "snapshot_ref": REF, "ordinal": ordinal, "operation": operation,
             "subject": subject} for ordinal, (operation, subject) in enumerate(pairs)]


def _replay():
    pre = _facts(True)["pre"]
    facts = [pre["target"]] + [record["fact"] for record in pre["nodes"]] + [
        pre[field] for field in FIELDS[1:]]
    return [{"request": request, "fact": _copy(fact)}
            for request, fact in zip(_requests(), facts)]


def _collector(complete=False):
    return {
        "collector_id": COLLECTOR, "stage": "PRE_CREATE", "mode": "SYNTHETIC_ONLY",
        "status": "COMPLETE" if complete else "PARTIAL",
        "evidence_scope": "SYNTHETIC_TRANSPORT_REPLAY_ONLY", "live_binding": "UNBOUND",
        "live_authority": False, "real_observations": False, "current_quiescence": "UNKNOWN",
        "current_child_termination": "UNKNOWN", "facts": _facts(complete),
        "plan": _plan([], "PLAN_CREATE") if complete else _unknown_plan(),
        "requests": _requests() if complete else _requests()[:1],
        "responses": _replay() if complete else [],
        "issues": [] if complete else [{"code": "RESPONSE_MISSING", "subject": R}],
    }


def _probe(status="COMPLETE_FAKE_ONLY", issue=None):
    disabled = status == "DISABLED"
    success = status == "COMPLETE_FAKE_ONLY"
    value = {"executable": LAUNCHER, "implementation": "CPython", "version": "3.12.10",
             "system": "Windows", "machine": "AMD64", "pointer_bits": 64}
    return {
        "adapter_id": "ocr31210-fake-probe-receipt-adapter-v1-20261011-01",
        "status": status, "provenance": PROBE_TAG, "live_binding": "UNBOUND",
        "real_observations": False, "live_authority": False,
        "cycle_id": None if disabled else "c1", "current_quiescence": "UNKNOWN",
        "current_child_termination": "UNKNOWN", "current_runtime": _unknown(), "issue": issue,
        "fake_reader_result": {
            "provenance": PROBE_TAG, "real_observations": False, "live_authority": False,
            "result": {"fact": {"state": "OBSERVED", "value": value,
                                "source_ref": "fake-windows-binding:probe-adapter:c1:runtime"},
                       "issue": None, "diagnostic": dict(value)},
        } if success else None,
        "diagnostic": None if disabled else {
            "supervisor_status": "COMPLETE" if success else "ACTIVE",
            "stage": "TERMINATED" if success else "RUNNING", "pending": True,
            "elapsed_ms": 12, "stdout_size": len(J) if success else 1,
            "supervisor_issues": [], "errors": [],
        },
        "calls": [] if disabled else ["begin", "poll"] + (["reader.read"] if success else []),
        "execute": False, "admission": False, "cleanup": "NONE",
        "partial_candidate": "KEEP_IF_PRESENT",
    }


def _outer(status="STOPPED", issue=None, calls=None, cycle="c1", ref=REF,
           probe=None, collector=None, current=None, plan=None):
    return {
        "composition_id": "ocr31210-synthetic-precreate-composition-v1-20261013-01",
        "stage": "PRE_CREATE", "status": status,
        "evidence_scope": "SYNTHETIC_PRECREATE_COMPOSITION_ONLY",
        "provenance": "SYNTHETIC_PRECREATE_COMPOSITION_TEST_ONLY", "live_binding": "UNBOUND",
        "live_authority": False, "real_observations": False, "cycle_id": cycle,
        "snapshot_ref": ref, "issue": issue, "probe_result": probe,
        "collector_result": collector, "current_facts": current, "current_plan": plan,
        "current_runtime": _unknown(), "current_paths": "UNKNOWN",
        "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
        "calls": [] if calls is None else calls, "execute": False, "admission": False,
        "install_allowed": False, "registered": False, "qualified": False, "available": False,
        "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT",
    }


class _Forbidden:
    def __init__(self):
        self.calls = []

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        raise AssertionError("Forbidden import/native/factory/snapshot/cancel/release")


def _load(filename, forbidden, guard=None, allow_json=False, pin=None):
    relative = "worker/ocr/" + filename
    raw = (ROOT / relative).read_bytes()
    if pin is not None:
        assert len(raw) == pin[0]
        assert hashlib.sha256(raw).hexdigest() == pin[1]

    def imports(name, globals=None, locals=None, fromlist=(), level=0):
        if allow_json and name == "json" and level == 0 and not fromlist:
            return json
        if (guard is not None and name == "preparation_guard" and level == 1
                and fromlist == ("evaluate_preparation",)):
            return guard
        return forbidden(name, fromlist, level)

    safe = dict(vars(builtins))
    safe["__import__"] = imports
    for name in ("open", "input", "eval", "exec", "compile", "breakpoint"):
        safe[name] = forbidden
    module = ModuleType("isolated_composition_" + filename[:-3])
    module.__dict__["__builtins__"] = safe
    exec(compile(raw, relative, "exec"), module.__dict__)
    for name in ("_require_live_packet", "native_services_from_reviewed_packet",
                 "_native_services_from_reviewed_packet", "_CtypesJobOps", "_OwnedHandles",
                 "_CtypesWin32Ops", "_PopenRuntimeOps", "Win32MetadataReader",
                 "WindowsPrecreateBinding", "FakeWindowsServices"):
        if name in module.__dict__:
            module.__dict__[name] = forbidden
    return module


@pytest.fixture
def modules(monkeypatch):
    forbidden = _Forbidden()
    guard = _load("preparation_guard.py", forbidden)
    collector = _load("preparation_collector.py", forbidden, guard=guard)
    supervisor = _load("preparation_probe_supervisor.py", forbidden,
                       pin=(31356, "06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728"))
    binding = _load("preparation_windows_binding.py", forbidden, allow_json=True,
                    pin=(27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"))
    adapter = _load("preparation_probe_adapter.py", forbidden)
    composition = _load("preparation_composition.py", forbidden)
    for name in ("snapshot", "cancel", "release"):
        monkeypatch.setattr(supervisor.ProbeSupervisor, name, forbidden)
    yield SimpleNamespace(g=guard, c=collector, s=supervisor, b=binding, a=adapter,
                          m=composition, forbidden=forbidden)
    assert forbidden.calls == []


class _Clock:
    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        return self.now


class _Lock:
    def __init__(self):
        self.held = False

    def acquire(self, blocking):
        assert blocking is False and not self.held
        self.held = True
        return True

    def release(self):
        assert self.held
        self.held = False


class _API:
    def __init__(self, clock, forbidden, partial=False, failed=False):
        self.clock, self.forbidden = clock, forbidden
        self.partial, self.failed = partial, failed
        self.token = object()
        self.calls = []

    def new_session(self, cycle, request):
        _exact(cycle, "c1")
        _exact(request, {
            "request_id": "windows-precreate-runtime:c1", "executable": LAUNCHER,
            "argv": [LAUNCHER, "-I", "-S", "-c", PROBE_CODE], "cwd": P,
            "timeout_ms": 5000, "max_output_bytes": 4096,
        })
        self.calls.append("new_session")
        return self.token

    def _operation(self, session, operation):
        assert session is self.token
        self.calls.append(operation)
        return {"session": session, "cycle_id": "c1", "operation": operation, "ok": True}

    def create_job(self, session):
        return self._operation(session, "create_job")

    def create_suspended(self, session):
        return self._operation(session, "create_suspended")

    def assign(self, session):
        return self._operation(session, "assign")

    def resume(self, session):
        return self._operation(session, "resume")

    def observe(self, session, allowance):
        assert type(allowance) is int and allowance == 4097
        assert self.calls.count("observe") == 0, "Composition must not retry"
        result = self._operation(session, "observe")
        self.clock.now = 0.012
        result.update(chunk=b"{" if self.partial else J, eof=not self.partial,
                      root_exited=not self.partial, exit_code=None if self.partial else
                      (3 if self.failed else 0), active_processes=1 if self.partial else 0)
        return result

    def cancel(self, *args):
        return self.forbidden("cancel", *args)

    def close(self, *args):
        return self.forbidden("close", *args)


def _environment(modules, monkeypatch, replay=None, partial=False, failed=False):
    clock, lock = _Clock(), _Lock()
    api = _API(clock, modules.forbidden, partial, failed)
    bridge = modules.a.FakeProbeBridge(modules.s, modules.b, api, clock, lock)
    probe = modules.a.ProbeReceiptAdapter(bridge)
    transport = modules.c.SyntheticTransport([] if replay is None else replay)
    seen = []
    original_probe = modules.a.ProbeReceiptAdapter.collect_fake
    original_collect = modules.c.PreCreateCollector.collect
    original_guard = modules.g.evaluate_preparation
    original_validate = modules.a.validate_outer_result

    def probe_call(self, cycle=None, max_polls=1):
        seen.append(("probe", cycle, max_polls))
        return original_probe(self, cycle, max_polls)

    def collect_call(self, cycle=None, ref=None):
        seen.append(("collector", cycle, ref))
        return original_collect(self, cycle, ref)

    def guard_call(stage, data):
        seen.append(("guard", stage, _copy(data)))
        return original_guard(stage, data)

    def validate_call(data):
        seen.append(("validate_probe", _copy(data)))
        return original_validate(data)

    monkeypatch.setattr(modules.a.ProbeReceiptAdapter, "collect_fake", probe_call)
    monkeypatch.setattr(modules.c.PreCreateCollector, "collect", collect_call)
    monkeypatch.setattr(modules.g, "evaluate_preparation", guard_call)
    monkeypatch.setattr(modules.a, "validate_outer_result", validate_call)
    services = modules.m.SyntheticPrecreateServices(modules.a, modules.c, modules.g, probe, transport)
    assert type(services.collector) is modules.c.PreCreateCollector
    assert services.collector._transport is transport
    return SimpleNamespace(services=services, composition=modules.m.SyntheticPrecreateComposition(services),
                           seen=seen, api=api, probe=probe, transport=transport,
                           real_guard=original_guard)


def _run(env):
    return env.composition.collect_fake("c1", REF, 1)


class _Uninspectable:
    def __getattribute__(self, name):
        raise AssertionError("Uninspectable argument touched")

    def __bool__(self):
        raise AssertionError("Argument coerced")

    def __str__(self):
        raise AssertionError("Argument coerced")


def test_disabled_is_zero_call_without_argument_inspection(modules, monkeypatch):
    for module, name in ((modules.a.ProbeReceiptAdapter, "collect_fake"),
                         (modules.c.PreCreateCollector, "collect"),
                         (modules.g, "evaluate_preparation")):
        monkeypatch.setattr(module, name, modules.forbidden)
    arg = _Uninspectable()
    result = modules.m.SyntheticPrecreateComposition().collect_fake(arg, arg, arg)
    _exact(result, _outer("DISABLED", cycle=None, ref=None))


@pytest.mark.parametrize("case", ["duck", "services_subclass", "probe_subclass",
                                 "transport_subclass", "collector_subclass"])
def test_exact_service_types_reject_before_any_driving(modules, monkeypatch, case):
    env = _environment(modules, monkeypatch)
    services = env.services
    if case == "duck":
        services = _Uninspectable()
    elif case == "services_subclass":
        class Derived(modules.m.SyntheticPrecreateServices):
            pass
        services = Derived(modules.a, modules.c, modules.g, env.probe, env.transport)
    elif case == "probe_subclass":
        class Derived(modules.a.ProbeReceiptAdapter):
            pass
        services.probe = Derived()
    elif case == "transport_subclass":
        class Derived(modules.c.SyntheticTransport):
            pass
        services.transport = Derived([])
    else:
        class Derived(modules.c.PreCreateCollector):
            pass
        services.collector = Derived(env.transport)
    result = modules.m.SyntheticPrecreateComposition(services).collect_fake("c1", REF, 1)
    _exact(result, _outer(issue="SERVICES_INVALID", cycle=None, ref=None))
    assert env.seen == [] and env.api.calls == []


@pytest.mark.parametrize("cycle,ref,cap,want_cycle,want_ref", [
    ("", REF, 1, None, REF), ("C1", REF, 1, None, REF),
    ("a" * 65, REF, 1, None, REF), ("c/1", REF, 1, None, REF),
    ("c1", "native:pre", 1, "c1", None), ("c1", "synthetic:\n", 1, "c1", None),
    ("c1", "synthetic:" + "x" * 151, 1, "c1", None),
    ("c1", REF, True, "c1", REF), ("c1", REF, 0, "c1", REF),
    ("c1", REF, 513, "c1", REF), ("c1", REF, 1.0, "c1", REF),
])
def test_invalid_inputs_make_no_calls_or_consume_grant(modules, monkeypatch,
                                                      cycle, ref, cap, want_cycle, want_ref):
    env = _environment(modules, monkeypatch)
    _exact(env.composition.collect_fake(cycle, ref, cap),
           _outer(issue="INPUT_INVALID", cycle=want_cycle, ref=want_ref))
    assert env.seen == [] and env.api.calls == []
    assert env.composition._used is False and env.services._consumed is False


@pytest.mark.parametrize("complete", [False, True])
def test_real_fake_join_retains_diagnostics_but_current_is_unknown(modules, monkeypatch, complete):
    env = _environment(modules, monkeypatch, _replay() if complete else [])
    _exact(_run(env), _outer("BLOCKED", "CURRENT_EVIDENCE_UNBOUND", NORMAL,
                            probe=_probe(), collector=_collector(complete),
                            current=_facts(), plan=_unknown_plan()))
    assert [item[0] for item in env.seen] == ["probe", "validate_probe", "collector", "guard", "guard"]
    _exact(env.seen[0], ("probe", "c1", 1))
    _exact(env.seen[2], ("collector", "c1", REF))
    _exact(env.seen[3][2], _facts(complete))
    _exact(env.seen[4][2], _facts())
    assert env.api.calls == ["new_session"] + SETUP + ["observe"]


@pytest.mark.parametrize("operation,field", [("TARGET", "target"), ("NODE", "nodes"),
    ("LAUNCHER_RUNTIME", "launcher_runtime"), ("QUIESCENCE", "quiescence")])
def test_explicit_unknown_replay_stays_unknown_with_prefix_preserved(modules, monkeypatch,
                                                                  operation, field):
    replay = _replay()
    index = next(index for index, item in enumerate(replay) if item["request"]["operation"] == operation)
    replay[index]["fact"] = _unknown()
    env = _environment(modules, monkeypatch, replay[:index + 1])
    result = _run(env)
    assert result["status"] == "BLOCKED" and result["issue"] == "CURRENT_EVIDENCE_UNBOUND"
    _exact(result["current_facts"], _facts())
    _exact(result["current_plan"], _unknown_plan())
    original = result["collector_result"]
    assert original["status"] == "STOPPED"
    _exact(original["requests"], _requests()[:index + 1])
    _exact(original["responses"], replay[:index + 1])
    _exact(original["issues"], [{"code": "PRECONDITION_BLOCKED", "subject": _requests()[index]["subject"]}])
    fact = original["facts"]["pre"][field]
    _exact(fact[0]["fact"] if field == "nodes" else fact, _unknown())
    for flag in ("live_authority", "real_observations", "execute", "admission", "install_allowed",
                 "registered", "qualified", "available"):
        assert result[flag] is False


@pytest.mark.parametrize("partial,failed,issue", [(True, False, "PARTIAL_RESULT"),
                                               (False, True, "PROBE_EXIT_NONZERO")])
def test_real_fake_probe_stop_preserves_full_envelope_without_later_calls(modules, monkeypatch,
                                                                         partial, failed, issue):
    env = _environment(modules, monkeypatch, partial=partial, failed=failed)
    expected = _probe("STOPPED", issue)
    if failed:
        expected["diagnostic"].update(supervisor_status="UNKNOWN", stage="TERMINATED",
                                      stdout_size=len(J), supervisor_issues=["PROBE_EXIT_NONZERO"])
    _exact(_run(env), _outer(issue=issue, calls=NORMAL[:1], probe=expected))
    assert [item[0] for item in env.seen] == ["probe", "validate_probe"]
    assert env.api.calls == ["new_session"] + SETUP + ["observe"]


def _literal_probe(env, monkeypatch, modules, raw):
    def collect(self, cycle=None, max_polls=1):
        env.seen.append(("literal_probe", cycle, max_polls))
        return raw
    monkeypatch.setattr(modules.a.ProbeReceiptAdapter, "collect_fake", collect)


def test_disabled_probe_retained_before_cycle_binding(modules, monkeypatch):
    env = _environment(modules, monkeypatch)
    _literal_probe(env, monkeypatch, modules, _probe("DISABLED"))
    _exact(_run(env), _outer(issue="PROBE_DISABLED", calls=NORMAL[:1], probe=_probe("DISABLED")))
    assert [item[0] for item in env.seen] == ["literal_probe", "validate_probe"]
    assert env.api.calls == []


@pytest.mark.parametrize("case", ["bare_fact", "bare_receipt", "missing_tag", "false_zero",
    "dict_subclass", "list_subclass", "non_builtin", "deep", "list_limit", "dict_limit",
    "string_limit", "bytes_limit", "int_limit", "budget"])
def test_corrupt_probe_is_not_retained_and_builtin_bounds_precede_validator(modules, monkeypatch, case):
    env = _environment(modules, monkeypatch)
    raw = _probe()
    clone_reject = case not in ("bare_fact", "bare_receipt", "missing_tag", "false_zero")
    if case == "bare_fact":
        raw = raw["fake_reader_result"]["result"]["fact"]
    elif case == "bare_receipt":
        raw = {"request": {}, "stdout": J, "exit_code": 0, "ownership": "CONFIRMED",
               "termination": "CONFIRMED", "output_complete": True, "elapsed_ms": 12, "error_code": None}
    elif case == "missing_tag":
        del raw["provenance"]
    elif case == "false_zero":
        raw["live_authority"] = 0
    elif case == "dict_subclass":
        class HookDict(dict):
            def items(self):
                return modules.forbidden("dict.items")
        raw = HookDict(raw)
    elif case == "list_subclass":
        class HookList(list):
            def __iter__(self):
                return modules.forbidden("list.iter")
        raw["calls"] = HookList(raw["calls"])
    else:
        value = {"non_builtin": _Uninspectable(), "list_limit": [None] * 519,
                 "dict_limit": {"k" + str(i): None for i in range(65)},
                 "string_limit": "x" * 4097, "bytes_limit": b"x" * 4097,
                 "int_limit": 1 << 16384}.get(case)
        if case == "deep":
            value = None
            for _ in range(18):
                value = [value]
        if case == "budget":
            value = [[None] * 518 for _ in range(24)]
        raw["extra"] = value
    _literal_probe(env, monkeypatch, modules, raw)
    _exact(_run(env), _outer(issue="PROBE_ENVELOPE_INVALID", calls=NORMAL[:1]))
    assert [item[0] for item in env.seen] == (["literal_probe"] if clone_reject else
                                           ["literal_probe", "validate_probe"])
    assert env.api.calls == []


def test_valid_wrong_cycle_probe_is_discarded(modules, monkeypatch):
    env = _environment(modules, monkeypatch)
    raw = _probe("STOPPED", "PARTIAL_RESULT")
    raw["cycle_id"] = "c2"
    _literal_probe(env, monkeypatch, modules, raw)
    _exact(_run(env), _outer(issue="PROBE_CYCLE_MISMATCH", calls=NORMAL[:1]))
    assert [item[0] for item in env.seen] == ["literal_probe", "validate_probe"]


@pytest.mark.parametrize("case,issue", [
    ("scope", "COLLECTOR_ENVELOPE_INVALID"), ("false_zero", "COLLECTOR_ENVELOPE_INVALID"),
    ("source_ref", "COLLECTOR_ENVELOPE_INVALID"), ("cycle", "COLLECTOR_CYCLE_MISMATCH"),
    ("request_cycle", "COLLECTOR_CYCLE_MISMATCH"), ("ordinal_bool", "COLLECTOR_CYCLE_MISMATCH"),
    ("plan", "COLLECTOR_PLAN_INVALID"),
])
def test_corrupt_collector_keeps_only_valid_probe(modules, monkeypatch, case, issue):
    env = _environment(modules, monkeypatch)
    raw = _collector()
    if case == "scope":
        raw["evidence_scope"] = "CURRENT_OBSERVATIONS"
    elif case == "false_zero":
        raw["real_observations"] = 0
    elif case == "source_ref":
        raw["facts"]["pre"]["target"]["source_ref"] = "fake-windows-binding:runtime"
    elif case == "cycle":
        raw["facts"]["pre"]["cycle_id"] = "c2"
    elif case == "request_cycle":
        raw["requests"][0]["cycle_id"] = "c2"
    elif case == "ordinal_bool":
        raw["requests"][0]["ordinal"] = False
    else:
        raw["plan"]["reasons"] = [{"code": "EVIDENCE_UNKNOWN", "subject": "invented"}]
    monkeypatch.setattr(modules.c.PreCreateCollector, "collect", lambda *args: raw)
    calls = NORMAL[:3] if case == "plan" else NORMAL[:2]
    _exact(_run(env), _outer(issue=issue, calls=calls, probe=_probe()))
    assert len([item for item in env.seen if item[0] == "guard"]) == (1 if case == "plan" else 0)


def test_facts_none_still_requires_synthetic_plan_check(modules, monkeypatch):
    env = _environment(modules, monkeypatch)
    raw = _collector()
    raw.update(status="TRANSPORT_INVALID", facts=None, requests=[], responses=[],
               issues=[{"code": "TRANSPORT_INVALID", "subject": "transport"}],
               plan=_plan([{"code": "INPUT_INVALID", "subject": "input"}]))
    monkeypatch.setattr(modules.c.PreCreateCollector, "collect", lambda *args: raw)
    _exact(_run(env), _outer(issue="COLLECTOR_STOPPED", calls=NORMAL[:3], probe=_probe(), collector=raw))
    _exact([item for item in env.seen if item[0] == "guard"], [("guard", "PRE_CREATE", None)])


def test_synthetic_fact_ref_without_suffix_is_kept_only_in_diagnostics(modules, monkeypatch):
    replay = _replay()
    for response in replay:
        response["fact"]["source_ref"] = "synthetic:"
    env = _environment(modules, monkeypatch, replay)
    expected = _collector(True)
    for response in expected["responses"]:
        response["fact"]["source_ref"] = "synthetic:"
    for record in expected["facts"]["pre"]["nodes"]:
        record["fact"]["source_ref"] = "synthetic:"
    for field in FIELDS:
        expected["facts"]["pre"][field]["source_ref"] = "synthetic:"
    _exact(_run(env), _outer("BLOCKED", "CURRENT_EVIDENCE_UNBOUND", NORMAL,
                            probe=_probe(), collector=expected, current=_facts(), plan=_unknown_plan()))


@pytest.mark.parametrize("case", ["promoted", "wrong_reason", "false_zero", "missing_key"])
def test_current_guard_rejects_malicious_or_invalid_plan(modules, monkeypatch, case):
    env = _environment(modules, monkeypatch)
    count = [0]
    def guard(stage, data):
        count[0] += 1
        if count[0] == 1:
            return env.real_guard(stage, data)
        result = _unknown_plan()
        if case == "promoted":
            result = _plan([], "PLAN_CREATE")
        elif case == "wrong_reason":
            result["reasons"][0]["code"] = "RUNTIME_MISMATCH"
        elif case == "false_zero":
            result["execute"] = 0
        else:
            del result["next_step"]
        return result
    env.services.guard = guard
    _exact(_run(env), _outer(issue="GUARD_RESULT_INVALID", calls=NORMAL, probe=_probe(),
                            collector=_collector(), current=_facts()))
    assert count[0] == 2


@pytest.mark.parametrize("stage,issue", [("probe", "PROBE_EXCEPTION"),
    ("collector", "COLLECTOR_EXCEPTION"), ("synthetic_guard", "GUARD_EXCEPTION"),
    ("current_guard", "GUARD_EXCEPTION")])
def test_exception_consumes_composition_and_shared_services_without_retry(modules, monkeypatch, stage, issue):
    env = _environment(modules, monkeypatch)
    attempted = []
    def fail(*args):
        assert env.composition._used is True and env.services._consumed is True
        attempted.append(stage)
        raise RuntimeError("inert test failure")
    if stage == "probe":
        monkeypatch.setattr(modules.a.ProbeReceiptAdapter, "collect_fake", fail)
    elif stage == "collector":
        monkeypatch.setattr(modules.c.PreCreateCollector, "collect", fail)
    elif stage == "synthetic_guard":
        env.services.guard = fail
    else:
        count = [0]
        def guard(kind, data):
            count[0] += 1
            return env.real_guard(kind, data) if count[0] == 1 else fail(kind, data)
        env.services.guard = guard
    index = {"probe": 1, "collector": 2, "synthetic_guard": 3, "current_guard": 4}[stage]
    _exact(_run(env), _outer(issue=issue, calls=NORMAL[:index],
                            probe=None if stage == "probe" else _probe(),
                            collector=_collector() if stage == "current_guard" else None,
                            current=_facts() if stage == "current_guard" else None))
    before = _copy(env.seen), list(env.api.calls)
    _exact(_run(env), _outer(issue="COMPOSITION_CONSUMED"))
    other = modules.m.SyntheticPrecreateComposition(env.services)
    _exact(other.collect_fake("c1", REF, 1), _outer(issue="COMPOSITION_CONSUMED"))
    assert (env.seen, env.api.calls) == before and attempted == [stage]


def test_success_consumes_before_probe_and_detaches_every_nested_boundary(modules, monkeypatch):
    env = _environment(modules, monkeypatch, _replay())
    raw_probe, raw_collector = _probe(), _collector(True)
    def probe(self, cycle=None, max_polls=1):
        assert env.composition._used is True and env.services._consumed is True
        return raw_probe
    monkeypatch.setattr(modules.a.ProbeReceiptAdapter, "collect_fake", probe)
    monkeypatch.setattr(modules.c.PreCreateCollector, "collect", lambda *args: raw_collector)
    held = []
    def guard(stage, data):
        held.append(data)
        plan = env.real_guard(stage, data)
        held.append(plan)
        return plan
    env.services.guard = guard
    result = _run(env)
    _exact(result, _outer("BLOCKED", "CURRENT_EVIDENCE_UNBOUND", NORMAL, probe=_probe(),
                          collector=_collector(True), current=_facts(), plan=_unknown_plan()))
    # Mutate retained callback objects after return: output is detached.
    raw_probe["fake_reader_result"]["result"]["fact"]["value"]["version"] = "changed"
    raw_collector["facts"]["paths"]["candidate"] = "changed"
    held[0]["baseline"]["profile_id"] = "changed"
    held[1]["verdict"] = "changed"
    held[2]["pre"]["nodes"][0]["fact"]["state"] = "OBSERVED"
    held[3]["reasons"][0]["code"] = "changed"
    _exact(result, _outer("BLOCKED", "CURRENT_EVIDENCE_UNBOUND", NORMAL, probe=_probe(),
                          collector=_collector(True), current=_facts(), plan=_unknown_plan()))
    # Mutating output never promotes another branch or the callback inputs.
    result["current_facts"]["paths"]["candidate"] = "output-only"
    assert result["collector_result"]["facts"]["paths"]["candidate"] == R
    result["collector_result"]["facts"]["pre"]["nodes"][0]["fact"]["value"]["object_id"] = "output-only"
    assert result["current_facts"]["pre"]["nodes"][0]["fact"]["value"] is None
    result["probe_result"]["fake_reader_result"]["result"]["fact"]["value"]["version"] = "output-only"
    assert raw_probe["fake_reader_result"]["result"]["fact"]["value"]["version"] == "changed"
    result["calls"].append("output-only")
    before = list(env.seen), list(env.api.calls)
    _exact(_run(env), _outer(issue="COMPOSITION_CONSUMED"))
    _exact(modules.m.SyntheticPrecreateComposition(env.services).collect_fake("c1", REF, 1),
           _outer(issue="COMPOSITION_CONSUMED"))
    assert (env.seen, env.api.calls) == before
