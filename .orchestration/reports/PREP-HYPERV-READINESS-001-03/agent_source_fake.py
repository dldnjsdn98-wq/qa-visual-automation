"""NOT_RUN: pure, finite-production adapter for the reviewed r3 JS data.

No JS evaluator, Node, tool dispatch, clock, sleep, subprocess or source import.
The grammar is FOUR complete programs: the SHA256-checked reviewed text with
the operative timer statement guarded by timerReady, guarded by !timerReady,
deleted, or unconditional. Only PAYLOAD_SHA256 may otherwise vary (64hex,
either case, compared exactly by the actual payload guard). Full-program equality,
including operative statement order, is checked
before lowering; a retained comment/anchor cannot authorize changed semantics.
Unknown syntax, reordered statements, added exits/calls and other mutations
raise UnsupportedSource. The reference is explicit immutable input, not trust
in whatever happens to be the current JS file.

The lowering below is handwritten for that finite grammar, NOT a general JS
parser. It preserves the exact source's guards, reservation order, catch/finally
order, await barriers and returned-row projection. It needs independent review
and separately authorized execution; authoring it proves no runtime fidelity.

Restricted fake values: plain dict/list/scalar tool responses, ASCII strings,
null/bool and finite integer-valued JS Numbers in the safe edge+1 range; two
ASCII output samples <=1MiB each, <=4096 lines, LF/CRLF, no ANSI/OSC, no lone CR.
Decoded JSON strings must also be ASCII. Noninteger metadata, Unicode, exotic
objects/getters/proxies, custom thenables, arbitrary microtask scheduling and
publication-boundary rounding outside this domain are rejected, not guessed.
Timer arm at logical zero and initial response at an injected integer offset
are scheduler substitutions, never measured clocks or latency certificates.
This schedule chooses timer callback before initial resolution at offsets
>=30000; it does not claim a real event-loop ordering at equality.
Reentry is injected only at input dispatch. There is no payload execution model:
only returned evidence can establish START_OBSERVED or NOT_RUN.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import re


REFERENCE_SHA256 = "4be8eb83f481f127538d429cd9c5873c775b5314719f1258c6067f62207c08de"
REFERENCE_BYTES = 20347
ID = "HYPERV-READINESS-001/r3/one"
POLICY_SHA256 = "f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4"
SAFE = 2**53 - 1
EVIDENCE_CAP, RESERVE, SUMMARY_CAP = 983040, 32768, 65536
STEPS = ("R1", "R2", "R3")
TIMER_STATEMENT = 'if (timerReady) await requestInput("RELATIVE_TARGET_REACHED");'
PIN = re.compile(r'const PAYLOAD_SHA256 = "([0-9a-fA-F]{64})";')
HEX = re.compile(r"[0-9a-f]{64}")
INVOCATION = {
    "cmd": "& 'C:\\Dev\\qa-visual-automation\\.orchestration\\reports\\PREP-HYPERV-READINESS-001-03\\readiness.ps1'",
    "workdir": "C:\\Dev\\qa-visual-automation", "login": False, "tty": True,
    "yield_time_ms": 10000, "max_output_tokens": 2000,
}


class UnsupportedSource(ValueError):
    """No supported full-program production; never a successful fake run."""


class UnsupportedScenario(ValueError):
    """Outside the explicitly bounded substitute-value/scheduler domain."""


class _Thrown(Exception):
    """Injected JS thrown string or source's new Error string, not a tool call."""


@dataclass(frozen=True)
class Program:
    payload_sha256: str
    timer_predicate: str  # timerReady, !timerReady, absent, true

    def requests_after_gate(self, timer_ready):
        if type(timer_ready) is not bool:
            raise UnsupportedScenario("timerReady must be a substituted boolean")
        return {"timerReady": timer_ready, "!timerReady": not timer_ready,
                "absent": False, "true": True}[self.timer_predicate]


def decode_program(source, reviewed_bytes):
    """Recognize the entire supported production, then lower its predicate.

    Fixed productions carry ALL other branch predicates and operative order;
    no unparsed body is ignored. LF/CRLF is the only layout normalization.
    Reference digest is checked over original bytes before normalization.
    """
    if (type(reviewed_bytes) is not bytes or len(reviewed_bytes) != REFERENCE_BYTES
            or hashlib.sha256(reviewed_bytes).hexdigest() != REFERENCE_SHA256):
        raise UnsupportedSource("reviewed reference digest/size mismatch")
    if type(source) is not str:
        raise UnsupportedSource("source must be text data")
    reference = reviewed_bytes.decode("utf-8").replace("\r\n", "\n")
    candidate = source.replace("\r\n", "\n")
    matches = list(PIN.finditer(candidate))
    if len(matches) != 1:
        raise UnsupportedSource("exact one valid payload pin declaration required")
    payload_pin = matches[0].group(1)
    canonical = PIN.sub('const PAYLOAD_SHA256 = "' + payload_pin + '";', reference)
    # The whole production is literal, not a bag of tokens or anchor checks.
    if canonical.count(TIMER_STATEMENT) != 1:
        raise UnsupportedSource("reviewed production has ambiguous timer statement")
    productions = {
        "timerReady": TIMER_STATEMENT,
        "!timerReady": TIMER_STATEMENT.replace("(timerReady)", "(!timerReady)"),
        "absent": "",
        "true": 'await requestInput("RELATIVE_TARGET_REACHED");',
    }
    for predicate, statement in productions.items():
        if candidate == canonical.replace(TIMER_STATEMENT, statement):
            return Program(payload_pin, predicate)
    raise UnsupportedSource("unknown full-program syntax/semantics/order")


def _ascii(value):
    return isinstance(value, str) and value.isascii()


def _safe(value):
    return (type(value) in (int, float) and math.isfinite(value)
            and int(value) == value and abs(value) <= SAFE)


def _integer(value):
    return type(value) in (int, float) and math.isfinite(value) and int(value) == value


def _hex(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _js_string(value):
    if value is None:
        return "null"
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) in (int, float):
        return str(int(value))
    if _ascii(value):
        return value
    # Objects/errors with unknown JS String coercion cannot be imitated.
    raise UnsupportedScenario("unsupported JS String coercion")


def _json(value):
    # In the bounded ASCII/integer domain this has JS JSON.stringify bytes.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _check_value(value, depth=0):
    if depth > 4:
        raise UnsupportedScenario("nested fake value outside bound")
    if value is None or type(value) is bool:
        return
    if type(value) in (int, float):
        if abs(value) > SAFE + 1 or not _integer(value):
            raise UnsupportedScenario("only finite integer-valued edge+1 numbers supported")
        return
    if type(value) is str:
        if not value.isascii() or len(value) > 1048576:
            raise UnsupportedScenario("fake string outside ASCII/1MiB bound")
        return
    if type(value) is dict and len(value) <= 32:
        for key, child in value.items():
            if not _ascii(key) or len(key) > 64:
                raise UnsupportedScenario("unsupported fake key")
            _check_value(child, depth + 1)
        return
    if type(value) is list and len(value) <= 32:
        for child in value:
            _check_value(child, depth + 1)
        return
    raise UnsupportedScenario("not a bounded plain fake value")


def _new_read():
    return dict(execution="UNKNOWN", outcome="UNKNOWN", value=None,
                reason="NO_USABLE_RECORD", error_id=None, error_category=None,
                error_code=None, provenance="E")


def _new_record(program):
    return {
        "schema_version": 3, "task_id": "HYPERV-READINESS-001", "purpose": "INFORMATION_ONLY",
        "attempt_id": ID, "overall": "NOT_ESTABLISHED", "transport_status": "NOT_EXECUTABLE",
        "cancel_status": "NOT_REQUESTED", "exit_code": None, "session_id": None,
        "no_session": False, "input_attempted": False, "input_response_ok": False,
        "pins": {"payload_sha256": program.payload_sha256, "policy_sha256": POLICY_SHA256},
        "routing": {"orchestration": "functions.exec", "launch": "tools.exec_command",
                    "input": "tools.write_stdin", "invocation": dict(INVOCATION)},
        "admission": {"policy_eligible": True, "implementation_reviewed": False,
                      "pm_one_attempt_activated": False, "runtime_support": "UNVERIFIED"},
        "counts": {"controller": {"launch": 0, "input": 0, "poll": 0},
                   "payload": dict.fromkeys(STEPS)},
        "reads": {step: _new_read() for step in STEPS},
        "timing": {"controller_relative_target_ms": 30000, "controller_elapsed_ms": None,
                   "overshoot_ms": None, "payload_p0_ticks": None, "payload_last_ticks": None,
                   "payload_deadline_ticks": None, "payload_local_elapsed_ticks": None,
                   "payload_tick_encoding": "DECIMAL_INT64_STRING_OR_NULL",
                   "origin_mapping": "UNKNOWN", "payload_clock": "UTC_WALL_TICKS_NOT_MONOTONIC"},
        "domains": {name: dict(handles=None, memory=None, peak=None, status="UNKNOWN") for name in
                    ("launcher", "controller", "runtime", "loader", "local_providers", "kernel_com_rpc")},
        "provider_stop": "UNKNOWN", "full_domain_stop": "UNKNOWN", "input_caused_exit": "UNKNOWN",
        "events": [], "transport_samples": [], "primary_error": None,
        "evidence": {"completeness": "EVIDENCE_INCOMPLETE", "truncated": False, "omitted": False,
                     "omitted_bytes": None, "upstream_total_bytes": None, "upstream_capture": "UNKNOWN",
                     "metadata_reserve_bytes": RESERVE, "report_handoff_summary_cap_bytes": SUMMARY_CAP},
    }


LABELS = set("schema_version attempt_id purpose local_origin_ticks local_last_ticks local_elapsed_ticks "
             "local_deadline_ticks overall result local_stop_reason primary_error_id primary_error_category "
             "primary_error_code primary_error_id_clipped primary_error_category_clipped primary_error_code_clipped "
             "primary_error_id_omitted primary_error_category_omitted primary_error_code_omitted".split())
for _step in STEPS:
    LABELS.update(_step + "_" + suffix for suffix in
                  "admission intent_count entry execution count outcome reason dispatch_failure Name Status "
                  "class_name namespace cardinality error_id error_category error_code error_id_clipped "
                  "error_category_clipped error_code_clipped error_id_omitted error_category_omitted error_code_omitted".split())


@dataclass(frozen=True)
class Scenario:
    admission: object
    initial: object
    input_response: object = None
    initial_at_ms: int = 10000
    attempt_reserved: bool = False
    tools_available: bool = True
    timers_available: bool = True
    arm_failure: str | None = None
    launch_failure: str | None = None
    input_failure: str | None = None
    clear_failure: str | None = None
    reenter_at_input_dispatch: bool = False


@dataclass
class Result:
    record: dict
    trace: list
    attempt_reserved: bool
    timer_settled: bool
    pending_promises: tuple
    timer_callback_pending: bool


class AgentSourceAdapter:
    def __init__(self, source, reviewed_bytes):
        self.program = decode_program(source, reviewed_bytes)

    def run(self, scenario):
        return _Run(self.program, scenario).execute()


class _Run:
    def __init__(self, program, scenario):
        self.program, self.s = program, scenario
        for value in (scenario.admission, scenario.initial, scenario.input_response):
            _check_value(value)
        for value in (scenario.arm_failure, scenario.launch_failure, scenario.input_failure, scenario.clear_failure):
            if value is not None and (not _ascii(value) or len(value) > 256):
                raise UnsupportedScenario("only bounded ASCII thrown-string failures supported")
        if type(scenario.initial_at_ms) is not int or not 0 <= scenario.initial_at_ms <= SAFE:
            raise UnsupportedScenario("unsupported logical response offset")
        for value in (scenario.attempt_reserved, scenario.tools_available, scenario.timers_available,
                      scenario.reenter_at_input_dispatch):
            if type(value) is not bool:
                raise UnsupportedScenario("fake availability/reservation flags must be bool")
        self.r = _new_record(program)
        self.rows, self.row_count, self.loss = {}, 0, False
        self.trace, self.pending = [], set()
        self.reserved = scenario.attempt_reserved
        self.armed = self.settled = self.ready = self.input_reserved = False
        self.owned = None

    def event(self, actor, name, detail=None):
        if len(self.r["events"]) >= 64:
            self.loss = True
            self.r["evidence"]["omitted"] = True
            self.r["evidence"]["completeness"] = "EVIDENCE_INCOMPLETE"
            if self.r["overall"] != "ERROR":
                self.r["overall"] = "NOT_ESTABLISHED"
            return
        self.r["events"].append(dict(actor=actor, name=name, detail=detail))

    def incomplete(self, reason):
        self.r["evidence"]["completeness"] = "EVIDENCE_INCOMPLETE"
        if self.r["overall"] != "ERROR":
            self.r["overall"] = "NOT_ESTABLISHED"
        self.event("E", reason)

    def error(self, reason, value):
        message = _js_string(value)
        if self.r["primary_error"] is None:
            self.r["primary_error"] = dict(source="C", reason=reason,
                                           selected_message=message[:256], message_complete=len(message) <= 256)
        self.r["overall"] = "ERROR"
        self.incomplete(reason)

    def settle(self, reason):
        if not self.settled:
            self.settled = True
            self.pending.discard("timerGate")
            self.event("C", "TIMER_GATE_SETTLED", reason)
            self.trace.append(("settle_timer", reason))

    def fire(self):
        if self.armed and not self.ready:
            self.ready = True
            self.trace.append(("timer_callback", 30000))
            self.settle("FIRED")

    def disarm(self):
        self.trace.append(("disarm",))
        if self.armed:
            if self.s.clear_failure is not None:
                self.error("TIMER_DISARM_ERROR", self.s.clear_failure)
            else:
                self.armed = False
        # Source finally settles even after clearTimeout throws.
        self.settle("DISARMED")

    def await_gate(self):
        if not self.settled:
            self.fire()
        if not self.settled:
            raise UnsupportedScenario("no supported timer settlement")
        self.trace.append(("await", "timerGate"))

    def parse(self, output, tokens):
        if type(output) is not str:
            self.loss = True
            self.incomplete("MISSING_RETURNED_TEXT")
            return
        if "\x1b" in output or "\r" in output.replace("\r\n", "") or output.count("\n") > 4096:
            raise UnsupportedScenario("ANSI/OSC/lone CR/excess lines outside row subset")
        if (type(tokens) in (int, float) and tokens > 2000) or "Warning: truncated output" in output:
            self.loss = True
            self.incomplete("TOOL_TRUNCATION")
        for line in output.replace("\r\n", "\n").split("\n"):
            if not line:
                continue
            match = re.fullmatch(r"([A-Za-z0-9_]{1,64})=(.*)", line)
            if not match or match[1] not in LABELS:
                self.loss = True
                self.incomplete("UNEXPECTED_RETURNED_ROW")
                continue
            label, encoded = match.groups()
            self.row_count += 1
            if self.row_count > 64 or label in self.rows:
                self.loss = True
                self.incomplete("ROW_BUDGET_OR_DUPLICATE")
                continue
            try:
                value = json.loads(encoded, parse_constant=lambda _: None)
            except (ValueError, TypeError):
                value = None
            if isinstance(value, str) and not value.isascii():
                raise UnsupportedScenario("decoded non-ASCII scalar outside adapter subset")
            if type(value) is not str or len(value) > 256:
                self.loss = True
                self.incomplete("INVALID_SCALAR_ROW")
                continue
            self.rows[label] = value
            if (label == "overall" or label.endswith("_outcome")) and value == "ERROR":
                self.r["overall"] = "ERROR"
                if self.r["primary_error"] is None:
                    self.r["primary_error"] = dict(source="E", reason="OBSERVED_PAYLOAD_ERROR",
                                                   step=label.split("_")[0], selected_id=None, category=None, code=None)
            primary = self.r["primary_error"]
            if primary is not None and primary["source"] == "E":
                first = primary.get("step")
                for suffix, field in (("error_id", "selected_id"), ("error_category", "category"), ("error_code", "code")):
                    if label in (str(first) + "_" + suffix, "primary_" + suffix):
                        primary[field] = value
            if label.endswith("_clipped") or label.endswith("_omitted"):
                self.loss = True
                self.incomplete("SELECTED_ERROR_PREFIX_OR_OMISSION")

    def capture(self, response, source):
        def numeric(key, integer, positive):
            value = response.get(key)
            if value is None:
                return None
            if type(value) in (int, float) and math.isfinite(value) and (not integer or _safe(value)) and (not positive or value > 0):
                return int(value)
            self.loss = True
            self.incomplete("INVALID_TOOL_METADATA")
            return None
        chunk = response.get("chunk_id")
        if chunk is not None and (type(chunk) is not str or len(chunk) > 256):
            chunk = chunk[:256] if type(chunk) is str else None
            self.loss = True
            self.incomplete("CLIPPED_OR_INVALID_CHUNK_ID")
        sample = {"source": source, "chunk_id": chunk,
                  "exit_code": numeric("exit_code", True, False), "session_id": numeric("session_id", True, True),
                  "wall_time_seconds": numeric("wall_time_seconds", False, False),
                  "original_token_count": numeric("original_token_count", True, False),
                  "output": response.get("output") if type(response.get("output")) is str else None}
        self.r["transport_samples"].append(sample)
        self.parse(sample["output"], sample["original_token_count"])
        overflow = len(_json(self.r)) > EVIDENCE_CAP - RESERVE
        if overflow:
            self.loss = True
            self.incomplete("RECEIVER_OVERFLOW")
        return overflow

    @staticmethod
    def reject_tool_error(response):
        if (type(response) is not dict or response.get("isError") is True
                or response.get("error") is not None):
            detail = response.get("error") if type(response) is dict else None
            message = _js_string(detail) if type(detail) in (str, int, float) else "INVALID_OR_EXPLICIT_ERROR_TOOL_RESPONSE"
            raise _Thrown("Error: " + message)

    def request_input(self, reason):
        if self.input_reserved or self.owned is None or self.r["overall"] == "ERROR":
            self.trace.append(("input_denied", reason))
            return
        self.input_reserved = True
        self.r["input_attempted"] = True
        self.r["counts"]["controller"]["input"] = 1
        self.event("C", "INPUT_RESERVED", reason)
        self.trace.append(("reserve_input", reason))
        try:
            self.trace.append(("dispatch_input", {"session_id": self.owned, "chars": "\u0003", "yield_time_ms": 250, "max_output_tokens": 2000}))
            # Synchronous throw means assignment to inputPromise never completes.
            # Injected failure below is promise rejection, with an awaited lifetime.
            self.pending.add("inputPromise")
            if self.s.reenter_at_input_dispatch:
                self.request_input("REENTRANT_FAKE_REQUEST")
            self.trace.append(("await", "inputPromise"))
            self.pending.discard("inputPromise")
            if self.s.input_failure is not None:
                raise _Thrown(self.s.input_failure)
            response = self.s.input_response
            self.reject_tool_error(response)
            self.r["input_response_ok"] = True
            self.r["cancel_status"] = "CANCEL_INPUT_SENT"
            self.capture(response, "INPUT_RESPONSE")
            exit_code = response.get("exit_code")
            if exit_code is not None and not _safe(exit_code):
                self.r["transport_status"] = "STOP_UNCONFIRMED"
                self.error("INVALID_EXIT_CODE", exit_code)
                return
            if _integer(exit_code):
                self.r["exit_code"] = int(exit_code)
                self.r["transport_status"] = "COMMAND_EXIT_OBSERVED"
                if exit_code != 0:
                    self.error("NONZERO_COMMAND_EXIT", exit_code)
            else:
                self.r["transport_status"] = "STOP_UNCONFIRMED"
        except _Thrown as failure:
            self.r["cancel_status"] = "CANCEL_INPUT_FAILED"
            self.r["input_response_ok"] = False
            self.r["transport_status"] = "STOP_UNCONFIRMED"
            self.error("INPUT_TOOL_ERROR", str(failure))

    def project(self):
        rows, r = self.rows, self.r
        bound = rows.get("schema_version") == "3" and rows.get("attempt_id") == ID and rows.get("purpose") == "INFORMATION_ONLY"
        if not bound:
            self.loss = True
            self.incomplete("MISSING_BOUND_HEADER")
        for label, field, zero in (("local_origin_ticks", "payload_p0_ticks", False),
                                   ("local_last_ticks", "payload_last_ticks", False),
                                   ("local_elapsed_ticks", "payload_local_elapsed_ticks", True),
                                   ("local_deadline_ticks", "payload_deadline_ticks", False)):
            value = rows.get(label)
            if not bound or value is None:
                continue
            if re.fullmatch(r"(0|[1-9][0-9]{0,18})", value) and (zero or value != "0") and (len(value) < 19 or value <= "9223372036854775807"):
                r["timing"][field] = value
            else:
                self.loss = True
                self.incomplete("INVALID_TICK_RECORD")
        for step in STEPS:
            if not bound:
                continue
            read = r["reads"][step]
            def get(suffix):
                return rows.get(step + "_" + suffix)
            if get("entry") == "RETURNED_QUERY" and get("execution") == "START_OBSERVED" and get("count") == "1":
                read["execution"] = "START_OBSERVED"
                r["counts"]["payload"][step] = 1
            elif get("execution") == "NOT_RUN" and get("count") == "0" and get("outcome") == "NOT_RUN" and step + "_reason" in rows:
                read["execution"] = "NOT_RUN"
                r["counts"]["payload"][step] = 0
            read["outcome"] = get("outcome") if get("outcome") in ("OBSERVED", "ERROR", "NOT_RUN") else "UNKNOWN"
            read["reason"] = get("reason") if get("reason") is not None else get("dispatch_failure") if get("dispatch_failure") is not None else "NO_USABLE_OUTCOME"
            for suffix in ("error_id", "error_category", "error_code"):
                read[suffix] = get(suffix)
            if read["execution"] == "START_OBSERVED" and read["outcome"] == "OBSERVED":
                keys = {"R1": ("Name", "Status"), "R2": ("class_name", "namespace"), "R3": ("Name", "cardinality")}[step]
                if all(step + "_" + key in rows for key in keys):
                    read["value"] = {key: get(key) for key in keys}
                else:
                    read["outcome"] = "UNKNOWN"
                    self.loss = True
                    self.incomplete("MISSING_SELECTED_VALUE")
        if "primary_error_id" in rows:
            if r["primary_error"] is None:
                r["primary_error"] = dict(source="E", selected_id=rows["primary_error_id"],
                                           category=rows.get("primary_error_category"), code=rows.get("primary_error_code"))
            r["overall"] = "ERROR"
        if rows.get("result") != "INFORMATION_ONLY_NOT_READINESS_PASS":
            self.loss = True
            self.incomplete("MISSING_TERMINAL")
        if rows.get("overall") not in ("OBSERVED", "NOT_ESTABLISHED", "ERROR"):
            self.loss = True
            self.incomplete("MISSING_OVERALL_TERMINAL")
        observed = all(read["execution"] == "START_OBSERVED" and read["outcome"] == "OBSERVED" and read["value"] is not None for read in r["reads"].values())
        exact = all(rows.get(key) == value for key, value in
                    (("R1_Name", "vmms"), ("R1_Status", "Running"), ("R2_class_name", "Msvm_VirtualSystemManagementService"),
                     ("R2_namespace", "root/virtualization/v2"), ("R3_Name", "vmms"), ("R3_cardinality", "1")))
        if rows.get("overall") == "OBSERVED" and (not observed or not exact):
            self.loss = True
            self.incomplete("INCONSISTENT_OBSERVED_TERMINAL")
        if not self.loss and r["overall"] != "ERROR" and rows.get("overall") == "OBSERVED" and observed and exact:
            r["overall"] = "OBSERVED"
        if not self.loss and r["transport_status"] == "COMMAND_EXIT_OBSERVED":
            r["evidence"]["completeness"] = "RETURNED_RECORDS_COMPLETE"

    def finalize(self):
        if self.r["counts"]["controller"]["launch"] > 0:
            self.project()
        if len(_json(self.r)) > EVIDENCE_CAP:
            self.loss = True
            self.r["evidence"]["truncated"] = self.r["evidence"]["omitted"] = True
            self.incomplete("SERIALIZED_PUBLICATION_OVERFLOW")
            for sample in self.r["transport_samples"]:
                original = sample["output"]
                if type(original) is not str:
                    continue
                low, high = 0, len(original)
                while low < high:
                    mid = (low + high + 1) // 2
                    sample["output"] = original[:mid]
                    if len(_json(self.r)) <= EVIDENCE_CAP - RESERVE:
                        low = mid
                    else:
                        high = mid - 1
                sample["output"] = original[:low]
                sample["returned_text_total_utf8_bytes"] = len(original)
                sample["returned_text_omitted_utf8_bytes"] = len(original) - low
        evidence = self.r["evidence"]
        evidence["serialized_bytes"] = evidence["aggregate_reserved_bytes"] = 0
        for _ in range(8):
            size = len(_json(self.r))
            if evidence["serialized_bytes"] == size:
                break
            evidence["serialized_bytes"] = size
            evidence["aggregate_reserved_bytes"] = size + SUMMARY_CAP
        if len(_json(self.r)) > EVIDENCE_CAP or len(_json(self.r)) + SUMMARY_CAP > 1048576:
            raise _Thrown("Error: PUBLICATION_METADATA_OVERFLOW_NO_SIDEFILE")
        self.trace.extend((("store_evidence",), ("publish_text",)))
        return Result(self.r, self.trace, self.reserved, self.settled,
                      tuple(sorted(self.pending)), self.armed and not self.ready)

    def execute(self):
        a, r = self.s.admission, self.r
        admitted = (type(a) is dict and a.get("identity") == ID and a.get("policy_sha256") == POLICY_SHA256
                    and a.get("payload_sha256") == self.program.payload_sha256 and _hex(a.get("agent_sha256"))
                    and a.get("agent_sha256") == a.get("reviewed_agent_sha256") and _hex(a.get("invocation_sha256"))
                    and _hex(a.get("activation_sha256")) and a.get("implementation_reviewed") is True
                    and a.get("pm_one_attempt_activated") is True and self.s.tools_available
                    and self.s.timers_available and not self.reserved)
        if not admitted:
            self.event("C", "PRELAUNCH_REJECTED")
            for step in STEPS:
                r["counts"]["payload"][step] = 0
                r["reads"][step].update(execution="NOT_RUN", outcome="NOT_RUN", reason="PRELAUNCH_REJECTED")
            return self.finalize()
        r["admission"].update(implementation_reviewed=True, pm_one_attempt_activated=True)
        for key in ("agent_sha256", "invocation_sha256", "activation_sha256"):
            r["pins"][key] = a[key]
        if len(_json(r)) > RESERVE:
            raise _Thrown("Error: PRELAUNCH_METADATA_OVERFLOW")
        self.reserved = True
        self.trace.append(("reserve_attempt",))
        self.pending.add("timerGate")
        try:
            if self.s.arm_failure is not None:
                raise _Thrown(self.s.arm_failure)
            self.armed = True
            self.trace.append(("arm_timer", 30000))
            r["counts"]["controller"]["launch"] = 1
            self.event("C", "LAUNCH_ATTEMPTED")
            self.trace.append(("dispatch_launch", dict(INVOCATION)))
            self.pending.add("launchPromise")
            if self.s.initial_at_ms >= 30000:
                self.fire()
            self.trace.append(("await", "launchPromise"))
            self.pending.discard("launchPromise")
            if self.s.launch_failure is not None:
                raise _Thrown(self.s.launch_failure)
            initial = self.s.initial
            self.reject_tool_error(initial)
            overflow = self.capture(initial, "INITIAL_RESPONSE")
            exit_code = initial.get("exit_code")
            if exit_code is not None and not _safe(exit_code):
                raise _Thrown("Error: INVALID_EXIT_CODE")
            if _integer(exit_code):
                r["exit_code"] = int(exit_code)
                r["transport_status"] = "COMMAND_EXIT_OBSERVED"
                self.disarm()
                if exit_code != 0:
                    self.error("NONZERO_COMMAND_EXIT", exit_code)
            elif not _safe(initial.get("session_id")) or initial["session_id"] <= 0:
                r["no_session"] = True
                r["transport_status"] = "STOP_UNCONFIRMED"
                self.event("C", "NO_SESSION")
                self.disarm()
            else:
                self.owned = int(initial["session_id"])
                r["session_id"] = self.owned
                r["transport_status"] = "STOP_UNCONFIRMED"
                if r["overall"] == "ERROR":
                    self.disarm()
                elif overflow:
                    self.disarm()
                    self.request_input("EARLY_RECEIVER_OVERFLOW")
                else:
                    self.await_gate()
                    if self.program.requests_after_gate(self.ready):
                        self.request_input("RELATIVE_TARGET_REACHED")
        except _Thrown as failure:
            self.disarm()
            r["transport_status"] = "NOT_EXECUTABLE" if r["counts"]["controller"]["launch"] == 0 else "STOP_UNCONFIRMED"
            self.error("LAUNCH_TOOL_ERROR", str(failure))
            if r["counts"]["controller"]["launch"] == 0:
                for step in STEPS:
                    r["counts"]["payload"][step] = 0
                    r["reads"][step].update(execution="NOT_RUN", outcome="NOT_RUN", reason="PRELAUNCH_TIMER_ERROR", provenance="C")
        finally:
            self.disarm()
            self.await_gate()
            if any(item[0] == "dispatch_input" for item in self.trace):
                self.trace.append(("await_finally", "inputPromise"))
                self.pending.discard("inputPromise")
        return self.finalize()
