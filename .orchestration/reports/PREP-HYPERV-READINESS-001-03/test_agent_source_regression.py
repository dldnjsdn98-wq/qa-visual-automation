"""Lane C authored regressions: ALL NOT_RUN (including collection/import).

No required pytest fixtures: parent can register test function aliases in the
fixed main target, including their parametrization marks. The helper reads the
current JS as DATA and the exact parent-preserved before snapshot as DATA.
Both this module and agent_source_fake.py and that snapshot must be candidate
inputs. No JS/Node/PS/host/tool execution, timing measurement or successor task.
"""

from dataclasses import replace
from pathlib import Path
import json

import pytest

from agent_source_fake import (
    AgentSourceAdapter, ID, INVOCATION, POLICY_SHA256, SAFE, Scenario,
    TIMER_STATEMENT, UnsupportedScenario, UnsupportedSource,
)


ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT.parent / "PREP-HYPERV-READINESS-001-03-r4-01" / "before" / "agent-binding.js.txt.txt"


def _texts():
    return (ROOT / "agent-binding.js.txt").read_text(encoding="utf-8"), REFERENCE.read_bytes()


def _adapter(source=None):
    current, reference = _texts()
    return AgentSourceAdapter(current if source is None else source, reference)


def _admission(adapter):
    return dict(identity=ID, policy_sha256=POLICY_SHA256,
                payload_sha256=adapter.program.payload_sha256, agent_sha256="a" * 64,
                reviewed_agent_sha256="a" * 64, invocation_sha256="b" * 64,
                activation_sha256="c" * 64, implementation_reviewed=True,
                pm_one_attempt_activated=True)


def _case(adapter, initial=None, **overrides):
    return Scenario(admission=_admission(adapter), initial=initial if initial is not None else dict(session_id=7, output=""),
                    input_response=dict(exit_code=0, output=""), **overrides)


def _rows(values):
    return "\n".join(key + "=" + json.dumps(value, ensure_ascii=True) for key, value in values.items())


def _observed():
    values = dict(schema_version="3", attempt_id=ID, purpose="INFORMATION_ONLY")
    for step in ("R1", "R2", "R3"):
        values.update({step + "_entry": "RETURNED_QUERY", step + "_execution": "START_OBSERVED",
                       step + "_count": "1", step + "_outcome": "OBSERVED"})
    values.update(R1_Name="vmms", R1_Status="Running", R2_class_name="Msvm_VirtualSystemManagementService",
                  R2_namespace="root/virtualization/v2", R3_Name="vmms", R3_cardinality="1",
                  overall="OBSERVED", result="INFORMATION_ONLY_NOT_READINESS_PASS")
    return values


def _calls(result, kind):
    return [item for item in result.trace if item[0] == kind]


def _no_successors(result, launch=1, inputs=0):
    assert len(_calls(result, "dispatch_launch")) == launch
    assert len(_calls(result, "dispatch_input")) == inputs
    assert result.record["counts"]["controller"] == dict(launch=launch, input=inputs, poll=0)
    assert all(item[0] in {"reserve_attempt", "arm_timer", "dispatch_launch", "timer_callback", "await",
                           "disarm", "settle_timer", "input_denied", "reserve_input", "dispatch_input",
                           "await_finally", "store_evidence", "publish_text"} for item in result.trace)
    assert result.pending_promises == ()
    assert result.record["provider_stop"] == result.record["full_domain_stop"] == "UNKNOWN"


def test_F01_agent_lane_reference_is_exact_not_current_source_authority():
    source, reference = _texts()
    with pytest.raises(UnsupportedSource, match="digest/size"):
        AgentSourceAdapter(source, reference + b"\n")
    with pytest.raises(UnsupportedSource, match="digest/size"):
        AgentSourceAdapter(source, reference.replace(b"if (timerReady)", b"if (!timerReady)"))


def test_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated():
    source, _ = _texts()
    original = _adapter(source)
    revised = source.replace(original.program.payload_sha256, "d" * 64, 1)
    candidate = _adapter(revised)
    assert candidate.program.payload_sha256 == "d" * 64
    admitted = candidate.run(_case(candidate, dict(exit_code=0, output="")))
    _no_successors(admitted)
    rejected = candidate.run(replace(_case(candidate), admission=_admission(original) | {"payload_sha256": "e" * 64}))
    _no_successors(rejected, launch=0)
    assert all(read["execution"] == "NOT_RUN" for read in rejected.record["reads"].values())


@pytest.mark.parametrize("replacement", ["a" * 63, "g" * 64, "a" * 65], ids=["short", "nonhex", "long"])
def test_F01_agent_lane_pin_declaration_must_be_valid64hex(replacement):
    source, _ = _texts()
    adapter = _adapter(source)
    with pytest.raises(UnsupportedSource):
        _adapter(source.replace(adapter.program.payload_sha256, replacement, 1))


def test_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard():
    source, _ = _texts()
    original = _adapter(source)
    candidate = _adapter(source.replace(original.program.payload_sha256, "D" * 64, 1))
    admitted = candidate.run(_case(candidate, dict(exit_code=0, output="")))
    _no_successors(admitted)
    wrong_case = replace(_case(candidate), admission=_admission(candidate) | {"payload_sha256": "d" * 64})
    _no_successors(candidate.run(wrong_case), launch=0)


@pytest.mark.parametrize("change", [
    {"identity": "wrong"}, {"implementation_reviewed": False}, {"pm_one_attempt_activated": False},
    {"agent_sha256": "bad"}, {"reviewed_agent_sha256": "d" * 64}, {"invocation_sha256": None},
    {"activation_sha256": "BAD"}, {"policy_sha256": "e" * 64},
], ids=["id", "review", "activation", "agentpin", "reviewedpin", "invocationpin", "activationpin", "policy"])
def test_F01_agent_lane_admission_rejects_before_attempt_reservation(change):
    adapter = _adapter()
    scenario = replace(_case(adapter), admission=_admission(adapter) | change)
    result = adapter.run(scenario)
    _no_successors(result, launch=0)
    assert result.attempt_reserved is False
    assert all(value == 0 for value in result.record["counts"]["payload"].values())


@pytest.mark.parametrize("flag", ["attempt_reserved", "tools_available", "timers_available"])
def test_T1_agent_lane_missing_route_or_existing_reservation_denies(flag):
    adapter = _adapter()
    result = adapter.run(replace(_case(adapter), **{flag: flag == "attempt_reserved"}))
    _no_successors(result, launch=0)


@pytest.mark.parametrize("statement,expected,predicate", [
    (TIMER_STATEMENT, 1, "timerReady"),
    (TIMER_STATEMENT.replace("(timerReady)", "(!timerReady)"), 0, "!timerReady"),
    ("", 0, "absent"),
    ('await requestInput("RELATIVE_TARGET_REACHED");', 1, "true"),
], ids=["original", "inverted", "deleted_statement", "deleted_guard"])
def test_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace(statement, expected, predicate):
    source, _ = _texts()
    adapter = _adapter(source.replace(TIMER_STATEMENT, statement, 1))
    assert adapter.program.timer_predicate == predicate
    result = adapter.run(_case(adapter))
    _no_successors(result, inputs=expected)
    assert result.timer_settled is True
    assert result.timer_callback_pending is False
    assert ("await", "launchPromise") in result.trace
    assert ("await", "timerGate") in result.trace
    if expected:
        assert ("await", "inputPromise") in result.trace
        assert ("await_finally", "inputPromise") in result.trace


def test_F13_agent_lane_guard_deletion_differs_at_false_continuation_state():
    # Predicate-entry proof only: DISARMED+healthy owned session is not claimed
    # reachable in the original timer-only branch. Normal traces use FIRED.
    source, _ = _texts()
    original = _adapter(source)
    unconditional = _adapter(source.replace(TIMER_STATEMENT, 'await requestInput("RELATIVE_TARGET_REACHED");', 1))
    inverted = _adapter(source.replace(TIMER_STATEMENT, TIMER_STATEMENT.replace("(timerReady)", "(!timerReady)"), 1))
    assert original.program.requests_after_gate(False) is False
    assert unconditional.program.requests_after_gate(False) is True
    assert inverted.program.requests_after_gate(False) is True


@pytest.mark.parametrize("old,new", [
    ('store(RESERVED_KEY, true);', ''),
    ('inputReserved = true;', ''),
    ('if (inputReserved || ownedSession === null || record.overall === "ERROR") return;', 'if (!inputReserved) return;'),
    ('!Number.isSafeInteger(initial.session_id) || initial.session_id <= 0', '!Number.isSafeInteger(initial.session_id) && initial.session_id <= 0'),
    ('initial.exit_code !== null && initial.exit_code !== undefined', 'initial.exit_code'),
    ('finally { settleTimer("DISARMED"); }', ''),
    ('await timerGate;', 'timerGate;'),
    ('const initial = await launchPromise;', 'const initial = launchPromise;'),
    ('const response = await inputPromise;', 'const response = inputPromise;'),
    ('try { await inputPromise; } catch (_) {}', 'try { inputPromise; } catch (_) {}'),
    ('if (keys.every(key => rows.has(step + "_" + key)))', 'if (true)'),
    ('if (rows.get("result") !== "INFORMATION_ONLY_NOT_READINESS_PASS")', 'if (false)'),
    ('if (toolResponseFailed(initial))', 'if (!toolResponseFailed(initial))'),
    ('ownedSession = initial.session_id;', 'ownedSession = 999;'),
    ('launchPromise = tools.exec_command(INVOCATION);', 'launchPromise = tools.exec_command(INVOCATION); return;'),
    ('else { await timerGate;', 'else { throw new Error("unexpected"); await timerGate;'),
    ('finalize();\n}', 'tools.exec_command(INVOCATION); finalize();\n}'),
], ids=["attempt_reservation", "input_reservation", "input_guard", "session_predicate", "exit_presence",
        "settlement", "gate_await", "launch_await", "input_await", "finally_await", "selected_projection",
        "terminal_projection", "tool_error", "owned_session", "early_return", "early_throw", "successor"])
def test_HYI08_002_agent_lane_unknown_control_mutations_fail_closed(old, new):
    source, _ = _texts()
    assert old in source, "mutation target must still be operative source"
    with pytest.raises(UnsupportedSource, match="unknown full-program"):
        _adapter(source.replace(old, new, 1))


def test_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected():
    source, _ = _texts()
    reservation = '    inputReserved = true; // Shared early-overflow/timer reservation BEFORE dispatch.\n'
    assert reservation in source
    revised = source.replace(reservation, "", 1).replace('      const response = await inputPromise;', reservation + '      const response = await inputPromise;', 1)
    # Every old anchor remains; the entire operative order must still reject.
    assert 'inputReserved = true;' in revised and 'tools.write_stdin' in revised
    with pytest.raises(UnsupportedSource):
        _adapter(revised)


@pytest.mark.parametrize("exit_code", [0, 1, -1, SAFE, -SAFE], ids=["zero", "positive", "negative", "safe", "negative_safe"])
def test_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late(exit_code):
    adapter = _adapter()
    result = adapter.run(_case(adapter, dict(exit_code=exit_code, session_id=7, output=""), initial_at_ms=32000))
    _no_successors(result)
    assert result.record["exit_code"] == exit_code
    assert result.record["session_id"] is None
    assert result.record["transport_status"] == "COMMAND_EXIT_OBSERVED"
    assert result.record["overall"] == ("ERROR" if exit_code else "NOT_ESTABLISHED")
    assert result.timer_settled


@pytest.mark.parametrize("exit_code", [SAFE + 1, -SAFE - 1, True, False, "0"])
def test_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input(exit_code):
    adapter = _adapter()
    result = adapter.run(_case(adapter, dict(exit_code=exit_code, session_id=7, output="")))
    _no_successors(result)
    assert result.record["overall"] == "ERROR"
    assert result.record["transport_status"] == "STOP_UNCONFIRMED"
    assert result.record["primary_error"]["reason"] == "LAUNCH_TOOL_ERROR"


@pytest.mark.parametrize("session", [None, 0, -1, True, False, "7", SAFE + 1, -SAFE - 1])
def test_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input(session):
    adapter = _adapter()
    result = adapter.run(_case(adapter, dict(session_id=session, output="")))
    _no_successors(result)
    assert result.record["no_session"] is True
    assert result.record["session_id"] is None
    assert all(read["execution"] == "UNKNOWN" for read in result.record["reads"].values())


@pytest.mark.parametrize("session", [1, SAFE])
def test_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch(session):
    adapter = _adapter()
    scenario = replace(_case(adapter, dict(session_id=session, output=""), reenter_at_input_dispatch=True),
                       input_response=dict(session_id=99, exit_code=0, output=""))
    result = adapter.run(scenario)
    _no_successors(result, inputs=1)
    assert _calls(result, "dispatch_input")[0][1] == dict(session_id=session, chars="\u0003", yield_time_ms=250, max_output_tokens=2000)
    assert result.record["session_id"] == session
    assert result.trace.index(_calls(result, "reserve_input")[0]) < result.trace.index(_calls(result, "dispatch_input")[0])
    assert result.trace.index(("reserve_attempt",)) < result.trace.index(("dispatch_launch", INVOCATION))
    assert _calls(result, "input_denied") == [("input_denied", "REENTRANT_FAKE_REQUEST")]


@pytest.mark.parametrize("response", [None, [], 0, {"isError": True}, {"error": "denied"}, {"error": ""}, {"error": 0}, {"error": False}],
                         ids=["null", "array", "scalar", "isError", "error", "empty_error", "zero_error", "false_error"])
def test_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors(response):
    adapter = _adapter()
    result = adapter.run(replace(_case(adapter), initial=response))
    _no_successors(result)
    assert result.record["overall"] == "ERROR"
    assert result.record["transport_samples"] == []
    assert result.timer_settled


def test_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows():
    adapter = _adapter()
    initial = dict(error="explicit_failure", exit_code=0, session_id=7, output=_rows(_observed()))
    result = adapter.run(_case(adapter, initial))
    _no_successors(result)
    assert result.record["exit_code"] is None
    assert result.record["transport_samples"] == []
    assert result.record["overall"] == "ERROR"
    assert all(read["execution"] == "UNKNOWN" for read in result.record["reads"].values())


def test_F07_agent_lane_input_error_response_consumes_reservation_without_capture():
    adapter = _adapter()
    scenario = replace(_case(adapter, reenter_at_input_dispatch=True),
                       input_response=dict(error="input_failure", exit_code=0, session_id=99, output=_rows(_observed())))
    result = adapter.run(scenario)
    _no_successors(result, inputs=1)
    assert result.record["cancel_status"] == "CANCEL_INPUT_FAILED"
    assert len(result.record["transport_samples"]) == 1
    assert result.record["overall"] == "ERROR"
    assert result.record["exit_code"] is None
    assert ("await_finally", "inputPromise") in result.trace


@pytest.mark.parametrize("failure", ["launch", "input", "arm"])
def test_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited(failure):
    adapter = _adapter()
    scenario = replace(_case(adapter, reenter_at_input_dispatch=True), **{failure + "_failure": "fixture_rejection"})
    result = adapter.run(scenario)
    _no_successors(result, launch=0 if failure == "arm" else 1, inputs=1 if failure == "input" else 0)
    assert result.attempt_reserved and result.timer_settled
    assert result.record["overall"] == "ERROR"
    if failure == "input":
        assert result.record["cancel_status"] == "CANCEL_INPUT_FAILED"
        assert ("await_finally", "inputPromise") in result.trace
    if failure == "arm":
        assert all(read["execution"] == "NOT_RUN" for read in result.record["reads"].values())


def test_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear():
    adapter = _adapter()
    result = adapter.run(_case(adapter, dict(exit_code=0, output=""), clear_failure="fixture_clear_failure"))
    _no_successors(result)
    assert result.timer_settled
    assert result.timer_callback_pending  # failed clear is NOT certified timer termination
    assert result.record["overall"] == "ERROR"
    assert result.record["primary_error"]["reason"] == "TIMER_DISARM_ERROR"
    assert ("await", "timerGate") in result.trace


@pytest.mark.parametrize("exit_code", [None, 0, 1, SAFE, SAFE + 1, True], ids=["missing", "zero", "nonzero", "safe", "unsafe", "bool"])
def test_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error(exit_code):
    adapter = _adapter()
    scenario = replace(_case(adapter), input_response=dict(exit_code=exit_code, output=""))
    result = adapter.run(scenario)
    _no_successors(result, inputs=1)
    assert result.record["cancel_status"] == "CANCEL_INPUT_SENT"
    assert result.record["input_response_ok"] is True
    expected_status = "STOP_UNCONFIRMED" if exit_code is None or exit_code == SAFE + 1 or type(exit_code) is bool else "COMMAND_EXIT_OBSERVED"
    assert result.record["transport_status"] == expected_status
    if exit_code is not None and exit_code != 0:
        assert result.record["overall"] == "ERROR"


def test_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input():
    adapter = _adapter()
    scenario = replace(_case(adapter, dict(session_id=7, output="x" * 1040000), reenter_at_input_dispatch=True),
                       input_response=dict(output=""))
    result = adapter.run(scenario)
    _no_successors(result, inputs=1)
    assert _calls(result, "reserve_input") == [("reserve_input", "EARLY_RECEIVER_OVERFLOW")]
    assert _calls(result, "timer_callback") == []
    assert result.timer_settled and not result.timer_callback_pending
    assert result.record["transport_status"] == "STOP_UNCONFIRMED"
    assert result.record["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"
    assert result.record["evidence"]["truncated"]
    assert result.record["transport_samples"][0]["returned_text_omitted_utf8_bytes"] > 0
    assert all(value is None for value in result.record["counts"]["payload"].values())


def test_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary():
    adapter = _adapter()
    output = _rows(dict(R1_outcome="ERROR", R1_error_id="selected.denied")) + "\nx" + "x" * 1030000
    result = adapter.run(_case(adapter, dict(session_id=7, output=output)))
    _no_successors(result)
    assert result.record["overall"] == "ERROR"
    assert result.record["primary_error"]["selected_id"] == "selected.denied"
    assert result.record["evidence"]["truncated"]


def test_F09_agent_lane_complete_selected_records_project_without_readiness_claim():
    adapter = _adapter()
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(_observed()))))
    _no_successors(result)
    assert result.record["overall"] == "OBSERVED"
    assert result.record["counts"]["payload"] == dict(R1=1, R2=1, R3=1)
    assert all(read["value"] is not None for read in result.record["reads"].values())
    assert result.record["evidence"]["completeness"] == "RETURNED_RECORDS_COMPLETE"
    assert result.record["evidence"]["upstream_capture"] == "UNKNOWN"


@pytest.mark.parametrize("missing", ["R1_Name", "R1_Status", "R2_class_name", "R2_namespace", "R3_Name", "R3_cardinality"])
def test_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome(missing):
    adapter = _adapter()
    rows = _observed()
    del rows[missing]
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(rows))))
    _no_successors(result)
    read = result.record["reads"][missing[:2]]
    assert read["execution"] == "START_OBSERVED"
    assert read["outcome"] == "UNKNOWN" and read["value"] is None
    assert result.record["overall"] == "NOT_ESTABLISHED"
    assert "MISSING_SELECTED_VALUE" in [event["name"] for event in result.record["events"]]


@pytest.mark.parametrize("key,value", [("R1_Name", "other"), ("R1_Status", "Stopped"), ("R2_class_name", "other"),
                                      ("R2_namespace", "other"), ("R3_Name", "other"), ("R3_cardinality", "0"), ("R3_cardinality", "2")])
def test_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal(key, value):
    adapter = _adapter()
    rows = _observed() | {key: value}
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(rows))))
    _no_successors(result)
    assert result.record["overall"] == "NOT_ESTABLISHED"
    assert result.record["reads"][key[:2]]["value"] is not None  # source retains returned strings
    assert "INCONSISTENT_OBSERVED_TERMINAL" in [event["name"] for event in result.record["events"]]


@pytest.mark.parametrize("missing", ["result", "overall", "schema_version", "attempt_id", "purpose"])
def test_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection(missing):
    adapter = _adapter()
    rows = _observed()
    del rows[missing]
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(rows))))
    _no_successors(result)
    assert result.record["overall"] == "NOT_ESTABLISHED"
    assert result.record["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"
    if missing in ("schema_version", "attempt_id", "purpose"):
        assert all(read["execution"] == "UNKNOWN" for read in result.record["reads"].values())


def test_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry():
    adapter = _adapter()
    rows = dict(schema_version="3", attempt_id=ID, purpose="INFORMATION_ONLY", R1_admission="ALLOW", R1_intent_count="1")
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(rows))))
    _no_successors(result)
    assert all(read["execution"] == "UNKNOWN" for read in result.record["reads"].values())
    assert all(count is None for count in result.record["counts"]["payload"].values())


def test_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start():
    adapter = _adapter()
    complete = _observed()
    # Writer may have thrown after this returned R1 prefix; no fake callback or
    # hidden writer flag is supplied to the receiver. R2/R3 remain UNKNOWN.
    visible = {key: value for key, value in complete.items() if key in ("schema_version", "attempt_id", "purpose") or key.startswith("R1_")}
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(visible))))
    _no_successors(result)
    assert result.record["reads"]["R1"]["execution"] == "START_OBSERVED"
    assert result.record["reads"]["R1"]["outcome"] == "OBSERVED"
    for step in ("R2", "R3"):
        assert result.record["reads"][step]["execution"] == "UNKNOWN"
        assert result.record["counts"]["payload"][step] is None
    assert result.record["overall"] == "NOT_ESTABLISHED"


@pytest.mark.parametrize("omit_reason", [False, True], ids=["usable_denial", "lost_denial_reason"])
def test_T4_agent_lane_not_run_requires_returned_denial_fields(omit_reason):
    adapter = _adapter()
    rows = dict(schema_version="3", attempt_id=ID, purpose="INFORMATION_ONLY", R2_execution="NOT_RUN",
                R2_count="0", R2_outcome="NOT_RUN", R2_reason="LOCAL_WRITER_ERROR")
    if omit_reason:
        del rows["R2_reason"]
    result = adapter.run(_case(adapter, dict(exit_code=0, output=_rows(rows))))
    _no_successors(result)
    assert result.record["reads"]["R2"]["execution"] == ("UNKNOWN" if omit_reason else "NOT_RUN")
    assert result.record["counts"]["payload"]["R2"] == (None if omit_reason else 0)
    assert result.record["reads"]["R3"]["execution"] == "UNKNOWN"


def test_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss():
    adapter = _adapter()
    rows = dict(schema_version="3", attempt_id=ID, purpose="INFORMATION_ONLY", R1_outcome="ERROR", R1_error_id="selected.denied",
                R1_error_category="PermissionDenied", R1_error_code="5")
    output = _rows(rows) + "\n" + "\n".join("unexpected" for _ in range(70))
    result = adapter.run(_case(adapter, dict(exit_code=0, output=output)))
    _no_successors(result)
    assert result.record["overall"] == "ERROR"
    assert result.record["primary_error"]["selected_id"] == "selected.denied"
    assert result.record["primary_error"]["category"] == "PermissionDenied"
    assert len(result.record["events"]) == 64
    assert result.record["evidence"]["omitted"]


@pytest.mark.parametrize("encoded", ['null', '1', 'true', '"' + "x" * 257 + '"', '"unterminated'],
                         ids=["null", "number", "bool", "overlength", "invalid_json"])
def test_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown(encoded):
    adapter = _adapter()
    rows = _observed()
    del rows["R3_cardinality"]
    output = _rows(rows) + "\nR3_cardinality=" + encoded
    result = adapter.run(_case(adapter, dict(exit_code=0, output=output)))
    _no_successors(result)
    assert result.record["reads"]["R3"]["outcome"] == "UNKNOWN"
    assert result.record["overall"] == "NOT_ESTABLISHED"


def test_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete():
    adapter = _adapter()
    output = _rows(_observed()) + "\n" + '\n'.join('R1_admission="ALLOW"' for _ in range(65))
    result = adapter.run(_case(adapter, dict(exit_code=0, output=output)))
    _no_successors(result)
    assert result.record["overall"] == "NOT_ESTABLISHED"
    assert "ROW_BUDGET_OR_DUPLICATE" in [event["name"] for event in result.record["events"]]


@pytest.mark.parametrize("initial", [dict(output="\x1b[0m"), dict(output="bare\r"), dict(output='R1_Name="\\u00e9"'),
                                    dict(output="nonascii\u00e9"), dict(wall_time_seconds=0.5, output=""), dict(session_id=1.5, output="")],
                         ids=["ansi", "lone_cr", "decoded_unicode", "raw_unicode", "fractional_metadata", "fractional_session"])
def test_agent_lane_unsupported_scenario_values_fail_closed(initial):
    adapter = _adapter()
    with pytest.raises(UnsupportedScenario):
        adapter.run(_case(adapter, initial))
