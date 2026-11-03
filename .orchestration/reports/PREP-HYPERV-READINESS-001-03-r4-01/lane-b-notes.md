# Lane B / PREP-HYPERV-READINESS-001 r4 static correction

Requested gpt-6.1-sol/high; actual unverified. Parent's exact reviewed-hash gate
and before snapshots receipt0b78aa reused. Accepted r3 contract unchanged.
This is source delivery for parent integration, not finding closure, independent
acceptance or executable admission. Branch/commit null/null.

Writes only existing03/readiness_policy.py, NEW existing03/test_evidence_regression.py
and this optional r4 note. No main/helper/PS/JS/metadata or historical receipt,
report, invocation, fake-results, map, PM/02/08/product writes. No thread-message
tools or subagents. Static Get-Content/rg reads, Get-FileHash/Get-Item byte/hash
reads and apply_patch edits only; the
initial overbroad rg file search encountered unrelated protected historical temp
directories (access denied/os error5); no retry, bypass or affected edit there.

## Proposed disposition / unchanged public APIs

HYI08-003..006: CORRECTION_PROPOSED, still OPEN pending parent integration,
separately authorized meaningful verification and independent08 adjudication.

- 003: ControllerModel session/exit guards match the safe Number integer domain
  [-9007199254740991,9007199254740991]; session additionally >0. Integral finite
  Python floats model JS Numbers; booleans, fractions, nonfinite, strings and
  unsafe ints fail validation. Error responses still precede numeric validation;
  explicit exit precedes session. Accepted values normalize to int. Existing
  model error code names retained; this is no claim of JS exception-text parity.
- 004: project_reads validates exact existing selected model schemas and scalar
  UTF16 bounds: R1 Name/Status, R2 Name/Namespace, R3 one-element list/Name.
  Missing/malformed success becomes UNKNOWN/value null while usable entry/count1
  remains. Visible ERROR survives success, denial and conflicting entry evidence.
  R1 Stopped remains a selected observation, but cannot establish overall
  OBSERVED. No query or hidden-model observation is synthesized.
- 005: serialize_evidence reserves publication_accounting and, when needed,
  raw_prefix_omission inside MAX_EVENTS=64 (separate from MAX_ROWS=64). First
  source prefix retained; omitted_events/event_prefix_only mark current event
  loss, demoting non-ERROR overall/completeness. Projected reads and primary
  visible ERROR are derived before event clipping and retained in metadata even
  if their source event is dropped. Metadata overflow fails closed.
- 006: omitted_returned_raw_bytes is only this publication's prefix clipping;
  prior_omitted_bytes is prior supplied/derived loss. Known source total gives
  cumulative omitted_bytes, e.g.100+1=101. No-prior returned-domain clipping
  still gives1. Unknown source/unknown prefix keeps source_total_bytes and
  omitted_bytes null, preserving supplied prior loss separately. Scopes are
  RETURNED_RAW_ONLY, SUPPLIED_SOURCE_DOMAIN or UNKNOWN_SOURCE_DOMAIN; upstream
  capture remains UNKNOWN. Inconsistent/negative/boolean numeric accounting
  raises OMISSION_ACCOUNTING_ERROR. UTF16 pairs are not cut in half. String raw
  uses explicit UTF8-surrogatepass byte accounting; invalid UTF8 bytes use the
  reversible Latin1 byte map. No JS TextEncoder equivalence claim for lone or
  explicitly paired Python surrogate strings.

Public signatures retained: ControllerModel, project_reads(events,
prelaunch_rejected=False), serialize_evidence(record, raw, summary_bytes=0),
fit_publication. Additive constants MAX_EVENTS/MAX_SAFE_INTEGER and evidence
fields described above. Generated omission events carry both cumulative loss
and current returned loss with explicit scopes. Final JSON, decimal byte totals
and summary count toward983040/65536/1048576; no raw sidefile.

## Integration / test exports

No module fixtures. Imports only json, pytest, readiness_policy; all source/raw
size strings are constructed inside tests. Large selected-value parameters have
short explicit IDs; full inputs/assertions retained. Parent can register
test_evidence_regression and alias these exact exports in the fixed main file:

```text
test_F05_F13_session_Number_safe_integer_domain
test_F07_exit_Number_safe_integer_domain_and_missing_exit
test_F07_explicit_tool_error_precedes_exit_and_session_validation
test_F07_explicit_safe_exit_precedes_invalid_session_and_null_error_is_not_failure
test_F09_missing_malformed_selected_values_preserve_entry_and_deny_OBSERVED
test_F09_missing_value_key_valid_values_and_nonrunning_R1_terminal
test_F09_F13_visible_ERROR_survives_malformed_value_denial_and_conflict
test_F10_common64_event_cap_counts_generated_publication_and_omission
test_F10_F13_dropped_visible_primary_ERROR_and_entry_are_preserved_outside_event_prefix
test_F10_F13_hidden_ERROR_is_not_imported_and_visible_overall_ERROR_is_not_downgraded
test_F10_known_prior100_plus_current1_has_separate_cumulative_and_prefix_scopes
test_F10_known_returned_domain_no_prior_omission_still_reports_one_byte
test_F10_unknown_source_total_and_prior_loss_remain_null_with_current_prefix_known
test_F10_malformed_or_contradictory_omission_accounting_fails_closed
test_F10_escaping_UTF8_surrogate_clipping_counts_source_bytes_and_final_JSON
test_F10_explicit_surrogate_pair_not_split_and_invalid_UTF8_bytes_reversible
test_F10_summary_budget_and_metadata_errors_fail_closed_without_sidefiles
```

Expected main assertion adjustments from Lane B: NONE required. In particular,
test_F10_evidence_raw_envelope_exact_and_one_more_includes_JSON_not_char_count
retains omitted_bytes==1; test_F13_serialization_ignores_hidden_model_counts_results_and_errors
retains the lone unchanged publication_accounting event. Optionally strengthen
test_F13_conflicting_entry_does_not_erase_visible_ERROR to assert the read's
outcome ERROR too; its execution UNKNOWN/count null assertions remain valid.
No existing assertion was weakened or edited here.

All17 exported regression functions and every parameter case: NOT_RUN. No
pytest/collection/Python start/import, PS/JS/agent execution, parser/runtime,
host/native/PTY probes, installs/fallback/venv/env/security or GitCommitPush.
Static reads/manual reasoning do not establish syntax/import success or
behavioral PASS. Lane B contains no source adapter or anchor qualification;
actual selected-row JS coupling belongs to Lane C/HYI08-002 and parent binding.
F05/F07/F09/F10/F13 coverage here is authored API-level regression coverage only.
Parent retains current-candidate pins/map/invocation and HYI08-007 attribution
work. No historical USER_REPORTED186 result is imported into r4 PASS.
