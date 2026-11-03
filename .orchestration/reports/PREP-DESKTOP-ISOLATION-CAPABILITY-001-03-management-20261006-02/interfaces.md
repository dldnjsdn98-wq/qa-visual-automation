# Correction interfaces and exclusive ownership

2026-10-06. STATIC CORRECTION ONLY, management-implementation-20261006-02.
Effective accepted contract remains r1+r2, input/observation /3, rejection /1.
Parent and A/B/C: difficulty high, requested gpt-6.1-sol/high, actual unverified.
No imports, AST, compile, parser/source evaluation, tests/harness/runtime or host
probes may be performed during authoring. Behavioral assertions are NOT_RUN.
Named source retention is authoring, not operational fixture-copy authority.

Parent owns shared.py, validation.py, core.py, test_validation.py, test_core.py,
ledger.py, test_ledger.py and publication metadata/report/handoff. A owns only
observation.py and test_observation.py. B owns only control.py/test_control.py.
C owns only run_fake.py/fixtures.py/contract-fixtures.json. No shared writes while
supports are active. Read only named project inputs; no broad orchestration scan.

All tests expose run_tests(check). check(case_id, expected, callable_actual)
compares the entire returned object with expected, with unique IDs. No support
runs tests, sends role messages, creates agents, or changes shared state.

Shared utc_order(stamp) returns a precision-preserving comparable UTC tuple,
accepting Z/+00:00, preserving all supplied fractional digits. Invalid stamps
raise ValueError. No clock sampling. validation._time wraps this as _Invalid.
Existing validate_operation_result(result,envelope,operation_id) performs typed
structural/reference checks; core.evaluate_operation(request,result,envelope)
returns (canonical_result,aggregate,incomplete), preserving supplied facts and
recomputing comparisons/reasons/provenance. observation may use these helpers
to verify canonical operation claims, without invoking run_model.

Controller.returned(operation_id,now,error=None) -> bool: True only if a unique
outstanding entry is accepted at a nonregressing stamp before seal. Rejected
returns record existing bounded errors and return False. An accepted overdue
return records missed OWNED 30s cancellation before clearing pending. Parent
consumes this acceptance signal before any append/usable/publication effect.

Selected synthetic guest: guest={mode: EXISTING_STOPPED_GUEST, subjectRef: selected
target, configurationRef: qualification id}; qualification kind QUALIFICATION,
role GUEST_CONFIGURATION, subjectRef same target, QUALIFIED status, sourceRef
to matching qualified source, coverageKeys include effectiveConfiguration,
channelCoverage,lifecycleCoverage. Required source coverage and references
remain strict. No real-only N2/N3 discovery is required.

Runner binds current correction manifest c1db4db71fde34246cd28523ae075dbd2697cf9e6773e11a02e431218a4b6303,
10586 bytes / 55 inputs / 800847 input bytes / 811433 packet bytes. It wires
test_observation.run_tests(check), exact all-nine P01 equality and full positive
retained observer/guest/management oracles. Post-test hashes are metadata, not
preexecution binding. No wrapper, user command or execution authority authored.

Supports return changed paths, authored oracle IDs and static checks/limits.
Parent integrates only at safe completion and closes supports. Independent08
review remains required; source corrections do not close findings by themselves.
