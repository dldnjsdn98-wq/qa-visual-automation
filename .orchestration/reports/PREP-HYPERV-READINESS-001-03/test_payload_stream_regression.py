"""NOT_RUN: Lane A pure saved-source regressions; no custom fixtures.

These tests author expectations for a bounded adapter, never launch PowerShell,
queries, parsers, clocks or agents. Historical input is the exact parent-owned
r4 before snapshot (receipt 0b78aa), not an invented runtime receipt.
"""

from pathlib import Path

import pytest

from payload_source_fake import (
    CapturingWriter, MutableClock, SavedAdmission, SavedPredicates, ScriptedClock,
    SourceContractError, function_body, powershell_success_truth, _translate,
)


ROOT = Path(__file__).resolve().parent
BEFORE = ROOT.parent / "PREP-HYPERV-READINESS-001-03-r4-01" / "before" / "readiness.ps1.txt"
WINDOW = 300_000_000
ROW = 'R1_admission="INTENT_ONLY"'
GATE = "if (-not (Check-LocalClock)) { return }"


def _source():
    return (ROOT / "readiness.ps1").read_text(encoding="utf-8-sig")


def _replace_once(source, before, after):
    # Assert mutation applicability; a stale mutation must never silently pass.
    assert source.count(before) == 1
    return source.replace(before, after, 1)


def _change_function(source, name, mutate):
    body = function_body(source, name)
    return _replace_once(source, body, mutate(body))


def _change_post_gate(source, replacement):
    def mutate(body):
        assert body.count(GATE) == 2
        offset = body.rindex(GATE)
        return body[:offset] + replacement + body[offset+len(GATE):]
    return _change_function(source, "Enter-Read", mutate)


def _assert_denied(result, clock, writer, *, reason, calls=2, emitted=(ROW,)):
    assert result["admitted"] is False
    assert result["dispatch_allowed"] is False
    assert result["state"]["readAdmitted"] is False
    assert result["state"]["counts"] == [0, 0, 0]
    assert result["state"]["callerStopped"] is True
    assert result["state"]["stopReason"] == reason
    assert result["emitted"] == emitted
    assert result["success_stream"] == emitted
    assert clock.calls == calls
    assert writer.rows == ([("R1_admission", "INTENT_ONLY")] if emitted else [])


@pytest.mark.parametrize("sample,reason,error", [
    (10 + WINDOW, "LOCAL_TARGET_REACHED", None),
    (10 + WINDOW + 1, "LOCAL_TARGET_REACHED", None),
    (19, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (9, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (None, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (True, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (0, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (2**63, "LOCAL_CLOCK_ERROR", "LOCAL_CLOCK_ERROR"),
    (RuntimeError("injected tick failure"), "LOCAL_CLOCK_ERROR", "RuntimeError"),
], ids=["eq", "past", "backward", "preorigin", "missing", "bool", "zero", "overflow", "raised"])
def test_F12_T4_post_writer_denial_controls_actual_caller(sample, reason, error):
    adapter = SavedAdmission(_source())
    clock, writer = ScriptedClock([20, sample]), CapturingWriter()
    result = adapter.attempt(clock=clock, writer=writer)
    _assert_denied(result, clock, writer, reason=reason)
    assert result["state"]["primaryError"] == error
    assert result["state"]["previous"] == 20
    assert result["state"]["rows"] == 1
    assert result["state"]["overall"] == ("ERROR" if error else "NOT_ESTABLISHED")
    # The denial break prevents either successor. No callback/query is simulated.
    for index, step in ((1, "R2"), (2, "R3")):
        with pytest.raises(SourceContractError, match="unreachable"):
            adapter.attempt(step=step, index=index, state=result["state"], clock=clock, writer=writer)
    assert clock.calls == 2 and result["state"]["counts"] == [0, 0, 0]


def test_F12_F13_admitted_output_is_independent_of_scalar_control():
    clock, writer = ScriptedClock([20, 21]), CapturingWriter()
    result = SavedAdmission(_source()).attempt(clock=clock, writer=writer)
    assert result["admitted"] is True and result["dispatch_allowed"] is True
    assert result["state"]["readAdmitted"] is True
    assert result["emitted"] == result["success_stream"] == (ROW,)
    assert all(type(item) is str for item in result["success_stream"])
    assert result["state"]["counts"] == [1, 0, 0]
    assert result["state"]["previous"] == 21 and clock.calls == 2
    assert writer.rows == [("R1_admission", "INTENT_ONLY")]
    # Emission/admission/dispatch intent never establishes returned native entry.
    assert "execution" not in result and "provider_entry" not in result


def test_F12_writer_callback_advances_clock_at_operative_gate():
    clock, writer = MutableClock(20), CapturingWriter()
    writer.on_write = lambda label, value: setattr(clock, "now", 10 + WINDOW)
    result = SavedAdmission(_source()).attempt(clock=clock, writer=writer)
    assert clock.samples == [20, 10 + WINDOW]
    assert result["emitted"] == (ROW,) and result["admitted"] is False
    assert result["dispatch_allowed"] is False and result["state"]["counts"] == [0, 0, 0]


@pytest.mark.parametrize("sample", [10 + WINDOW, 19, RuntimeError("tick failure")], ids=["expiry", "backward", "error"])
def test_HYI08_001_historical_mixed_output_static_counterexample(sample):
    source = BEFORE.read_text(encoding="utf-8-sig")
    with pytest.raises(SourceContractError):
        SavedAdmission(source)  # default never accepts mixed evidence/control
    result = SavedAdmission(source, historical=True).attempt(
        clock=ScriptedClock([20, sample]), writer=CapturingWriter())
    assert result["admitted"] is False
    assert result["success_stream"] == (ROW, False)
    assert powershell_success_truth(result["success_stream"]) is True
    assert result["dispatch_allowed"] is True  # modeled static historical bypass
    assert result["emitted"] == ()  # condition swallowed evidence
    assert result["state"]["counts"] == [1, 0, 0]


@pytest.mark.parametrize("objects,expected", [
    ([], False), ([False], False), ([True], True), ([""], False),
    ([ROW], True), ([ROW, False], True), ([False, False], True),
], ids=["empty", "false", "true", "emptystr", "row", "rowfalse", "twofalse"])
def test_HYI08_001_bounded_success_stream_truth(objects, expected):
    assert powershell_success_truth(objects) is expected
    with pytest.raises(SourceContractError):
        powershell_success_truth([None])


def test_HYI08_002_post_writer_gate_removal_is_rejected_with_comment_retained():
    mutated = _change_post_gate(_source(), "")
    assert "# Recheck AFTER admission writer" in mutated
    with pytest.raises(SourceContractError, match="admission program"):
        SavedAdmission(mutated)


def test_HYI08_002_post_writer_gate_inversion_changes_dispatch():
    mutated = _change_post_gate(_source(), "if ((Check-LocalClock)) { return }")
    original = SavedAdmission(_source()).attempt(clock=ScriptedClock([20, 10+WINDOW]), writer=CapturingWriter())
    changed = SavedAdmission(mutated).attempt(clock=ScriptedClock([20, 10+WINDOW]), writer=CapturingWriter())
    assert original["dispatch_allowed"] is False
    assert changed["dispatch_allowed"] is True and changed["state"]["stop"] is True
    valid_but_inverted = SavedAdmission(mutated).attempt(clock=ScriptedClock([20, 21]), writer=CapturingWriter())
    assert valid_but_inverted["dispatch_allowed"] is False


def test_HYI08_002_caller_gate_inversion_changes_dispatch_independently_of_output():
    source = _replace_once(_source(), "if (-not $script:readAdmitted) {", "if ($script:readAdmitted) {")
    denied = SavedAdmission(source).attempt(clock=ScriptedClock([20, 10+WINDOW]), writer=CapturingWriter())
    assert denied["admitted"] is False and denied["dispatch_allowed"] is True
    assert denied["emitted"] == (ROW,)
    admitted = SavedAdmission(source).attempt(clock=ScriptedClock([20, 21]), writer=CapturingWriter())
    assert admitted["admitted"] is True and admitted["dispatch_allowed"] is False
    assert admitted["emitted"] == (ROW,)


@pytest.mark.parametrize("replacement", [
    "$captured = @(Enter-Read $step $index)",
    "if (-not (Enter-Read $step $index)) { return }",
    "[void](Enter-Read $step $index)",
    "Enter-Read $step $index | Out-Null",
], ids=["array", "conditional", "void", "pipe"])
def test_HYI08_002_output_capture_or_discard_is_rejected(replacement):
    mutated = _replace_once(_source(), "\n        Enter-Read $step $index\n", "\n        " + replacement + "\n")
    with pytest.raises(SourceContractError, match="caller"):
        SavedAdmission(mutated)


def test_F13_caller_reset_prevents_stale_true_on_next_denial():
    adapter = SavedAdmission(_source())
    state = adapter.state()
    first = adapter.attempt(state=state, clock=ScriptedClock([20, 21]), writer=CapturingWriter())
    assert first["state"]["readAdmitted"] is True
    # Prior result validation/advancement is established input, not modeled here.
    state["next"] = "R2"
    second = adapter.attempt(step="R2", index=1, state=state,
                             clock=ScriptedClock([state["deadline"]]), writer=CapturingWriter())
    assert second["state"]["readAdmitted"] is False
    assert second["dispatch_allowed"] is False and second["emitted"] == ()
    assert second["state"]["counts"] == [1, 0, 0]


@pytest.mark.parametrize("replacement", ["", "$script:readAdmitted = $true", "Enter-Read $step $index\n        $script:readAdmitted = $false"], ids=["remove", "true", "aftercall"])
def test_HYI08_002_missing_or_reordered_reset_is_rejected(replacement):
    before = "$script:readAdmitted = $false\n        Enter-Read $step $index"
    after = (replacement + "\n        Enter-Read $step $index") if replacement != "Enter-Read $step $index\n        $script:readAdmitted = $false" else replacement
    with pytest.raises(SourceContractError, match="caller"):
        SavedAdmission(_replace_once(_source(), before, after))


@pytest.mark.parametrize("rows,fail,expected_rows", [(5, True, 6), (64, False, 64)], ids=["outputfault", "row64"])
def test_F10_F11_T5_local_writer_fault_denies_without_retry_or_second_clock(rows, fail, expected_rows):
    adapter = SavedAdmission(_source())
    clock, writer = ScriptedClock([20, 21]), CapturingWriter()
    writer.fail = fail
    result = adapter.attempt(state=adapter.state(rows=rows), clock=clock, writer=writer)
    _assert_denied(result, clock, writer, reason="LOCAL_WRITER_ERROR", calls=1, emitted=())
    assert result["state"]["rows"] == expected_rows
    assert result["state"]["writerOk"] is False
    assert result["state"]["primaryError"] == "LOCAL_WRITER_ERROR"
    assert result["state"]["overall"] == "ERROR"
    with pytest.raises(SourceContractError, match="unreachable"):
        adapter.attempt(step="R2", index=1, state=result["state"], clock=clock, writer=writer)


def test_F10_row63_admission_is_final_budgeted_row():
    adapter = SavedAdmission(_source())
    result = adapter.attempt(state=adapter.state(rows=63), clock=ScriptedClock([20, 21]), writer=CapturingWriter())
    assert result["state"]["rows"] == 64
    assert result["dispatch_allowed"] is True and result["emitted"] == (ROW,)


def test_F11_local_writer_fault_retains_existing_primary_error():
    adapter = SavedAdmission(_source())
    state, writer = adapter.state(), CapturingWriter()
    # Established prior primary error; normally stop already prevents admission.
    # Exercise the helper's first-error preservation with supplied local state.
    state.update(primaryError="FIRST", primaryCategory="Selected", primaryCode="123", overall="ERROR")
    writer.fail = True
    result = adapter.attempt(state=state, clock=ScriptedClock([20, 21]), writer=writer)
    assert result["state"]["primaryError"] == "FIRST"
    assert result["state"]["primaryCategory"] == "Selected" and result["state"]["primaryCode"] == "123"
    assert result["state"]["secondaryError"] == "LOCAL_WRITER_ERROR"
    assert result["dispatch_allowed"] is False and result["emitted"] == ()


@pytest.mark.parametrize("patch,reason", [
    ({"identity": "wrong"}, "LOCAL_STATE_ERROR"),
    ({"next": "R2"}, "LOCAL_STATE_ERROR"),
    ({"counts": [1, 0, 0]}, "LOCAL_STATE_ERROR"),
    ({"stop": True}, "LOCAL_DENIED"),
    ({"writerOk": False}, "LOCAL_DENIED"),
    ({"priorOk": False}, "LOCAL_DENIED"),
], ids=["identity", "order", "count", "stop", "writer", "outcome"])
def test_F01_F08_F13_local_state_denies_before_clock_and_output(patch, reason):
    adapter = SavedAdmission(_source())
    state, clock, writer = adapter.state(), ScriptedClock([20, 21]), CapturingWriter()
    state.update(patch)
    counts = list(state["counts"])
    result = adapter.attempt(state=state, clock=clock, writer=writer)
    assert result["dispatch_allowed"] is False and result["emitted"] == ()
    assert result["state"]["stopReason"] == reason
    assert result["state"]["counts"] == counts and clock.calls == 0 and writer.rows == []


@pytest.mark.parametrize("statement", ["return", "return $true", "throw 'BYPASS'", "Write-Output 'BYPASS'", "$script:readAdmitted = $true"], ids=["return", "true", "throw", "output", "assign"])
def test_HYI08_002_extra_admission_statements_fail_closed(statement):
    source = _change_function(_source(), "Enter-Read", lambda body: "\n    " + statement + "\n" + body)
    with pytest.raises(SourceContractError, match="admission program"):
        SavedAdmission(source)


@pytest.mark.parametrize("statement", ["return 'ALLOW'", "throw 'BYPASS'", "Write-Output 'ALLOW'", "$now = 1"], ids=["return", "throw", "output", "assign"])
def test_HYI08_002_extra_predicate_statements_fail_closed(statement):
    source = _change_function(_source(), "Test-ClockValue", lambda body: "\n    " + statement + "\n" + body)
    with pytest.raises(SourceContractError):
        SavedPredicates(source).decision("Test-ClockValue", now=20, p0=10, previous=10, deadline=10+WINDOW)
    with pytest.raises(SourceContractError):
        SavedAdmission(source)


@pytest.mark.parametrize("name", ["Set-FirstError", "Check-LocalClock", "Write-ScalarRow"], ids=["error", "clock", "writer"])
def test_HYI08_002_unsupported_support_body_fails_closed(name):
    source = _change_function(_source(), name, lambda body: "\n    return\n" + body)
    with pytest.raises(SourceContractError, match="support body"):
        SavedAdmission(source)


def test_HYI08_002_dispatch_before_admission_or_extra_caller_return_fails_closed():
    source = _source()
    for statement in ("return", "throw 'BYPASS'", "$script:counts[0]++"):
        changed = _replace_once(source, "$step = $steps[$index]", "$step = $steps[$index]\n        " + statement)
        with pytest.raises(SourceContractError, match="caller"):
            SavedAdmission(changed)


def test_HYI08_002_unreachable_unsupported_predicate_condition_is_rejected():
    source = _change_function(_source(), "Test-ClockValue", lambda body: body.replace("$now -ge $deadline", "$true -or __import__('os')"))
    # Even a first-branch return must not hide unsupported later source syntax.
    with pytest.raises(SourceContractError):
        SavedPredicates(source).decision("Test-ClockValue", now=None, p0=10, previous=10, deadline=10+WINDOW)


def test_HYI08_002_writer_gate_inversion_changes_fault_control():
    source = _change_function(_source(), "Enter-Read", lambda body: body.replace("-not $script:writerOk -or $script:stop", "$script:writerOk -and -not $script:stop"))
    good_clock, good_writer = ScriptedClock([20, 21]), CapturingWriter()
    good = SavedAdmission(source).attempt(clock=good_clock, writer=good_writer)
    assert good["dispatch_allowed"] is False and good_clock.calls == 1
    fault_writer = CapturingWriter()
    fault_writer.fail = True
    fault_clock = ScriptedClock([20, 21])
    fault = SavedAdmission(source).attempt(clock=fault_clock, writer=fault_writer)
    assert fault["dispatch_allowed"] is True and fault_clock.calls == 2
    assert fault["state"]["writerOk"] is False and fault["emitted"] == ()


@pytest.mark.parametrize("mode", ["joined", "splitreturn", "interpolated", "uncased"], ids=["joined", "splitreturn", "interpolated", "uncased"])
def test_HYI08_002_unsupported_statement_or_comparison_semantics_fail_closed(mode):
    source = _source()
    if mode == "joined":
        source = _replace_once(source, "$script:readAdmitted = $false\n        Enter-Read $step $index", "$script:readAdmitted = $false Enter-Read $step $index")
    elif mode == "splitreturn":
        source = _change_function(source, "Test-ClockValue", lambda body: body.replace("return 'ALLOW'", "return\n    'ALLOW'"))
    elif mode == "interpolated":
        source = _change_function(source, "Test-ReadAdmission", lambda body: body.replace("'HYPERV-READINESS-001/r3/one'", '"$script:fixedIdentity"'))
    else:
        source = _change_function(source, "Test-ReadAdmission", lambda body: body.replace("-cne 'HYPERV-READINESS-001/r3/one'", "-ne 'HYPERV-READINESS-001/r3/one'"))
    with pytest.raises(SourceContractError):
        SavedAdmission(source)


def test_HYI08_002_callback_state_mutation_or_reentry_fails_closed():
    adapter = SavedAdmission(_source())
    state, writer = adapter.state(), CapturingWriter()
    writer.on_write = lambda label, value: state.update(stop=True)
    with pytest.raises(SourceContractError, match="mutated"):
        adapter.attempt(state=state, clock=ScriptedClock([20, 21]), writer=writer)
    writer = CapturingWriter()
    writer.on_write = lambda label, value: adapter.attempt(clock=ScriptedClock([20, 21]), writer=CapturingWriter())
    with pytest.raises(SourceContractError, match="reentrant"):
        adapter.attempt(clock=ScriptedClock([20, 21]), writer=writer)


def test_HYI08_002_exact_mixed_writer_clause_fails_closed_before_lowering():
    # Isolated r5 counterexample: writerOk=true/stop=false/clock20-21 would
    # allow under PS ((true or false) and false), but deny under Python
    # (true or (false and false)). Never silently admit that grammar.
    clause = "$script:writerOk -or $script:stop -and $false"
    with pytest.raises(SourceContractError, match="mixed -and/-or"):
        _translate(clause)
    source = _change_function(_source(), "Enter-Read", lambda body: _replace_once(
        body, "-not $script:writerOk -or $script:stop", clause))
    # The operative constructor must reject before any admission evaluation,
    # output callback, clock sampling or dispatch-intent increment is possible.
    with pytest.raises(SourceContractError, match="mixed -and/-or"):
        SavedAdmission(source)


@pytest.mark.parametrize("clause", [
    "$script:writerOk -and $script:stop -or $true",
    "($script:writerOk -or $script:stop) -and $false",
    "$script:writerOk -or ($script:stop -and $false)",
    "-not ($script:writerOk -or ($script:stop -and $false))",
    "$script:writerOk -OR $script:stop -AnD $false",
], ids=["reverse", "leftgroup", "rightgroup", "nestednot", "case"])
def test_HYI08_002_mixed_logical_family_is_rejected_in_every_group(clause):
    # Explicitly grouped mixed expressions are deliberately outside this small
    # grammar too; no parenthesis shape may bypass pre-lowering rejection.
    with pytest.raises(SourceContractError, match="mixed -and/-or"):
        _translate(clause)
    source = _change_function(_source(), "Enter-Read", lambda body: _replace_once(
        body, "-not $script:writerOk -or $script:stop", clause))
    with pytest.raises(SourceContractError, match="mixed -and/-or"):
        SavedAdmission(source)


@pytest.mark.parametrize("clause,dispatch,clock_calls", [
    ("(-not $script:writerOk) -or ($script:stop -or $false)", True, 2),
    ("($script:writerOk -or $script:stop) -or $false", False, 1),
    ("$script:writerOk -and (-not $script:stop -and $true)", False, 1),
    ("($script:writerOk -and $script:stop) -and $true", True, 2),
], ids=["orallow", "ordeny", "anddeny", "andallow"])
def test_HYI08_002_single_logical_family_nested_writer_conditions_preserved(clause, dispatch, clock_calls):
    source = _change_function(_source(), "Enter-Read", lambda body: _replace_once(
        body, "-not $script:writerOk -or $script:stop", clause))
    clock, writer = ScriptedClock([20, 21]), CapturingWriter()
    result = SavedAdmission(source).attempt(clock=clock, writer=writer)
    assert result["admitted"] is dispatch and result["dispatch_allowed"] is dispatch
    assert result["state"]["readAdmitted"] is dispatch
    assert result["state"]["counts"] == ([1, 0, 0] if dispatch else [0, 0, 0])
    assert result["state"]["callerStopped"] is (not dispatch)
    assert result["state"]["writerOk"] is True and result["state"]["stop"] is False
    assert result["emitted"] == result["success_stream"] == (ROW,)
    assert writer.rows == [("R1_admission", "INTENT_ONLY")]
    assert clock.calls == clock_calls
