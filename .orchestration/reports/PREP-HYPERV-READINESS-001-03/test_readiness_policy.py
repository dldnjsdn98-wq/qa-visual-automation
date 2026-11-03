"""PREP r4 corrective pure fakes; current authorization is static only.

Integration requested gpt-6.1-sol/xhigh; actual unverified. These tests read saved
PS/JS as data only. Management/native/input/runtime/parser execution NOT_RUN.
Fxx/Tn names refer to the exact accepted amendment, not acceptance verdicts.
"""

import json
import re
from pathlib import Path

import pytest

# Register every bounded r4 regression in the unchanged explicit-file target.
# Module fixtures are plugins; test aliases remain in this collection only.
# Merely authoring this loader does not execute/collect tests in this delivery.
from importlib import import_module as _import_regression_module

pytest_plugins = (
    "test_payload_stream_regression",
    "test_evidence_regression",
    "test_agent_source_regression",
)
pytest.register_assert_rewrite(*pytest_plugins)
for _regression_module_name in pytest_plugins:
    _regression_module = _import_regression_module(_regression_module_name)
    for _regression_name, _regression_value in vars(_regression_module).items():
        if _regression_name.startswith("test_") and callable(_regression_value):
            globals()["test_r4_" + _regression_module_name[5:] + "_" + _regression_name[5:]] = _regression_value

import readiness_policy as policy
from payload_source_fake import (
    CapturingWriter, MutableClock, SavedAdmission, SavedPredicates, ScriptedClock,
    SourceContractError, function_body, utf16_length,
)


ROOT = Path(__file__).resolve().parent
ID = "HYPERV-READINESS-001/r3/one"
WINDOW = 300_000_000
MAX_LONG = 2**63 - 1
READS = ("R1", "R2", "R3")


@pytest.fixture(scope="module")
def ps_source():
    # Missing source is an integration failure, never a silently skipped test.
    return (ROOT / "readiness.ps1").read_text(encoding="utf-8-sig")


@pytest.fixture(scope="module")
def actual(ps_source):
    return SavedPredicates(ps_source)


@pytest.mark.parametrize("now,p0,previous,expected", [
    (100, 100, 100, "ALLOW"),
    (100 + WINDOW - 1, 100, 101, "ALLOW"),
    (100 + WINDOW, 100, 101, "LOCAL_TARGET_REACHED"),
    (100 + WINDOW + 1, 100, 101, "LOCAL_TARGET_REACHED"),
    (99, 100, 100, "LOCAL_CLOCK_ERROR"),
    (101, 100, 102, "LOCAL_CLOCK_ERROR"),
    (None, 100, 100, "LOCAL_CLOCK_ERROR"),
    (0, 100, 100, "LOCAL_CLOCK_ERROR"),
    (-1, 100, 100, "LOCAL_CLOCK_ERROR"),
    (True, 100, 100, "LOCAL_CLOCK_ERROR"),
    (100.0, 100, 100, "LOCAL_CLOCK_ERROR"),
    ("100", 100, 100, "LOCAL_CLOCK_ERROR"),
    (MAX_LONG + 1, 100, 100, "LOCAL_CLOCK_ERROR"),
])
def test_F12_saved_clock_conditions_independently_match_model(actual, now, p0, previous, expected):
    deadline = p0 + WINDOW
    assert actual.decision("Test-ClockValue", now=now, p0=p0, previous=previous, deadline=deadline) == expected
    assert policy.clock_decision(now, p0, previous, deadline) == expected


def test_F12_source_boundary_mutation_is_detected(ps_source):
    body = function_body(ps_source, "Test-ClockValue")
    assert "$now -ge $deadline" in body
    mutated = ps_source.replace("$now -ge $deadline", "$now -gt $deadline", 1)
    original = SavedPredicates(ps_source).decision("Test-ClockValue", now=WINDOW+1, p0=1, previous=1, deadline=WINDOW+1)
    changed = SavedPredicates(mutated).decision("Test-ClockValue", now=WINDOW+1, p0=1, previous=1, deadline=WINDOW+1)
    assert original == "LOCAL_TARGET_REACHED" and changed == "ALLOW"


@pytest.mark.parametrize("p0", [None, False, 0, -1, 1.5, "1", MAX_LONG-WINDOW+1, MAX_LONG+1])
def test_F12_invalid_initial_clock_never_substitutes(p0):
    with pytest.raises(policy.PolicyError):
        policy.init_deadline(p0)


def test_F12_deadline_last_safe_long_boundary():
    assert policy.init_deadline(1) == 1 + WINDOW
    assert policy.init_deadline(MAX_LONG - WINDOW) == MAX_LONG


@pytest.mark.parametrize("value,units", [
    ("", 0), ("x"*256, 256), ("한"*256, 256),
    ("\U0001f600"*128, 256), ("\ud800"*256, 256),
    ("\ud83d\ude00"*128, 256), ("\"\\\b\f\n\r\t\x00한\U0001f600\ud800", 12),
])
def test_F10_scalar_utf16_json_semantics_and_ASCII_normalization(actual, value, units):
    assert utf16_length(value) == units
    assert actual.decision("Test-ScalarAdmission", label="VALUE", value=value, rowCount=63) == "ALLOW"
    row = policy.scalar_row("VALUE", value, 63)
    assert type(row) is str and row.endswith("\n")
    label, serialized = row.rstrip("\r\n").split("=", 1)
    assert label == "VALUE"
    assert row.isascii()
    assert json.loads(serialized).encode("utf-16-le", "surrogatepass") == value.encode("utf-16-le", "surrogatepass")
    assert len(serialized) <= 6*256 + 2


@pytest.mark.parametrize("value", ["x"*257, "한"*257, "\U0001f600"*128+"x", "\ud800"*257, None, 17, True])
def test_F10_required_scalar_257_or_nonstring_is_rejected_never_clipped(actual, value):
    assert actual.decision("Test-ScalarAdmission", label="VALUE", value=value, rowCount=0) != "ALLOW"
    with pytest.raises(policy.PolicyError):
        policy.scalar_row("VALUE", value, 0)


@pytest.mark.parametrize("label,allowed", [
    ("A"*64, True), ("A"*65, False), ("", False),
    ("_09azAZ", True), ("한", False), ("A\n", False),
    ("A-B", False), ("A B", False), (None, False), (123, False),
])
def test_F10_label_64_65_ASCII_boundaries(actual, label, allowed):
    assert (actual.decision("Test-ScalarAdmission", label=label, value="ok", rowCount=0) == "ALLOW") == allowed
    if allowed:
        assert policy.scalar_row(label, "ok", 0).startswith(label + "=")
    else:
        with pytest.raises(policy.PolicyError):
            policy.scalar_row(label, "ok", 0)


@pytest.mark.parametrize("label", ["SCHEMA_VERSION", "ATTEMPT", "P0", "R1_ADMISSION", "ERROR_ID", "OMITTED", "TERMINAL"])
def test_F10_all_application_row_classes_share_64_cap(actual, label):
    assert actual.decision("Test-ScalarAdmission", label=label, value="x", rowCount=63) == "ALLOW"
    assert actual.decision("Test-ScalarAdmission", label=label, value="x", rowCount=64) != "ALLOW"
    assert policy.scalar_row(label, "x", 63)
    with pytest.raises(policy.PolicyError):
        policy.scalar_row(label, "x", 64)


def test_F10_64_rows_size_includes_JSON_escapes_and_line_endings():
    rows = [policy.scalar_row("L"*64, "\ud800"*256, index) for index in range(64)]
    final_bytes = "".join(rows).encode("ascii")
    assert len(final_bytes) == 64 * (64 + 1 + 1538 + 1)
    assert len(final_bytes) <= 102_720  # contract's CRLF allowance
    with pytest.raises(policy.PolicyError):
        policy.scalar_row("TERMINAL", "x", len(rows))


def test_source_adapter_rejects_code_outside_narrow_predicate_language():
    source = "function Test-ClockValue { if (__import__('os')) { return 'ALLOW' }; return 'ALLOW' }"
    with pytest.raises(SourceContractError):
        SavedPredicates(source).decision("Test-ClockValue")
    with pytest.raises(SourceContractError):
        function_body(source, "Get-Service")


def selected(step):
    return {
        "R1": {"Name": "vmms", "Status": "Running"},
        "R2": {"Name": "Msvm_VirtualSystemManagementService", "Namespace": "root/virtualization/v2"},
        "R3": [{"Name": "vmms"}],
    }[step]


def run_payload(*, origin=1, completions=None, values=None, failures=None, writer=None, attempt_id=ID):
    clock = MutableClock(origin)
    output = writer or CapturingWriter()
    calls = []

    def read(step):
        calls.append(step)
        if completions and step in completions:
            clock.now = completions[step]
        if failures and step in failures:
            failure = failures[step]
            if callable(failure):
                return failure(output, clock)
            raise failure
        return values[step] if values and step in values else selected(step)

    model = policy.PayloadModel(clock, output, read, attempt_id=attempt_id)
    model.run()
    return model, calls, output, clock


def test_F02_three_actual_modeled_callbacks_once_in_order():
    model, calls, writer, _ = run_payload()
    assert calls == list(READS)
    assert model.counts == {"R1": 1, "R2": 1, "R3": 1}
    assert model.primary_error is None
    assert writer.rows
    for label, value in writer.rows:
        assert len(policy.scalar_row(label, value, 0).encode("ascii")) <= 1606


@pytest.mark.parametrize("status", ["Stopped", "StartPending", "StopPending", "Paused", "Unknown"])
def test_F08_R1_nonrunning_stops_before_R2_without_reread(status):
    model, calls, _, _ = run_payload(values={"R1": {"Name": "vmms", "Status": status}})
    assert calls == ["R1"]
    assert model.counts == {"R1": 1, "R2": 0, "R3": 0}
    assert model.stop


@pytest.mark.parametrize("step,error_id,category,code", [
    ("R1", "NoServiceFoundForGivenName,Microsoft.PowerShell.Commands.GetServiceCommand", "ObjectNotFound", "404"),
    ("R1", "PermissionDenied,Get-Service", "PermissionDenied", "5"),
    ("R2", "InvalidNamespace,Get-CimClass", "MetadataError", "0x8004100e"),
    ("R2", "CommandNotFoundException,Get-CimClass", "ObjectNotFound", "UNSUPPORTED"),
    ("R2", "PermissionDenied,Get-CimClass", "PermissionDenied", "5"),
])
def test_F08_exact_error_identity_retained_no_fallback(step, error_id, category, code):
    failure = policy.ReadFailure(error_id, category, code, entry_observed=False)
    model, calls, _, _ = run_payload(failures={step: failure})
    assert calls == list(READS[:READS.index(step)+1])
    assert model.primary_error is not None
    error = model.primary_error
    assert error["error_id"] == error_id
    assert error["category"] == category and error["code"] == code
    assert model.stop
    projected = policy.project_reads(model.trace)
    assert projected[step]["execution"] == "UNKNOWN" and projected[step]["count"] is None
    assert projected[step]["outcome"] == "ERROR"


@pytest.mark.parametrize("step,value", [
    ("R1", {}), ("R1", {"Name": "other", "Status": "Running"}),
    ("R1", [{"Name": "vmms", "Status": "Running"}]*2),
    ("R2", {}), ("R2", {"Name": "Msvm_VirtualSystemManagementService"}),
    ("R2", {"Name": "wrong", "Namespace": "root/virtualization/v2"}),
    ("R3", []), ("R3", [{"Name": "vmms"}]*2), ("R3", [{}]),
    ("R3", [{"Name": "other"}]), ("R3", {"Name": "vmms"}), ("R3", None),
])
def test_F09_cardinality_schema_selected_fields_no_followup(step, value):
    model, calls, _, _ = run_payload(values={step: value})
    assert calls == list(READS[:READS.index(step)+1])
    assert model.stop


def test_F04_T2_delayed_payload_origin_continues_after_external_target():
    model, calls, _, clock = run_payload(origin=20*10_000_000, completions={"R1": 35*10_000_000, "R2": 36*10_000_000})
    assert calls == list(READS)
    assert clock.samples[0] == 20*10_000_000
    assert model.primary_error is None
    # These known fixture coordinates do not certify real c0/p0 mapping.


def test_F04_T4_ordinary_origin_late_R1_denies_R2_at_local_clock_gate():
    model, calls, _, _ = run_payload(origin=1*10_000_000, completions={"R1": 35*10_000_000})
    assert calls == ["R1"]
    assert model.counts == {"R1": 1, "R2": 0, "R3": 0}
    assert model.stop and model.primary_error is None


@pytest.mark.parametrize("bad_clock", [None, 0, -1, 2**63, RuntimeError("unsupported clock primitive")])
def test_F12_clock_failure_before_first_query_no_probe(bad_clock):
    calls = []
    model = policy.PayloadModel(ScriptedClock([bad_clock]), CapturingWriter(), lambda step: calls.append(step))
    model.run()
    assert calls == []
    assert model.counts == dict.fromkeys(READS, 0)
    assert model.primary_error is not None and model.stop


@pytest.mark.parametrize("sample", [5, None, RuntimeError("clock inaccessible"), 300_000_010])
def test_F12_post_admission_writer_clock_recheck_denies_dispatch(sample):
    clock, writer, calls = MutableClock(10), CapturingWriter(), []

    def shift(label, value):
        if "ADMISSION" in label.upper():
            clock.now = sample

    writer.on_write = shift
    model = policy.PayloadModel(clock, writer, lambda step: calls.append(step))
    model.run()
    assert calls == []
    assert model.stop
    assert any("ADMISSION" in label.upper() for label, _ in writer.rows)


def test_F11_T5_local_writer_failure_with_time_remaining_denies_next_read():
    writer = CapturingWriter()

    def r1(output, clock):
        output.fail = True
        return selected("R1")

    model, calls, _, _ = run_payload(origin=20*10_000_000, completions={"R1": 35*10_000_000}, failures={"R1": r1}, writer=writer)
    assert calls == ["R1"]
    assert model.stop and model.primary_error is not None
    assert model.primary_error["code"] == "LOCAL_WRITER_ERROR"


def test_F10_F11_primary_read_error_survives_secondary_writer_fault():
    def fail_read_then_output(output, clock):
        output.fail = True
        raise policy.ReadFailure("AccessDenied,Get-Service", "PermissionDenied", "5", entry_observed=False)

    model, calls, _, _ = run_payload(failures={"R1": fail_read_then_output})
    assert calls == ["R1"]
    assert model.primary_error["error_id"] == "AccessDenied,Get-Service"
    assert model.primary_error["code"] == "5"
    assert model.secondary_errors
    assert any(error["code"] == "LOCAL_WRITER_ERROR" for error in model.secondary_errors)
    assert model.stop


def test_F13_intent_increment_before_dispatch_failure_is_not_native_entry():
    failure = policy.ReadFailure("CommandNotFoundException,Get-Service", "ObjectNotFound", "UNSUPPORTED", entry_observed=False)
    model, calls, _, _ = run_payload(failures={"R1": failure})
    assert calls == ["R1"] and model.counts["R1"] == 1
    assert model.primary_error["code"] == "UNSUPPORTED"
    published = policy.project_reads(model.trace)
    assert published["R1"]["execution"] == "UNKNOWN"
    assert published["R1"]["count"] is None
    assert published["R1"]["outcome"] == "ERROR"


@pytest.mark.parametrize("patch,expected", [
    ({}, "ALLOW"), ({"identity": "wrong"}, "LOCAL_STATE_ERROR"),
    ({"identity": ID.lower()}, "LOCAL_STATE_ERROR"),
    ({"step": "R2"}, "LOCAL_STATE_ERROR"), ({"count": 1}, "LOCAL_STATE_ERROR"),
    ({"stop": True}, "LOCAL_DENIED"), ({"writerOk": False}, "LOCAL_DENIED"),
    ({"priorOk": False}, "LOCAL_DENIED"),
])
def test_F01_F08_F13_saved_read_admission_state_predicates(actual, patch, expected):
    state = dict(step="R1", next="R1", count=0, identity=ID, stop=False, writerOk=True, priorOk=True)
    state.update(patch)
    assert actual.decision("Test-ReadAdmission", **state) == expected


@pytest.mark.parametrize("row_count", [-1, None, True, 0.0, 2**31, 64, 65])
def test_F10_row_count_type_and_range_match_saved_source(actual, row_count):
    assert actual.decision("Test-ScalarAdmission", label="VERSION", value="3", rowCount=row_count) != "ALLOW"
    with pytest.raises(policy.PolicyError):
        policy.scalar_row("VERSION", "3", row_count)


def test_F01_T1_wrong_payload_identity_never_dispatches(actual):
    assert actual.decision("Test-ReadAdmission", step="R1", next="R1", count=0,
                           identity="wrong", stop=False, writerOk=True, priorOk=True) == "LOCAL_STATE_ERROR"
    model, calls, _, _ = run_payload(attempt_id="wrong")
    assert not calls and model.counts == dict.fromkeys(READS, 0)
    assert model.primary_error["code"] == "LOCAL_STATE_ERROR"


@pytest.mark.parametrize("post_write_now,expected", [(20, "ALLOW"), (10+WINDOW, "LOCAL_TARGET_REACHED"), (9, "LOCAL_CLOCK_ERROR")])
def test_F12_source_admission_callbacks_compare_model_gate(ps_source, post_write_now, expected):
    # Operative saved admission + caller, not a manually reconstructed gate.
    # Dispatch_allowed is modeled intent, never evidence of native entry.
    clock, writer = MutableClock(10), CapturingWriter()
    writer.on_write = lambda label, value: setattr(clock, "now", post_write_now)
    result = SavedAdmission(ps_source).attempt(
        state=SavedAdmission.state(p0=10), clock=clock, writer=writer)
    assert result["admitted"] is (expected == "ALLOW")
    assert result["dispatch_allowed"] is (expected == "ALLOW")
    model_clock, model_writer = MutableClock(10), CapturingWriter()
    model_calls = []

    def after_admission(label, value):
        if "ADMISSION" in label.upper():
            model_clock.now = post_write_now

    model_writer.on_write = after_admission

    def read(step):
        model_calls.append(step)
        return selected(step)

    policy.PayloadModel(model_clock, model_writer, read).run()
    assert ("R1" in model_calls) == result["dispatch_allowed"]


def test_F08_F09_F10_F13_saved_payload_order_writer_and_error_branch_anchors(ps_source):
    # These anchors complement evaluated admission predicates; they are not PS execution.
    read_calls = [
        "Get-Service -Name vmms -ErrorAction Stop",
        "Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop",
        "Get-CimInstance -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -Filter \"Name = 'vmms'\" -Shallow -Property Name -ErrorAction Stop",
    ]
    for index, call in enumerate(read_calls):
        assert ps_source.count(call) == 1
        pattern = r"\$script:counts\[" + str(index) + r"\]\+\+\s*\r?\n\s*\$selected = @\(" + re.escape(call) + r"\)"
        assert re.search(pattern, ps_source)
    # Supplementary scalar/query anchors; comments do not certify a gate.
    assert "ConvertTo-Json -InputObject $value -Compress -ErrorAction Stop" in ps_source
    assert "$unit.ToString('x4')" in ps_source and "$unit -gt 127" in ps_source
    assert "$script:rows++" in ps_source and "Write-Output -InputObject" in ps_source
    assert "$null -eq $script:primaryError" in ps_source and "$script:secondaryError = $errorId" in ps_source
    assert "$script:writerOk = $false" in ps_source
    assert "'OBSERVED_RUNTIME_DISPATCH_ERROR'" in ps_source
    assert "'UNRESOLVED_ENTRY_ATTRIBUTION'" in ps_source
    assert "Write-ScalarRow ($step + '_execution') 'UNKNOWN'" in ps_source
    assert "Write-ScalarRow ($step + '_count') 'UNKNOWN'" in ps_source
    assert "Write-ScalarRow ($step + '_outcome') 'NOT_ESTABLISHED'" in ps_source
    assert "Write-ScalarRow ($label + '_clipped') 'true'" in ps_source


def assert_unknown(reads, steps=READS):
    for step in steps:
        assert reads[step]["execution"] == "UNKNOWN"
        assert reads[step]["count"] is None


@pytest.mark.parametrize("bad", [{"admitted": False}, {"pins_ok": False}, {"support_ok": False}, {"attempt_id": "wrong"}])
def test_F01_T1_missing_actual_requirement_rejects_before_controller_launch(bad):
    calls = []
    controller = policy.ControllerModel(dispatch=lambda *args: calls.append(args), **bad)
    controller.launch()
    assert calls == [] and controller.counts == {"launch": 0, "input": 0, "poll": 0}
    assert controller.transport_status == "NOT_EXECUTABLE" and controller.timer_settled
    reads = policy.project_reads(controller.trace, prelaunch_rejected=True)
    assert all(row["execution"] == "NOT_RUN" and row["count"] == 0 for row in reads.values())


def test_F01_cross_boundary_latch_absence_is_not_rejection():
    controller = policy.ControllerModel().launch()
    assert controller.counts["launch"] == 1
    assert [event["event"] for event in controller.trace][:2] == ["arm", "launch"]


@pytest.mark.parametrize("arrival", [1, 29_999, 32_000])
def test_F02_T5_explicit_exit_zero_disarms_settles_no_input_even_late(arrival):
    controller = policy.ControllerModel().launch()
    controller.response({"exit_code": 0, "session_id": 777}, arrival)
    controller.timer(35_000).overflow().launch()
    assert controller.exit_code == 0
    assert controller.transport_status == "COMMAND_EXIT_OBSERVED"
    assert controller.cancel_status == "NOT_REQUESTED"
    assert controller.counts == {"launch": 1, "input": 0, "poll": 0}
    assert controller.timer_settled and not controller.timer_armed
    assert controller.provider_stop == controller.full_domain_stop == "UNKNOWN"
    assert_unknown(policy.project_reads(controller.trace))


def test_F03_timer_29999_then_30000_single_owned_input_exit_observed_separately():
    calls = []
    controller = policy.ControllerModel(dispatch=lambda kind, arguments: calls.append((kind, dict(arguments))))
    controller.launch().response({"session_id": 43}, 100)
    controller.timer(29_999)
    assert controller.counts["input"] == 0
    controller.timer(30_000)
    assert controller.counts["input"] == 1
    assert calls[-1] == ("input", {"session_id": 43, "chars": "\u0003", "yield_time_ms": 250, "max_output_tokens": 2000})
    controller.input_response({"exit_code": 0})
    assert controller.cancel_status == "CANCEL_INPUT_SENT" and controller.input_response_ok
    assert controller.transport_status == "COMMAND_EXIT_OBSERVED" and controller.exit_code == 0
    controller.timer(90_000).overflow().launch()
    assert len(calls) == 2 and controller.counts == {"launch": 1, "input": 1, "poll": 0}


def test_F04_T2_timer_latches_before_delayed_owned_response_no_guessed_session():
    controller = policy.ControllerModel().launch()
    controller.timer(30_000)
    assert controller.target_reached and controller.counts["input"] == 0
    controller.response({"session_id": 55}, 32_000)
    controller.input_response({"output": "request accepted"})
    assert controller.session_id == 55 and controller.counts["input"] == 1
    assert controller.transport_status == "STOP_UNCONFIRMED"
    model, calls, _, _ = run_payload(origin=20*10_000_000, completions={"R1": 35*10_000_000})
    assert calls == list(READS) and model.counts["R2"] == 1
    assert_unknown(policy.project_reads(controller.trace))


@pytest.mark.parametrize("response", [{}, {"exit_code": None}, {"output": "TERMINAL=done"}, {"session_id": None}, {"session_id": 0}])
def test_F05_no_session_missing_exit_terminal_text_never_stops_provider(response):
    controller = policy.ControllerModel().launch().response(response, 100)
    assert controller.no_session and controller.transport_status == "STOP_UNCONFIRMED"
    assert controller.counts["input"] == 0 and controller.timer_settled
    controller.timer(31_000).overflow().launch()
    assert controller.counts == {"launch": 1, "input": 0, "poll": 0}
    assert_unknown(policy.project_reads(controller.trace))


@pytest.mark.parametrize("response,error,cancel", [
    ({}, None, "CANCEL_INPUT_SENT"),
    ({"output": "terminal only"}, None, "CANCEL_INPUT_SENT"),
    ({"error": "session not found"}, None, "CANCEL_INPUT_FAILED"),
    (None, RuntimeError("input failed"), "CANCEL_INPUT_FAILED"),
    ({"isError": True}, None, "CANCEL_INPUT_FAILED"),
])
def test_F06_input_failure_or_missing_exit_consumes_attempt_no_later_calls(response, error, cancel):
    calls = []
    controller = policy.ControllerModel(dispatch=lambda kind, arguments: calls.append((kind, arguments)))
    controller.launch().response({"session_id": 9}, 10).timer(30_000)
    controller.input_response(response, error=error)
    assert controller.cancel_status == cancel and controller.transport_status == "STOP_UNCONFIRMED"
    assert controller.timer_settled and controller.input_attempted
    before = list(calls)
    controller.timer(60_000).overflow().launch().input_response({"exit_code": 0})
    assert calls == before and controller.counts == {"launch": 1, "input": 1, "poll": 0}


@pytest.mark.parametrize("reply", [{"error": "permission denied"}, {"isError": True}, None])
def test_F07_tool_error_disarms_no_input_no_absence_inference(reply):
    controller = policy.ControllerModel().launch().response(reply, 32_000)
    assert controller.primary_error and controller.stop and controller.timer_settled
    controller.timer(90_000).overflow().launch()
    assert controller.counts == {"launch": 1, "input": 0, "poll": 0}
    assert_unknown(policy.project_reads(controller.trace))


@pytest.mark.parametrize("first", ["overflow", "timer"])
def test_F13_early_overflow_timer_share_reservation_before_reentrant_dispatch(first):
    calls = []
    controller = None

    def dispatch(kind, arguments):
        calls.append((kind, dict(arguments)))
        if kind == "input":
            assert controller.counts["input"] == 1 and controller.input_attempted
            controller.timer(30_000).overflow()  # reentrancy before input reply
            raise RuntimeError("input dispatch failed after reservation")

    controller = policy.ControllerModel(dispatch=dispatch)
    controller.launch().response({"session_id": 19}, 10)
    if first == "overflow":
        controller.overflow().timer(30_000)
    else:
        controller.timer(30_000).overflow()
    assert [kind for kind, _ in calls] == ["launch", "input"]
    assert controller.cancel_status == "CANCEL_INPUT_FAILED"
    assert controller.counts == {"launch": 1, "input": 1, "poll": 0}
    events = [event["event"] for event in controller.trace]
    assert events.index("input_reserved") < events.index("input_dispatch") < events.index("input_failed")
    assert controller.timer_settled and controller.stop


def test_F11_T3_receiver_loss_is_not_local_writer_failure_and_hidden_events_stay_unknown():
    controller = policy.ControllerModel().launch().response({"session_id": 99}, 10_000)
    controller.overflow().input_response({})
    model, calls, _, _ = run_payload(origin=1*10_000_000, completions={"R1": 20*10_000_000})
    assert calls == list(READS) and model.writer_ok and model.primary_error is None
    assert controller.transport_status == "STOP_UNCONFIRMED" and controller.counts["input"] == 1
    visible_intent = [event for event in model.trace if event["event"] == "admission"]
    assert_unknown(policy.project_reads(visible_intent + controller.trace))
    usable_entry = {"actor": "E", "event": "actual_entry", "step": "R1", "visible": True, "provenance": "SUPPLIED_FAKE_ENTRY"}
    reads = policy.project_reads([usable_entry])
    assert reads["R1"]["execution"] == "START_OBSERVED" and reads["R1"]["outcome"] == "UNKNOWN"
    assert_unknown(reads, ("R2", "R3"))


def test_F13_T4_complete_local_denial_proves_model_no_start_dropping_evidence_does_not():
    model, calls, _, _ = run_payload(origin=10_000_000, completions={"R1": 35*10_000_000})
    assert calls == ["R1"]
    complete = policy.project_reads(model.trace)
    assert complete["R1"]["execution"] == "START_OBSERVED"
    assert all(complete[step]["execution"] == "NOT_RUN" and complete[step]["count"] == 0 for step in ("R2", "R3"))
    filtered = [dict(event, visible=False) if event.get("step") in ("R2", "R3") else event for event in model.trace]
    assert_unknown(policy.project_reads(filtered), ("R2", "R3"))


def test_F13_T5_lost_writer_fault_terminal_does_not_fill_receiver_error_or_no_start():
    def r1(output, clock):
        output.fail = True
        return selected("R1")

    model, calls, _, _ = run_payload(failures={"R1": r1})
    assert calls == ["R1"] and model.primary_error and model.stop
    assert_unknown(policy.project_reads(model.trace))


def test_F13_dispatch_error_completion_intent_alone_retains_error_but_entry_unknown():
    events = [
        {"actor": "P", "event": "admission", "step": "R1", "visible": True},
        {"actor": "P", "event": "intent", "step": "R1", "count": 1, "visible": True},
        {"actor": "E", "event": "complete", "step": "R1", "outcome": "ERROR", "error": {"error_id": "CommandNotFoundException"}},
        {"actor": "C", "event": "command_exit", "exit_code": 0, "step": "R2"},
    ]
    reads = policy.project_reads(events)
    assert_unknown(reads)
    assert reads["R1"]["outcome"] == "ERROR" and reads["R1"]["error"]["error_id"] == "CommandNotFoundException"


def complete_events():
    return [event for step in READS for event in (
        {"actor": "E", "event": "actual_entry", "step": step, "visible": True},
        {"actor": "E", "event": "complete", "step": step, "outcome": "OBSERVED", "value": selected(step), "visible": True},
    )]


def information_record(**updates):
    record = {"overall": "OBSERVED", "events": complete_events(), "counts": {"C": {"launch": 1, "input": 0, "poll": 0}},
              "transport_status": "COMMAND_EXIT_OBSERVED", "cancel_status": "NOT_REQUESTED", "exit_code": 0}
    record.update(updates)
    return record


def assert_serialized_accounting(encoded, summary_bytes):
    document = json.loads(encoded)
    assert document["schema_version"] == 3 and document["purpose"] == "INFORMATION_ONLY"
    assert document["provider_stop"] == document["full_domain_stop"] == "UNKNOWN"
    assert document["evidence"]["evidence_bytes"] == len(encoded)
    assert document["evidence"]["summary_bytes"] == summary_bytes
    assert document["evidence"]["aggregate_bytes"] == len(encoded) + summary_bytes
    assert len(encoded) <= 983_040 and len(encoded) + summary_bytes <= 1_048_576
    assert document["evidence"]["upstream_capture"] == "UNKNOWN"
    return document


def test_F10_exact_1MiB_final_valid_JSON_plus_summary_and_each_plus_one_boundary():
    encoded = policy.serialize_evidence(information_record(), "\"\\\n한\U0001f600", summary_bytes=65_536)
    document = assert_serialized_accounting(encoded, 65_536)
    assert document["raw"] == "\"\\\n한\U0001f600"
    # JSON trailing whitespace is valid publication data and must be counted.
    exact_json = encoded + b" " * (983_040 - len(encoded))
    assert json.loads(exact_json) == document
    assert len(exact_json) + 65_536 == 1_048_576
    assert policy.fit_publication(len(exact_json), 65_536)
    assert not policy.fit_publication(len(exact_json) + 1, 65_536)
    assert not policy.fit_publication(len(exact_json), 65_537)
    with pytest.raises(policy.PolicyError):
        policy.serialize_evidence(information_record(), "x", 65_537)


@pytest.mark.parametrize("raw", ["x"*(950_272+1), "\""*500_000, "\\"*500_000, "\x00"*160_000, "한"*160_000, "\U0001f600"*80_000, "\ud800"*160_000], ids=["ascii-envelope-plus-one", "quotes-500k", "backslash-500k", "nul-160k", "korean-160k", "emoji-80k", "surrogate-160k"])
def test_F10_serialized_JSON_escape_UTF8_overflow_marked_not_complete(raw):
    encoded = policy.serialize_evidence(information_record(), raw, summary_bytes=65_536)
    document = assert_serialized_accounting(encoded, 65_536)
    assert document["overall"] == "NOT_ESTABLISHED"
    evidence = document["evidence"]
    assert evidence["completeness"] == "EVIDENCE_INCOMPLETE" and evidence["omitted"] and evidence["truncated"]
    assert evidence["raw_prefix_only"] and evidence["omitted_bytes"] > 0
    assert raw.startswith(document["raw"])
    assert evidence["source_total_bytes"] == len(raw.encode("utf-8", "surrogatepass"))


def test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count():
    # Reserved metadata is included in evidence, not an uncounted sidecar.
    edge = 983_040 - 32_768
    complete = assert_serialized_accounting(policy.serialize_evidence(information_record(), "x"*edge, 65_536), 65_536)
    overflow = assert_serialized_accounting(policy.serialize_evidence(information_record(), "x"*(edge+1), 65_536), 65_536)
    assert complete["evidence"]["completeness"] == "RETURNED_RECORDS_COMPLETE"
    assert not complete["evidence"]["omitted"]
    assert overflow["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"
    assert overflow["evidence"]["omitted_bytes"] == 1
    assert overflow["overall"] == "NOT_ESTABLISHED"


def test_F10_primary_error_survives_large_raw_omission_and_terminal_success():
    primary = {"error_id": "PermissionDenied,Get-Service", "category": "PermissionDenied", "code": "5"}
    record = information_record(primary_error=primary, secondary_errors=[{"code": "LOCAL_WRITER_ERROR"}])
    document = assert_serialized_accounting(policy.serialize_evidence(record, "x"*1_048_577, 65_536), 65_536)
    assert document["overall"] == "ERROR" and document["primary_error"] == primary
    assert document["secondary_errors"] == [{"code": "LOCAL_WRITER_ERROR"}]
    assert document["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"


def test_F10_selected_error_prefix_marker_fits_UTF16_even_split_surrogate():
    for value in ("x"*257, "\U0001f600"*129, "\ud800"*257):
        clipped = policy.clip_prefix(value)
        assert utf16_length(clipped) <= 256 and "CLIPPED" in clipped
        row = policy.scalar_row("ERROR_ID", clipped, 63)
        assert row.isascii() and json.loads(row.split("=", 1)[1])


@pytest.mark.parametrize("record,raw", [
    ({"events": [], "extra": object()}, "x"),
    ({"events": [], "extra": float("nan")}, "x"),
    ({"events": [{"actor": "native_provider", "event": "entry"}]}, "x"),
    ({"events": [], "counts": {"launch": 2}}, "x"),
    ({"events": [], "counts": {"poll": 1}}, "x"),
    ({"events": [], "extra": "x"*32_769}, "x"),
    ({"events": []}, object()),
])
def test_F10_serializer_metadata_normalizer_and_provenance_faults_fail_closed(record, raw):
    with pytest.raises(policy.PolicyError):
        policy.serialize_evidence(record, raw, 0)


def test_F11_receiver_incomplete_prefix_cannot_restore_complete_or_hidden_history():
    record = information_record(events=[], evidence={"completeness": "EVIDENCE_INCOMPLETE", "truncated": True})
    document = assert_serialized_accounting(policy.serialize_evidence(record, "small prefix", 0), 0)
    assert document["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"
    assert document["overall"] == "NOT_ESTABLISHED"
    assert_unknown(document["reads"])
    assert all(value is None for value in document["counts"]["P"].values())


def test_F10_invalid_UTF8_raw_bytes_preserve_reversible_byte_map():
    raw = b"\xff\x00\xfe\\\""
    document = json.loads(policy.serialize_evidence(information_record(), raw, 0))
    assert document["raw"].encode("latin-1") == raw
    assert document["evidence"]["raw_encoding"] == "latin-1-byte-map"
    assert document["evidence"]["source_total_bytes"] == len(raw)


@pytest.mark.parametrize("fault_at", ["header", "admission", "selected", "terminal"])
def test_F11_writer_callback_fault_phase_has_no_successors(fault_at):
    writer, calls = CapturingWriter(), []

    def fault(label, row):
        header = label in ("schema_version", "VERSION")
        admission = "ADMISSION" in label.upper()
        selected_row = label.upper() == "R1_NAME"
        terminal = label.upper() in ("TERMINAL", "RESULT", "OVERALL")
        if ((fault_at == "header" and header) or (fault_at == "admission" and admission)
                or (fault_at == "selected" and selected_row) or (fault_at == "terminal" and terminal)):
            raise RuntimeError("injected " + fault_at + " writer fault")

    writer.on_write = fault

    def read(step):
        calls.append(step)
        return selected(step)

    model = policy.PayloadModel(MutableClock(1), writer, read).run()
    expected_calls = {"header": [], "admission": [], "selected": ["R1"], "terminal": list(READS)}
    assert calls == expected_calls[fault_at]
    assert model.primary_error["code"] == "LOCAL_WRITER_ERROR"
    assert model.stop and not model.writer_ok
    model.run()
    assert calls == expected_calls[fault_at]  # no repeated launch/model retry


def test_F10_65th_total_model_row_fails_before_first_query():
    calls, writer = [], CapturingWriter()
    model = policy.PayloadModel(MutableClock(1), writer, lambda step: calls.append(step))
    model.row_count = 62
    model.run()
    assert model.row_count == 64 and len(writer.rows) == 2
    assert calls == [] and model.counts == dict.fromkeys(READS, 0)
    assert model.primary_error["code"] == "LOCAL_WRITER_ERROR"


def test_F12_clock_check_dispatch_gap_is_unmeasured_no_retroactive_denial():
    clock, calls = MutableClock(1), []

    def read(step):
        # Scheduling after the last valid sample can cross deadline before entry.
        calls.append(step)
        clock.now = WINDOW+1
        return selected(step)

    model = policy.PayloadModel(clock, CapturingWriter(), read).run()
    assert calls == ["R1"] and model.counts == {"R1": 1, "R2": 0, "R3": 0}
    assert model.stop and model.primary_error is None


def test_F12_forward_jump_denies_next_read_despite_short_controller_elapsed():
    controller = policy.ControllerModel().launch().response({"session_id": 1}, 100)
    controller.timer(101)
    model, calls, _, _ = run_payload(origin=1, completions={"R1": WINDOW+1})
    assert calls == ["R1"] and model.stop
    assert controller.counts["input"] == 0 and not controller.target_reached


def test_F13_actor_spoof_and_hidden_entry_are_not_projected():
    events = [
        {"actor": "C", "event": "actual_entry", "step": "R1", "visible": True},
        {"actor": "P", "event": "actual_entry", "step": "R2", "visible": False},
        {"actor": "P", "event": "model_no_start", "step": "R3", "visible": True},
    ]
    assert_unknown(policy.project_reads(events))


def test_F13_conflicting_entry_and_no_start_fail_closed():
    events = [{"actor": "E", "event": "actual_entry", "step": "R1"},
              {"actor": "E", "event": "no_start", "step": "R1", "reason": "LOCAL_DENIED"}]
    for ordering in (events, list(reversed(events))):
        reads = policy.project_reads(ordering)
        assert reads["R1"]["execution"] == "UNKNOWN" and reads["R1"]["count"] is None


def test_F02_F03_F07_F13_JS_timer_lifetime_and_input_reservation_static_anchors():
    source = (ROOT / "agent-binding.js.txt").read_text(encoding="utf-8-sig")
    assert "setTimeout" in source and re.search(r"setTimeout\([^\n]*30000\)", source)
    arm = source.index("timerHandle = setTimeout")
    launch = source.index("launchPromise = tools.exec_command(INVOCATION)")
    assert arm < launch < source.index("const initial = await launchPromise")
    assert 'clearTimeout(timerHandle)' in source
    assert 'finally { settleTimer("DISARMED"); }' in source
    assert "timerResolve(reason)" in source and "if (!timerSettled)" in source
    assert "await timerGate" in source and "await inputPromise" in source
    reserve = source.index("inputReserved = true;")
    dispatch = source.index("inputPromise = tools.write_stdin(")
    assert reserve < dispatch and "if (inputReserved || ownedSession === null" in source
    assert 'chars: "\\u0003", yield_time_ms: 250, max_output_tokens: 2000' in source
    assert 'await requestInput("EARLY_RECEIVER_OVERFLOW")' in source
    assert 'await requestInput("RELATIVE_TARGET_REACHED")' in source
    assert "Number.isInteger(initial.exit_code)" in source
    assert "Number.isInteger(response.exit_code)" in source
    assert 'record.cancel_status = "CANCEL_INPUT_SENT"' in source
    assert 'record.cancel_status = "CANCEL_INPUT_FAILED"' in source
    assert 'error("LAUNCH_TOOL_ERROR", failure)' in source
    assert "inputReserved = true" in source and "ownedSession = initial.session_id" in source
    assert 'load("HYPERV_R3_APPROVED_ADMISSION")' in source
    assert "admission.implementation_reviewed === true" in source
    assert "admission.pm_one_attempt_activated === true" in source
    assert "store(RESERVED_KEY, true)" in source and source.index("store(RESERVED_KEY, true)") < launch
    assert source.count("tools.exec_command(INVOCATION)") == 1
    assert source.count("tools.write_stdin({") == 1
    assert "chars: \"\"" not in source
    # Static source evidence only: these strings do not establish live routing.


def test_F12_source_initial_deadline_range_uses_signed_Int64_not_new_clock_domain(ps_source):
    assert "$script:p0 -isnot [long]" in ps_source
    assert "$script:p0 -le 0" in ps_source
    assert "([long]::MaxValue - 300000000)" in ps_source
    assert "$script:deadline = $script:p0 + 300000000" in ps_source
    assert "DateTime]::MaxValue" not in ps_source


def test_F04_T2_delayed_continuation_R2_allowed_R3_requires_its_own_gate(actual):
    p0 = 20*10_000_000
    assert actual.decision("Test-ClockValue", now=36*10_000_000, p0=p0,
                           previous=35*10_000_000, deadline=50*10_000_000) == "ALLOW"
    model, calls, _, _ = run_payload(origin=p0, completions={"R1": 35*10_000_000, "R2": 50*10_000_000})
    assert calls == ["R1", "R2"] and model.counts == {"R1": 1, "R2": 1, "R3": 0}
    assert model.primary_error is None
    visible_intent = [event for event in model.trace if event["event"] in ("admission", "intent")]
    assert_unknown(policy.project_reads(visible_intent))


def test_F11_F13_overflow_before_session_latches_without_unowned_dispatch():
    calls = []
    controller = policy.ControllerModel(dispatch=lambda kind, arguments: calls.append((kind, arguments)))
    controller.launch().overflow()
    assert controller.counts["input"] == 0
    controller.response({"session_id": 23}, 10_000)
    assert controller.counts["input"] == 1 and calls[-1][1]["session_id"] == 23
    controller.input_response(error=RuntimeError("session disappeared"))
    controller.timer(30_000).overflow()
    assert [kind for kind, _ in calls] == ["launch", "input"]


def test_F10_required_returned_observation_257_fails_writer_never_becomes_success():
    model, calls, writer, _ = run_payload(values={"R1": {"Name": "vmms", "Status": "x"*257}})
    assert calls == ["R1"] and model.primary_error["code"] == "LOCAL_WRITER_ERROR"
    assert not model.writer_ok and model.stop and model.overall == "ERROR"
    assert not any(label.upper() == "R1_STATUS" for label, _ in writer.rows)


@pytest.mark.parametrize("failure", [ValueError("scalar serializer"), UnicodeError("ASCII normalizer"), OSError("Write-Output local failure")])
def test_F11_serializer_normalizer_output_throwing_callbacks_fail_closed(failure):
    calls = []

    def writer(label, row):
        raise failure

    model = policy.PayloadModel(MutableClock(1), writer, lambda step: calls.append(step)).run()
    assert calls == [] and model.primary_error["code"] == "LOCAL_WRITER_ERROR"
    assert not model.writer_ok and model.stop


def test_F13_serialization_ignores_hidden_model_counts_results_and_errors():
    model, calls, _, _ = run_payload()
    assert calls == list(READS)
    hidden = [dict(event, visible=False) for event in model.trace]
    record = information_record(events=hidden, counts={"C": {"launch": 1, "input": 1, "poll": 0}, "P": model.counts},
                                transport_status="STOP_UNCONFIRMED", cancel_status="CANCEL_INPUT_SENT")
    document = json.loads(policy.serialize_evidence(record, "returned prefix", 0))
    assert_unknown(document["reads"])
    assert document["counts"]["P"] == dict.fromkeys(READS, None)
    assert document["overall"] == "NOT_ESTABLISHED"
    assert document["transport_status"] == "STOP_UNCONFIRMED"
    assert document["events"] == [{"actor": "E", "event": "publication_accounting", "scope": "RETURNED_RECORDS_ONLY"}]


@pytest.mark.parametrize("reply", [{"error": ""}, {"error": 0}, {"exit_code": "0", "session_id": 9}])
def test_F07_explicit_error_or_invalid_exit_cannot_admit_input(reply):
    controller = policy.ControllerModel().launch().response(reply, 32_000)
    controller.timer(90_000).overflow()
    assert controller.primary_error and controller.stop and controller.timer_settled
    assert controller.counts == {"launch": 1, "input": 0, "poll": 0}


def test_F10_oversized_selected_error_is_marked_prefix_with_ERROR_precedence():
    encoded = policy.serialize_evidence(information_record(primary_error="x"*32_769), "small", 0)
    document = assert_serialized_accounting(encoded, 0)
    assert document["overall"] == "ERROR"
    assert utf16_length(document["primary_error"]) <= 256
    assert document["primary_error"].endswith("[CLIPPED]")
    assert document["evidence"]["selected_error_prefix_clipped"]
    assert document["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"


def test_F13_conflicting_entry_does_not_erase_visible_ERROR():
    events = [{"actor": "E", "event": "actual_entry", "step": "R1"},
              {"actor": "E", "event": "complete", "step": "R1", "outcome": "ERROR"},
              {"actor": "E", "event": "no_start", "step": "R1"}]
    document = json.loads(policy.serialize_evidence(information_record(events=events), "", 0))
    assert document["overall"] == "ERROR"
    assert document["reads"]["R1"]["execution"] == "UNKNOWN"
    assert document["reads"]["R1"]["count"] is None
    assert document["reads"]["R1"]["outcome"] == "ERROR"


def test_F07_F10_agent_error_and_omission_guards_static_only():
    source = (ROOT / "agent-binding.js.txt").read_text(encoding="utf-8-sig")
    assert 'if (toolResponseFailed(initial))' in source
    assert 'if (toolResponseFailed(response))' in source
    assert 'response.isError === true' in source
    assert 'initial.session_id <= 0' in source
    assert 'Number.isSafeInteger(initial.session_id)' in source
    assert 'record.events.length >= 64' in source
    assert 'INCONSISTENT_OBSERVED_TERMINAL' in source
    assert 'MISSING_OVERALL_TERMINAL' in source
    assert 'INVALID_TICK_RECORD' in source


