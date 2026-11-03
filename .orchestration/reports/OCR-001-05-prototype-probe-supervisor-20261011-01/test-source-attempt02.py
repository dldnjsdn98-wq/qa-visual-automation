"""SOURCE+FAKE support for prototype-probe-supervisor-20261011-01.

Requested gpt-6.1-sol/high; actual unverified. Authored without executing,
importing, compiling or parsing production source. Parent is the sole runner
(focused new file, needed1/max2). No existing support is reopened here.

The parent-run harness evaluates ONLY this zero-import source in an isolated
namespace with imports/open/eval trapped. Every runtime seam is an inert fake;
no worker package import, real clock, lock, process, Job or ctypes is used.
AST checks below are source-only coverage, not native/ABI qualification.
"""

import ast
import builtins
from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "worker/ocr/preparation_probe_supervisor.py"
BINDING = ROOT / "worker/ocr/preparation_windows_binding.py"
CYCLE = "prototype-probe-supervisor-20261011-01"
OTHER_CYCLE = "foreign-cycle"
PROJECT = "C:/Dev/qa-visual-automation"
LAUNCHER = PROJECT + "/.venv/Scripts/python.exe"
EXPECTED_PROBE = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8},ensure_ascii=True))"
)
SETUP = ["new_session", "create_job", "create_suspended", "assign", "resume"]


def forbidden(*args, **kwargs):
    raise AssertionError("Accidental import or real API access in SOURCE+FAKE test")


@pytest.fixture
def subject():
    # Direct source evaluation avoids worker/__init__, importlib, real native
    # factories and bytecode caches. This is performed only by the parent run.
    safe = vars(builtins).copy()
    safe.update(__import__=forbidden, open=forbidden, eval=forbidden)
    namespace = {"__builtins__": safe, "__name__": "fake_probe_supervisor_subject"}
    exec(compile(SOURCE.read_text(encoding="utf-8"), str(SOURCE), "exec"), namespace)
    return SimpleNamespace(**namespace)


def expected_request(cycle=CYCLE):
    return {
        "request_id": "windows-precreate-runtime:" + cycle,
        "executable": LAUNCHER,
        "argv": [LAUNCHER, "-I", "-S", "-c", EXPECTED_PROBE],
        "cwd": PROJECT,
        "timeout_ms": 5000,
        "max_output_bytes": 4096,
    }


class Clock:
    def __init__(self):
        self.now = 100.0
        self.calls = 0
        self.failure = None

    def monotonic(self):
        self.calls += 1
        if self.failure is not None:
            raise self.failure
        return self.now


class Lock:
    """Deterministic nonblocking lock; no threads or native synchronization."""

    def __init__(self):
        self.held = False
        self.acquisitions = []
        self.releases = 0
        self.acquire_failure = None
        self.acquire_result = True
        self.release_result = None

    def acquire(self, blocking):
        assert blocking is False, "Supervisor must never wait for its lock"
        self.acquisitions.append(blocking)
        if self.acquire_failure is not None:
            raise self.acquire_failure
        if self.held:
            return False
        if self.acquire_result is not True:
            return self.acquire_result
        self.held = True
        return True

    def release(self):
        assert self.held, "Unowned/double lock release"
        self.held = False
        self.releases += 1
        if isinstance(self.release_result, BaseException):
            raise self.release_result
        return self.release_result


class JobAPI:
    """Session is object(), deliberately without PID/handle/OS resources.

    Behaviors are reply transformations or exceptions. The fake records method
    attempts BEFORE injecting failures, exposing accidental retry/double action.
    Observation plans never read anything. A 4097th sentinel byte detects
    overflow; other malformed plans test refusal of out-of-allowance replies.
    """

    def __init__(self, lock):
        self.lock = lock
        self.token = object()
        self.cycle = None
        self.request = None
        self.calls = []
        self.allowances = []
        self.behaviors = {}
        self.observations = []
        self.callback = None
        self.last_reply = None
        self.missing_session = False

    def _call(self, operation, session):
        assert self.lock.held, "Every API action must be serialized"
        assert session is self.token, "Foreign session forwarded to API"
        self.calls.append(operation)
        if self.callback is not None:
            self.callback(operation)

    def new_session(self, cycle, request):
        assert self.lock.held
        self.calls.append("new_session")
        self.cycle = cycle
        self.request = request
        assert request == expected_request(cycle)
        behavior = self.behaviors.get("new_session")
        if isinstance(behavior, BaseException):
            raise behavior
        if callable(behavior):
            behavior(request)
        return None if self.missing_session else self.token

    def _reply(self, operation, session, **extra):
        self._call(operation, session)
        reply = {"session": session, "cycle_id": self.cycle,
                 "operation": operation, "ok": True, **extra}
        behavior = self.behaviors.get(operation)
        if isinstance(behavior, BaseException):
            raise behavior
        if callable(behavior):
            reply = behavior(reply)
        self.last_reply = reply
        return reply

    def create_job(self, session):
        return self._reply("create_job", session)

    def create_suspended(self, session):
        return self._reply("create_suspended", session)

    def assign(self, session):
        return self._reply("assign", session)

    def resume(self, session):
        return self._reply("resume", session)

    def observe(self, session, allowance):
        assert type(allowance) is int and 0 <= allowance <= 4097
        self.allowances.append(allowance)
        event = self.observations.pop(0) if self.observations else {}
        return self._reply(
            "observe", session,
            **{"chunk": b"", "eof": False, "root_exited": False,
               "exit_code": None, "active_processes": 1, **event},
        )

    def cancel(self, session):
        return self._reply("cancel", session, sent=True)

    def close(self, session):
        return self._reply("close", session)


@pytest.fixture
def rig(subject):
    clock, lock = Clock(), Lock()
    api = JobAPI(lock)
    services = subject.FakeSupervisorServices(api, clock, lock)
    supervisor = subject.ProbeSupervisor(services)
    return SimpleNamespace(subject=subject, clock=clock, lock=lock, api=api,
                           services=services, supervisor=supervisor)


def provenance(receipt):
    assert type(receipt) is dict
    assert receipt["provenance"] == "FAKE_JOB_API_TEST_ONLY"
    assert receipt["live_authority"] is False
    assert receipt["real_observations"] is False
    assert type(receipt["stdout"]) is bytes
    assert type(receipt["issues"]) is list
    assert type(receipt["history"]) is list
    assert type(receipt["observations"]) is list
    assert type(receipt["errors"]) is list
    assert type(receipt["supervisor_id"]) is str
    assert receipt["ownership"] in ("UNKNOWN", "CONFIRMED")
    assert receipt["termination"] in ("UNKNOWN", "CONFIRMED")
    assert receipt["cancellation"]["sent"] in ("NOT_SENT", "SENT", "UNKNOWN")
    assert receipt["cancellation"]["accepted"] in ("UNKNOWN", "ACCEPTED", "REJECTED")


def issue_codes(receipt):
    assert all(type(item) is str for item in receipt["issues"])
    return set(receipt["issues"])


def begin(rig):
    receipt = rig.supervisor.begin(CYCLE)
    provenance(receipt)
    assert rig.api.calls == SETUP
    assert receipt["attempted"] is True
    assert receipt["pending"] is True
    assert receipt["ownership"] == "CONFIRMED"
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["request"] == expected_request()
    return receipt


def terminate(rig, **extra):
    rig.api.observations.append({"root_exited": True, "active_processes": 0,
                                 "exit_code": 0, "eof": True, **extra})
    return rig.supervisor.poll(CYCLE)


def test_import_default_and_live_gate_are_inert(subject):
    supervisor = subject.ProbeSupervisor()
    for receipt in (supervisor.snapshot(), supervisor.begin(CYCLE),
                    supervisor.poll(CYCLE), supervisor.cancel(CYCLE),
                    supervisor.release(CYCLE)):
        provenance(receipt)
        assert receipt["attempted"] is False
        assert receipt["pending"] is False
        assert receipt["ownership"] == receipt["termination"] == "UNKNOWN"
    # Every import is trapped, including ones already in sys.modules. If gate
    # ordering regresses, AssertionError cannot masquerade as the gate error.
    for packet in (None, True, False, {}, {"approved": True, "execute": True}):
        with pytest.raises(subject.LiveSupervisorUnbound):
            subject.native_services_from_reviewed_packet(packet)


def test_exact_request_and_probe_match_accepted_binding(subject):
    assert subject.PROBE_CODE == EXPECTED_PROBE
    assert subject.runtime_request(CYCLE) == expected_request()
    # AST literal comparison does not import/execute the accepted binding.
    tree = ast.parse(BINDING.read_text(encoding="utf-8"))
    code = next(node.value for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "PROBE_CODE" for t in node.targets))
    assert ast.literal_eval(code) == subject.PROBE_CODE
    first = subject.runtime_request(CYCLE)
    second = subject.runtime_request(CYCLE)
    first["argv"][0] = "caller-corruption"
    first["timeout_ms"] = 1
    assert second == expected_request()


@pytest.mark.parametrize("cycle", [None, True, 1, "", "UPPER", "bad/cycle", "bad cycle",
                                  ".hidden", "a" * 65, "한글", "a\n"])
def test_invalid_cycle_has_no_api_effects_or_consumed_attempt(rig, cycle):
    assert rig.subject.runtime_request(cycle) is None
    receipt = rig.supervisor.begin(cycle)
    assert receipt["attempted"] is False
    assert receipt["pending"] is False
    assert rig.api.calls == []
    begin(rig)


def test_order_assignment_ownership_and_single_attempt_latch(rig):
    receipt = begin(rig)
    assert receipt["output_complete"] is False
    assert receipt["cancellation"] == {"requested": False, "sent": "NOT_SENT", "accepted": "UNKNOWN"}
    for cycle in (CYCLE, OTHER_CYCLE):
        rig.supervisor.begin(cycle)
    assert rig.api.calls == SETUP


@pytest.mark.parametrize("failure", ["exception", "missing-token", "clock"])
def test_session_preparation_failure_consumes_attempt_without_any_resource_call(rig, failure):
    if failure == "exception":
        rig.api.behaviors["new_session"] = RuntimeError("fake session failure")
    elif failure == "missing-token":
        rig.api.missing_session = True
    else:
        rig.clock.failure = RuntimeError("fake clock failure")
    receipt = rig.supervisor.begin(CYCLE)
    assert receipt["attempted"] is True
    assert receipt["pending"] is False
    assert receipt["ownership"] == receipt["termination"] == "UNKNOWN"
    assert "SESSION_UNKNOWN" in issue_codes(receipt)
    rig.supervisor.begin(CYCLE)
    rig.supervisor.begin(OTHER_CYCLE)
    assert rig.api.calls == ([] if failure == "clock" else ["new_session"])


@pytest.mark.parametrize("method", SETUP[1:])
@pytest.mark.parametrize("failure", ["negative", "exception"])
def test_setup_failure_retains_pending_and_never_retries(rig, method, failure):
    rig.api.behaviors[method] = (RuntimeError("fake setup failure") if failure == "exception"
                                 else lambda reply: {**reply, "ok": False})
    receipt = rig.supervisor.begin(CYCLE)
    expected = SETUP[:SETUP.index(method) + 1]
    assert rig.api.calls == expected
    assert receipt["attempted"] is receipt["pending"] is True
    assert receipt["ownership"] == ("CONFIRMED" if method == "resume" else "UNKNOWN")
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["issues"]
    rig.supervisor.begin(CYCLE)
    rig.supervisor.begin(OTHER_CYCLE)
    rig.supervisor.release(CYCLE)
    assert rig.api.calls == expected
    assert rig.supervisor.snapshot()["pending"] is True


@pytest.mark.parametrize("field,value", [("session", None), ("cycle_id", OTHER_CYCLE),
                                         ("operation", "resume"), ("ok", 1)])
def test_assignment_receipt_mismatch_never_resumes_or_confirms_ownership(rig, field, value):
    rig.api.behaviors["assign"] = lambda reply: {**reply, field: value}
    receipt = rig.supervisor.begin(CYCLE)
    assert rig.api.calls == SETUP[:-1]
    assert receipt["ownership"] == receipt["termination"] == "UNKNOWN"
    assert receipt["pending"] is True
    assert receipt["issues"]
    rig.supervisor.begin(CYCLE)
    rig.supervisor.release(CYCLE)
    assert "resume" not in rig.api.calls
    assert "close" not in rig.api.calls


def test_foreign_session_identity_is_rejected_even_when_equal(rig):
    class EqualToken:
        def __eq__(self, other):
            return True

    rig.api.behaviors["assign"] = lambda reply: {**reply, "session": EqualToken()}
    receipt = rig.supervisor.begin(CYCLE)
    assert receipt["ownership"] == "UNKNOWN"
    assert rig.api.calls == SETUP[:-1]


def test_request_given_to_api_is_independent_of_retained_request(rig):
    def corrupt(request):
        request["argv"][:] = ["foreign"]
        request["timeout_ms"] = 1
        request["injected"] = True

    rig.api.behaviors["new_session"] = corrupt
    receipt = begin(rig)
    assert receipt["request"] == expected_request()
    assert rig.supervisor.snapshot()["request"] == expected_request()


@pytest.mark.parametrize("method", ["poll", "cancel", "release"])
def test_wrong_cycle_cannot_observe_cancel_or_release_owned_session(rig, method):
    begin(rig)
    before = list(rig.api.calls)
    receipt = getattr(rig.supervisor, method)(OTHER_CYCLE)
    assert rig.api.calls == before
    assert receipt["cycle_id"] == CYCLE
    assert receipt["pending"] is True
    assert receipt["termination"] == "UNKNOWN"


def test_single_bounded_poll_and_monotonic_elapsed(rig):
    begin(rig)
    rig.clock.now += 0.125
    rig.api.observations.append({"chunk": b"abc"})
    receipt = rig.supervisor.poll(CYCLE)
    assert rig.api.calls == SETUP + ["observe"]
    assert rig.api.allowances == [4097]
    assert receipt["elapsed_ms"] == 125
    assert receipt["stdout"] == b"abc"
    assert receipt["timed_out"] is False
    assert receipt["output_complete"] is False
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls


@pytest.mark.parametrize("invalid", [True, None, -1.0, float("nan"), float("inf"), 10**12 + 1])
def test_invalid_clock_reads_force_query_only_without_automatic_cleanup(rig, invalid):
    begin(rig)
    rig.clock.now = invalid
    receipt = rig.supervisor.poll(CYCLE)
    assert "CLOCK_UNKNOWN" in issue_codes(receipt)
    assert rig.api.allowances == [0]
    assert receipt["elapsed_ms"] == 0
    assert receipt["pending"] is True
    assert receipt["termination"] == "UNKNOWN"
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls


def test_clock_regression_preserves_last_elapsed_and_queries_without_reading(rig):
    begin(rig)
    rig.clock.now += 0.5
    assert rig.supervisor.poll(CYCLE)["elapsed_ms"] == 500
    rig.clock.now -= 0.25
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["elapsed_ms"] == 500
    assert "CLOCK_UNKNOWN" in issue_codes(receipt)
    assert rig.api.allowances == [4097, 0]


def test_submillisecond_clock_regression_is_rejected_even_when_elapsed_int_is_unchanged(rig):
    begin(rig)
    rig.clock.now += 0.0005
    assert rig.supervisor.poll(CYCLE)["elapsed_ms"] == 0
    rig.clock.now -= 0.0001
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["elapsed_ms"] == 0
    assert "CLOCK_UNKNOWN" in issue_codes(receipt)
    assert rig.api.allowances[-1] == 0


def test_time_spent_inside_setup_blocks_next_resource_action(rig):
    def consume_time(operation):
        if operation == "create_job":
            rig.clock.now += 5.0

    rig.api.callback = consume_time
    receipt = rig.supervisor.begin(CYCLE)
    assert rig.api.calls == SETUP[:2]
    assert receipt["timed_out"] is True
    assert receipt["pending"] is True
    assert receipt["ownership"] == "UNKNOWN"
    assert "resume" not in rig.api.calls
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls


def test_observation_callback_time_prevents_late_success(rig):
    begin(rig)

    def consume_time(operation):
        if operation == "observe":
            rig.clock.now += 5.0

    rig.api.callback = consume_time
    receipt = terminate(rig)
    assert receipt["elapsed_ms"] == 5000
    assert receipt["timed_out"] is True
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["output_complete"] is False
    assert receipt["cancellation"]["requested"] is False


@pytest.mark.parametrize("field,value", [
    ("session", None), ("cycle_id", OTHER_CYCLE), ("operation", "close"),
    ("ok", 1), ("chunk", "text"), ("chunk", bytearray(b"x")),
    ("eof", 1), ("root_exited", 1), ("exit_code", True),
    ("active_processes", True), ("active_processes", -1),
])
def test_entire_observation_is_validated_before_accepting_any_fact(rig, field, value):
    begin(rig)
    rig.api.observations.append({"chunk": b"untrusted", "eof": True,
                                 "root_exited": True, "exit_code": 0, "active_processes": 0})
    rig.api.behaviors["observe"] = lambda reply: {**reply, field: value}
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["stdout"] == b""
    assert receipt["exit_code"] is None
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["output_complete"] is False
    assert receipt["pending"] is True
    assert receipt["issues"]
    rig.supervisor.release(CYCLE)
    assert "close" not in rig.api.calls


@pytest.mark.parametrize("operation", ["assign", "observe", "cancel", "close"])
@pytest.mark.parametrize("shape", ["missing", "extra", "not-dict"])
def test_bound_receipts_require_exact_shape(rig, operation, shape):
    def malformed(reply):
        if shape == "missing":
            return {key: value for key, value in reply.items() if key != "cycle_id"}
        if shape == "extra":
            return {**reply, "foreign": True}
        return None

    if operation != "assign":
        begin(rig)
    if operation == "close":
        terminate(rig)
    rig.api.behaviors[operation] = malformed
    action = {"assign": "begin", "observe": "poll", "cancel": "cancel", "close": "release"}[operation]
    receipt = getattr(rig.supervisor, action)(CYCLE)
    assert receipt["issues"]
    assert receipt["pending"] is True
    if operation == "assign":
        assert receipt["ownership"] == "UNKNOWN"
        assert "resume" not in rig.api.calls
    if operation == "observe":
        assert receipt["termination"] == "UNKNOWN"
    if operation == "cancel":
        assert receipt["cancellation"]["accepted"] == "UNKNOWN"


def test_observe_exception_retains_pending_and_unknown_termination(rig):
    begin(rig)
    rig.api.behaviors["observe"] = RuntimeError("fake observe failure")
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["pending"] is True
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["issues"]
    rig.supervisor.release(CYCLE)
    assert "close" not in rig.api.calls


def test_output_allowance_decreases_and_4096_bytes_can_complete(rig):
    begin(rig)
    rig.api.observations.extend([{"chunk": b"a" * 4000}, {"chunk": b"b" * 96}])
    rig.supervisor.poll(CYCLE)
    receipt = rig.supervisor.poll(CYCLE)
    assert rig.api.allowances == [4097, 97]
    assert receipt["stdout"] == b"a" * 4000 + b"b" * 96
    receipt = terminate(rig)
    assert rig.api.allowances[-1] == 1
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["output_complete"] is True
    assert "OUTPUT_LIMIT" not in issue_codes(receipt)


@pytest.mark.parametrize("split", [False, True])
def test_overflow_preserves_bounded_prefix_and_never_accepts_complete(rig, split):
    begin(rig)
    if split:
        rig.api.observations.append({"chunk": b"a" * 4000})
        rig.supervisor.poll(CYCLE)
        chunk, prefix = b"b" * 97, b"a" * 4000 + b"b" * 96
    else:
        chunk, prefix = b"z" * 4097, b"z" * 4096
    receipt = terminate(rig, chunk=chunk)
    assert receipt["stdout"] == prefix
    assert len(receipt["stdout"]) == 4096
    assert "OUTPUT_LIMIT" in issue_codes(receipt)
    assert receipt["output_complete"] is False
    assert "close" not in rig.api.calls
    receipt = terminate(rig)
    assert receipt["stdout"] == prefix
    assert receipt["output_complete"] is False
    assert "OUTPUT_LIMIT" in issue_codes(receipt)


@pytest.mark.parametrize("seconds,timed_out", [(4.999, False), (5.0, True), (6.0, True)])
def test_timeout_boundary_is_independent_of_cancel_and_termination(rig, seconds, timed_out):
    begin(rig)
    rig.clock.now = 100.0 + seconds
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["timed_out"] is timed_out
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["pending"] is True
    assert receipt["cancellation"]["requested"] is False
    assert receipt["cancellation"]["sent"] == "NOT_SENT"
    assert receipt["cancellation"]["accepted"] == "UNKNOWN"
    assert rig.api.allowances == [0 if timed_out else 4097]
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls
    if timed_out:
        receipt = terminate(rig)
        assert receipt["timed_out"] is True
        assert receipt["termination"] == "CONFIRMED"
        assert receipt["cancellation"]["requested"] is False


def test_timeout_rejects_late_output_without_losing_already_collected_prefix(rig):
    begin(rig)
    rig.api.observations.append({"chunk": b"before-timeout"})
    rig.supervisor.poll(CYCLE)
    rig.clock.now += 5.0
    receipt = terminate(rig, chunk=b"late")
    assert rig.api.allowances == [4097, 0]
    assert receipt["stdout"] == b"before-timeout"
    assert receipt["timed_out"] is True
    assert receipt["output_complete"] is False
    assert receipt["pending"] is True
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls


def test_cancel_is_one_shot_and_acceptance_is_not_termination(rig):
    begin(rig)
    receipt = rig.supervisor.cancel(CYCLE)
    assert receipt["cancellation"] == {"requested": True, "sent": "SENT", "accepted": "ACCEPTED"}
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["timed_out"] is False
    assert receipt["pending"] is True
    rig.supervisor.cancel(CYCLE)
    rig.supervisor.release(CYCLE)
    assert rig.api.calls.count("cancel") == 1
    assert "close" not in rig.api.calls
    receipt = terminate(rig)
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["cancellation"]["accepted"] == "ACCEPTED"


@pytest.mark.parametrize("sent", [False, True])
def test_rejected_cancel_does_not_retry_or_claim_termination(rig, sent):
    begin(rig)
    rig.api.behaviors["cancel"] = lambda reply: {**reply, "ok": False, "sent": sent}
    receipt = rig.supervisor.cancel(CYCLE)
    assert receipt["cancellation"] == {"requested": True,
                                        "sent": "SENT" if sent else "NOT_SENT",
                                        "accepted": "REJECTED" if sent else "UNKNOWN"}
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["pending"] is True
    rig.supervisor.cancel(CYCLE)
    assert rig.api.calls.count("cancel") == 1
    receipt = terminate(rig)
    assert receipt["cancellation"]["accepted"] == ("REJECTED" if sent else "UNKNOWN")
    assert receipt["termination"] == "CONFIRMED"


@pytest.mark.parametrize("failure", ["exception", "session", "sent-type"])
def test_cancel_failure_retains_unknown_and_consumes_its_attempt(rig, failure):
    begin(rig)
    rig.api.behaviors["cancel"] = (
        RuntimeError("fake cancellation failure") if failure == "exception" else
        (lambda reply: {**reply, "session": object()}) if failure == "session" else
        (lambda reply: {**reply, "sent": 1})
    )
    receipt = rig.supervisor.cancel(CYCLE)
    assert receipt["cancellation"] == {"requested": True, "sent": "UNKNOWN", "accepted": "UNKNOWN"}
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["pending"] is True
    rig.supervisor.cancel(CYCLE)
    rig.supervisor.begin(CYCLE)
    assert rig.api.calls.count("cancel") == 1
    assert rig.api.calls.count("resume") == 1


@pytest.mark.parametrize("root,active", [(True, 2), (False, 0)])
def test_root_exit_or_empty_job_alone_is_not_tree_termination(rig, root, active):
    begin(rig)
    rig.api.observations.append({"root_exited": root, "active_processes": active,
                                 "exit_code": 0 if root else None, "eof": True})
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["termination"] == "UNKNOWN"
    rig.supervisor.release(CYCLE)
    assert "close" not in rig.api.calls
    assert rig.supervisor.snapshot()["pending"] is True


def test_unassigned_pending_session_never_claims_tree_termination(rig):
    rig.api.behaviors["assign"] = lambda reply: {**reply, "ok": False}
    rig.supervisor.begin(CYCLE)
    receipt = terminate(rig)
    assert receipt["ownership"] == "UNKNOWN"
    assert receipt["termination"] == "UNKNOWN"
    rig.supervisor.release(CYCLE)
    assert "close" not in rig.api.calls
    assert "resume" not in rig.api.calls


def test_confirmed_empty_tree_can_release_without_eof_but_output_stays_incomplete(rig):
    begin(rig)
    receipt = terminate(rig, eof=False)
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["output_complete"] is False
    assert "close" not in rig.api.calls
    assert receipt["pending"] is True
    receipt = rig.supervisor.release(CYCLE)
    assert rig.api.calls.count("close") == 1
    assert receipt["pending"] is False
    assert receipt["attempted"] is True
    assert receipt["output_complete"] is False
    rig.supervisor.release(CYCLE)
    rig.supervisor.begin(CYCLE)
    rig.supervisor.begin(OTHER_CYCLE)
    assert rig.api.calls.count("close") == 1
    assert rig.api.calls.count("new_session") == 1


def test_eof_and_successful_result_do_not_implicitly_close_handles(rig):
    begin(rig)
    receipt = terminate(rig, chunk=b"result")
    assert receipt["output_complete"] is True
    assert receipt["pending"] is True
    assert "close" not in rig.api.calls
    receipt = rig.supervisor.release(CYCLE)
    assert receipt["pending"] is False
    assert receipt["output_complete"] is True
    assert rig.api.calls.count("close") == 1


@pytest.mark.parametrize("code", [1, 259, 0xC000013A])
def test_nonzero_exit_is_not_success_even_with_confirmed_tree_and_eof(rig, code):
    begin(rig)
    receipt = terminate(rig, exit_code=code)
    assert receipt["exit_code"] == code
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["status"] == "UNKNOWN"
    assert receipt["output_complete"] is False
    assert "PROBE_EXIT_NONZERO" in issue_codes(receipt)
    assert rig.supervisor.release(CYCLE)["pending"] is False


@pytest.mark.parametrize("action", ["timeout", "cancel"])
def test_timeout_or_cancel_can_release_only_after_current_empty_tree_observation(rig, action):
    begin(rig)
    if action == "timeout":
        rig.clock.now += 5.0
        rig.supervisor.poll(CYCLE)
    else:
        rig.supervisor.cancel(CYCLE)
    receipt = rig.supervisor.release(CYCLE)
    assert receipt["pending"] is True
    assert "close" not in rig.api.calls
    receipt = terminate(rig, eof=False)
    assert rig.api.allowances[-1] == 0
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["output_complete"] is False
    receipt = rig.supervisor.release(CYCLE)
    assert receipt["pending"] is False
    assert receipt["output_complete"] is False
    assert rig.api.calls.count("close") == 1


@pytest.mark.parametrize("failure", ["exception", "negative", "malformed", "foreign", "invalid-data"])
def test_failed_poll_invalidates_current_termination_but_preserves_prior_observations(rig, failure):
    begin(rig)
    good = terminate(rig, chunk=b"prior")
    assert good["termination"] == "CONFIRMED"
    observations = good["observations"]
    rig.api.behaviors["observe"] = (
        RuntimeError("fake query failure") if failure == "exception" else
        (lambda reply: {**reply, "ok": False}) if failure == "negative" else
        (lambda reply: {"ok": True}) if failure == "malformed" else
        (lambda reply: {**reply, "session": object()}) if failure == "foreign" else
        (lambda reply: {**reply, "active_processes": -1})
    )
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["exit_code"] is None
    assert receipt["output_complete"] is False
    assert receipt["stdout"] == b"prior"
    assert receipt["observations"] == observations
    receipt = rig.supervisor.release(CYCLE)
    assert receipt["pending"] is True
    assert "close" not in rig.api.calls


@pytest.mark.parametrize("contradiction", ["bytes-after-eof", "eof-retracted", "root-running",
                                         "tree-nonempty", "exit-code-changed"])
def test_contradictory_observation_revokes_release_proof_and_retains_history(rig, contradiction):
    begin(rig)
    good = terminate(rig)
    event = {"bytes-after-eof": {"chunk": b"late"}, "eof-retracted": {"eof": False},
             "root-running": {"root_exited": False, "exit_code": None},
             "tree-nonempty": {"active_processes": 1},
             "exit-code-changed": {"exit_code": 1}}[contradiction]
    receipt = terminate(rig, **event)
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["exit_code"] is None
    assert receipt["output_complete"] is False
    assert receipt["observations"] == good["observations"]
    rig.supervisor.release(CYCLE)
    assert "close" not in rig.api.calls


@pytest.mark.parametrize("failure", ["negative", "exception", "foreign-session"])
def test_close_failure_retains_pending_and_blocks_retry(rig, failure):
    begin(rig)
    terminate(rig)
    rig.api.behaviors["close"] = (
        RuntimeError("fake close failure") if failure == "exception" else
        (lambda reply: {**reply, "session": object()}) if failure == "foreign-session" else
        (lambda reply: {**reply, "ok": False})
    )
    receipt = rig.supervisor.release(CYCLE)
    assert receipt["pending"] is True
    assert receipt["termination"] == "CONFIRMED"
    assert receipt["issues"]
    rig.supervisor.release(CYCLE)
    rig.supervisor.begin(CYCLE)
    assert rig.api.calls.count("close") == 1
    assert rig.api.calls.count("new_session") == 1
    assert rig.supervisor.snapshot()["pending"] is True


def corrupt_receipt(receipt):
    receipt["stdout"] = b"caller-corruption"
    receipt["pending"] = False
    if receipt["request"] is not None:
        receipt["request"]["argv"][:] = ["caller-corruption"]
    receipt["cancellation"]["accepted"] = "ACCEPTED"
    receipt["issues"].append("CALLER_INJECTED")
    if receipt["history"]:
        receipt["history"][0] = "CALLER_INJECTED"
    receipt["history"].append("CALLER_INJECTED")
    if receipt["observations"]:
        receipt["observations"][0]["exit_code"] = 123
    receipt["observations"].append({"caller_injected": True})
    if receipt["errors"]:
        receipt["errors"][0]["winerror"] = 999
    receipt["errors"].append({"caller_injected": True})


def test_every_return_and_snapshot_is_independent_under_caller_mutation(rig):
    receipts = [begin(rig), rig.supervisor.snapshot(), rig.supervisor.poll(CYCLE),
                rig.supervisor.cancel(CYCLE), rig.supervisor.release(CYCLE)]
    before = rig.supervisor.snapshot()
    for receipt in receipts:
        assert receipt is not before
        corrupt_receipt(receipt)
    assert rig.supervisor.snapshot() == before
    after = rig.supervisor.snapshot()
    corrupt_receipt(after)
    assert rig.supervisor.snapshot() == before


@pytest.mark.parametrize("method", ["begin", "poll", "cancel", "release"])
def test_busy_lock_returns_without_actions_or_releasing_foreign_lock(rig, method):
    if method != "begin":
        begin(rig)
    before = rig.supervisor.snapshot()
    calls_before, releases_before = list(rig.api.calls), rig.lock.releases
    rig.lock.held = True
    receipt = getattr(rig.supervisor, method)(CYCLE)
    assert type(receipt) is dict
    assert rig.api.calls == calls_before
    assert rig.lock.held is True
    assert rig.lock.releases == releases_before
    assert receipt["ownership"] == receipt["termination"] == "UNKNOWN"
    assert "BUSY_OR_LOCK_UNKNOWN" in issue_codes(receipt)
    rig.lock.held = False
    assert rig.supervisor.snapshot() == before
    if method == "begin":
        begin(rig)


def test_reentrant_interleaving_never_double_spawns_cancels_or_closes(rig):
    nested = []

    def interleave(operation):
        if operation in ("create_job", "assign", "resume", "cancel", "close"):
            for method in ("begin", "poll", "cancel", "release"):
                nested.append(getattr(rig.supervisor, method)(CYCLE))

    rig.api.callback = interleave
    begin(rig)
    rig.supervisor.cancel(CYCLE)
    terminate(rig)
    receipt = rig.supervisor.release(CYCLE)
    assert rig.api.calls == SETUP + ["cancel", "observe", "close"]
    assert receipt["pending"] is False
    assert nested
    assert all(type(item) is dict for item in nested)
    assert rig.lock.held is False
    assert all(blocking is False for blocking in rig.lock.acquisitions)


def test_api_failure_releases_lock_but_does_not_reset_attempt(rig):
    rig.api.behaviors["create_job"] = RuntimeError("fake job failure")
    receipt = rig.supervisor.begin(CYCLE)
    assert rig.lock.held is False
    assert rig.lock.releases >= 1
    assert receipt["attempted"] is receipt["pending"] is True
    rig.supervisor.begin(CYCLE)
    assert rig.lock.held is False
    assert rig.api.calls == SETUP[:2]


@pytest.mark.parametrize("operation", ["create_job", "observe", "cancel", "close"])
@pytest.mark.parametrize("winerror", [5, True])
def test_api_exception_code_and_detached_error_history_are_preserved(rig, operation, winerror):
    if operation != "create_job":
        begin(rig)
    if operation == "close":
        terminate(rig)
    error = OSError("inert fake access error")
    error.winerror = winerror
    rig.api.behaviors[operation] = error
    action = {"create_job": "begin", "observe": "poll", "cancel": "cancel", "close": "release"}[operation]
    receipt = getattr(rig.supervisor, action)(CYCLE)
    expected = [{"operation": operation, "winerror": 5 if winerror is not True else None}]
    assert receipt["errors"] == expected
    assert receipt["pending"] is True
    receipt["errors"][0]["winerror"] = 999
    receipt["errors"].append({"operation": "caller"})
    assert rig.supervisor.snapshot()["errors"] == expected


def test_lock_acquire_exception_latches_uncertainty_without_retry(rig):
    rig.lock.acquire_failure = RuntimeError("fake acquire uncertainty")
    receipt = rig.supervisor.begin(CYCLE)
    assert "BUSY_OR_LOCK_UNKNOWN" in issue_codes(receipt)
    assert rig.api.calls == []
    acquisitions = list(rig.lock.acquisitions)
    rig.lock.acquire_failure = None
    for receipt in (rig.supervisor.begin(CYCLE), rig.supervisor.poll(CYCLE),
                    rig.supervisor.cancel(CYCLE), rig.supervisor.release(CYCLE),
                    rig.supervisor.snapshot()):
        assert "LOCK_STATE_UNKNOWN" in issue_codes(receipt)
        assert receipt["ownership"] == receipt["termination"] == "UNKNOWN"
    assert rig.lock.acquisitions == acquisitions
    assert rig.lock.releases == 0
    assert rig.api.calls == []


@pytest.mark.parametrize("result", [False, 1, 0, "ok", RuntimeError("fake release uncertainty")])
def test_lock_release_uncertainty_blocks_further_lock_and_api_calls(rig, result):
    rig.lock.release_result = result
    receipt = rig.supervisor.begin(CYCLE)
    assert "LOCK_RELEASE_UNKNOWN" in issue_codes(receipt)
    assert receipt["pending"] is True
    assert rig.api.calls == SETUP
    acquisitions, releases = list(rig.lock.acquisitions), rig.lock.releases
    for receipt in (rig.supervisor.begin(CYCLE), rig.supervisor.poll(CYCLE),
                    rig.supervisor.cancel(CYCLE), rig.supervisor.release(CYCLE),
                    rig.supervisor.snapshot()):
        assert "LOCK_STATE_UNKNOWN" in issue_codes(receipt)
    assert rig.lock.acquisitions == acquisitions
    assert rig.lock.releases == releases
    assert rig.api.calls == SETUP


def test_explicit_true_lock_release_is_success(rig):
    rig.lock.release_result = True
    receipt = begin(rig)
    assert "LOCK_RELEASE_UNKNOWN" not in issue_codes(receipt)
    assert rig.supervisor.poll(CYCLE)["pending"] is True


@pytest.mark.parametrize("result", [None, 1, 0, "ok"])
def test_nonboolean_lock_acquire_response_latches_uncertainty(rig, result):
    rig.lock.acquire_result = result
    rig.supervisor.begin(CYCLE)
    acquisitions = list(rig.lock.acquisitions)
    rig.lock.acquire_result = True
    receipt = rig.supervisor.begin(CYCLE)
    assert "LOCK_STATE_UNKNOWN" in issue_codes(receipt)
    assert rig.lock.acquisitions == acquisitions
    assert rig.api.calls == []


class Value:
    def __init__(self, value=0):
        self.value = value


class Accounting:
    active_processes = 0


class FakeFFI:
    c_uint32 = c_int32 = Value

    @staticmethod
    def byref(value):
        return value

    @staticmethod
    def sizeof(value):
        assert isinstance(value, Accounting)
        return 48

    @staticmethod
    def get_last_error():
        return 5


class FakeKernel:
    """Exact inert integer labels; never loaded from a library or process."""

    def __init__(self):
        self.calls = []
        self.member = 1
        self.resume_count = 1
        self.wait = 0
        self.exit_code = 259
        self.active = 0
        self.query_ok = True
        self.cancel_ok = True
        self.failed_close = None

    def AssignProcessToJobObject(self, job, root):
        assert (job, root) == (11, 22)
        self.calls.append(("assign", job, root))
        return True

    def IsProcessInJob(self, root, job, member):
        assert (root, job) == (22, 11)
        self.calls.append(("membership", root, job))
        member.value = self.member
        return True

    def ResumeThread(self, thread):
        assert thread == 33
        self.calls.append(("resume", thread))
        return self.resume_count

    def WaitForSingleObject(self, root, wait):
        assert (root, wait) == (22, 0)
        self.calls.append(("wait", root, wait))
        return self.wait

    def GetExitCodeProcess(self, root, code):
        assert root == 22
        self.calls.append(("exit", root))
        code.value = self.exit_code
        return True

    def QueryInformationJobObject(self, job, kind, info, size, returned):
        assert (job, kind, size) == (11, 1, 48)
        self.calls.append(("query", job, kind, size))
        info.active_processes = self.active
        returned.value = size
        return self.query_ok

    def TerminateJobObject(self, job, code):
        assert (job, code) == (11, 0xC000013A)
        self.calls.append(("cancel", job, code))
        return self.cancel_ok

    def CloseHandle(self, handle):
        assert handle in (11, 22, 33, 44)
        self.calls.append(("close", handle))
        return handle != self.failed_close

    def __getattr__(self, name):
        raise AssertionError("Unexpected/native kernel access: " + name)


@pytest.fixture
def native_rig(subject):
    # Constructor/layout/signature binding is explicitly NOT exercised. Only
    # concrete method bodies below receive fake FFI/kernel and inert sessions.
    ops = object.__new__(subject._CtypesJobOps)
    ops.ffi, ops.kernel = FakeFFI(), FakeKernel()
    ops.Accounting = Accounting
    ops._sessions = set()
    session = ops.new_session(CYCLE, expected_request())
    session.job, session.root, session.thread, session.read = 11, 22, 33, 44
    session.completed.update(("create_job", "create_suspended"))
    return SimpleNamespace(ops=ops, session=session, kernel=ops.kernel)


def test_concrete_fake_assign_checks_membership_before_resume(native_rig):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    assert ops.assign(session)["ok"] is True
    assert session.assigned is True
    assert ops.resume(session)["ok"] is True
    assert kernel.calls == [("assign", 11, 22), ("membership", 22, 11), ("resume", 33)]


def test_concrete_fake_failed_membership_never_allows_resume(native_rig):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    kernel.member = 0
    with pytest.raises(OSError):
        ops.assign(session)
    with pytest.raises(ValueError):
        ops.resume(session)
    assert session.assigned is False
    assert kernel.calls == [("assign", 11, 22), ("membership", 22, 11)]


def test_concrete_fake_foreign_session_is_rejected_before_any_api(native_rig):
    ops, kernel = native_rig.ops, native_rig.kernel
    for operation in ("assign", "resume", "cancel", "close"):
        with pytest.raises(ValueError):
            getattr(ops, operation)(object())
    with pytest.raises(ValueError):
        ops.observe(object(), 0)
    assert kernel.calls == []


@pytest.mark.parametrize("count", [0, 2, 0xFFFFFFFF])
def test_concrete_fake_bad_resume_count_consumes_attempt(native_rig, count):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = True
    kernel.resume_count = count
    with pytest.raises(OSError):
        ops.resume(session)
    with pytest.raises(ValueError):
        ops.resume(session)
    assert session.resumed is False
    assert kernel.calls == [("resume", 33)]


@pytest.mark.parametrize("wait", [0, 258])
def test_concrete_fake_wait_zero_and_job_query_distinguish_signaled_exit259(native_rig, wait):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = True
    kernel.wait = wait
    receipt = ops.observe(session, 0)
    assert receipt["root_exited"] is (wait == 0)
    assert receipt["exit_code"] == (259 if wait == 0 else None)
    assert receipt["active_processes"] == 0
    assert session.empty is (wait == 0)
    assert kernel.calls == [("wait", 22, 0)] + ([("exit", 22)] if wait == 0 else []) + [("query", 11, 1, 48)]
    assert receipt["chunk"] == b""  # No Peek/Read API at allowance zero.


@pytest.mark.parametrize("ok", [False, True])
def test_concrete_fake_cancel_bool_does_not_prove_termination_and_never_retries(native_rig, ok):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = True
    kernel.cancel_ok = ok
    receipt = ops.cancel(session)
    assert receipt["ok"] is ok and receipt["sent"] is True
    assert session.empty is False
    with pytest.raises(ValueError):
        ops.cancel(session)
    with pytest.raises(ValueError):
        ops.close(session)
    assert kernel.calls == [("cancel", 11, 0xC000013A)]


def test_concrete_fake_close_failure_retains_only_failed_handle_without_retry(native_rig):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = session.empty = True
    session.eof = False  # Safe closure after empty tree explicitly discards output.
    kernel.failed_close = 44
    assert ops.close(session)["ok"] is False
    assert session.read == 44
    assert session.job is session.root is session.thread is None
    assert session.closed is False
    with pytest.raises(ValueError):
        ops.close(session)
    assert kernel.calls == [("close", 33), ("close", 22), ("close", 44), ("close", 11)]


def test_concrete_fake_query_failure_revokes_stale_empty_job_proof(native_rig):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = True
    assert ops.observe(session, 0)["root_exited"] is True
    assert session.empty is True
    kernel.query_ok = False
    with pytest.raises(OSError):
        ops.observe(session, 0)
    assert session.empty is False
    with pytest.raises(ValueError):
        ops.close(session)
    assert not any(call[0] == "close" for call in kernel.calls)


def test_parent_integration_poll_budget_returns_without_more_queries_or_actions(rig):
    begin(rig)
    for _ in range(512):
        rig.supervisor.poll(CYCLE)
    before = list(rig.api.calls)
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["status"] == "UNKNOWN"
    assert "POLL_LIMIT" in issue_codes(receipt)
    assert len(receipt["observations"]) == 512
    assert receipt["pending"] is True
    assert rig.api.calls == before
    assert "cancel" not in rig.api.calls and "close" not in rig.api.calls


def test_parent_integration_concrete_poll_budget_stops_before_next_api(native_rig):
    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = True
    kernel.wait = 258
    for _ in range(512):
        ops.observe(session, 0)
    before = list(kernel.calls)
    with pytest.raises(ValueError):
        ops.observe(session, 0)
    assert kernel.calls == before
    assert session.empty is False


def test_parent_integration_over_allowance_response_is_wholly_rejected(rig):
    begin(rig)
    receipt = terminate(rig, chunk=b"x" * 4098)
    assert receipt["stdout"] == b""
    assert receipt["termination"] == "UNKNOWN"
    assert receipt["observations"] == []
    assert "OBSERVATION_INVALID" in issue_codes(receipt)
    assert rig.supervisor.release(CYCLE)["pending"] is True
    assert "close" not in rig.api.calls


def test_parent_integration_nonexact_services_never_reach_dependencies(subject):
    class Foreign:
        def __getattr__(self, name):
            raise AssertionError("Unexpected service access")

    class Derived(subject.FakeSupervisorServices):
        pass

    for services in (Foreign(), Derived(None, None, None)):
        receipt = subject.ProbeSupervisor(services).begin(CYCLE)
        assert receipt["issues"] == ["SERVICES_INVALID"]
        assert receipt["attempted"] is False


def test_parent_finalization_partial_close_blocks_all_later_queries(rig, native_rig):
    begin(rig)
    terminate(rig)
    rig.api.behaviors["close"] = lambda reply: {**reply, "ok": False}
    assert rig.supervisor.release(CYCLE)["pending"] is True
    calls = list(rig.api.calls)
    receipt = rig.supervisor.poll(CYCLE)
    assert receipt["pending"] is True
    assert receipt["output_complete"] is False
    assert "OBSERVATION_AFTER_CLOSE_REFUSED" in issue_codes(receipt)
    assert rig.api.calls == calls

    ops, session, kernel = native_rig.ops, native_rig.session, native_rig.kernel
    session.assigned = session.empty = True
    kernel.failed_close = 44
    assert ops.close(session)["ok"] is False
    native_calls = list(kernel.calls)
    with pytest.raises(ValueError):
        ops.observe(session, 0)
    with pytest.raises(ValueError):
        ops.cancel(session)
    assert kernel.calls == native_calls
    assert session.read == 44  # The unresolved resource remains, without reuse.


def test_static_import_gate_and_no_destructor_or_kill_on_close():
    # SOURCE-ONLY: checks the declared structure. This does not certify real
    # Windows behavior, ABI layout, Job semantics, or actual handle disposal.
    text = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(text)
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in tree.body)
    factory = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "native_services_from_reviewed_packet")
    first = factory.body[0]
    assert isinstance(first, ast.Expr) and isinstance(first.value, ast.Call)
    assert isinstance(first.value.func, ast.Name) and first.value.func.id == "_require_live_packet"
    gate = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name == "_require_live_packet")
    assert isinstance(gate.body[0], ast.Raise)
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(gate))
    factory_imports = {id(node) for node in ast.walk(factory)
                       if isinstance(node, (ast.Import, ast.ImportFrom))}
    assert all(id(node) in factory_imports for node in ast.walk(tree)
               if isinstance(node, (ast.Import, ast.ImportFrom)))
    assert not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and node.name == "__del__" for node in ast.walk(tree))
    native = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                  and node.name == "_CtypesJobOps")
    create_job = next(node for node in native.body if isinstance(node, ast.FunctionDef)
                      and node.name == "create_job")
    # The prose names the prohibited flag. Check executable creation instead:
    # zero-initialized limits and no flags assignment/operator in this method.
    assert any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
               and node.func.attr == "ExtendedLimits" and not node.args and not node.keywords
               for node in ast.walk(create_job))
    assert not any(isinstance(node, ast.Attribute) and node.attr == "flags"
                   for node in ast.walk(create_job))
