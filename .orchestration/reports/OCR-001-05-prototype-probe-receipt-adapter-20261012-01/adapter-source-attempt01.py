"""Separate SOURCE+FAKE bridge. No imports, native factory or live grant.

Dependencies are explicitly supplied accepted modules in an isolated fake test
harness. These trusted Python seams are not a sandbox/authenticated capability.
Current facts stay UNKNOWN even when the unchanged reader accepts fake JSON.
"""

ADAPTER_ID = "ocr31210-fake-probe-receipt-adapter-v1-20261011-01"
PROVENANCE = "FAKE_PROBE_RECEIPT_ADAPTER_TEST_ONLY"
SUPERVISOR_ID = "ocr31210-probe-supervisor-v1-20261011-01"
P = "C:/Dev/qa-visual-automation"
LAUNCHER = P + "/.venv/Scripts/python.exe"
PROBE_CODE = (
    "import json,sys,struct,platform;"
    "sys.stdout.write(json.dumps({'executable':sys.executable.replace(chr(92),'/'),"
    "'implementation':'CPython' if sys.implementation.name=='cpython' else sys.implementation.name,"
    "'version':'.'.join(str(n) for n in sys.version_info[:3]),"
    "'system':'Windows' if sys.platform=='win32' else sys.platform,"
    "'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8},ensure_ascii=True))"
)
_SNAPSHOT_KEYS = {"supervisor_id", "cycle_id", "request", "provenance", "live_authority",
    "real_observations", "status", "stage", "attempted", "pending", "ownership",
    "termination", "stdout", "exit_code", "output_complete", "elapsed_ms", "timed_out",
    "cancellation", "issues", "history", "observations", "errors"}
_OBS_KEYS = {"ordinal", "chunk", "eof", "root_exited", "exit_code", "active_processes", "allowance"}
_RECEIPT_KEYS = {"request", "stdout", "exit_code", "ownership", "termination",
                 "output_complete", "elapsed_ms", "error_code"}
_STAGES = ("IDLE", "SETUP", "RUNNING", "TERMINATED", "RELEASED")
_STATUSES = ("DISABLED", "ACTIVE", "UNKNOWN", "COMPLETE")


def _text(value, limit=160):
    return type(value) is str and 0 < len(value) <= limit and all(32 <= ord(c) <= 126 for c in value)


def _cycle(value):
    return (_text(value, 64) and value[0] in "abcdefghijklmnopqrstuvwxyz0123456789"
            and all(c in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in value))


def _keys(value, keys):
    return type(value) is dict and all(type(k) is str for k in value) and set(value) == set(keys)


def _integer(value, maximum=2**32 - 1):
    return type(value) is int and 0 <= value <= maximum


def runtime_request(cycle_id):
    if not _cycle(cycle_id):
        return None
    return {"request_id": "windows-precreate-runtime:" + cycle_id, "executable": LAUNCHER,
            "argv": [LAUNCHER, "-I", "-S", "-c", PROBE_CODE], "cwd": P,
            "timeout_ms": 5000, "max_output_bytes": 4096}


def _request_shape(value):
    return (_keys(value, ("request_id", "executable", "argv", "cwd", "timeout_ms", "max_output_bytes"))
            and _text(value["request_id"]) and _text(value["executable"], 512)
            and _text(value["cwd"], 512) and type(value["argv"]) is list
            and len(value["argv"]) == 5 and all(_text(arg, 4096) for arg in value["argv"])
            and _integer(value["timeout_ms"]) and _integer(value["max_output_bytes"]))


def _copy_request(value):
    return {**value, "argv": list(value["argv"])}


def _opaque(value):
    return value is not None and type(value) not in (
        bool, int, float, str, bytes, bytearray, dict, list, tuple, set, frozenset)


def _errors_shape(value):
    return (type(value) is list and len(value) <= 518 and all(
        _keys(item, ("operation", "winerror")) and _text(item["operation"])
        and (item["winerror"] is None or type(item["winerror"]) is int) for item in value))


def _issues_shape(value):
    return (type(value) is list and len(value) <= 64 and all(_text(item) for item in value)
            and len(set(value)) == len(value))


def _observation_shape(value):
    return (_keys(value, _OBS_KEYS) and _integer(value["ordinal"], 512) and value["ordinal"] > 0
            and type(value["chunk"]) is bytes and len(value["chunk"]) <= 4097
            and type(value["eof"]) is bool and type(value["root_exited"]) is bool
            and _integer(value["active_processes"]) and _integer(value["allowance"], 4097)
            and len(value["chunk"]) <= value["allowance"]
            and ((_integer(value["exit_code"]) and value["root_exited"])
                 or (value["exit_code"] is None and not value["root_exited"])))


def _snapshot_shape(value):
    if not _keys(value, _SNAPSHOT_KEYS):
        return False
    cancellation = value["cancellation"]
    return (_text(value["supervisor_id"]) and value["supervisor_id"] == SUPERVISOR_ID
        and _cycle(value["cycle_id"]) and _request_shape(value["request"])
        and type(value["status"]) is str and value["status"] in _STATUSES
        and type(value["stage"]) is str and value["stage"] in _STAGES
        and all(type(value[k]) is bool for k in ("attempted", "pending", "output_complete", "timed_out"))
        and all(type(value[k]) is str and value[k] in ("CONFIRMED", "UNKNOWN")
                for k in ("ownership", "termination"))
        and type(value["stdout"]) is bytes and len(value["stdout"]) <= 4096
        and (value["exit_code"] is None or _integer(value["exit_code"]))
        and type(value["elapsed_ms"]) is int and value["elapsed_ms"] >= 0
        and _keys(cancellation, ("requested", "sent", "accepted"))
        and type(cancellation["requested"]) is bool
        and type(cancellation["sent"]) is str and cancellation["sent"] in ("NOT_SENT", "SENT", "UNKNOWN")
        and type(cancellation["accepted"]) is str and cancellation["accepted"] in ("UNKNOWN", "ACCEPTED", "REJECTED")
        and _issues_shape(value["issues"]) and _errors_shape(value["errors"])
        and type(value["history"]) is list and len(value["history"]) <= 518
        and all(_text(item) for item in value["history"])
        and type(value["observations"]) is list and len(value["observations"]) <= 512
        and all(_observation_shape(item) for item in value["observations"])
        and sum(len(item["chunk"]) for item in value["observations"]) <= 4097)


def _copy_snapshot(value):
    return {**value, "request": _copy_request(value["request"]),
            "cancellation": dict(value["cancellation"]), "history": list(value["history"]),
            "issues": list(value["issues"]), "errors": [dict(item) for item in value["errors"]],
            "observations": [dict(item) for item in value["observations"]]}


def _prefix(before, after):
    return len(after) >= len(before) and after[:len(before)] == before


def _closure(snapshot):
    return (snapshot["stage"] == "RELEASED" or "close" in snapshot["history"]
            or any("CLOSE" in item or "RELEASE" in item for item in snapshot["issues"]))


def _cancelled(snapshot):
    cancellation = snapshot["cancellation"]
    return (cancellation["requested"] or cancellation["sent"] != "NOT_SENT"
            or cancellation["accepted"] != "UNKNOWN" or "cancel" in snapshot["history"]
            or any("CANCEL" in item for item in snapshot["issues"]))


def _semantic(snapshot, ordinal):
    if _closure(snapshot):
        return "CLOSURE_UNCONFIRMED", False
    if _cancelled(snapshot):
        return "CANCELLED", False
    if snapshot["timed_out"] or snapshot["elapsed_ms"] >= 5000 or "TIME_LIMIT" in snapshot["issues"]:
        return "TIME_LIMIT", False
    chunks = b"".join(item["chunk"] for item in snapshot["observations"])
    if "OUTPUT_LIMIT" in snapshot["issues"] or len(chunks) > 4096:
        return "OUTPUT_LIMIT", False
    if snapshot["exit_code"] not in (None, 0):
        return "PROBE_EXIT_NONZERO", False
    if (snapshot["status"] == "UNKNOWN" or snapshot["issues"] or snapshot["errors"]
            or not snapshot["attempted"] or not snapshot["pending"]
            or snapshot["ownership"] != "CONFIRMED" or chunks != snapshot["stdout"]):
        return "SUPERVISOR_UNKNOWN", False
    if ordinal == 0:
        clean = (snapshot["status"] == "ACTIVE" and snapshot["stage"] == "RUNNING"
                 and snapshot["termination"] == "UNKNOWN" and not snapshot["output_complete"]
                 and snapshot["exit_code"] is None and not snapshot["observations"]
                 and snapshot["history"] == ["create_job", "create_suspended", "assign", "resume"])
        return (None, False) if clean else ("SUPERVISOR_UNKNOWN", False)
    latest = snapshot["observations"][-1] if snapshot["observations"] else None
    if latest is None or latest["ordinal"] != ordinal:
        return "SUPERVISOR_UNKNOWN", False
    if (snapshot["status"] == "ACTIVE" and snapshot["stage"] == "RUNNING"
            and snapshot["termination"] == "UNKNOWN" and not snapshot["output_complete"]):
        # A direct root exit with a nonempty Job is still a clean partial state.
        if latest["root_exited"] and latest["active_processes"] == 0:
            return "SUPERVISOR_UNKNOWN", False
        return None, False
    terminated = (snapshot["stage"] == "TERMINATED" and snapshot["termination"] == "CONFIRMED"
        and snapshot["exit_code"] == 0 and latest["root_exited"]
        and latest["active_processes"] == 0 and latest["exit_code"] == 0)
    if terminated and snapshot["status"] == "ACTIVE" and not snapshot["output_complete"] and not latest["eof"]:
        return None, False
    if terminated and snapshot["status"] == "COMPLETE" and snapshot["output_complete"] and latest["eof"]:
        return None, True
    return "SUPERVISOR_UNKNOWN", False


class _Witness:
    """Private fake consistency witness; never a live/caller-issued grant."""

    def __init__(self, cycle_id, request, session=None):
        self.invocation_cycle = cycle_id
        self.cycle_id, self.request, self.session = cycle_id, _copy_request(request), session
        self.last_ordinal = -1
        self.prior_snapshot = None
        self.poll_count = 0
        self.consumed = False
        self.terminal = False


def _conversion_stop(result, witness, issue):
    result["issue"] = issue
    witness.terminal = True
    return result


def _convert_frame(frame, witness):
    result = {"issue": None, "candidate": False, "receipt": None, "snapshot": None}
    snapshot = frame.get("snapshot") if type(frame) is dict else None
    # Provenance precedes all remaining frame/snapshot shape checks.
    if (type(snapshot) is not dict or type(snapshot.get("provenance")) is not str
            or snapshot.get("provenance") != "FAKE_JOB_API_TEST_ONLY"
            or snapshot.get("live_authority") is not False or snapshot.get("real_observations") is not False):
        return _conversion_stop(result, witness, "FAKE_PROVENANCE_LOST")
    if (not _keys(frame, ("ordinal", "operation", "session", "snapshot"))
            or not _integer(frame["ordinal"], 512) or type(frame["operation"]) is not str
            or frame["operation"] not in ("BEGIN", "POLL") or not _snapshot_shape(snapshot)):
        return _conversion_stop(result, witness, "INPUT_INVALID")
    expected = runtime_request(witness.invocation_cycle)
    if (expected is None or snapshot["cycle_id"] != witness.invocation_cycle
            or snapshot["request"] != expected or witness.cycle_id != witness.invocation_cycle
            or not _request_shape(witness.request) or witness.request != expected):
        return _conversion_stop(result, witness, "REQUEST_BINDING_MISMATCH")
    if not _opaque(witness.session):
        return _conversion_stop(result, witness, "SESSION_UNCONFIRMED")
    if frame["session"] is not witness.session:
        return _conversion_stop(result, witness, "SESSION_BINDING_MISMATCH")
    ordinal, prior = frame["ordinal"], witness.prior_snapshot
    fresh = (not witness.terminal and ordinal == witness.last_ordinal + 1
             and frame["operation"] == ("BEGIN" if ordinal == 0 else "POLL"))
    if fresh and prior is not None:
        fresh = (_prefix(prior["history"], snapshot["history"])
            and _prefix(prior["observations"], snapshot["observations"])
            and snapshot["stdout"].startswith(prior["stdout"])
            and snapshot["elapsed_ms"] >= prior["elapsed_ms"])
        # Same ordinal labels cannot freshen replay. Refusals may add no observe
        # but must introduce a NEW issue and reach a terminal semantic outcome.
        observed = snapshot["history"] == prior["history"] + ["observe"]
        refusal = (any(item not in prior["issues"] for item in snapshot["issues"])
                   and _semantic(snapshot, ordinal)[0] is not None)
        fresh = fresh and (observed or refusal)
    if not fresh:
        return _conversion_stop(result, witness, "SNAPSHOT_STALE")
    detached = _copy_snapshot(snapshot)
    issue, candidate = _semantic(detached, ordinal)
    nonzero = [item["winerror"] for item in detached["errors"]
               if type(item["winerror"]) is int and item["winerror"] != 0]
    result.update(issue=issue, candidate=candidate, snapshot=detached,
        receipt={"request": _copy_request(expected), "stdout": detached["stdout"],
                 "exit_code": detached["exit_code"], "ownership": detached["ownership"],
                 "termination": detached["termination"], "output_complete": candidate,
                 "elapsed_ms": detached["elapsed_ms"],
                 "error_code": None if candidate else (nonzero[-1] if nonzero else -1)})
    witness.prior_snapshot = _copy_snapshot(detached)
    witness.last_ordinal = ordinal
    witness.poll_count = ordinal
    witness.terminal = issue is not None or candidate
    return result


class _SessionAPI:
    """Capture only same-call new_session identity; never peek native handles."""

    def __init__(self, api):
        self._api = api
        self.session = self.cycle_id = self.request = None
        self._called = False

    def new_session(self, cycle, request):
        if self._called:
            raise ValueError("Session capture already consumed")
        self._called = True
        expected = runtime_request(cycle)
        if not _request_shape(request) or request != expected:
            raise ValueError("Only the designated fake request")
        self.cycle_id, self.request = cycle, _copy_request(request)
        token = self._api.new_session(cycle, _copy_request(request))
        self.session = token
        return token

    def create_job(self, session):
        return self._api.create_job(session)

    def create_suspended(self, session):
        return self._api.create_suspended(session)

    def assign(self, session):
        return self._api.assign(session)

    def resume(self, session):
        return self._api.resume(session)

    def observe(self, session, allowance):
        return self._api.observe(session, allowance)

    def cancel(self, session):
        return self._api.cancel(session)

    def close(self, session):
        return self._api.close(session)


class FakeProbeBridge:
    """Only explicit isolated accepted modules + test-owned inert callbacks.

    No module imports or defaults here. The API wrapper forwards only fake
    callbacks; supplying arbitrary Python is trusted test setup, not permission.
    One synchronous collect driver per bridge; no real thread stress guarantee.
    """

    def __init__(self, supervisor_module, binding_module, api, clock, lock):
        self._api = _SessionAPI(api)
        self._supervisor_type = supervisor_module.ProbeSupervisor
        self._services_type = supervisor_module.FakeSupervisorServices
        self._reader_type = binding_module.BoundedRuntimeReader
        self._services = self._services_type(self._api, clock, lock)
        self.supervisor = self._supervisor_type(self._services)
        self._consumed = False
        self._last_receipt = None
        self._last_context = None
        self._witness = None

    def _valid(self):
        return (type(self.supervisor) is self._supervisor_type
                and type(self._services) is self._services_type and type(self._api) is _SessionAPI)

    def _begin_frame(self, cycle):
        snapshot = self.supervisor.begin(cycle)
        return {"ordinal": 0, "operation": "BEGIN", "session": self._api.session, "snapshot": snapshot}

    def _poll_frame(self, cycle, ordinal):
        snapshot = self.supervisor.poll(cycle)
        return {"ordinal": ordinal, "operation": "POLL", "session": self._api.session, "snapshot": snapshot}


class _SealedRunner:
    def __init__(self, receipt):
        if not _keys(receipt, _RECEIPT_KEYS) or not _request_shape(receipt["request"]):
            raise ValueError("Invalid private receipt")
        self._receipt = {**receipt, "request": _copy_request(receipt["request"])}
        self._used = False

    def run(self, request):
        if self._used:
            raise ValueError("Private runner already consumed")
        self._used = True
        if not _request_shape(request) or request != self._receipt["request"]:
            raise ValueError("Private runner request mismatch")
        return {**self._receipt, "request": _copy_request(self._receipt["request"])}


def _runtime_shape(value):
    return (_keys(value, ("executable", "implementation", "version", "system", "machine", "pointer_bits"))
        and _text(value["executable"], 512) and all(_text(value[k]) for k in (
            "implementation", "version", "system", "machine")) and type(value["pointer_bits"]) is int)


def _reader_copy(value, source_ref):
    if not _keys(value, ("fact", "issue", "diagnostic")):
        return None
    fact = value["fact"]
    if not (_keys(fact, ("state", "value", "source_ref"))
        and type(fact["state"]) is str and fact["state"] in ("UNKNOWN", "DENIED", "OBSERVED")
        and type(fact["source_ref"]) is str and fact["source_ref"] == source_ref
        and (value["issue"] is None or _text(value["issue"]))
        and (value["diagnostic"] is None or _runtime_shape(value["diagnostic"]))
        and ((_runtime_shape(fact["value"]) and fact["state"] == "OBSERVED")
             or (fact["value"] is None and fact["state"] in ("UNKNOWN", "DENIED")))):
        return None
    if value["issue"] is None and fact["state"] != "OBSERVED":
        return None
    return {"fact": {**fact, "value": None if fact["value"] is None else dict(fact["value"])},
            "issue": value["issue"],
            "diagnostic": None if value["diagnostic"] is None else dict(value["diagnostic"])}


def _outer(status="DISABLED", cycle=None, issue=None):
    return {"adapter_id": ADAPTER_ID, "status": status, "provenance": PROVENANCE,
        "live_binding": "UNBOUND", "real_observations": False, "live_authority": False,
        "cycle_id": cycle, "current_quiescence": "UNKNOWN", "current_child_termination": "UNKNOWN",
        "current_runtime": {"state": "UNKNOWN", "value": None, "source_ref": None},
        "issue": issue, "fake_reader_result": None, "diagnostic": None, "calls": [],
        "execute": False, "admission": False, "cleanup": "NONE", "partial_candidate": "KEEP_IF_PRESENT"}


def _diagnostic(snapshot):
    return {"supervisor_status": snapshot["status"], "stage": snapshot["stage"],
            "pending": snapshot["pending"], "elapsed_ms": snapshot["elapsed_ms"],
            "stdout_size": len(snapshot["stdout"]), "supervisor_issues": list(snapshot["issues"]),
            "errors": [dict(item) for item in snapshot["errors"]]}


def _diagnostic_shape(value):
    return (_keys(value, ("supervisor_status", "stage", "pending", "elapsed_ms", "stdout_size", "supervisor_issues", "errors"))
        and type(value["supervisor_status"]) is str and value["supervisor_status"] in _STATUSES
        and type(value["stage"]) is str and value["stage"] in _STAGES
        and type(value["pending"]) is bool and type(value["elapsed_ms"]) is int and value["elapsed_ms"] >= 0
        and _integer(value["stdout_size"], 4096) and _issues_shape(value["supervisor_issues"])
        and _errors_shape(value["errors"]))


def validate_outer_result(value):
    """Consumers must keep this exact fake envelope; a bare receipt/Fact fails."""
    if not _keys(value, _outer()):
        return False
    expected = _outer()
    fixed = ("adapter_id", "provenance", "live_binding", "current_quiescence", "current_child_termination", "cleanup", "partial_candidate")
    if not (all(type(value[k]) is str and value[k] == expected[k] for k in fixed)
            and all(value[k] is False for k in ("real_observations", "live_authority", "execute", "admission"))
            and _keys(value["current_runtime"], ("state", "value", "source_ref"))
            and type(value["current_runtime"]["state"]) is str and value["current_runtime"]["state"] == "UNKNOWN"
            and value["current_runtime"]["value"] is None and value["current_runtime"]["source_ref"] is None
            and type(value["status"]) is str and value["status"] in ("DISABLED", "STOPPED", "COMPLETE_FAKE_ONLY")
            and (value["cycle_id"] is None or _cycle(value["cycle_id"]))
            and (value["issue"] is None or _text(value["issue"]))
            and (value["diagnostic"] is None or _diagnostic_shape(value["diagnostic"]))
            and type(value["calls"]) is list and len(value["calls"]) <= 514
            and all(type(item) is str and item in ("begin", "poll", "reader.read") for item in value["calls"])):
        return False
    calls = value["calls"]
    if calls and (calls[0] != "begin" or calls.count("begin") != 1
                  or not _cycle(value["cycle_id"]) or calls.count("reader.read") > 1
                  or ("reader.read" in calls and (calls[-1] != "reader.read" or "poll" not in calls))):
        return False
    if not calls and (value["diagnostic"] is not None or value["fake_reader_result"] is not None):
        return False
    if value["status"] == "DISABLED":
        return value == expected
    if value["status"] == "STOPPED" and value["issue"] is None:
        return False
    tagged = value["fake_reader_result"]
    if tagged is not None:
        if not (_keys(tagged, ("provenance", "real_observations", "live_authority", "result"))
            and type(tagged["provenance"]) is str and tagged["provenance"] == PROVENANCE
            and tagged["real_observations"] is False and tagged["live_authority"] is False
            and _cycle(value["cycle_id"]) and calls and calls[-1] == "reader.read"):
            return False
        reader = _reader_copy(tagged["result"], "fake-windows-binding:probe-adapter:" + value["cycle_id"] + ":runtime")
        if reader is None or reader["issue"] != value["issue"]:
            return False
    if value["status"] == "COMPLETE_FAKE_ONLY":
        return (value["issue"] is None and tagged is not None
                and tagged["result"]["fact"]["state"] == "OBSERVED" and value["diagnostic"] is not None)
    return True


class ProbeReceiptAdapter:
    def __init__(self, services=None):
        self._services = services
        self._used = False

    def collect_fake(self, cycle_id=None, max_polls=1):
        if self._services is None:
            return _outer()
        if type(self._services) is not FakeProbeBridge or not self._services._valid():
            return _outer("STOPPED", issue="SERVICES_INVALID")
        cycle = cycle_id if _cycle(cycle_id) else None
        if self._used or self._services._consumed:
            return _outer("STOPPED", cycle, "ADAPTER_CONSUMED")
        if cycle is None or type(max_polls) is not int or not 1 <= max_polls <= 512:
            return _outer("STOPPED", cycle, "INPUT_INVALID")
        request = runtime_request(cycle)
        self._used = self._services._consumed = True  # before ANY fake driving
        result = _outer("STOPPED", cycle)
        witness = _Witness(cycle, request)
        witness.consumed = True
        self._services._witness = witness
        for ordinal in range(max_polls + 1):
            result["calls"].append("begin" if ordinal == 0 else "poll")
            try:
                if ordinal == 0:
                    frame = self._services._begin_frame(cycle)
                    witness.session = self._services._api.session
                    witness.cycle_id = self._services._api.cycle_id
                    witness.request = self._services._api.request
                else:
                    frame = self._services._poll_frame(cycle, ordinal)
            except Exception:
                witness.terminal = True
                result["issue"] = "SUPERVISOR_UNKNOWN"
                return result
            converted = _convert_frame(frame, witness)
            if converted["snapshot"] is not None:
                result["diagnostic"] = _diagnostic(converted["snapshot"])
                self._services._last_receipt = {**converted["receipt"], "request": _copy_request(converted["receipt"]["request"])}
                self._services._last_context = {"provenance": PROVENANCE,
                    "real_observations": False, "live_authority": False,
                    "ordinal": frame["ordinal"], "operation": frame["operation"],
                    "session": frame["session"], "snapshot": _copy_snapshot(converted["snapshot"])}
            if converted["issue"] is not None:
                result["issue"] = converted["issue"]
                return result
            if converted["candidate"]:
                source_ref = "fake-windows-binding:probe-adapter:" + cycle + ":runtime"
                result["calls"].append("reader.read")
                try:
                    runner = _SealedRunner(converted["receipt"])
                    reader = self._services._reader_type(runner)
                    raw = reader.read(cycle, source_ref)
                    copied = _reader_copy(raw, source_ref) if runner._used else None
                except Exception:
                    copied = None
                if copied is None:
                    result["issue"] = "READER_PROVENANCE_LOST"
                    return result
                result["fake_reader_result"] = {"provenance": PROVENANCE,
                    "real_observations": False, "live_authority": False, "result": copied}
                result["issue"] = copied["issue"]
                if copied["issue"] is None:
                    result["status"] = "COMPLETE_FAKE_ONLY"
                return result
        witness.terminal = True
        result["issue"] = "PARTIAL_RESULT"
        return result
