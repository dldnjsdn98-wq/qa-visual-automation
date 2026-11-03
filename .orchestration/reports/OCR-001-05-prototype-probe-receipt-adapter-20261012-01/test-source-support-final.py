"""Independent contract S6 oracles for the NEW adapter purpose only.

prototype-probe-receipt-adapter-20261012-01; HIGH requested sol/high,
actual unverified. Support authored this file without execution. Parent owns
the sole approved necessary1/max2 focused test run. No old support is reopened.

Only the three named sources are evaluated by the parent-run harness. Their
imports are trapped; binding may import only stdlib json. No worker package,
native factory, launcher, snapshot(), automatic cancel/release or extra fixture
file is used. Source isolation is an inert test seam, not a security sandbox.
"""

import builtins
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).parents[2]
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
MISMATCH_J = (b'{"executable":"C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",'
              b'"implementation":"CPython","version":"3.12.14","system":"Windows",'
              b'"machine":"AMD64","pointer_bits":64}')
REF = "fake-windows-binding:probe-adapter:c1:runtime"
TAG = "FAKE_PROBE_RECEIPT_ADAPTER_TEST_ONLY"
SETUP = ["create_job", "create_suspended", "assign", "resume"]
RECEIPT_KEYS = {"request", "stdout", "exit_code", "ownership", "termination",
                "output_complete", "elapsed_ms", "error_code"}


def _request():
    # Copy the accepted literal; never call adapter/dependency runtime_request
    # to produce an expected value.
    return {
        "request_id": "windows-precreate-runtime:c1",
        "executable": "C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",
        "argv": ["C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",
                 "-I", "-S", "-c", PROBE_CODE],
        "cwd": "C:/Dev/qa-visual-automation", "timeout_ms": 5000,
        "max_output_bytes": 4096,
    }


def _value(version="3.12.10"):
    return {"executable": "C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",
            "implementation": "CPython", "version": version, "system": "Windows",
            "machine": "AMD64", "pointer_bits": 64}


def _reader_result(version="3.12.10", issue=None):
    return {"fact": {"state": "OBSERVED", "value": _value(version), "source_ref": REF},
            "issue": issue, "diagnostic": _value(version)}


def _receipt(stdout=J, code=0, ownership="CONFIRMED", termination="CONFIRMED",
             complete=True, elapsed=12, error=None):
    return {"request": _request(), "stdout": stdout, "exit_code": code,
            "ownership": ownership, "termination": termination,
            "output_complete": complete, "elapsed_ms": elapsed, "error_code": error}


def _begin_snapshot():
    return {
        "supervisor_id": "ocr31210-probe-supervisor-v1-20261011-01",
        "cycle_id": "c1", "request": _request(),
        "provenance": "FAKE_JOB_API_TEST_ONLY", "live_authority": False,
        "real_observations": False, "status": "ACTIVE", "stage": "RUNNING",
        "attempted": True, "pending": True, "ownership": "CONFIRMED",
        "termination": "UNKNOWN", "stdout": b"", "exit_code": None,
        "output_complete": False, "elapsed_ms": 0, "timed_out": False,
        "cancellation": {"requested": False, "sent": "NOT_SENT", "accepted": "UNKNOWN"},
        "issues": [], "history": ["create_job", "create_suspended", "assign", "resume"],
        "observations": [], "errors": [],
    }


def _observation(ordinal=1, chunk=J, eof=True, exited=True, code=0, active=0,
                 allowance=4097):
    return {"ordinal": ordinal, "chunk": chunk, "eof": eof, "root_exited": exited,
            "exit_code": code, "active_processes": active, "allowance": allowance}


def _complete_snapshot(stdout=J, elapsed=12):
    snapshot = _begin_snapshot()
    snapshot.update(status="COMPLETE", stage="TERMINATED", termination="CONFIRMED",
                    stdout=stdout, exit_code=0, output_complete=True, elapsed_ms=elapsed,
                    history=SETUP + ["observe"], observations=[_observation(chunk=stdout)])
    return snapshot


def _partial_snapshot():
    snapshot = _begin_snapshot()
    snapshot.update(stdout=b"{", elapsed_ms=12, history=SETUP + ["observe"],
                    observations=[_observation(chunk=b"{", eof=False, exited=False,
                                               code=None, active=1)])
    return snapshot


def _frame(snapshot, session, ordinal=1, operation="POLL"):
    return {"ordinal": ordinal, "operation": operation, "session": session,
            "snapshot": snapshot}


def _diagnostic(status="ACTIVE", stage="RUNNING", pending=True, elapsed=0,
                size=0, issues=(), errors=()):
    return {"supervisor_status": status, "stage": stage, "pending": pending,
            "elapsed_ms": elapsed, "stdout_size": size,
            "supervisor_issues": list(issues), "errors": [dict(item) for item in errors]}


def _assert_outer(module, actual, status, issue, calls, diagnostic=None,
                  reader=None, cycle="c1"):
    expected = {
        "adapter_id": "ocr31210-fake-probe-receipt-adapter-v1-20261011-01",
        "status": status, "provenance": TAG, "live_binding": "UNBOUND",
        "real_observations": False, "live_authority": False, "cycle_id": cycle,
        "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
        "current_runtime": {"state": "UNKNOWN", "value": None, "source_ref": None},
        "issue": issue, "fake_reader_result": None, "diagnostic": diagnostic,
        "calls": calls, "execute": False, "admission": False, "cleanup": "NONE",
        "partial_candidate": "KEEP_IF_PRESENT",
    }
    if reader is not None:
        expected["fake_reader_result"] = {"provenance": TAG, "real_observations": False,
                                          "live_authority": False, "result": reader}
    assert type(actual) is dict and actual == expected
    for name in ("real_observations", "live_authority", "execute", "admission"):
        assert actual[name] is False  # dict equality alone would accept integer 0.
    assert module.validate_outer_result(actual) is True


class _Forbidden:
    def __init__(self):
        self.calls = []

    def __call__(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        raise AssertionError("Native/factory/snapshot/cancel/release path prohibited")


def _isolated_source(relative, name, forbidden, allow_json=False, pin=None):
    raw = (ROOT / relative).read_bytes()
    if pin is not None:
        assert len(raw) == pin[0]
        assert hashlib.sha256(raw).hexdigest() == pin[1]

    def trapped_import(import_name, globals=None, locals=None, fromlist=(), level=0):
        if allow_json and import_name == "json" and level == 0 and not fromlist:
            return json
        forbidden(import_name, fromlist, level)

    safe = dict(vars(builtins))
    safe["__import__"] = trapped_import
    for entry in ("open", "input", "eval", "exec", "compile", "breakpoint"):
        safe[entry] = forbidden
    namespace = {"__name__": name, "__builtins__": safe}
    # Only the parent-approved test invocation evaluates these exact files.
    exec(compile(raw, relative, "exec"), namespace)
    for entry in ("_require_live_packet", "native_services_from_reviewed_packet",
                  "_native_services_from_reviewed_packet", "_CtypesJobOps",
                  "_OwnedHandles", "_CtypesWin32Ops", "_PopenRuntimeOps"):
        if entry in namespace:
            namespace[entry] = forbidden
    return SimpleNamespace(**namespace)


class _Clock:
    def __init__(self):
        self.now = 0.0
        self.calls = 0

    def monotonic(self):
        self.calls += 1
        return self.now


class _Lock:
    def __init__(self):
        self.held = False
        self.calls = []

    def acquire(self, blocking):
        assert blocking is False and not self.held
        self.calls.append("acquire")
        self.held = True
        return True

    def release(self):
        assert self.held
        self.calls.append("release")
        self.held = False
        return None


class _API:
    """Inert Job-shaped callbacks. Token is this same new_session return."""
    def __init__(self, clock, observations, times, forbidden, token=True, setup_fail=None):
        self.clock, self.observations, self.times = clock, list(observations), list(times)
        self.forbidden, self.return_token, self.setup_fail = forbidden, token, setup_fail
        self.token = object()
        self.calls = []
        self.new_calls = []
        self.polls = 0

    def new_session(self, cycle, request):
        self.calls.append("new_session")
        self.new_calls.append((cycle, request))
        assert cycle == "c1" and request == _request()
        return self.token if self.return_token else None

    def _operation(self, session, operation):
        assert session is self.token
        self.calls.append(operation)
        return {"session": session, "cycle_id": "c1", "operation": operation,
                "ok": operation != self.setup_fail}

    def create_job(self, session):
        return self._operation(session, "create_job")

    def create_suspended(self, session):
        return self._operation(session, "create_suspended")

    def assign(self, session):
        return self._operation(session, "assign")

    def resume(self, session):
        return self._operation(session, "resume")

    def observe(self, session, allowance):
        assert type(allowance) is int and 0 <= allowance <= 4097
        assert self.polls < len(self.observations), "No extra poll/retry authorized"
        result = self._operation(session, "observe")
        record = self.observations[self.polls]
        assert allowance == record["allowance"]
        self.clock.now = self.times[self.polls]
        self.polls += 1
        result.update({key: record[key] for key in
                       ("chunk", "eof", "root_exited", "exit_code", "active_processes")})
        return result

    def cancel(self, *args):
        return self.forbidden("cancel", *args)

    def close(self, *args):
        return self.forbidden("close", *args)


@pytest.fixture
def modules(monkeypatch):
    forbidden = _Forbidden()
    supervisor = _isolated_source(
        "worker/ocr/preparation_probe_supervisor.py", "isolated_adapter_supervisor", forbidden,
        pin=(31356, "06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728"))
    binding = _isolated_source(
        "worker/ocr/preparation_windows_binding.py", "isolated_adapter_binding", forbidden,
        allow_json=True,
        pin=(27063, "9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be"))
    adapter = _isolated_source(
        "worker/ocr/preparation_probe_adapter.py", "isolated_probe_adapter", forbidden)
    reader_calls = []
    real_read = binding.BoundedRuntimeReader.read

    def recorded_read(self, cycle, ref):
        reader_calls.append((cycle, ref))
        assert cycle == "c1" and ref == REF
        return real_read(self, cycle, ref)

    monkeypatch.setattr(binding.BoundedRuntimeReader, "read", recorded_read)
    for method in ("snapshot", "cancel", "release"):
        monkeypatch.setattr(supervisor.ProbeSupervisor, method, forbidden)
    result = SimpleNamespace(a=adapter, s=supervisor, b=binding, forbidden=forbidden,
                             reader_calls=reader_calls, real_read=recorded_read)
    yield result
    assert forbidden.calls == [], "A forbidden callback/import was attempted"


def _bridge(modules, observations=None, times=None, **kwargs):
    observations = [_observation()] if observations is None else observations
    times = [0.012] * len(observations) if times is None else times
    clock, lock = _Clock(), _Lock()
    api = _API(clock, observations, times, modules.forbidden, **kwargs)
    bridge = modules.a.FakeProbeBridge(modules.s, modules.b, api, clock, lock)
    assert type(bridge.supervisor) is modules.s.ProbeSupervisor
    return SimpleNamespace(bridge=bridge, api=api, clock=clock, lock=lock)


def _assert_calls(modules, env, polls, readers):
    assert env.api.calls == ["new_session"] + SETUP + ["observe"] * polls
    assert env.api.new_calls == [("c1", _request())]
    assert env.api.polls == polls
    assert modules.reader_calls == [("c1", REF)] * readers
    assert env.lock.calls == ["acquire", "release"] * (polls + 1)
    assert not env.lock.held
    assert modules.forbidden.calls == []


def _assert_private(env, expected, ordinal, operation):
    # Never inspect/transfer a failure receipt without its private fake context.
    context = env.bridge._last_context
    assert context["provenance"] == TAG
    assert context["real_observations"] is False and context["live_authority"] is False
    assert context["ordinal"] == ordinal and context["operation"] == operation
    assert context["session"] is env.api.token
    assert context["snapshot"]["provenance"] == "FAKE_JOB_API_TEST_ONLY"
    assert context["snapshot"]["live_authority"] is False
    assert context["snapshot"]["real_observations"] is False
    assert type(env.bridge._last_receipt) is dict
    assert set(env.bridge._last_receipt) == RECEIPT_KEYS
    assert env.bridge._last_receipt == expected
    assert env.bridge._last_receipt["output_complete"] is expected["output_complete"]


def _replace_poll(monkeypatch, env, literal_snapshot, *, ordinal=1, operation="POLL",
                  replacement_session=False):
    same_call = env.bridge._poll_frame

    def poll(cycle, count):
        captured = same_call(cycle, count)  # capture this return, no snapshot().
        return _frame(literal_snapshot, object() if replacement_session else captured["session"],
                      ordinal, operation)

    monkeypatch.setattr(env.bridge, "_poll_frame", poll)


def _pure_start(modules):
    token = object()
    witness = modules.a._Witness("c1", _request(), token)
    result = modules.a._convert_frame(_frame(_begin_snapshot(), token, 0, "BEGIN"), witness)
    assert result["issue"] is None and result["candidate"] is False
    assert result["receipt"] == _receipt(b"", None, termination="UNKNOWN",
                                         complete=False, elapsed=0, error=-1)
    return token, witness


def _assert_conversion(result, issue, receipt=None, candidate=False):
    assert type(result) is dict and set(result) == {"issue", "candidate", "receipt", "snapshot"}
    assert result["issue"] == issue and result["candidate"] is candidate
    assert result["receipt"] == receipt
    if receipt is None:
        assert result["snapshot"] is None
    else:
        assert set(result["receipt"]) == RECEIPT_KEYS
        assert result["receipt"]["output_complete"] is candidate
        assert result["snapshot"]["provenance"] == "FAKE_JOB_API_TEST_ONLY"
        assert result["snapshot"]["real_observations"] is False
        assert result["snapshot"]["live_authority"] is False


def test_contract_01_disabled_precedes_parameter_inspection(modules):
    class Uninspectable:
        def __getattribute__(self, name):
            raise AssertionError("Disabled adapter inspected a parameter")

    result = modules.a.ProbeReceiptAdapter().collect_fake(Uninspectable(), Uninspectable())
    _assert_outer(modules.a, result, "DISABLED", None, [], cycle=None)
    assert modules.reader_calls == []


@pytest.mark.parametrize("cycle,cap", [(None, 1), ("C1", 1), ("../c1", 1),
                                      ("a" * 65, 1), ("c1", True), ("c1", 0),
                                      ("c1", 513), ("c1", 1.0)])
def test_contract_02_enabled_invalid_input_never_drives(modules, cycle, cap):
    env = _bridge(modules)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake(cycle, cap)
    _assert_outer(modules.a, result, "STOPPED", "INPUT_INVALID", [],
                  cycle="c1" if cycle == "c1" else None)
    assert env.api.calls == [] and env.clock.calls == 0 and env.lock.calls == []
    assert modules.reader_calls == []


def test_contract_03_exact_success_receipt_and_fake_outer(modules):
    env = _bridge(modules)
    assert modules.a.runtime_request("c1") == _request()
    assert modules.s.runtime_request("c1") == _request()
    assert modules.b.runtime_request("c1") == _request()
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    _assert_private(env, _receipt(), 1, "POLL")
    _assert_calls(modules, env, 1, 1)
    assert env.bridge._witness.consumed is True
    # Public output has no receipt or token/handle and holds pending fake state.
    assert "receipt" not in result and "session" not in result
    assert result["diagnostic"]["pending"] is True


@pytest.mark.parametrize("field", ["request_id", "argv", "cycle_id"])
def test_contract_04_request_binding_precedes_session(modules, monkeypatch, field):
    snapshot = _complete_snapshot()
    if field == "argv":
        snapshot["request"]["argv"][4] = "different literal code"
    elif field == "cycle_id":
        snapshot["cycle_id"] = "c2"
    else:
        snapshot["request"]["request_id"] = "windows-precreate-runtime:c2"
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, object()), witness),
                       "REQUEST_BINDING_MISMATCH")
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot, replacement_session=True)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "REQUEST_BINDING_MISMATCH",
                  ["begin", "poll"], _diagnostic())
    _assert_private(env, _receipt(b"", None, termination="UNKNOWN", complete=False,
                                 elapsed=0, error=-1), 0, "BEGIN")
    _assert_calls(modules, env, 1, 0)


def test_contract_05_equal_looking_token_is_not_same_session(modules, monkeypatch):
    class EqualToken:
        def __eq__(self, other):
            return True

    token = EqualToken()
    witness = modules.a._Witness("c1", _request(), token)
    modules.a._convert_frame(_frame(_begin_snapshot(), token, 0, "BEGIN"), witness)
    _assert_conversion(modules.a._convert_frame(_frame(_complete_snapshot(), EqualToken()), witness),
                       "SESSION_BINDING_MISMATCH")
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, _complete_snapshot(), replacement_session=True)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "SESSION_BINDING_MISMATCH",
                  ["begin", "poll"], _diagnostic())
    _assert_calls(modules, env, 1, 0)


def test_contract_06_no_captured_token_stops_after_begin(modules):
    env = _bridge(modules, token=False)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SESSION_UNCONFIRMED", ["begin"])
    assert env.api.calls == ["new_session"] and env.api.polls == 0
    assert modules.reader_calls == [] and env.bridge._last_receipt is None
    assert env.bridge._last_context is None


@pytest.mark.parametrize("variant", ["repeat", "skip", "operation", "elapsed", "replay",
                                      "history", "stdout", "observations"])
def test_contract_07_freshness_rejects_relabel_and_regression(modules, monkeypatch, variant):
    token, witness = _pure_start(modules)
    snapshot, ordinal, operation = _complete_snapshot(), 1, "POLL"
    if variant == "repeat":
        ordinal = 0
    elif variant == "skip":
        ordinal = 2
    elif variant == "operation":
        operation = "BEGIN"
    elif variant == "replay":
        snapshot = _begin_snapshot()
    elif variant == "history":
        snapshot["history"][0] = "assign"
    else:
        prior = _partial_snapshot()
        _assert_conversion(modules.a._convert_frame(_frame(prior, token), witness), None,
                           _receipt(b"{", None, termination="UNKNOWN", complete=False, error=-1))
        snapshot = _complete_snapshot()
        snapshot["history"] = SETUP + ["observe", "observe"]
        snapshot["observations"] = [prior["observations"][0],
                                    _observation(2, J[1:], allowance=4096)]
        ordinal = 2
        if variant == "elapsed":
            snapshot["elapsed_ms"] = 11
        elif variant == "stdout":
            snapshot["stdout"] = b"x"
        else:
            snapshot["observations"][0] = _observation(chunk=b"x", eof=False,
                                                       exited=False, code=None, active=1)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token, ordinal, operation), witness),
                       "SNAPSHOT_STALE")
    # An invalid poll preserves last accepted BEGIN diagnostic in public output.
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, _begin_snapshot(), ordinal=1)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SNAPSHOT_STALE",
                  ["begin", "poll"], _diagnostic())
    _assert_calls(modules, env, 1, 0)


def test_contract_08_partial_at_cap_keeps_state_without_reader(modules):
    env = _bridge(modules, [_observation(chunk=b"{", eof=False, exited=False, code=None, active=1)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "PARTIAL_RESULT", ["begin", "poll"],
                  _diagnostic(elapsed=12, size=1))
    _assert_private(env, _receipt(b"{", None, termination="UNKNOWN", complete=False, error=-1),
                    1, "POLL")
    _assert_calls(modules, env, 1, 0)


def test_contract_09_cumulative_partial_then_suffix_is_exact_json(modules):
    # C1: never append full J to the existing b'{'.
    env = _bridge(modules, [
        _observation(chunk=b"{", eof=False, exited=False, code=None, active=1),
        _observation(2, J[1:], allowance=4096)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    _assert_private(env, _receipt(), 2, "POLL")
    _assert_calls(modules, env, 2, 1)
    assert env.bridge._last_context["snapshot"]["observations"] == [
        _observation(chunk=b"{", eof=False, exited=False, code=None, active=1),
        _observation(2, J[1:], allowance=4096)]


def test_contract_10_timeout_exact_5000_does_not_cancel(modules):
    env = _bridge(modules, times=[5.0])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "TIME_LIMIT", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "TERMINATED", elapsed=5000, size=len(J), issues=["TIME_LIMIT"]))
    _assert_private(env, _receipt(complete=False, elapsed=5000, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


def test_contract_11_cancelled_even_with_confirmed_fake_termination(modules, monkeypatch):
    snapshot = _complete_snapshot()
    snapshot.update(status="UNKNOWN", output_complete=False, issues=["CANCELLATION_REQUESTED"],
                    cancellation={"requested": True, "sent": "SENT", "accepted": "ACCEPTED"})
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "CANCELLED", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "TERMINATED", elapsed=12, size=len(J),
                              issues=["CANCELLATION_REQUESTED"]))
    _assert_private(env, _receipt(complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


def test_contract_12_unknown_observation_does_not_reuse_confirmation(modules, monkeypatch):
    snapshot = _partial_snapshot()
    snapshot.update(status="UNKNOWN", issues=["OBSERVE_FAILED"], exit_code=None, termination="UNKNOWN")
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SUPERVISOR_UNKNOWN", ["begin", "poll"],
                  _diagnostic("UNKNOWN", elapsed=12, size=1, issues=["OBSERVE_FAILED"]))
    _assert_private(env, _receipt(b"{", None, termination="UNKNOWN", complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)
    # A prior TERMINATED/no-EOF partial can be invalidated by a fresh failure.
    token, witness = _pure_start(modules)
    prior = _complete_snapshot()
    prior.update(status="ACTIVE", output_complete=False)
    prior["observations"][0]["eof"] = False
    _assert_conversion(modules.a._convert_frame(_frame(prior, token), witness), None,
                       _receipt(complete=False, error=-1))
    failed = _complete_snapshot()
    failed.update(status="UNKNOWN", output_complete=False, termination="UNKNOWN", exit_code=None,
                  issues=["OBSERVE_FAILED"], history=SETUP + ["observe", "observe"],
                  observations=prior["observations"])
    _assert_conversion(modules.a._convert_frame(_frame(failed, token, 2), witness),
                       "SUPERVISOR_UNKNOWN", _receipt(code=None, termination="UNKNOWN",
                                                       complete=False, error=-1))


def test_contract_13_root_exit_with_active_job_stays_running_partial(modules):
    env = _bridge(modules, [_observation(active=1)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "PARTIAL_RESULT", ["begin", "poll"],
                  _diagnostic(elapsed=12, size=len(J)))
    _assert_private(env, _receipt(termination="UNKNOWN", complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


@pytest.mark.parametrize("released", [False, True])
def test_contract_14_close_refusal_is_issue_not_stage(modules, monkeypatch, released):
    snapshot = _complete_snapshot()
    snapshot.update(status="UNKNOWN", output_complete=False, issues=["CLOSE_FAILED"],
                    history=SETUP + ["observe", "close"],
                    stage="RELEASED" if released else "TERMINATED", pending=not released)
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness),
                       "CLOSURE_UNCONFIRMED", _receipt(complete=False, error=-1))
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "CLOSURE_UNCONFIRMED", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "RELEASED" if released else "TERMINATED",
                              pending=not released, elapsed=12, size=len(J), issues=["CLOSE_FAILED"]))
    _assert_private(env, _receipt(complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


@pytest.mark.parametrize("variant", ["missing", "wrong", "real", "authority", "int_false"])
def test_contract_15_provenance_loss_precedes_shape_and_binding(modules, monkeypatch, variant):
    snapshot = _complete_snapshot()
    if variant == "missing":
        del snapshot["provenance"]
    elif variant == "wrong":
        snapshot["provenance"] = "NATIVE"
    elif variant == "real":
        snapshot["real_observations"] = True
    elif variant == "authority":
        snapshot["live_authority"] = True
    else:
        snapshot["real_observations"] = 0
    snapshot["stdout"] = b"x" * 4097
    snapshot["request"]["request_id"] = "windows-precreate-runtime:c2"
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, object(), 2), witness),
                       "FAKE_PROVENANCE_LOST")
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "FAKE_PROVENANCE_LOST",
                  ["begin", "poll"], _diagnostic())
    _assert_calls(modules, env, 1, 0)


def test_contract_16_lifecycle_complete_invalid_json_is_tagged_unknown(modules):
    env = _bridge(modules, [_observation(chunk=b"{")])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    reader = {"fact": {"state": "UNKNOWN", "value": None, "source_ref": REF},
              "issue": "OUTPUT_INVALID", "diagnostic": None}
    _assert_outer(modules.a, result, "STOPPED", "OUTPUT_INVALID",
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=1), reader)
    _assert_private(env, _receipt(b"{"), 1, "POLL")
    _assert_calls(modules, env, 1, 1)


def test_contract_17_mismatch_observed_only_in_tagged_fake_result(modules):
    env = _bridge(modules, [_observation(chunk=MISMATCH_J)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "RUNTIME_MISMATCH",
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(MISMATCH_J)),
                  _reader_result("3.12.14", "RUNTIME_MISMATCH"))
    _assert_private(env, _receipt(MISMATCH_J), 1, "POLL")
    _assert_calls(modules, env, 1, 1)


@pytest.mark.parametrize("fault", ["missing_ref", "different_ref", "bare_fact", "extra_key"])
def test_contract_18_reader_provenance_loss_discards_result(modules, monkeypatch, fault):
    def corrupt(self, cycle, ref):
        result = modules.real_read(self, cycle, ref)  # consume real sealed fake runner first.
        assert result == _reader_result()
        if fault == "missing_ref":
            del result["fact"]["source_ref"]
        elif fault == "different_ref":
            result["fact"]["source_ref"] = "win32-precreate:c1:runtime"
        elif fault == "bare_fact":
            return result["fact"]
        else:
            result["native"] = True
        return result

    monkeypatch.setattr(modules.b.BoundedRuntimeReader, "read", corrupt)
    env = _bridge(modules)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "READER_PROVENANCE_LOST",
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)))
    _assert_calls(modules, env, 1, 1)


def test_contract_19_consumed_bridge_cannot_restart_through_another_adapter(modules):
    env = _bridge(modules)
    adapter = modules.a.ProbeReceiptAdapter(env.bridge)
    first = adapter.collect_fake("c1")
    _assert_outer(modules.a, first, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    for instance in (adapter, modules.a.ProbeReceiptAdapter(env.bridge)):
        _assert_outer(modules.a, instance.collect_fake("c1"), "STOPPED", "ADAPTER_CONSUMED", [])
    _assert_calls(modules, env, 1, 1)


def test_contract_20_fresh_close_cancel_timeout_composite_closure_wins(modules, monkeypatch):
    snapshot = _complete_snapshot(elapsed=5000)
    snapshot.update(status="UNKNOWN", output_complete=False, timed_out=True,
                    history=SETUP + ["observe", "cancel", "close"],
                    issues=["CLOSE_FAILED", "CANCELLATION_REQUESTED", "TIME_LIMIT"],
                    cancellation={"requested": True, "sent": "SENT", "accepted": "ACCEPTED"})
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "CLOSURE_UNCONFIRMED", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "TERMINATED", elapsed=5000, size=len(J),
                              issues=["CLOSE_FAILED", "CANCELLATION_REQUESTED", "TIME_LIMIT"]))
    _assert_private(env, _receipt(complete=False, elapsed=5000, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


def test_contract_21_success_on_last_permitted_poll_and_no_eof_progression(modules):
    # Normal accepted supervisor state: TERMINATED/CONFIRMED but still no EOF.
    env = _bridge(modules, [_observation(eof=False),
                           _observation(2, b"", allowance=4097 - len(J))])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    _assert_private(env, _receipt(), 2, "POLL")
    _assert_calls(modules, env, 2, 1)


def test_contract_22_setup_unknown_with_present_token_stops(modules):
    env = _bridge(modules, setup_fail="assign")
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SUPERVISOR_UNKNOWN", ["begin"],
                  _diagnostic("UNKNOWN", "SETUP", issues=["ASSIGN_FAILED"]))
    _assert_private(env, _receipt(b"", None, ownership="UNKNOWN", termination="UNKNOWN",
                                 complete=False, elapsed=0, error=-1), 0, "BEGIN")
    assert env.api.calls == ["new_session", "create_job", "create_suspended", "assign"]
    assert env.api.polls == 0 and modules.reader_calls == []
    snapshot = _begin_snapshot()
    snapshot.update(status="UNKNOWN", stage="SETUP", ownership="UNKNOWN", issues=["ASSIGN_FAILED"],
                    history=["create_job", "create_suspended", "assign"])
    no_session = modules.a._Witness("c1", _request(), None)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, None, 0, "BEGIN"), no_session),
                       "SESSION_UNCONFIRMED")


@pytest.mark.parametrize("token", [None, True, 1234, "session-looking-token", b"token", [], {}])
def test_primitive_tokens_cannot_establish_owned_session(modules, token):
    witness = modules.a._Witness("c1", _request(), token)
    _assert_conversion(modules.a._convert_frame(_frame(_begin_snapshot(), token, 0, "BEGIN"), witness),
                       "SESSION_UNCONFIRMED")


@pytest.mark.parametrize("marker", ["elapsed", "flag", "issue"])
def test_each_timeout_marker_stops_without_an_extra_millisecond(modules, marker):
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot()
    if marker == "elapsed":
        snapshot["elapsed_ms"] = 5000
    elif marker == "flag":
        snapshot["timed_out"] = True
    else:
        snapshot["issues"] = ["TIME_LIMIT"]
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness),
                       "TIME_LIMIT", _receipt(complete=False,
                                               elapsed=5000 if marker == "elapsed" else 12, error=-1))


@pytest.mark.parametrize("gate", ["shape", "request", "session", "freshness"])
def test_earlier_gates_precede_composite_closure_cancel_time(modules, gate):
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot(elapsed=5000)
    snapshot.update(status="UNKNOWN", output_complete=False, timed_out=True,
                    history=SETUP + ["observe", "cancel", "close"],
                    issues=["CLOSE_FAILED", "CANCELLATION_REQUESTED", "TIME_LIMIT"],
                    cancellation={"requested": True, "sent": "SENT", "accepted": "ACCEPTED"})
    frame = _frame(snapshot, token)
    if gate == "shape":
        snapshot["elapsed_ms"] = True
    elif gate == "request":
        snapshot["request"]["argv"][4] = "different code"
    elif gate == "session":
        frame["session"] = None
    else:
        frame["ordinal"] = 2
    _assert_conversion(modules.a._convert_frame(frame, witness), {
        "shape": "INPUT_INVALID", "request": "REQUEST_BINDING_MISMATCH",
        "session": "SESSION_BINDING_MISMATCH", "freshness": "SNAPSHOT_STALE"}[gate])


def test_accepted_maximum_poll_cap_does_not_require_extra_work(modules):
    env = _bridge(modules)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 512)
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    _assert_calls(modules, env, 1, 1)
    # The inclusive 64-character cycle uses the same fixed bounded request.
    expected = _request()
    expected["request_id"] = "windows-precreate-runtime:" + "a" * 64
    assert modules.a.runtime_request("a" * 64) == expected


@pytest.mark.parametrize("variant", [
    "stdout_4097", "stdout_bytearray", "stdout_text", "extra_snapshot_key", "missing_key",
    "frame_extra", "ordinal_bool", "ordinal_513", "elapsed_bool", "elapsed_negative",
    "attempted_int", "pending_int", "complete_int", "timed_out_int", "exit_bool",
    "exit_negative", "exit_too_large", "request_timeout_bool", "request_limit_bool",
    "argv_tuple", "argv_extra", "request_extra", "cancellation_requested_int",
    "cancellation_extra", "history_tuple", "history_519", "history_text_161",
    "errors_tuple", "errors_519", "error_bool", "error_extra", "issues_tuple",
    "issues_65", "issues_duplicate", "issue_non_ascii", "issue_text_161",
    "observations_tuple", "observations_513", "observation_extra", "chunk_bytearray",
    "chunk_over_allowance", "chunks_4098", "eof_int", "root_int", "active_bool",
    "active_negative", "active_too_large", "observation_code_bool",
    "running_has_code", "exited_no_code", "allowance_bool", "allowance_4098",
    "observation_ordinal_bool", "observation_ordinal_zero", "close_failed_stage",
])
def test_bounded_shapes_precede_binding_session_and_semantics(modules, monkeypatch, variant):
    snapshot = _complete_snapshot()
    frame = _frame(snapshot, object())  # Deliberately wrong token; shape comes first.
    if variant == "stdout_4097":
        snapshot["stdout"] = b"x" * 4097
    elif variant == "stdout_bytearray":
        snapshot["stdout"] = bytearray(J)
    elif variant == "stdout_text":
        snapshot["stdout"] = "{}"
    elif variant == "extra_snapshot_key":
        snapshot["receipt"] = {}
    elif variant == "missing_key":
        del snapshot["pending"]
    elif variant == "frame_extra":
        frame["provenance"] = TAG
    elif variant == "ordinal_bool":
        frame["ordinal"] = True
    elif variant == "ordinal_513":
        frame["ordinal"] = 513
    elif variant.startswith("elapsed_"):
        snapshot["elapsed_ms"] = True if variant == "elapsed_bool" else -1
    elif variant in ("attempted_int", "pending_int", "complete_int", "timed_out_int"):
        key = {"attempted_int": "attempted", "pending_int": "pending",
               "complete_int": "output_complete", "timed_out_int": "timed_out"}[variant]
        snapshot[key] = 1
    elif variant.startswith("exit_"):
        snapshot["exit_code"] = {"exit_bool": False, "exit_negative": -1,
                                  "exit_too_large": 2**32}[variant]
    elif variant.startswith("request_"):
        key = {"request_timeout_bool": "timeout_ms", "request_limit_bool": "max_output_bytes"}.get(variant)
        if key is None:
            snapshot["request"]["extra"] = 0
        else:
            snapshot["request"][key] = True
    elif variant == "argv_tuple":
        snapshot["request"]["argv"] = tuple(snapshot["request"]["argv"])
    elif variant == "argv_extra":
        snapshot["request"]["argv"].append("extra")
    elif variant == "cancellation_requested_int":
        snapshot["cancellation"]["requested"] = 0
    elif variant == "cancellation_extra":
        snapshot["cancellation"]["terminated"] = True
    elif variant == "history_tuple":
        snapshot["history"] = tuple(snapshot["history"])
    elif variant == "history_519":
        snapshot["history"] = ["observe"] * 519
    elif variant == "history_text_161":
        snapshot["history"] = ["x" * 161]
    elif variant == "errors_tuple":
        snapshot["errors"] = ()
    elif variant == "errors_519":
        snapshot["errors"] = [{"operation": "observe", "winerror": None}] * 519
    elif variant == "error_bool":
        snapshot["errors"] = [{"operation": "observe", "winerror": True}]
    elif variant == "error_extra":
        snapshot["errors"] = [{"operation": "observe", "winerror": 5, "handle": 1}]
    elif variant == "issues_tuple":
        snapshot["issues"] = ()
    elif variant == "issues_65":
        snapshot["issues"] = ["I" + str(index) for index in range(65)]
    elif variant == "issues_duplicate":
        snapshot["issues"] = ["OBSERVE_FAILED", "OBSERVE_FAILED"]
    elif variant == "issue_non_ascii":
        snapshot["issues"] = ["BAD\nISSUE"]
    elif variant == "issue_text_161":
        snapshot["issues"] = ["X" * 161]
    elif variant == "observations_tuple":
        snapshot["observations"] = tuple(snapshot["observations"])
    elif variant == "observations_513":
        snapshot["observations"] = [_observation(chunk=b"")] * 513
    elif variant == "observation_extra":
        snapshot["observations"][0]["session"] = object()
    elif variant == "chunk_bytearray":
        snapshot["observations"][0]["chunk"] = bytearray(J)
    elif variant == "chunk_over_allowance":
        snapshot["observations"][0]["allowance"] = len(J) - 1
    elif variant == "chunks_4098":
        snapshot["observations"] = [_observation(chunk=b"x" * 4097),
                                    _observation(2, b"x", allowance=1)]
    elif variant in ("eof_int", "root_int", "active_bool", "active_negative", "active_too_large",
                     "observation_code_bool", "running_has_code", "exited_no_code",
                     "allowance_bool", "allowance_4098", "observation_ordinal_bool",
                     "observation_ordinal_zero"):
        observation = snapshot["observations"][0]
        if variant == "running_has_code":
            observation["root_exited"] = False
        elif variant == "exited_no_code":
            observation["exit_code"] = None
        else:
            key, value = {
                "eof_int": ("eof", 1), "root_int": ("root_exited", 1),
                "active_bool": ("active_processes", False),
                "active_negative": ("active_processes", -1),
                "active_too_large": ("active_processes", 2**32),
                "observation_code_bool": ("exit_code", False),
                "allowance_bool": ("allowance", True), "allowance_4098": ("allowance", 4098),
                "observation_ordinal_bool": ("ordinal", True),
                "observation_ordinal_zero": ("ordinal", 0),
            }[variant]
            observation[key] = value
    elif variant == "close_failed_stage":
        snapshot["stage"] = "CLOSE_FAILED"  # C1: this is never a stage enum.
    else:
        raise AssertionError("Unspecified literal variant")
    snapshot["request"]["request_id"] = "windows-precreate-runtime:c2"
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(frame, witness), "INPUT_INVALID")
    env = _bridge(modules)
    same_call = env.bridge._poll_frame

    def invalid_poll(cycle, ordinal):
        same_call(cycle, ordinal)
        return frame

    monkeypatch.setattr(env.bridge, "_poll_frame", invalid_poll)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "INPUT_INVALID", ["begin", "poll"], _diagnostic())
    _assert_private(env, _receipt(b"", None, termination="UNKNOWN", complete=False,
                                 elapsed=0, error=-1), 0, "BEGIN")
    _assert_calls(modules, env, 1, 0)


def test_retained_4096_observed_4097_sentinel_is_output_limit(modules):
    env = _bridge(modules, [_observation(chunk=b"x" * 4097)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "OUTPUT_LIMIT", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "TERMINATED", elapsed=12, size=4096, issues=["OUTPUT_LIMIT"]))
    _assert_private(env, _receipt(b"x" * 4096, complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)
    # Missing OUTPUT_LIMIT flag still cannot turn an attempted sentinel into success.
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot(b"x" * 4096)
    snapshot["observations"][0]["chunk"] = b"x" * 4097
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness),
                       "OUTPUT_LIMIT", _receipt(b"x" * 4096, complete=False, error=-1))


@pytest.mark.parametrize("code", [1, 259, 2**32 - 1])
def test_observed_nonzero_exit_is_not_running_or_success(modules, code):
    env = _bridge(modules, [_observation(code=code)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "PROBE_EXIT_NONZERO", ["begin", "poll"],
                  _diagnostic("UNKNOWN", "TERMINATED", elapsed=12, size=len(J),
                              issues=["PROBE_EXIT_NONZERO"]))
    _assert_private(env, _receipt(code=code, complete=False, error=-1), 1, "POLL")
    _assert_calls(modules, env, 1, 0)


@pytest.mark.parametrize("winner", ["cancel", "time", "output", "nonzero", "unknown"])
def test_semantic_priority_after_binding_and_freshness(modules, winner):
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot()
    snapshot.update(status="UNKNOWN", output_complete=False, exit_code=7, issues=["OBSERVE_FAILED"])
    snapshot["observations"][0]["exit_code"] = 7
    expected, elapsed, stdout = "SUPERVISOR_UNKNOWN", 12, J
    if winner in ("cancel", "time", "output"):
        snapshot["stdout"] = b"x" * 4096
        snapshot["observations"][0]["chunk"] = b"x" * 4097
        expected, stdout = "OUTPUT_LIMIT", b"x" * 4096
    if winner in ("cancel", "time"):
        snapshot.update(elapsed_ms=5000, timed_out=True)
        expected, elapsed = "TIME_LIMIT", 5000
    if winner == "cancel":
        snapshot["cancellation"] = {"requested": True, "sent": "SENT", "accepted": "ACCEPTED"}
        expected = "CANCELLED"
    if winner == "nonzero":
        expected = "PROBE_EXIT_NONZERO"
    if winner == "unknown":
        snapshot["exit_code"] = 0
        snapshot["observations"][0]["exit_code"] = 0
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness), expected,
                       _receipt(stdout, 0 if winner == "unknown" else 7,
                                complete=False, elapsed=elapsed, error=-1))


@pytest.mark.parametrize("marker", ["requested", "sent", "accepted", "history", "issue"])
def test_each_cancel_marker_independently_stops(modules, marker):
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot()
    if marker == "requested":
        snapshot["cancellation"]["requested"] = True
    elif marker == "sent":
        snapshot["cancellation"]["sent"] = "UNKNOWN"
    elif marker == "accepted":
        snapshot["cancellation"]["accepted"] = "REJECTED"
    elif marker == "history":
        snapshot["history"].append("cancel")
        snapshot["issues"] = ["CANCELLATION_REQUESTED"]  # Fresh terminal refusal.
    else:
        snapshot["issues"] = ["CANCEL_RECEIPT_INVALID"]
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness),
                       "CANCELLED", _receipt(complete=False, error=-1))


@pytest.mark.parametrize("variant", ["ownership", "pending", "attempted", "termination",
                                      "stage", "status", "complete", "active", "eof", "stdout"])
def test_inconsistent_success_never_reaches_reader(modules, monkeypatch, variant):
    snapshot = _complete_snapshot()
    if variant == "ownership":
        snapshot["ownership"] = "UNKNOWN"
    elif variant == "pending":
        snapshot["pending"] = False
    elif variant == "attempted":
        snapshot["attempted"] = False
    elif variant == "termination":
        snapshot["termination"] = "UNKNOWN"
    elif variant == "stage":
        snapshot["stage"] = "RUNNING"
    elif variant == "status":
        snapshot["status"] = "ACTIVE"
    elif variant == "complete":
        snapshot["output_complete"] = False
    elif variant == "active":
        snapshot["observations"][0]["active_processes"] = 1
    elif variant == "eof":
        snapshot["observations"][0]["eof"] = False
    else:
        snapshot["stdout"] = b"x"
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(_frame(snapshot, token), witness),
                       "SUPERVISOR_UNKNOWN",
                       _receipt(stdout=b"x" if variant == "stdout" else J,
                                ownership="UNKNOWN" if variant == "ownership" else "CONFIRMED",
                                termination="UNKNOWN" if variant == "termination" else "CONFIRMED",
                                complete=False, error=-1))
    env = _bridge(modules)
    _replace_poll(monkeypatch, env, snapshot)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SUPERVISOR_UNKNOWN", ["begin", "poll"],
                  _diagnostic("ACTIVE" if variant == "status" else "COMPLETE",
                              "RUNNING" if variant == "stage" else "TERMINATED",
                              pending=variant != "pending", elapsed=12,
                              size=1 if variant == "stdout" else len(J)))
    _assert_calls(modules, env, 1, 0)


def test_bounded_list_upper_edges_and_last_nonzero_error_are_retained(modules):
    # Literals at the inclusive schema limits; these are impossible fake states,
    # not a replay of supervisor implementation or a second 512-poll test run.
    snapshot = _begin_snapshot()
    snapshot.update(status="UNKNOWN", stage="SETUP", ownership="UNKNOWN",
                    issues=["I" + str(index) for index in range(64)],
                    history=["observe"] * 518,
                    observations=[_observation(index + 1, b"") for index in range(512)],
                    errors=[{"operation": "observe", "winerror": None}] * 514 + [
                        {"operation": "observe", "winerror": 5},
                        {"operation": "observe", "winerror": 0},
                        {"operation": "observe", "winerror": 87},
                        {"operation": "observe", "winerror": None}])
    witness = modules.a._Witness("c1", _request(), object())
    result = modules.a._convert_frame(_frame(snapshot, witness.session, 0, "BEGIN"), witness)
    _assert_conversion(result, "SUPERVISOR_UNKNOWN",
                       _receipt(b"", None, ownership="UNKNOWN", termination="UNKNOWN",
                                complete=False, elapsed=0, error=87))
    assert result["snapshot"]["errors"] == snapshot["errors"]
    assert result["snapshot"]["issues"] == snapshot["issues"]


@pytest.mark.parametrize("fault", ["provenance", "binding", "session", "freshness"])
def test_conversion_invalidation_cannot_be_followed_by_valid_complete(modules, fault):
    token, witness = _pure_start(modules)
    snapshot = _complete_snapshot()
    frame = _frame(snapshot, token)
    issue = {"provenance": "FAKE_PROVENANCE_LOST", "binding": "REQUEST_BINDING_MISMATCH",
             "session": "SESSION_BINDING_MISMATCH", "freshness": "SNAPSHOT_STALE"}[fault]
    if fault == "provenance":
        snapshot["provenance"] = "NATIVE"
    elif fault == "binding":
        snapshot["request"]["request_id"] = "windows-precreate-runtime:c2"
    elif fault == "session":
        frame["session"] = object()
    else:
        frame["ordinal"] = 2
    _assert_conversion(modules.a._convert_frame(frame, witness), issue)
    _assert_conversion(modules.a._convert_frame(_frame(_complete_snapshot(), token), witness),
                       "SNAPSHOT_STALE")
    assert witness.terminal is True and witness.last_ordinal == 0
    assert witness.prior_snapshot == _begin_snapshot()


def test_completed_converter_cannot_adopt_a_later_frame(modules):
    token, witness = _pure_start(modules)
    _assert_conversion(modules.a._convert_frame(_frame(_complete_snapshot(), token), witness),
                       None, _receipt(), candidate=True)
    later = _complete_snapshot()
    later.update(status="UNKNOWN", output_complete=False, issues=["OBSERVE_FAILED"],
                 history=SETUP + ["observe", "observe"])
    _assert_conversion(modules.a._convert_frame(_frame(later, token, 2), witness), "SNAPSHOT_STALE")
    assert witness.prior_snapshot == _complete_snapshot()


@pytest.mark.parametrize("phase", ["begin", "poll"])
def test_bridge_exception_consumes_latch_and_has_no_retry(modules, monkeypatch, phase):
    env = _bridge(modules)
    real = env.bridge._begin_frame if phase == "begin" else env.bridge._poll_frame

    def failure(*args):
        assert env.bridge._consumed is True  # Latch is consumed BEFORE driving.
        real(*args)
        raise RuntimeError("Inert injected bridge failure")

    monkeypatch.setattr(env.bridge, "_begin_frame" if phase == "begin" else "_poll_frame", failure)
    adapter = modules.a.ProbeReceiptAdapter(env.bridge)
    result = adapter.collect_fake("c1", 2)
    _assert_outer(modules.a, result, "STOPPED", "SUPERVISOR_UNKNOWN",
                  ["begin"] if phase == "begin" else ["begin", "poll"],
                  None if phase == "begin" else _diagnostic())
    _assert_outer(modules.a, adapter.collect_fake("c1"), "STOPPED", "ADAPTER_CONSUMED", [])
    _assert_outer(modules.a, modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1"),
                  "STOPPED", "ADAPTER_CONSUMED", [])
    _assert_calls(modules, env, 0 if phase == "begin" else 1, 0)


def test_reader_cannot_replace_consumption_with_a_bare_success(modules, monkeypatch):
    invocations = []

    def unconsumed(self, cycle, source_ref):
        invocations.append((cycle, source_ref))
        return _reader_result()  # Does not use the sealed runner: must fail.

    monkeypatch.setattr(modules.b.BoundedRuntimeReader, "read", unconsumed)
    env = _bridge(modules)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "READER_PROVENANCE_LOST",
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)))
    assert invocations == [("c1", REF)]
    _assert_calls(modules, env, 1, 0)


@pytest.mark.parametrize("value", [-1, 2**40])
def test_reader_exact_int_pointer_mismatch_is_preserved(modules, value):
    # Keep accepted reader semantics, including signed/large mismatch diagnostics.
    raw = (b'{"executable":"C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",'
           b'"implementation":"CPython","version":"3.12.10","system":"Windows",'
           b'"machine":"AMD64","pointer_bits":' + str(value).encode("ascii") + b'}')
    expected = _reader_result(issue="RUNTIME_MISMATCH")
    expected["fact"]["value"]["pointer_bits"] = value
    expected["diagnostic"]["pointer_bits"] = value
    env = _bridge(modules, [_observation(chunk=raw)])
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "RUNTIME_MISMATCH",
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(raw)), expected)
    _assert_calls(modules, env, 1, 1)


@pytest.mark.parametrize("variant", ["object", "bridge_subclass", "supervisor_subclass", "services_subclass"])
def test_services_must_be_exact_fake_types_before_any_driving(modules, variant):
    env = _bridge(modules)
    services = env.bridge
    if variant == "object":
        services = object()
    elif variant == "bridge_subclass":
        class OtherBridge(modules.a.FakeProbeBridge):
            pass
        services = OtherBridge(modules.s, modules.b, env.api, env.clock, env.lock)
    elif variant == "supervisor_subclass":
        class OtherSupervisor(modules.s.ProbeSupervisor):
            pass
        env.bridge.supervisor = OtherSupervisor()
    else:
        class OtherServices(modules.s.FakeSupervisorServices):
            pass
        env.bridge._services = OtherServices(env.api, env.clock, env.lock)
    result = modules.a.ProbeReceiptAdapter(services).collect_fake("c1")
    _assert_outer(modules.a, result, "STOPPED", "SERVICES_INVALID", [], cycle=None)
    assert env.api.calls == [] and env.clock.calls == 0 and env.lock.calls == []
    assert modules.reader_calls == []


def test_sealed_runner_exact_request_detached_one_use(modules):
    literal = _receipt()
    runner = modules.a._SealedRunner(literal)
    literal["request"]["argv"][4] = "changed caller input"
    result = runner.run(_request())
    assert result == _receipt() and set(result) == RECEIPT_KEYS
    result["request"]["argv"][4] = "changed returned data"
    with pytest.raises(ValueError):
        runner.run(_request())
    for variant in ("other_id", "argv_tuple", "timeout_bool"):
        wrong = _request()
        if variant == "other_id":
            wrong["request_id"] = "windows-precreate-runtime:c2"
        elif variant == "argv_tuple":
            wrong["argv"] = tuple(wrong["argv"])
        else:
            wrong["timeout_ms"] = True
        sealed = modules.a._SealedRunner(_receipt())
        with pytest.raises(ValueError):
            sealed.run(wrong)
        with pytest.raises(ValueError):
            sealed.run(_request())  # Wrong first call cannot reset the latch.
    assert modules.reader_calls == []


def test_conversion_detaches_nested_input_result_and_witness(modules):
    token = object()
    witness = modules.a._Witness("c1", _request(), token)
    literal = _begin_snapshot()
    first = modules.a._convert_frame(_frame(literal, token, 0, "BEGIN"), witness)
    literal["request"]["argv"][4] = "input mutation"
    literal["history"].append("close")
    first["snapshot"]["cancellation"]["requested"] = True
    first["receipt"]["request"]["argv"][4] = "result mutation"
    assert witness.prior_snapshot == _begin_snapshot()
    complete = _complete_snapshot()
    converted = modules.a._convert_frame(_frame(complete, token), witness)
    _assert_conversion(converted, None, _receipt(), candidate=True)
    complete["observations"][0]["chunk"] = b"bad"
    complete["request"]["argv"][4] = "later input mutation"
    assert converted["snapshot"] == _complete_snapshot()
    assert converted["receipt"] == _receipt()


def test_public_and_private_fake_diagnostics_are_detached(modules, monkeypatch):
    env = _bridge(modules)
    literal = _complete_snapshot()
    _replace_poll(monkeypatch, env, literal)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    literal["request"]["argv"][4] = "input mutation"
    literal["issues"].append("CLOSE_FAILED")
    literal["observations"][0]["chunk"] = b"bad"
    assert env.bridge._last_context["snapshot"] == _complete_snapshot()
    _assert_private(env, _receipt(), 1, "POLL")
    result["diagnostic"]["supervisor_issues"].append("public mutation")
    result["fake_reader_result"]["result"]["fact"]["value"]["version"] = "3.12.14"
    assert result["fake_reader_result"]["result"]["diagnostic"] == _value()
    assert env.bridge._last_context["snapshot"] == _complete_snapshot()
    assert env.bridge._last_receipt == _receipt()
    _assert_calls(modules, env, 1, 1)


@pytest.mark.parametrize("fault", [
    "bare_receipt", "bare_fact", "bare_reader", "untagged_reader", "outer_tag", "inner_tag",
    "outer_false_int", "inner_false_int", "lost_ref", "native_ref", "wrong_cycle_ref",
    "current_observed", "execute_int", "admission_true", "extra_key", "missing_key",
    "calls_tuple", "reader_before_poll", "duplicate_begin", "reader_twice", "extra_call",
    "diagnostic_extra", "diagnostic_bool_elapsed", "fact_extra", "fact_pointer_bool",
])
def test_outer_validator_rejects_envelope_loss_and_corruption(modules, fault):
    env = _bridge(modules)
    result = modules.a.ProbeReceiptAdapter(env.bridge).collect_fake("c1")
    _assert_outer(modules.a, result, "COMPLETE_FAKE_ONLY", None,
                  ["begin", "poll", "reader.read"],
                  _diagnostic("COMPLETE", "TERMINATED", elapsed=12, size=len(J)), _reader_result())
    if fault == "bare_receipt":
        _assert_private(env, _receipt(), 1, "POLL")
        result = env.bridge._last_receipt
    elif fault == "bare_fact":
        result = result["fake_reader_result"]["result"]["fact"]
    elif fault == "bare_reader":
        result = result["fake_reader_result"]["result"]
    elif fault == "untagged_reader":
        result["fake_reader_result"] = result["fake_reader_result"]["result"]
    elif fault == "outer_tag":
        result["provenance"] = "FAKE_WINDOWS_API_TEST_ONLY"
    elif fault == "inner_tag":
        result["fake_reader_result"]["provenance"] = "FAKE_WINDOWS_API_TEST_ONLY"
    elif fault == "outer_false_int":
        result["real_observations"] = 0
    elif fault == "inner_false_int":
        result["fake_reader_result"]["live_authority"] = 0
    elif fault in ("lost_ref", "native_ref", "wrong_cycle_ref"):
        result["fake_reader_result"]["result"]["fact"]["source_ref"] = {
            "lost_ref": None, "native_ref": "win32-precreate:c1:runtime",
            "wrong_cycle_ref": "fake-windows-binding:probe-adapter:c2:runtime"}[fault]
    elif fault == "current_observed":
        result["current_runtime"] = {"state": "OBSERVED", "value": _value(), "source_ref": REF}
    elif fault == "execute_int":
        result["execute"] = 0
    elif fault == "admission_true":
        result["admission"] = True
    elif fault == "extra_key":
        result["receipt"] = _receipt()
    elif fault == "missing_key":
        del result["current_quiescence"]
    elif fault == "calls_tuple":
        result["calls"] = tuple(result["calls"])
    elif fault == "reader_before_poll":
        result["calls"] = ["begin", "reader.read"]
    elif fault == "duplicate_begin":
        result["calls"] = ["begin", "begin", "poll", "reader.read"]
    elif fault == "reader_twice":
        result["calls"] = ["begin", "poll", "reader.read", "reader.read"]
    elif fault == "extra_call":
        result["calls"] = ["begin", "poll", "release", "reader.read"]
    elif fault == "diagnostic_extra":
        result["diagnostic"]["receipt"] = _receipt()
    elif fault == "diagnostic_bool_elapsed":
        result["diagnostic"]["elapsed_ms"] = True
    elif fault == "fact_extra":
        result["fake_reader_result"]["result"]["fact"]["live_authority"] = True
    elif fault == "fact_pointer_bool":
        result["fake_reader_result"]["result"]["fact"]["value"]["pointer_bits"] = True
    else:
        raise AssertionError("Unspecified envelope corruption")
    assert modules.a.validate_outer_result(result) is False
    _assert_calls(modules, env, 1, 1)
