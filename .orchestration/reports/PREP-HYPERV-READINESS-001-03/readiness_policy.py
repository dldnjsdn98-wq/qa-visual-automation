"""Pure r3 policy models. No tool, host, clock, process or filesystem access.

Injected callbacks describe a model only. P traces describe model observations;
project_reads consumes only the explicitly supplied visible evidence, never the
model's counts/results. Neither a fake callback nor this module proves runtime
support, native routing, upstream capture, or provider termination.
"""

import json
import math
import re


ID = "HYPERV-READINESS-001/r3/one"
STEPS = ("R1", "R2", "R3")
DURATION_TICKS = 300_000_000
MAX_INT64 = (1 << 63) - 1
TARGET_MS = 30_000
MAX_EVIDENCE_BYTES = 983_040
METADATA_RESERVE_BYTES = 32_768
MAX_SUMMARY_BYTES = 65_536
MAX_PUBLICATION_BYTES = 1_048_576
MAX_ROWS = 64
MAX_EVENTS = 64  # Separate from payload scalar-row admission.
MAX_SAFE_INTEGER = (1 << 53) - 1
MAX_VALUE_UNITS = 256
ALLOW = "ALLOW"
LOCAL_CLOCK_ERROR = "LOCAL_CLOCK_ERROR"
LOCAL_TARGET_REACHED = "LOCAL_TARGET_REACHED"


class PolicyError(Exception):
    def __init__(self, code, detail=None):
        self.code = code
        self.detail = detail
        super().__init__(code)


class ReadFailure(Exception):
    """Selected invocation failure; entry_observed is injected evidence, not intent."""

    def __init__(self, error_id, category, code, entry_observed=True):
        self.error_id = error_id
        self.category = category
        self.code = code
        self.entry_observed = entry_observed
        super().__init__("READ_FAILURE")


def _tick(value):
    return type(value) is int and 0 < value <= MAX_INT64


def _safe_integer(value):
    """Number.isSafeInteger domain for supplied Python representations of Number.

    Integral finite floats represent JS numbers too; booleans do not. This is a
    pure numeric model, not qualification of a JS parser or runtime.
    """
    return (type(value) is int and abs(value) <= MAX_SAFE_INTEGER
            or type(value) is float and math.isfinite(value)
            and value.is_integer() and abs(value) <= MAX_SAFE_INTEGER)


def _selected_value_valid(step, value):
    """Existing model selected-value schema, including the scalar UTF16 bound."""
    def scalar(item):
        return type(item) is str and utf16_units(item) <= MAX_VALUE_UNITS

    if step == "R1":
        return (type(value) is dict and set(value) == {"Name", "Status"}
                and scalar(value["Name"]) and value["Name"] == "vmms"
                and scalar(value["Status"]) and bool(value["Status"]))
    if step == "R2":
        return (type(value) is dict and set(value) == {"Name", "Namespace"}
                and scalar(value["Name"])
                and value["Name"] == "Msvm_VirtualSystemManagementService"
                and scalar(value["Namespace"])
                and value["Namespace"] == "root/virtualization/v2")
    if step == "R3":
        return (type(value) is list and len(value) == 1
                and type(value[0]) is dict and set(value[0]) == {"Name"}
                and scalar(value[0]["Name"]) and value[0]["Name"] == "vmms")
    return False


def init_deadline(p0):
    if not _tick(p0) or p0 > MAX_INT64 - DURATION_TICKS:
        raise PolicyError(LOCAL_CLOCK_ERROR)
    return p0 + DURATION_TICKS


def clock_decision(now, p0, previous, deadline):
    if not all(_tick(v) for v in (now, p0, previous, deadline)):
        return LOCAL_CLOCK_ERROR
    if p0 > MAX_INT64 - DURATION_TICKS or deadline != p0 + DURATION_TICKS:
        return LOCAL_CLOCK_ERROR
    if previous < p0 or now < previous or now < p0:
        return LOCAL_CLOCK_ERROR
    if now >= deadline:
        return LOCAL_TARGET_REACHED
    return ALLOW


ClockDecision = clock_decision


def utf16_units(value):
    if type(value) is not str:
        raise PolicyError("SCALAR_TYPE_ERROR")
    return len(value.encode("utf-16-le", "surrogatepass")) // 2


def scalar_row(label, value, row_count):
    """Return one LF row; row_count includes *all* previously admitted rows."""
    if type(label) is not str or re.fullmatch(r"[A-Za-z0-9_]{1,64}", label) is None:
        raise PolicyError("SCALAR_LABEL_ERROR")
    if type(value) is not str:
        raise PolicyError("SCALAR_TYPE_ERROR")
    if utf16_units(value) > MAX_VALUE_UNITS:
        raise PolicyError("SCALAR_VALUE_TOO_LONG")
    if type(row_count) is not int or not 0 <= row_count < MAX_ROWS:
        raise PolicyError("SCALAR_ROW_LIMIT")
    # ensure_ascii preserves UTF-16 units including lone surrogates and pairs.
    try:
        encoded = json.dumps(value, ensure_ascii=True, separators=(",", ":"))
        row = label + "=" + encoded + "\n"
        row.encode("ascii", "strict")
    except Exception as exc:
        raise PolicyError("SCALAR_SERIALIZATION_ERROR", type(exc).__name__) from exc
    return row


def clip_prefix(value, limit=MAX_VALUE_UNITS):
    """Bound a selected error string, explicitly marking an omitted suffix."""
    if type(value) is not str:
        raise PolicyError("SCALAR_TYPE_ERROR")
    if type(limit) is not int or not 10 <= limit <= MAX_VALUE_UNITS:
        raise PolicyError("SCALAR_VALUE_TOO_LONG")
    data = value.encode("utf-16-le", "surrogatepass")
    if len(data) // 2 <= limit:
        return value
    marker = "[CLIPPED]"
    return data[: (limit - len(marker)) * 2].decode("utf-16-le", "surrogatepass") + marker


class PayloadModel:
    """Fixed single-attempt payload state machine using only injected callbacks.

    writer(label, encoded_row) is pipeline-local acceptance, not receiver capture.
    reader(step) returns the selected R1/R2 dict or selected R3 list. run returns
    self; calling it again is inert. Intent counts increment directly before
    reader dispatch and remain distinct from usable entry evidence.
    """

    def __init__(self, clock, writer, reader, attempt_id=ID):
        self.clock, self.writer, self.reader = clock, writer, reader
        self.attempt_id = attempt_id
        self.trace = []
        self.counts = dict.fromkeys(STEPS, 0)
        self.results = {}
        self.primary_error = None
        self.secondary_errors = []
        self.stop = False
        self.writer_ok = True
        self.row_count = 0
        self.next = "R1"
        self.p0 = self.previous = self.deadline = None
        self.overall = "NOT_ESTABLISHED"
        self.stop_reason = None
        self.evidence_incomplete = False
        self._ran = False

    def _event(self, event, **fields):
        self.trace.append(dict(actor="P", event=event, **fields))

    def _error(self, policy_code, **fields):
        error = dict(policy_code=policy_code, **fields)
        error.setdefault("code", policy_code)
        if self.primary_error is None:
            self.primary_error = error
        else:
            self.secondary_errors.append(error)
        self.overall = "ERROR"
        self.stop = True
        if self.stop_reason is None:
            self.stop_reason = policy_code
        self._event("local_error", error=error, visible=False)

    def _write(self, label, value):
        if not self.writer_ok:
            return False
        try:
            row = scalar_row(label, value, self.row_count)
            self.row_count += 1
            self.writer(label, row)
        except Exception as exc:
            self.writer_ok = False
            self.evidence_incomplete = True
            self._error("LOCAL_WRITER_ERROR", cause=getattr(exc, "code", type(exc).__name__))
            return False
        self._event("row", label=label, row=row, visible=True, provenance="MODEL_PIPELINE_ACCEPTANCE")
        return True

    def _clock_gate(self):
        try:
            now = self.clock()
        except Exception:
            self._error(LOCAL_CLOCK_ERROR)
            return False
        decision = clock_decision(now, self.p0, self.previous, self.deadline)
        self._event("clock_gate", decision=decision, now=now, visible=False)
        if decision == ALLOW:
            self.previous = now
            return True
        self.stop = True
        if decision == LOCAL_CLOCK_ERROR:
            self._error(decision)
        else:
            self.stop_reason = decision
            self._event("local_target", visible=False)
        return False

    def _deny_unstarted(self, reason):
        for step in STEPS:
            if self.counts[step] != 0:
                continue
            self._event("model_no_start", step=step, reason=reason, visible=False)
            accepted = True
            for label, value in ((step + "_execution", "NOT_RUN"), (step + "_count", "0"),
                                 (step + "_outcome", "NOT_RUN"), (step + "_reason", reason)):
                if not self._write(label, value):
                    accepted = False
                    break
            if accepted:
                self._event("no_start", step=step, reason=reason, visible=True,
                            provenance="MODEL_SELECTED_ROW")

    def _entry(self, step, returned=True):
        for label, value in ((step + "_intent_count", str(self.counts[step])),
                             (step + "_entry", "RETURNED_QUERY" if returned else "USABLE_FAKE_ENTRY"),
                             (step + "_execution", "START_OBSERVED"), (step + "_count", "1")):
            if not self._write(label, value):
                return
        self._event("actual_entry", step=step, visible=True,
                    provenance="MODEL_SELECTED_RETURN" if returned else "MODEL_FAKE_ACTUAL_ENTRY")

    def _completion(self, step, outcome, value=None, error=None):
        if self._write(step + "_outcome", "NOT_ESTABLISHED" if outcome == "UNKNOWN" else outcome):
            self._event("complete", step=step, outcome=outcome, value=value,
                        error=error, visible=True, provenance="MODEL_SELECTED_ROW")

    def _error_scalar(self, label, value):
        if value is None:
            self.evidence_incomplete = True
            return self._write(label + "_omitted", "MISSING_ERROR_FIELD"), None
        try:
            prefix = clip_prefix(value)
        except Exception as exc:
            self.writer_ok = False
            self.evidence_incomplete = True
            self._error("LOCAL_WRITER_ERROR", cause=getattr(exc, "code", type(exc).__name__))
            return False, None
        if not self._write(label, prefix):
            return False, prefix
        if prefix != value:
            self.evidence_incomplete = True
            if not self._write(label + "_clipped", "true"):
                return False, prefix
        return True, prefix

    def _selected_failure(self, step, failure):
        # Preserve first ERROR before writing any error/entry/terminal row.
        selected = dict(error_id=failure.error_id, category=failure.category, code=failure.code)
        self._error("READ_ERROR", step=step, **selected)
        self.results[step] = dict(outcome="ERROR", error=selected)
        if failure.entry_observed is True:
            self._entry(step, returned=False)
        else:
            # The source's caught errors are conservative even for a known
            # CommandNotFound/ParameterBinding dispatch failure. No count0 claim.
            if not self._write(step + "_intent_count", str(self.counts[step])):
                return
            dispatch = ("OBSERVED_RUNTIME_DISPATCH_ERROR" if type(failure.error_id) is str
                        and failure.error_id.startswith(("CommandNotFoundException", "ParameterBinding"))
                        else "UNRESOLVED_ENTRY_ATTRIBUTION")
            for label, value in ((step + "_dispatch_failure", dispatch),
                                 (step + "_execution", "UNKNOWN"), (step + "_count", "UNKNOWN")):
                if not self._write(label, value):
                    return
        self._completion(step, "ERROR")
        if not self.writer_ok:
            return
        bounded = {}
        for field, value in selected.items():
            suffix = "error_id" if field == "error_id" else "error_" + field
            accepted, prefix = self._error_scalar(step + "_" + suffix, value)
            if not accepted:
                return
            bounded[field] = prefix
        self._event("selected_error", step=step, error=bounded, visible=True,
                    provenance="MODEL_SELECTED_ERROR_ROWS")

    def _selected(self, step, value):
        self._entry(step)
        if not self.writer_ok:
            return False
        valid = False
        outcome = "UNKNOWN"
        selected = None
        if step == "R1":
            valid = (type(value) is dict and set(value) == {"Name", "Status"}
                     and type(value["Name"]) is str and value["Name"] == "vmms"
                     and type(value["Status"]) is str and bool(value["Status"]))
            if valid:
                selected = dict(value)
                outcome = "OBSERVED"
                if not self._write("R1_Name", value["Name"]) or not self._write("R1_Status", value["Status"]):
                    return False
                valid = value["Status"] == "Running"
                if not valid:
                    self.stop_reason = "R1_NOT_RUNNING"
        elif step == "R2":
            valid = (type(value) is dict and set(value) == {"Name", "Namespace"}
                     and type(value["Name"]) is str
                     and value["Name"] == "Msvm_VirtualSystemManagementService"
                     and type(value["Namespace"]) is str
                     and value["Namespace"] == "root/virtualization/v2")
            if valid:
                selected = dict(value)
                outcome = "OBSERVED"
                if not self._write("R2_class_name", value["Name"]) or not self._write("R2_namespace", value["Namespace"]):
                    return False
        else:
            valid = (type(value) is list and len(value) == 1 and type(value[0]) is dict
                     and set(value[0]) == {"Name"} and type(value[0]["Name"]) is str
                     and value[0]["Name"] == "vmms")
            if type(value) is list:
                if not self._write("R3_cardinality", str(len(value))):
                    return False
            if valid:
                selected = [{"Name": "vmms"}]
                outcome = "OBSERVED"
                if not self._write("R3_Name", "vmms"):
                    return False
        self.results[step] = dict(outcome=outcome, value=selected)
        self._completion(step, outcome, value=selected)
        if not valid and self.stop_reason is None:
            self.stop_reason = step + ("_INVALID_SCHEMA" if step == "R2" else "_INVALID_RESULT")
            self._write(step + "_reason", self.stop_reason)
        return valid and self.writer_ok

    def run(self):
        if self._ran:
            return self
        self._ran = True
        self._event("initialize", attempt_id=self.attempt_id, visible=False)
        try:
            self.p0 = self.clock()
            self.deadline = init_deadline(self.p0)
            self.previous = self.p0
        except Exception:
            self._error(LOCAL_CLOCK_ERROR)
        if self.attempt_id != ID:
            self._error("LOCAL_STATE_ERROR")
        if not self.stop:
            for label, value in (("schema_version", "3"), ("attempt_id", ID),
                                 ("purpose", "INFORMATION_ONLY"),
                                 ("local_origin_ticks", str(self.p0)),
                                 ("local_deadline_ticks", str(self.deadline))):
                if not self._write(label, value):
                    break
        for index, step in enumerate(STEPS):
            if self.stop:
                break
            prior = index == 0 or self.results.get(STEPS[index - 1], {}).get("outcome") == "OBSERVED"
            if (self.next != step or self.counts[step] != 0 or self.attempt_id != ID
                    or not self.writer_ok or not prior):
                self._error("LOCAL_STATE_ERROR", step=step)
                break
            if not self._clock_gate():
                break
            if not self._write(step + "_admission", "INTENT_ONLY"):
                break
            self._event("admission", step=step, visible=True, provenance="MODEL_SELECTED_ROW")
            if not self._clock_gate():
                break
            self.counts[step] += 1
            self._event("intent", step=step, count=self.counts[step], visible=False)
            try:
                value = self.reader(step)
            except ReadFailure as failure:
                self._selected_failure(step, failure)
                break
            except Exception as exc:
                # Generic callback/dispatch error has no usable entry evidence.
                self._error("RUNTIME_DISPATCH_ERROR", step=step, error_id=type(exc).__name__)
                self.results[step] = dict(outcome="ERROR", error_id=type(exc).__name__)
                self._completion(step, "ERROR", error={"error_id": type(exc).__name__})
                break
            if not self._selected(step, value):
                self.stop = True
                break
            self.next = STEPS[index + 1] if index + 1 < len(STEPS) else "DONE"
        if self.next == "DONE" and self.primary_error is None:
            self.overall = "OBSERVED"
        self._deny_unstarted(self.stop_reason or "LOCAL_ADMISSION_DENIED")
        if self.writer_ok and self.p0 is not None and self.previous is not None:
            self._write("local_last_ticks", str(self.previous))
            self._write("local_elapsed_ticks", str(self.previous - self.p0))
        if self.writer_ok and self.primary_error is not None:
            error = self.primary_error
            for label, value in (("primary_error_id", error.get("error_id", error["code"])),
                                 ("primary_error_category", error.get("category", "Policy")),
                                 ("primary_error_code", error.get("code"))):
                accepted, _ = self._error_scalar(label, value)
                if not accepted:
                    break
        if self.stop_reason is not None:
            self._write("local_stop_reason", self.stop_reason)
        self._write("overall", self.overall)
        self._write("result", "INFORMATION_ONLY_NOT_READINESS_PASS")
        self.stop = True
        return self


def project_reads(events, prelaunch_rejected=False):
    """Project only supplied visible entry/outcome/no-start evidence.

    A complete outcome does not itself prove entry: dispatch errors can complete
    with no native entry. Admission, intent, exit0 and terminal are ignored.
    Unknown counts are null, never an invented zero.
    """
    reads = {step: dict(execution="UNKNOWN", outcome="UNKNOWN", count=None,
                        value=None, error=None, reason="NO_USABLE_EVIDENCE", provenance=[])
             for step in STEPS}
    if prelaunch_rejected is True:
        for row in reads.values():
            row.update(execution="NOT_RUN", outcome="NOT_RUN", count=0,
                       reason="PRELAUNCH_REJECTED", provenance=["C:PRELAUNCH_REJECTION"])
        return reads
    for event in events:
        if type(event) is not dict or event.get("visible", True) is not True:
            continue
        if event.get("actor", event.get("source")) not in ("P", "E"):
            continue
        step = event.get("step")
        if step not in reads:
            continue
        kind = event.get("event")
        row = reads[step]
        if kind in ("actual_entry", "entry"):
            if row["execution"] == "NOT_RUN":
                row.update(execution="UNKNOWN", count=None,
                           reason="CONFLICTING_ENTRY_EVIDENCE", value=None)
                if row["outcome"] != "ERROR":
                    row.update(outcome="UNKNOWN", error=None)
                row["conflict"] = True
            elif not row.get("conflict"):
                row.update(execution="START_OBSERVED", count=1, reason="USABLE_ENTRY_EVIDENCE")
        elif kind in ("no_start", "denial"):
            if row["execution"] == "START_OBSERVED":
                row.update(execution="UNKNOWN", count=None,
                           reason="CONFLICTING_ENTRY_EVIDENCE", value=None)
                if row["outcome"] != "ERROR":
                    row.update(outcome="UNKNOWN", error=None)
                row["conflict"] = True
            elif not row.get("conflict"):
                row.update(execution="NOT_RUN", count=0,
                           reason=event.get("reason", "ESTABLISHED_LOCAL_DENIAL"))
                if row["outcome"] != "ERROR":
                    row.update(outcome="NOT_RUN", value=None)
        elif kind in ("complete", "completion"):
            outcome = event.get("outcome")
            # ERROR is receiver truth even when entry evidence conflicts or is
            # missing; subsequent success/denial cannot erase the first error.
            if outcome == "ERROR":
                if row["outcome"] != "ERROR":
                    row.update(outcome="ERROR", value=None, error=event.get("error"))
            elif row["outcome"] != "ERROR" and not row.get("conflict"):
                if outcome == "OBSERVED" and _selected_value_valid(step, event.get("value")):
                    row.update(outcome="OBSERVED", value=event["value"], error=None)
                else:
                    row.update(outcome="UNKNOWN", value=None, error=None,
                               reason="MISSING_OR_INVALID_SELECTED_VALUE" if outcome == "OBSERVED"
                               else "NO_USABLE_OUTCOME")
        elif kind == "selected_error":
            if row["outcome"] != "ERROR" or row["error"] is None:
                row.update(outcome="ERROR", value=None, error=event.get("error"))
        else:
            continue
        row["provenance"].append(event.get("provenance", "VISIBLE_" + kind.upper()))
    return reads


class ControllerModel:
    """Injected controller only; dispatch(kind, arguments) may supply fake replies.

    Admission booleans represent supplied fake pin/support assertions, never live
    support certification. No model operation sleeps, polls, or calls a tool.
    """

    def __init__(self, admitted=True, pins_ok=True, support_ok=True, attempt_id=ID, dispatch=None):
        self.admitted, self.pins_ok, self.support_ok = admitted, pins_ok, support_ok
        self.attempt_id, self.dispatch = attempt_id, dispatch
        self.trace = []
        self.counts = {"launch": 0, "input": 0, "poll": 0}
        self.transport_status = "NOT_EXECUTABLE"
        self.cancel_status = "NOT_REQUESTED"
        self.exit_code = self.session_id = None
        self.no_session = False
        self.input_attempted = False
        self.input_response_ok = False
        self.stop = False
        self.timer_armed = False
        self.timer_settled = True
        self.target_reached = False
        self.overflow_observed = False
        self.primary_error = None
        self.provider_stop = self.full_domain_stop = "UNKNOWN"
        self._launch_responded = False
        self._input_responded = False
        self._elapsed = 0

    def _event(self, event, **fields):
        self.trace.append(dict(actor="C", event=event, **fields))

    def disarm(self):
        self.timer_armed = False
        self.timer_settled = True
        self._event("disarm", settled=True)
        return self

    def _fail(self, code):
        if self.primary_error is None:
            self.primary_error = {"code": code}
        self.transport_status = "STOP_UNCONFIRMED" if self.counts["launch"] else "NOT_EXECUTABLE"
        self.stop = True
        self._event("error", code=code)
        self.disarm()

    def launch(self):
        if self.stop or self.counts["launch"]:
            return self
        if (self.admitted is not True or self.pins_ok is not True
                or self.support_ok is not True or self.attempt_id != ID):
            self.stop = True
            self._event("prelaunch_rejected")
            self.disarm()
            return self
        self.timer_armed, self.timer_settled = True, False
        self._event("arm", delay_ms=TARGET_MS)
        self.counts["launch"] = 1
        self.transport_status = "STOP_UNCONFIRMED"
        self._event("launch", attempt_id=ID)
        if self.dispatch is not None:
            try:
                response = self.dispatch("launch", {"attempt_id": ID})
            except Exception:
                self._fail("LAUNCH_TOOL_ERROR")
            else:
                if response is not None:
                    self.response(response)
        return self

    def _explicit_exit(self, response):
        if "exit_code" not in response or response["exit_code"] is None:
            return False
        if not _safe_integer(response["exit_code"]):
            self._fail("INVALID_EXIT_CODE")
            return True
        self.exit_code = int(response["exit_code"])
        self.transport_status = "COMMAND_EXIT_OBSERVED"
        self._event("command_exit", exit_code=self.exit_code)
        if self.exit_code != 0 and self.primary_error is None:
            self.primary_error = {"code": "COMMAND_NONZERO_EXIT", "exit_code": self.exit_code}
        self.stop = True
        self.disarm()
        return True

    def response(self, response, elapsed=None, **kwargs):
        if self.stop or self.counts["launch"] != 1 or self._launch_responded:
            return self
        # Time arrival latches first; session remains unknown until reply validation.
        if elapsed is None:
            elapsed = kwargs.get("time")
        if elapsed is not None:
            self.timer(elapsed)
        if self.stop:
            return self
        self._launch_responded = True
        if type(response) is not dict or ("error" in response and response["error"] is not None) or response.get("isError") is True:
            self._fail("LAUNCH_TOOL_ERROR")
            return self
        self._event("launch_response", exit_code=response.get("exit_code"), session_id=response.get("session_id"))
        if self._explicit_exit(response):
            return self
        session = response.get("session_id")
        if not _safe_integer(session) or session <= 0:
            self.no_session = True
            self._event("no_session", reason="NO_SESSION")
            self.transport_status = "STOP_UNCONFIRMED"
            self.stop = True
            self.disarm()
            return self
        self.session_id = int(session)
        if self.target_reached or self.overflow_observed:
            self._request_input()
        return self

    def timer(self, elapsed):
        if self.stop or not self.timer_armed:
            return self
        if (type(elapsed) not in (int, float)
                or (type(elapsed) is float and not math.isfinite(elapsed))
                or elapsed < self._elapsed):
            self._fail("CONTROLLER_CLOCK_ERROR")
            return self
        self._elapsed = elapsed
        if elapsed >= TARGET_MS:
            self.target_reached = True
            self.timer_armed = False
            self.timer_settled = True
            self._event("target_reached", elapsed_ms=elapsed)
            self._request_input()
        return self

    def overflow(self):
        if not self.stop and self.counts["launch"] == 1:
            self.overflow_observed = True
            self._event("receiver_overflow")
            self._request_input()
        return self

    def _request_input(self):
        if self.stop or self.session_id is None or self.counts["input"]:
            return
        # Reservation MUST precede the callback (including reentrant callbacks).
        self.counts["input"] = 1
        self.input_attempted = True
        self.cancel_status = "NOT_REQUESTED"
        self._event("input_reserved", session_id=self.session_id)
        self.disarm()
        args = {"session_id": self.session_id, "chars": "\u0003",
                "yield_time_ms": 250, "max_output_tokens": 2000}
        self._event("input_dispatch", **args)
        if self.dispatch is not None:
            try:
                reply = self.dispatch("input", args)
            except Exception as exc:
                self.input_response(error=exc)
            else:
                if reply is not None:
                    self.input_response(reply)

    def input_response(self, response=None, error=None):
        if self.counts["input"] != 1 or self._input_responded or self.stop:
            return self
        self._input_responded = True
        if (error is not None or type(response) is not dict
                or ("error" in response and response["error"] is not None) or response.get("isError") is True):
            self.cancel_status = "CANCEL_INPUT_FAILED"
            self._event("input_failed")
            self._fail("INPUT_TOOL_ERROR")
            return self
        self.cancel_status = "CANCEL_INPUT_SENT"
        self.input_response_ok = True
        self._event("input_response", exit_code=response.get("exit_code"))
        if not self._explicit_exit(response):
            self.transport_status = "STOP_UNCONFIRMED"
            self.stop = True
            self.disarm()
        return self


def fit_publication(evidence_bytes, summary_bytes=0):
    """Exact inclusive final byte admission; no clipping or completeness claim."""
    return (type(evidence_bytes) is int and type(summary_bytes) is int
            and 0 <= evidence_bytes <= MAX_EVIDENCE_BYTES
            and 0 <= summary_bytes <= MAX_SUMMARY_BYTES
            and evidence_bytes + summary_bytes <= MAX_PUBLICATION_BYTES)


def _json_bytes(value):
    try:
        return json.dumps(value, ensure_ascii=True, separators=(",", ":"),
                          allow_nan=False).encode("utf-8", "strict")
    except Exception as exc:
        raise PolicyError("SERIALIZATION_ERROR", type(exc).__name__) from exc


def _omission_basis(prior, raw_size):
    """Establish byte-domain accounting from explicitly supplied evidence only.

    source_total_bytes describes this supplied source domain, never upstream
    host capture. An incomplete prefix with no source total stays unknown.
    Known prior loss is retained separately even when the total is unknown.
    Contradictory or malformed numeric accounting fails closed.
    """
    supplied_loss = prior.get("omitted_bytes")
    if supplied_loss is not None and (type(supplied_loss) is not int or supplied_loss < 0):
        raise PolicyError("OMISSION_ACCOUNTING_ERROR")
    raw_prefix_declared = (prior.get("raw_prefix_only") is True
                           or prior.get("prior_raw_prefix_only") is True)
    prior_prefix = (prior.get("completeness") == "EVIDENCE_INCOMPLETE"
                    or prior.get("omitted") is True or prior.get("truncated") is True
                    or raw_prefix_declared
                    or "omitted_bytes" in prior and supplied_loss is None
                    or supplied_loss is not None and supplied_loss > 0)
    if "source_total_bytes" in prior:
        total = prior["source_total_bytes"]
        scope = "SUPPLIED_SOURCE_DOMAIN" if total is not None else "UNKNOWN_SOURCE_DOMAIN"
    elif prior_prefix:
        total, scope = None, "UNKNOWN_SOURCE_DOMAIN"
    else:
        total, scope = raw_size, "RETURNED_RAW_ONLY"
    if total is not None:
        if type(total) is not int or total < raw_size:
            raise PolicyError("OMISSION_ACCOUNTING_ERROR")
        known_loss = total - raw_size
        if supplied_loss is not None and supplied_loss != known_loss:
            raise PolicyError("OMISSION_ACCOUNTING_ERROR")
        # A declared raw prefix cannot simultaneously establish zero source
        # loss. Reject the contradiction rather than silently heal evidence.
        if raw_prefix_declared and known_loss == 0:
            raise PolicyError("OMISSION_ACCOUNTING_ERROR")
    else:
        known_loss = supplied_loss
    return total, known_loss, scope


def _prior_event_loss(prior):
    """Carry supplied earlier event loss separately from this publication.

    omitted_events is the supplied record's current loss; prior_omitted_events
    is its already carried earlier loss. Their scopes are disjoint. Unknown
    counts/prefix-only declarations stay unknown rather than becoming zero.
    """
    current = prior.get("omitted_events", 0)
    carried = prior.get("prior_omitted_events", 0)
    for count in (current, carried):
        if count is not None and (type(count) is not int or count < 0):
            raise PolicyError("EVENT_ACCOUNTING_ERROR")
    prefix = (prior.get("event_prefix_only") is True
              or prior.get("prior_event_prefix_only") is True
              or current is None or carried is None
              or current > 0 or carried > 0)
    count = None if current is None or carried is None else current + carried
    if prefix and count == 0:
        count = None
    return prefix, count


def _publication_events(events, generated):
    """Reserve generated records inside the common cap; return source loss."""
    if len(generated) > MAX_EVENTS:
        raise PolicyError("EVENT_BUDGET_OVERFLOW")
    retained = events[:MAX_EVENTS - len(generated)]
    return retained + generated, len(events) - len(retained)


def serialize_evidence(record, raw, summary_bytes=0):
    """Serialize schema3 C/P/E evidence with reserved metadata and marked prefix.

    Returns the final JSON bytes. Raw byte input is reversible: UTF-8 when valid,
    otherwise a Latin-1 byte map. No replacement decoder loses source bytes.
    Prefix-only omissions are explicit; a fitting excerpt never becomes complete.
    The caller still accounts for the actual combined report/handoff bytes.
    """
    if type(record) is not dict:
        raise PolicyError("RECORD_TYPE_ERROR")
    if not fit_publication(0, summary_bytes):
        raise PolicyError("SUMMARY_BUDGET_OVERFLOW")
    if type(raw) is bytes:
        raw_size = len(raw)
        try:
            text = raw.decode("utf-8", "strict")
            raw_encoding = "utf-8"
        except UnicodeError:
            text = raw.decode("latin-1")
            raw_encoding = "latin-1-byte-map"
    elif type(raw) is str:
        text = raw
        raw_size = len(raw.encode("utf-8", "surrogatepass"))
        raw_encoding = "utf-8-surrogatepass"
    else:
        raise PolicyError("RAW_TYPE_ERROR")
    document = dict(record)
    document.update(schema_version=3, task_id="HYPERV-READINESS-001", purpose="INFORMATION_ONLY")
    for field in ("pins", "routing", "admission", "timing", "domains"):
        document.setdefault(field, {})
    for field in ("session_id", "exit_code", "no_session", "input_attempted", "input_response_ok"):
        document.setdefault(field, None)
    document.setdefault("transport_status", "NOT_EXECUTABLE" if record.get("prelaunch_rejected") is True else "STOP_UNCONFIRMED")
    document.setdefault("cancel_status", "NOT_REQUESTED")
    document.setdefault("primary_error", None)
    document.setdefault("secondary_errors", [])
    document["provider_stop"] = document["full_domain_stop"] = "UNKNOWN"
    events = record.get("events", [])
    if type(events) is not list or any(type(event) is not dict or event.get("actor", event.get("source")) not in ("C", "P", "E") for event in events):
        raise PolicyError("EVENT_PROVENANCE_ERROR")
    # Only caller-supplied visible evidence enters the receiver record.
    events = [dict(event) for event in events if event.get("visible", True) is True]
    document["events"] = events
    reads = project_reads(events, record.get("prelaunch_rejected") is True)
    document["reads"] = reads
    counts = record.get("counts", {})
    if type(counts) is not dict:
        raise PolicyError("COUNT_TYPE_ERROR")
    controller_counts = counts.get("C", counts.get("controller", counts))
    if type(controller_counts) is not dict:
        raise PolicyError("COUNT_TYPE_ERROR")
    projected_counts = {}
    for name, cap in (("launch", 1), ("input", 1), ("poll", 0)):
        value = controller_counts.get(name)
        if value is not None and (type(value) is not int or not 0 <= value <= cap):
            raise PolicyError("COUNT_RANGE_ERROR")
        projected_counts[name] = value
    document["counts"] = {"C": projected_counts, "P": {s: reads[s]["count"] for s in STEPS}}
    prior_evidence = record.get("evidence", {})
    if type(prior_evidence) is not dict:
        raise PolicyError("EVIDENCE_TYPE_ERROR")
    prior_event_prefix, prior_event_loss = _prior_event_loss(prior_evidence)
    prior_raw_prefix = (prior_evidence.get("raw_prefix_only") is True
                        or prior_evidence.get("prior_raw_prefix_only") is True)
    incomplete = (prior_evidence.get("completeness") == "EVIDENCE_INCOMPLETE"
                  or prior_evidence.get("omitted") is True or prior_evidence.get("truncated") is True
                  or prior_event_prefix or prior_raw_prefix
                  or record.get("evidence_incomplete") is True
                  or ("source_total_bytes" in prior_evidence and prior_evidence["source_total_bytes"] is None))
    source_total, prior_loss, omission_scope = _omission_basis(prior_evidence, raw_size)
    incomplete = incomplete or source_total is None or (prior_loss is not None and prior_loss > 0)
    primary_error = record.get("primary_error")
    # Project all supplied visible events before the publication event cap.
    # Their observations remain in bounded selected metadata if their event is
    # later omitted. Hidden events never enter this scan.
    visible_errors = [event for event in events
                      if event.get("actor", event.get("source")) in ("P", "E")
                      and (event.get("event") in ("complete", "completion")
                           and event.get("outcome") == "ERROR"
                           or event.get("event") == "selected_error")]
    if primary_error is None and visible_errors:
        first_error = visible_errors[0]
        primary_error = first_error.get("error")
        if primary_error is None:
            primary_error = {"source": "E", "code": "OBSERVED_SELECTED_ERROR",
                             "step": first_error.get("step"), "selected_detail": "UNKNOWN"}
        document["primary_error"] = primary_error
    selected_error_clipped = False
    # Explicitly supplied observed selected errors can be published as marked
    # prefixes. This never imports a hidden model error into receiver truth.
    if type(primary_error) is dict:
        bounded_error = {}
        for key, value in primary_error.items():
            if type(value) is str and utf16_units(value) > MAX_VALUE_UNITS:
                bounded_error[key] = clip_prefix(value)
                incomplete = True
                selected_error_clipped = True
            else:
                bounded_error[key] = value
        document["primary_error"] = bounded_error
    elif type(primary_error) is str and utf16_units(primary_error) > MAX_VALUE_UNITS:
        document["primary_error"] = clip_prefix(primary_error)
        incomplete = True
        selected_error_clipped = True
    overall = record.get("overall", "NOT_ESTABLISHED")
    if overall not in ("OBSERVED", "NOT_ESTABLISHED", "ERROR"):
        raise PolicyError("OVERALL_TYPE_ERROR")
    if overall == "ERROR" or primary_error is not None or visible_errors or any(r["outcome"] == "ERROR" for r in reads.values()):
        overall = "ERROR"
    elif not all(r["outcome"] == "OBSERVED" and r["execution"] == "START_OBSERVED" for r in reads.values()):
        overall = "NOT_ESTABLISHED"
    elif reads["R1"]["value"]["Status"] != "Running":
        # A visible nonrunning service is a selected observation, but cannot
        # establish the exact three-success informational terminal.
        overall = "NOT_ESTABLISHED"
    evidence = dict(prior_evidence)
    evidence.update(completeness="EVIDENCE_INCOMPLETE" if incomplete else "RETURNED_RECORDS_COMPLETE",
                    source_total_bytes=source_total, source_total_scope=omission_scope,
                    returned_raw_bytes=raw_size, upstream_source_total_bytes=None,
                    upstream_capture="UNKNOWN", raw_encoding=raw_encoding,
                    omitted=prior_evidence.get("omitted") is True or prior_event_prefix or prior_raw_prefix
                    or (prior_loss is not None and prior_loss > 0),
                    truncated=incomplete,
                    omitted_bytes=prior_loss if source_total is not None else None,
                    omitted_bytes_scope=omission_scope,
                    prior_omitted_bytes=prior_loss,
                    prior_omitted_bytes_scope="SUPPLIED_OR_DERIVED_PRIOR_SOURCE_LOSS",
                    omitted_returned_raw_bytes=0,
                    omitted_returned_raw_bytes_scope="CURRENT_RETURNED_RAW_PREFIX",
                    raw_prefix_only=False, prior_raw_prefix_only=prior_raw_prefix,
                    metadata_reserve_bytes=METADATA_RESERVE_BYTES,
                    event_count_scope="CURRENT_VISIBLE_INPUT_AND_GENERATED_PUBLICATION",
                    prior_event_prefix_only=prior_event_prefix, prior_omitted_events=prior_event_loss,
                    prior_event_count_scope="SUPPLIED_PRIOR_EVENT_LOSS",
                    returned_visible_event_count=len(events), generated_event_count=1,
                    published_event_count=0, omitted_events=0, event_prefix_only=False,
                    selected_error_prefix_clipped=selected_error_clipped,
                    evidence_bytes=0, summary_bytes=summary_bytes, aggregate_bytes=0)
    document["evidence"] = evidence
    accounting = {"actor": "E", "event": "publication_accounting", "scope": "RETURNED_RECORDS_ONLY"}
    document["raw"] = ""
    document["overall"] = "ERROR" if overall == "ERROR" else ("NOT_ESTABLISHED" if incomplete else overall)
    # Metadata must fit BEFORE any modeled/live admission; never silently discard
    # primary/terminal metadata to make room for raw text.
    def omission_event(amount):
        return {"actor": "E", "event": "raw_prefix_omission",
                "omitted_bytes": None if source_total is None else prior_loss + amount,
                "omitted_bytes_scope": omission_scope,
                "omitted_returned_raw_bytes": amount,
                "omitted_returned_raw_bytes_scope": "CURRENT_RETURNED_RAW_PREFIX"}

    # Check both possible event reservations; source records displaced by an
    # omission event can be large, so neither metadata shape subsumes the other.
    for generated in ([accounting], [accounting, omission_event(raw_size)]):
        worst_metadata = dict(document)
        worst_metadata["overall"] = "NOT_ESTABLISHED" if overall != "ERROR" else "ERROR"
        worst_events, worst_event_loss = _publication_events(events, generated)
        worst_evidence = dict(evidence)
        worst_evidence.update(completeness="EVIDENCE_INCOMPLETE", omitted=True, truncated=True,
                              raw_prefix_only=True,
                              omitted_bytes=None if source_total is None else prior_loss + raw_size,
                              omitted_returned_raw_bytes=raw_size,
                              generated_event_count=len(generated), published_event_count=len(worst_events),
                              omitted_events=worst_event_loss, event_prefix_only=True,
                              evidence_bytes=MAX_EVIDENCE_BYTES,
                              aggregate_bytes=MAX_EVIDENCE_BYTES + summary_bytes)
        worst_metadata["evidence"] = worst_evidence
        worst_metadata["events"] = worst_events
        if len(_json_bytes(worst_metadata)) > METADATA_RESERVE_BYTES:
            raise PolicyError("METADATA_BUDGET_OVERFLOW")
    raw_budget = MAX_EVIDENCE_BYTES - METADATA_RESERVE_BYTES
    low, high = 0, len(text)
    while low < high:
        middle = (low + high + 1) // 2
        if len(_json_bytes(text[:middle])) - 2 <= raw_budget:
            low = middle
        else:
            high = middle - 1
    retained = text[:low]
    # Do not turn an explicitly paired UTF16 surrogate into a lone prefix unit.
    # Python astral code points are already indivisible at this slice boundary.
    if (0 < low < len(text) and 0xD800 <= ord(text[low - 1]) <= 0xDBFF
            and 0xDC00 <= ord(text[low]) <= 0xDFFF):
        low -= 1
        retained = text[:low]
    dropped = low != len(text)
    generated = [accounting]
    if dropped:
        evidence.update(completeness="EVIDENCE_INCOMPLETE", omitted=True, truncated=True,
                        raw_prefix_only=True)
        if raw_encoding == "latin-1-byte-map":
            retained_bytes = len(retained)
        else:
            retained_bytes = len(retained.encode("utf-8", "surrogatepass"))
        current_loss = raw_size - retained_bytes
        evidence["omitted_bytes"] = None if source_total is None else prior_loss + current_loss
        evidence["omitted_returned_raw_bytes"] = current_loss
        if overall != "ERROR":
            document["overall"] = "NOT_ESTABLISHED"
        generated.append(omission_event(current_loss))
    document["events"], event_loss = _publication_events(events, generated)
    evidence.update(generated_event_count=len(generated), published_event_count=len(document["events"]),
                    omitted_events=event_loss, event_prefix_only=event_loss > 0)
    if event_loss:
        evidence.update(completeness="EVIDENCE_INCOMPLETE", omitted=True, truncated=True)
        if overall != "ERROR":
            document["overall"] = "NOT_ESTABLISHED"
    document["raw"] = retained
    actual_metadata = dict(document)
    actual_metadata["raw"] = ""
    reserved_evidence = dict(evidence)
    reserved_evidence.update(evidence_bytes=MAX_EVIDENCE_BYTES,
                             aggregate_bytes=MAX_EVIDENCE_BYTES + summary_bytes)
    actual_metadata["evidence"] = reserved_evidence
    if len(_json_bytes(actual_metadata)) > METADATA_RESERVE_BYTES:
        raise PolicyError("METADATA_BUDGET_OVERFLOW")
    # The measured decimal totals are part of the serialized bytes themselves.
    for _ in range(8):
        encoded = _json_bytes(document)
        size = len(encoded)
        if evidence["evidence_bytes"] == size and evidence["aggregate_bytes"] == size + summary_bytes:
            break
        evidence["evidence_bytes"] = size
        evidence["aggregate_bytes"] = size + summary_bytes
    else:
        raise PolicyError("BYTE_ACCOUNTING_ERROR")
    if not fit_publication(len(encoded), summary_bytes):
        raise PolicyError("PUBLICATION_BUDGET_OVERFLOW")
    return encoded
