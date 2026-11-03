# Lane C / r4 static candidate / NOT_RUN

Same PREP-HYPERV-READINESS-001, requested gpt-6.1-sol/high, actual unverified. New files only: existing03 `agent_source_fake.py`, `test_agent_source_regression.py`, and this note. Accepted r3 unchanged; JS read-only in this lane. No main-test/policy/helper/metadata/PM/02/08/product edits. Branch/commit null/null. No messages or duplicate supports.

Proposed disposition: HYI08-002 **JS part correction submitted for parent integration and independent review**, not CLOSED or executable. The adapter recognizes four complete source productions, not retained string anchors: the SHA256-verified exact reviewed program, with its actual timer continuation guarded, inverted, deleted, or unconditional. It decodes that predicate; all other operative predicates and order belong to the exact literal production. Unknown changes anywhere (including comments/layout beyond LF/CRLF, early exits/throws, added calls, ordering, session/reservation/disarm/await/projection) fail closed before simulation. Only the exact PAYLOAD_SHA256 literal may otherwise vary by 64 hexadecimal digits of either case; payload admission equality remains exact. Other admission pins retain the source's lowercase validHex predicate.

Reference dependency: `.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/before/agent-binding.js.txt.txt`, 20347 bytes, SHA256 `4be8eb83f481f127538d429cd9c5873c775b5314719f1258c6067f62207c08de`. Static Get-FileHash/Get-Item matched this parent snapshot. Adapter accepts its original bytes explicitly and verifies both size and digest before decoding. Parent HYI08-007 candidate/map must bind both new Python files and this reference dependency, as well as current JS and its revised payload pin. No historical receipt is a corrected behavioral result.

API: `AgentSourceAdapter(source: str, reviewed_bytes: bytes).run(Scenario(...)) -> Result`. `decode_program(...) -> Program(payload_sha256, timer_predicate)`; `Program.requests_after_gate(bool)` exposes the decoded continuation predicate. Scenario fields: required `admission`, `initial`; optional `input_response=None`, `initial_at_ms=10000`, `attempt_reserved=False`, `tools_available=True`, `timers_available=True`, `arm_failure=None`, `launch_failure=None`, `input_failure=None`, `clear_failure=None`, `reenter_at_input_dispatch=False`. Launch/input failures substitute rejected promises with ASCII thrown strings; arm/clear failures substitute synchronous ASCII throws. Result fields: `record`, `trace`, `attempt_reserved`, `timer_settled`, `pending_promises`, `timer_callback_pending`. A settled gate after failed clear does NOT establish timer termination; that callback remains separately visible. No real store/tool/promise/timer exists in this adapter.

Restricted domain: two plain ASCII tool-response samples <=1MiB each, <=4096 LF/CRLF lines, no ANSI/OSC/lone CR; ASCII decoded scalar strings; null/bool/finite integer-valued Numbers within safe edge+1, bounded plain containers. Noninteger metadata, Unicode/UTF16 escaping, custom objects/getters/proxies/thenables, arbitrary scheduler races and source outside the four productions raise UnsupportedScenario/UnsupportedSource. Logical offsets >=30000 choose timer callback before initial response; no real ordering/latency proof. The false-ready continuation test is explicitly a predicate-entry counterexample, not a reachable original-program schedule claim. Raw overflow is derived from the bounded record's serialized ASCII bytes, not an injected overflow flag. Row and event limits remain separate. No hidden payload/local-writer trace is imported: returned R1 prefix plus missing selected/terminal/no-start rows preserves R2/R3 UNKNOWN. Actual PS writer/control qualification belongs to Lane A.

Tests have no required pytest fixtures and can be registered as function aliases in the fixed main module; keep their parametrization marks. Large source/raw/mutant inputs have short explicit IDs or are constructed inside tests. Exact exports (33 source function declarations, not a collected/runtime test count):

```text
test_F01_agent_lane_reference_is_exact_not_current_source_authority
test_F01_agent_lane_parent_payload_pin_only_change_is_supported_and_gated
test_F01_agent_lane_pin_declaration_must_be_valid64hex
test_F01_agent_lane_uppercase_payload_pin_preserves_exact_payload_guard
test_F01_agent_lane_admission_rejects_before_attempt_reservation
test_T1_agent_lane_missing_route_or_existing_reservation_denies
test_F03_agent_lane_actual_timer_branch_mutation_changes_call_trace
test_F13_agent_lane_guard_deletion_differs_at_false_continuation_state
test_HYI08_002_agent_lane_unknown_control_mutations_fail_closed
test_HYI08_002_agent_lane_reordering_reservation_not_just_anchor_presence_is_rejected
test_F02_T5_agent_lane_explicit_exit_precedes_owned_session_even_late
test_F07_agent_lane_invalid_explicit_exit_is_error_before_any_input
test_F05_agent_lane_no_owned_safe_positive_initial_session_means_no_input
test_F13_agent_lane_only_owned_initial_session_used_reservation_before_dispatch
test_F07_agent_lane_initial_tool_errors_have_precedence_and_no_successors
test_F07_agent_lane_error_response_beats_exit_zero_session_and_apparent_rows
test_F07_agent_lane_input_error_response_consumes_reservation_without_capture
test_F06_F07_agent_lane_rejected_promises_are_consumed_and_lifetime_awaited
test_F13_agent_lane_disarm_throw_still_settles_gate_without_claiming_timer_clear
test_F06_F07_agent_lane_input_exit_response_preserves_transport_and_error
test_F03_F11_agent_lane_early_overflow_uses_same_reservation_and_awaits_input
test_F11_agent_lane_payload_error_suppresses_overflow_input_and_preserves_primary
test_F09_agent_lane_complete_selected_records_project_without_readiness_claim
test_F09_agent_lane_missing_selected_row_preserves_entry_but_downgrades_outcome
test_F09_agent_lane_inconsistent_selected_values_cannot_support_observed_terminal
test_F09_agent_lane_missing_bound_or_terminal_rows_fail_evidence_projection
test_F13_agent_lane_admission_intent_and_exit_do_not_supply_actual_entry
test_T5_F11_agent_lane_local_writer_omission_does_not_invent_hidden_no_start
test_T4_agent_lane_not_run_requires_returned_denial_fields
test_F11_agent_lane_visible_primary_error_survives_missing_rows_and_event_loss
test_F09_F10_agent_lane_invalid_selected_scalar_remains_unknown
test_F10_agent_lane_duplicate_and_row65_do_not_restore_evidence_complete
test_agent_lane_unsupported_scenario_values_fail_closed
```

Actual actions: static named source/data reads, manual semantic comparison, source edits, snapshot digest/size check, textual export listing. Initial broad `rg --files .orchestration` returned access-denied for unrelated historical report directories; no attempt to read/retry/bypass those directories. Later reads used explicit assigned inputs. Truncated aggregate text outputs were reread in bounded named excerpts. No Python start/import/AST/collection/pytest, owner JS/PS/agent/parser/runtime/host/native/PTY probe, install/fallback/env/security change or GitCommitPush. ALL new behavioral assertions and execution attribution remain NOT_RUN/UNKNOWN. Parent integration, meaningful separately authorized pure verification, and independent08 disposition remain necessary; no lane result claims actual routing, management entry, cancellation effect, provider stop or acceptance.
