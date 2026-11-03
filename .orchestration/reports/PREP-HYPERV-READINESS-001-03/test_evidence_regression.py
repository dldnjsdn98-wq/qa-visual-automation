"""Lane B r4 regressions, authored NOT_RUN under static correction authority.

Self-contained: no module fixtures, file reads, source adapter or host access.
These exercise the pure policy API, not JS/PS/runtime qualification. Integration
must collect these through the fixed main target; authoring is not collection.
"""

import json

import pytest

import readiness_policy as policy


SAFE = 2**53 - 1
RAW_EDGE = 983_040 - 32_768


def _selected(step):
    return {"R1": {"Name": "vmms", "Status": "Running"},
            "R2": {"Name": "Msvm_VirtualSystemManagementService", "Namespace": "root/virtualization/v2"},
            "R3": [{"Name": "vmms"}]}[step]


def _events():
    return [event for step in policy.STEPS for event in (
        {"actor": "E", "event": "actual_entry", "step": step, "provenance": "VISIBLE_SELECTED_RETURN"},
        {"actor": "E", "event": "complete", "step": step, "outcome": "OBSERVED", "value": _selected(step)},
    )]


def _record(**updates):
    record = {"overall": "OBSERVED", "events": _events(),
              "counts": {"C": {"launch": 1, "input": 0, "poll": 0}}}
    record.update(updates)
    return record


def _publish(record, raw="", summary=65_536):
    encoded = policy.serialize_evidence(record, raw, summary)
    document = json.loads(encoded)
    evidence = document["evidence"]
    assert evidence["evidence_bytes"] == len(encoded)
    assert evidence["aggregate_bytes"] == len(encoded) + summary
    assert evidence["summary_bytes"] == summary
    assert len(encoded) <= 983_040 and len(encoded) + summary <= 1_048_576
    assert evidence["published_event_count"] == len(document["events"]) <= 64
    assert (evidence["returned_visible_event_count"] + evidence["generated_event_count"]
            == evidence["published_event_count"] + evidence["omitted_events"])
    assert document["provider_stop"] == document["full_domain_stop"] == "UNKNOWN"
    assert evidence["upstream_capture"] == "UNKNOWN"
    return document


@pytest.mark.parametrize("session,accepted", [
    (SAFE, True), (float(SAFE), True), (1, True), (1.0, True),
    (SAFE + 1, False), (float(SAFE + 1), False),
    (-SAFE, False), (-SAFE - 1, False), (0, False), (-0.0, False),
    (True, False), (False, False), (None, False), ("1", False),
    (1.5, False), (float("inf"), False), (float("nan"), False),
], ids=["safe-edge", "safe-edge-number", "one", "integral-number", "edge-plus-one",
        "unsafe-number", "negative-safe", "negative-unsafe", "zero", "negative-zero",
        "true", "false", "null", "string", "fraction", "infinity", "nan"])
def test_F05_F13_session_Number_safe_integer_domain(session, accepted):
    calls = []
    controller = policy.ControllerModel(dispatch=lambda kind, args: calls.append((kind, args)))
    controller.launch().response({"session_id": session}, 30_000)
    assert controller.counts == {"launch": 1, "input": int(accepted), "poll": 0}
    assert controller.no_session is (not accepted)
    assert controller.primary_error is None
    if accepted:
        assert controller.session_id == int(session)
        assert calls[-1] == ("input", {"session_id": int(session), "chars": "\u0003",
                                      "yield_time_ms": 250, "max_output_tokens": 2000})
    else:
        assert controller.session_id is None and controller.stop and controller.timer_settled
    controller.timer(90_000).overflow().launch()
    assert controller.counts["input"] == int(accepted) and controller.counts["poll"] == 0


@pytest.mark.parametrize("exit_value,kind", [
    (SAFE, "exit"), (-SAFE, "exit"), (0, "exit"), (0.0, "exit"), (1.0, "exit"),
    (SAFE + 1, "invalid"), (-SAFE - 1, "invalid"), (float(SAFE + 1), "invalid"),
    (True, "invalid"), (False, "invalid"), (1.5, "invalid"), ("0", "invalid"),
    (float("inf"), "invalid"), (float("nan"), "invalid"), (None, "missing"),
], ids=["safe-positive", "safe-negative", "zero", "zero-number", "one-number", "unsafe-positive",
        "unsafe-negative", "unsafe-number", "true", "false", "fraction", "string",
        "infinity", "nan", "null"])
@pytest.mark.parametrize("channel", ["launch", "input"])
def test_F07_exit_Number_safe_integer_domain_and_missing_exit(channel, exit_value, kind):
    controller = policy.ControllerModel().launch()
    reply = {"exit_code": exit_value, "session_id": SAFE}
    if channel == "launch":
        controller.response(reply, 30_000)
    else:
        controller.response({"session_id": SAFE}, 30_000).input_response(reply)
    expected_inputs = 1 if channel == "input" or kind == "missing" else 0
    assert controller.counts == {"launch": 1, "input": expected_inputs, "poll": 0}
    if kind == "exit":
        assert controller.exit_code == int(exit_value)
        assert controller.transport_status == "COMMAND_EXIT_OBSERVED"
        assert (controller.primary_error is None) == (exit_value == 0)
    elif kind == "invalid":
        assert controller.exit_code is None
        assert controller.primary_error["code"] == "INVALID_EXIT_CODE"
        assert controller.transport_status == "STOP_UNCONFIRMED"
    else:
        assert controller.exit_code is None and controller.primary_error is None
    if channel == "input":
        assert controller.input_response_ok and controller.cancel_status == "CANCEL_INPUT_SENT"
    controller.timer(90_000).overflow().launch().input_response({"exit_code": 0})
    assert controller.counts["input"] == expected_inputs


@pytest.mark.parametrize("channel", ["launch", "input"])
@pytest.mark.parametrize("error_fields", [{"error": ""}, {"error": 0}, {"error": False}, {"isError": True}],
                         ids=["empty-error", "zero-error", "false-error", "isError"])
def test_F07_explicit_tool_error_precedes_exit_and_session_validation(channel, error_fields):
    controller = policy.ControllerModel().launch()
    reply = dict(error_fields, exit_code=SAFE + 1, session_id=SAFE + 1)
    if channel == "launch":
        controller.response(reply, 30_000)
    else:
        controller.response({"session_id": SAFE}, 30_000).input_response(reply)
    assert controller.primary_error["code"] == ("LAUNCH_TOOL_ERROR" if channel == "launch" else "INPUT_TOOL_ERROR")
    assert controller.exit_code is None and not controller.no_session
    assert controller.counts["input"] == int(channel == "input")
    assert controller.stop and controller.timer_settled
    if channel == "input":
        assert controller.cancel_status == "CANCEL_INPUT_FAILED" and not controller.input_response_ok


def test_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure():
    controller = policy.ControllerModel().launch().response(
        {"exit_code": 0, "session_id": SAFE + 1, "error": None, "isError": False}, 30_000)
    assert controller.exit_code == 0 and controller.primary_error is None
    assert controller.session_id is None and not controller.no_session
    assert controller.counts == {"launch": 1, "input": 0, "poll": 0}


@pytest.mark.parametrize("step,value", [
    ("R1", None), ("R1", {}), ("R1", {"Name": "vmms"}),
    ("R1", {"Name": "wrong", "Status": "Running"}),
    ("R1", {"Name": "vmms", "Status": True}),
    ("R1", {"Name": "vmms", "Status": ""}),
    ("R1", {"Name": "vmms", "Status": "x" * 257}),
    ("R1", {"Name": "vmms", "Status": "Running", "Extra": "unselected"}),
    ("R2", None), ("R2", {"Name": "Msvm_VirtualSystemManagementService"}),
    ("R2", {"Name": 1, "Namespace": "root/virtualization/v2"}),
    ("R2", {"Name": "Msvm_VirtualSystemManagementService", "Namespace": "wrong"}),
    ("R3", None), ("R3", []), ("R3", [{"Name": "vmms"}] * 2),
    ("R3", {"Name": "vmms"}), ("R3", [{}]), ("R3", [{"Name": False}]),
    ("R3", [{"Name": "other"}]), ("R3", [{"Name": "vmms", "Extra": "unselected"}]),
], ids=["r1-null", "r1-empty", "r1-status-missing", "r1-name", "r1-type", "r1-empty-status",
        "r1-257", "r1-extra", "r2-null", "r2-namespace-missing", "r2-type", "r2-namespace",
        "r3-null", "r3-zero", "r3-two", "r3-not-list", "r3-name-missing", "r3-type", "r3-name", "r3-extra"])
def test_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED(step, value):
    events = _events()
    next(e for e in events if e.get("step") == step and e["event"] == "complete")["value"] = value
    reads = policy.project_reads(events)
    assert reads[step]["execution"] == "START_OBSERVED" and reads[step]["count"] == 1
    assert reads[step]["outcome"] == "UNKNOWN" and reads[step]["value"] is None
    assert reads[step]["reason"] == "MISSING_OR_INVALID_SELECTED_VALUE"
    document = _publish(_record(events=events))
    assert document["overall"] == "NOT_ESTABLISHED"
    assert document["reads"][step] == reads[step]
    assert document["counts"]["P"][step] == 1


def test_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal():
    events = _events()
    del events[1]["value"]
    assert _publish(_record(events=events))["reads"]["R1"]["outcome"] == "UNKNOWN"
    assert _publish(_record())["overall"] == "OBSERVED"
    events = _events()
    events[1]["value"]["Status"] = "Stopped"
    document = _publish(_record(events=events))
    assert document["reads"]["R1"]["outcome"] == "OBSERVED"
    assert document["reads"]["R1"]["value"]["Status"] == "Stopped"
    assert document["overall"] == "NOT_ESTABLISHED"


@pytest.mark.parametrize("entry_present", [False, True])
@pytest.mark.parametrize("order", ["error-first", "error-last"])
def test_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict(entry_present, order):
    primary = {"error_id": "SelectedFailure", "category": "PermissionDenied", "code": "5"}
    error = {"actor": "E", "event": "complete", "step": "R1", "outcome": "ERROR", "error": primary}
    malformed = {"actor": "E", "event": "complete", "step": "R1", "outcome": "OBSERVED"}
    denial = {"actor": "E", "event": "no_start", "step": "R1"}
    events = ([{"actor": "E", "event": "actual_entry", "step": "R1"}] if entry_present else [])
    events += [error, malformed, denial] if order == "error-first" else [malformed, denial, error]
    document = _publish(_record(events=events))
    assert document["overall"] == "ERROR" and document["primary_error"] == primary
    assert document["reads"]["R1"]["outcome"] == "ERROR"
    assert document["reads"]["R1"]["error"] == primary
    if entry_present:
        assert document["reads"]["R1"]["execution"] == "UNKNOWN"
        assert document["counts"]["P"]["R1"] is None


@pytest.mark.parametrize("input_count", [63, 64, 65])
@pytest.mark.parametrize("clip_raw", [False, True])
def test_F10_common64_event_cap_counts_generated_publication_and_omission(input_count, clip_raw):
    events = _events() + [{"actor": "C", "event": "sample", "ordinal": n} for n in range(input_count - 6)]
    document = _publish(_record(events=events), "x" * (RAW_EDGE + 1) if clip_raw else "small")
    evidence = document["evidence"]
    generated = 2 if clip_raw else 1
    expected_loss = input_count + generated - 64
    assert evidence["generated_event_count"] == generated
    assert evidence["omitted_events"] == expected_loss
    assert evidence["event_prefix_only"] is (expected_loss > 0)
    assert document["events"][:64 - generated] == events[:64 - generated]
    assert document["events"][64 - generated]["event"] == "publication_accounting"
    assert evidence["omitted_returned_raw_bytes"] == int(clip_raw)
    if clip_raw:
        assert document["events"][-1]["event"] == "raw_prefix_omission"
    if expected_loss or clip_raw:
        assert evidence["completeness"] == "EVIDENCE_INCOMPLETE"
        assert evidence["omitted"] and document["overall"] == "NOT_ESTABLISHED"
    else:
        assert evidence["completeness"] == "RETURNED_RECORDS_COMPLETE" and document["overall"] == "OBSERVED"


@pytest.mark.parametrize("clip_raw", [False, True])
def test_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix(clip_raw):
    primary = {"error_id": "FirstSelectedFailure", "code": "5"}
    events = [{"actor": "C", "event": "sample", "ordinal": n} for n in range(63)]
    events += [{"actor": "E", "event": "actual_entry", "step": "R1"},
               {"actor": "E", "event": "complete", "step": "R1", "outcome": "ERROR", "error": primary},
               {"actor": "E", "event": "complete", "step": "R1", "outcome": "OBSERVED", "value": _selected("R1")}]
    document = _publish(_record(events=events), "x" * (RAW_EDGE + 1) if clip_raw else "")
    assert all(e["event"] not in ("actual_entry", "complete") for e in document["events"])
    assert document["overall"] == "ERROR" and document["primary_error"] == primary
    assert document["reads"]["R1"]["outcome"] == "ERROR"
    assert document["reads"]["R1"]["execution"] == "START_OBSERVED"
    assert document["counts"]["P"]["R1"] == 1
    assert document["evidence"]["omitted_events"] == 3 + int(clip_raw)


def test_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded():
    events = [{"actor": "P", "event": "complete", "step": "R1", "outcome": "ERROR", "visible": False}]
    document = _publish(_record(events=events))
    assert document["overall"] == "NOT_ESTABLISHED" and document["primary_error"] is None
    assert document["evidence"]["returned_visible_event_count"] == 0
    assert _publish(_record(overall="ERROR", events=[]))["overall"] == "ERROR"


@pytest.mark.parametrize("clip_raw", [False, True])
def test_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes(clip_raw):
    raw = "x" * (RAW_EDGE + int(clip_raw))
    prior = {"source_total_bytes": len(raw) + 100, "omitted_bytes": 100,
             "completeness": "EVIDENCE_INCOMPLETE", "omitted": True}
    document = _publish(_record(evidence=prior), raw)
    evidence = document["evidence"]
    assert evidence["source_total_bytes"] == len(raw) + 100
    assert evidence["prior_omitted_bytes"] == 100
    assert evidence["omitted_returned_raw_bytes"] == int(clip_raw)
    assert evidence["omitted_bytes"] == 100 + int(clip_raw)
    assert evidence["omitted_bytes_scope"] == "SUPPLIED_SOURCE_DOMAIN"
    assert evidence["omitted_returned_raw_bytes_scope"] == "CURRENT_RETURNED_RAW_PREFIX"
    assert evidence["completeness"] == "EVIDENCE_INCOMPLETE"
    if clip_raw:
        assert document["events"][-1]["omitted_bytes"] == 101
        assert document["events"][-1]["omitted_returned_raw_bytes"] == 1


def test_F10_known_returned_domain_no_prior_omission_still_reports_one_byte():
    document = _publish(_record(), "x" * (RAW_EDGE + 1))
    evidence = document["evidence"]
    assert evidence["source_total_bytes"] == RAW_EDGE + 1
    assert evidence["prior_omitted_bytes"] == 0
    assert evidence["omitted_bytes"] == evidence["omitted_returned_raw_bytes"] == 1
    assert evidence["source_total_scope"] == evidence["omitted_bytes_scope"] == "RETURNED_RAW_ONLY"


@pytest.mark.parametrize("prior", [
    {"source_total_bytes": None, "omitted_bytes": 100, "completeness": "EVIDENCE_INCOMPLETE"},
    {"source_total_bytes": None, "omitted_bytes": None},
    {"omitted_bytes": 100, "omitted": True},
    {"completeness": "EVIDENCE_INCOMPLETE", "truncated": True},
    {"omitted_bytes": None},
], ids=["unknown-total-known-loss", "unknown-total-unknown-loss", "unscoped-known-loss",
        "prefix-without-total", "unknown-loss-without-total"])
def test_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known(prior):
    document = _publish(_record(evidence=prior), "x" * (RAW_EDGE + 1))
    evidence = document["evidence"]
    assert evidence["source_total_bytes"] is None and evidence["omitted_bytes"] is None
    assert evidence["source_total_scope"] == evidence["omitted_bytes_scope"] == "UNKNOWN_SOURCE_DOMAIN"
    assert evidence["prior_omitted_bytes"] == prior.get("omitted_bytes")
    assert evidence["omitted_returned_raw_bytes"] == 1
    assert document["events"][-1]["omitted_bytes"] is None
    assert document["events"][-1]["omitted_returned_raw_bytes"] == 1
    assert evidence["completeness"] == "EVIDENCE_INCOMPLETE"


@pytest.mark.parametrize("prior", [
    {"source_total_bytes": -1}, {"source_total_bytes": True}, {"source_total_bytes": "1"},
    {"source_total_bytes": 1}, {"source_total_bytes": 5, "omitted_bytes": 0},
    {"omitted_bytes": -1}, {"omitted_bytes": True}, {"omitted_bytes": 1.0},
], ids=["negative-total", "boolean-total", "string-total", "total-below-returned",
        "inconsistent-loss", "negative-loss", "boolean-loss", "noninteger-loss"])
def test_F10_malformed_or_contradictory_omission_accounting_fails_closed(prior):
    with pytest.raises(policy.PolicyError) as error:
        policy.serialize_evidence(_record(evidence=prior), "abc")
    assert error.value.code == "OMISSION_ACCOUNTING_ERROR"


@pytest.mark.parametrize("unit", ['"', "\\", "\x00", "한", "\U0001f600", "\ud800"],
                         ids=["quote", "backslash", "nul", "korean", "astral", "lone-surrogate"])
def test_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON(unit):
    cost = len(json.dumps(unit, ensure_ascii=True, separators=(",", ":"))) - 2
    raw = unit * (RAW_EDGE // cost + 1)
    source_bytes = len(raw.encode("utf-8", "surrogatepass"))
    prior = {"source_total_bytes": source_bytes + 100, "omitted_bytes": 100,
             "completeness": "EVIDENCE_INCOMPLETE"}
    document = _publish(_record(evidence=prior), raw)
    retained = document["raw"]
    loss = source_bytes - len(retained.encode("utf-8", "surrogatepass"))
    assert raw.startswith(retained) and loss > 0
    assert document["evidence"]["omitted_returned_raw_bytes"] == loss
    assert document["evidence"]["omitted_bytes"] == 100 + loss
    assert document["overall"] == "NOT_ESTABLISHED"


def test_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible():
    # With seven serialized bytes remaining only the high unit would fit.
    raw = "x" * (RAW_EDGE - 7) + "\ud83d\ude00"
    document = _publish(_record(), raw)
    assert document["raw"] == "x" * (RAW_EDGE - 7)
    assert document["evidence"]["raw_encoding"] == "utf-8-surrogatepass"
    assert document["evidence"]["omitted_returned_raw_bytes"] == 6
    assert document["evidence"]["omitted_bytes"] == 6
    raw_bytes = b"x" * (RAW_EDGE - 1) + b"\xff"
    document = _publish(_record(), raw_bytes)
    assert raw_bytes.startswith(document["raw"].encode("latin-1"))
    assert document["evidence"]["raw_encoding"] == "latin-1-byte-map"
    assert document["evidence"]["omitted_returned_raw_bytes"] == 1


def test_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles():
    with pytest.raises(policy.PolicyError) as error:
        policy.serialize_evidence(_record(), "", 65_537)
    assert error.value.code == "SUMMARY_BUDGET_OVERFLOW"
    with pytest.raises(policy.PolicyError) as error:
        policy.serialize_evidence(_record(extra="x" * 32_769), "")
    assert error.value.code == "METADATA_BUDGET_OVERFLOW"
    with pytest.raises(policy.PolicyError):
        policy.serialize_evidence(_record(events=[{"actor": "native", "event": "entry"}]), "")


def test_F10_r5_isolated_prior_event_loss_cannot_become_complete_without_new_loss():
    # Exactly the HYI08-005 counterexample; no redundant incomplete/raw marker.
    prior = {"source_total_bytes": 3, "event_prefix_only": True, "omitted_events": 1}
    record = _record(evidence=prior)
    assert len(record["events"]) == 6 and record["overall"] == "OBSERVED"
    assert record["counts"] == {"C": {"launch": 1, "input": 0, "poll": 0}}
    document = _publish(record, raw="abc", summary=0)
    evidence = document["evidence"]
    assert document["overall"] == "NOT_ESTABLISHED"
    assert evidence["completeness"] == "EVIDENCE_INCOMPLETE"
    assert evidence["prior_event_prefix_only"] and evidence["prior_omitted_events"] == 1
    assert evidence["prior_event_count_scope"] == "SUPPLIED_PRIOR_EVENT_LOSS"
    assert evidence["event_count_scope"] == "CURRENT_VISIBLE_INPUT_AND_GENERATED_PUBLICATION"
    assert evidence["returned_visible_event_count"] == 6
    assert evidence["generated_event_count"] == 1 and evidence["published_event_count"] == 7
    assert evidence["omitted_events"] == 0 and not evidence["event_prefix_only"]
    assert evidence["omitted_returned_raw_bytes"] == 0 and not evidence["raw_prefix_only"]
    assert document["raw"] == "abc" and record["evidence"] == prior
    # Bounded invariant: serializing the returned evidence again must not erase
    # the carried loss now that its current counters legitimately report zero.
    repeated = _publish(document, raw="abc", summary=0)
    assert repeated["overall"] == "NOT_ESTABLISHED"
    assert repeated["evidence"]["completeness"] == "EVIDENCE_INCOMPLETE"
    assert repeated["evidence"]["prior_omitted_events"] == 1
    assert repeated["evidence"]["prior_event_prefix_only"]
    assert repeated["evidence"]["omitted_events"] == 0


def test_F10_r5_isolated_raw_prefix_with_zero_source_loss_fails_closed():
    # Exactly the HYI08-006 counterexample; no redundant event/loss marker.
    prior = {"source_total_bytes": 3, "raw_prefix_only": True}
    record = _record(evidence=prior)
    assert len(record["events"]) == 6 and record["overall"] == "OBSERVED"
    assert record["counts"] == {"C": {"launch": 1, "input": 0, "poll": 0}}
    with pytest.raises(policy.PolicyError) as error:
        policy.serialize_evidence(record, raw="abc", summary_bytes=0)
    assert error.value.code == "OMISSION_ACCOUNTING_ERROR"
    assert record["evidence"] == prior
