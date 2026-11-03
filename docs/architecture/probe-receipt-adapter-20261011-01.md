# Fake probe snapshot to runtime reader: minimal adapter contract

Prepared 2026-10-11; final submission 2026-10-12 Asia/Seoul. ARCH-OCR-001 /02, revision `prototype-probe-receipt-adapter-20261011-01`, **READY_FOR_REVIEW**. Requested gpt-6.1-sol/high; actual unverified. Contract ID `ocr31210-fake-probe-receipt-adapter-v1-20261011-01`.

This delta connects the accepted supervisor and reader in an explicit fake test path only. Default construction does nothing. No existing contract, dependency source, registry/profile, guard/collector, public API or live capability changes. PM routes this new pinned delta to08, adopts accepted bytes, then claims05's separate adapter/test files.02 does not activate either owner or self-accept. Future actual factories remain unbound.

## 1. Boundaries and fixed request

Dependencies: `worker/ocr/preparation_windows_binding.py` (27063 bytes/SHA256 `9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be`) and `worker/ocr/preparation_probe_supervisor.py` (31356/`06d742e281e59697950d337411053c3d5c872bd37ad5e53e864bf71b7b44b728`). Final08 supervisor acceptance is SOURCE+FAKE only. Do not reopen that acceptance or run its consumed trials. No indispensable dependency modification was identified; the new adapter/witness/outer wrapper can be separate source.

The existing reader's runner.run result has exactly eight keys: `request, stdout, exit_code, ownership, termination, output_complete, elapsed_ms, error_code`. It has no provenance/session slot. Supervisor snapshots contain provenance but no session token. Consequently neither a bare snapshot dictionary nor an eight-key receipt is a public integration result or an authenticated observation.

For a valid cycle (the existing `[a-z0-9][a-z0-9._-]{0,63}` grammar), exact request is the existing `runtime_request(cycle)`: request_id `windows-precreate-runtime:<cycle>`, executable `C:/Dev/qa-visual-automation/.venv/Scripts/python.exe`, argv exactly `[executable, "-I", "-S", "-c", PROBE_CODE]`, cwd `C:/Dev/qa-visual-automation`, timeout_ms5000 and max_output_bytes4096. PROBE_CODE is the unchanged literal in the pinned two dependencies. Compare exact typed dictionaries/list/values, not a prefix, alternate command or path normalization. `bool` is not an integer. Validate the full request before any fake driving or reader consumption.

## 2. Separate fake bridge and fresh frames

05 can provide a small disabled adapter with `collect_fake(cycle_id=None, max_polls=1)` and one private receipt converter/sealed runner. With no services, return DISABLED before consulting parameters or dependencies: zero begin/poll/reader/native/clock calls. Explicit services must be the new exact fake bridge type, configured solely with the accepted ProbeSupervisor and its exact FakeSupervisorServices using test-owned inert API/clock/lock callbacks. No native constructor/factory, subprocess, OS clock, host collector or production transport can be substituted by a boolean/environment/CLI switch. This is a trusted test seam, not a hostile-Python sandbox or proof that arbitrary injected Python is harmless.

The bridge supplies the missing session witness without modifying supervisor snapshots or reading `_session` or native handles. A small fake API wrapper records the returned opaque token from the one `new_session(cycle, request)` call and the exact cycle/request passed to it; the supervisor continues to validate its own operation receipts. Keep that object identity in the bridge. A token is not a PID/handle/session string, and equal-looking tokens are not identical. No caller-created witness is accepted by the integrated path. A pure converter's literal fake inputs may model the witness for tests but confer no authority.

```text
Frame = {ordinal: int, operation: BEGIN | POLL,
         session: opaque_token | null, snapshot: detached_supervisor_snapshot}
Witness = bridge-owned {cycle_id, request, session, last_ordinal,
                       prior_snapshot, consumed, poll_count}
```

The bridge emits ordinal0 directly from its sole begin(cycle) return, then ordinal1..max_polls directly from successive poll(cycle) returns. It attaches the captured token to the same synchronous return before passing it to the converter. Do not issue an extra snapshot() call to relabel an old return, cache an earlier COMPLETE, reuse a caller ordinal as a freshness claim, or inspect/adopt another session. No time-based physical freshness is claimed. Fake freshness means these local same-call identity/ordinal bindings only.

Before begin, validate enabled seam type, cycle, max_polls integer1..512 and exact request. The bridge instance has a one-use latch, consumed before begin; an exception or failed begin does not reset it. Repeated collect returns ADAPTER_CONSUMED with no further seam call. If new_session did not return a token, return SESSION_UNCONFIRMED, retain existing fake diagnostics and do not poll/consume a receipt.

For each frame upon delivery, check its provenance and structure, then exact snapshot cycle/request and bridge witness cycle/request, then token identity, then expected ordinal/operation. A missing/replaced/null token cannot establish session binding. Sequence must not skip/repeat; after terminal outcome no more frames are requested or adopted. The detached prior history/observations must be prefixes of the new histories; retained stdout must extend its prior bytes, and elapsed_ms must not decrease. Equal elapsed values/empty chunks are permitted. An unchanged replayed frame does not acquire freshness from a newly supplied ordinal: a POLL return must extend history by exactly one final `observe`, or be a terminal refusal with a new issue. Otherwise reject SNAPSHOT_STALE. A later invalidation cannot be replaced by earlier confirmation.

No automatic cancel, terminate, release, retry, reset, sleep/wait loop, background work or second child. The only integrated driver calls are one fake begin and up to max_polls fake polls. Tests can supply literal canceled/closed frames or explicitly perform separate fake lifecycle actions to create boundary fixtures; adapter itself never requests those actions. Held fake resources/state remain held after success as well as failure. A confirmed fake termination does not automatically close a handle or establish current global quiescence.

## 3. Bounded frame validation and stop priority

Use plain detached built-in data, no coercion or filesystem/host lookup. A snapshot has the exact existing keys from ProbeSupervisor._empty; this contract adds none. Validate strings (printable ASCII, identifiers/issues<=160, cycle<=64), exact booleans, nonnegative integer elapsed_ms, stdout bytes<=4096, exit_code null or integer0..2^32-1, and ownership/termination CONFIRMED|UNKNOWN. Cancellation has exactly requested bool, sent NOT_SENT|SENT|UNKNOWN, accepted ACCEPTED|REJECTED|UNKNOWN. Request is the fixed bounded request. Histories/errors<=518 entries and observations<=512; retained observation chunks collectively<=4097 bytes, each record has the existing exact observe fields/types; issues<=64 distinct bounded strings. Detach nested mutable data. This only checks conversion input consistency; it does not replay/requalify the supervisor's native implementation.

Validation is incremental: do not validate future frames after stopping. Default-disabled and already-consumed gates precede frame processing. On each delivered frame, choose the first applicable condition below; preserve bounded supervisor issues/errors in diagnostics without replacing the primary issue. Missing/contradictory fake provenance is checked before the remaining snapshot shape so its loss cannot be hidden by receipt conversion.

| Priority | Primary issue | Rule |
| --- | --- | --- |
| 1 | FAKE_PROVENANCE_LOST | snapshot provenance is not FAKE_JOB_API_TEST_ONLY, missing flags, or live_authority/real_observations is not exactly false |
| 2 | INPUT_INVALID | remaining frame/snapshot basic shape, keys, enums, types or bounds invalid |
| 3 | REQUEST_BINDING_MISMATCH | snapshot or captured cycle/request differs from this invocation's exact request |
| 4 | SESSION_UNCONFIRMED / SESSION_BINDING_MISMATCH | missing captured token / frame token is not captured object |
| 5 | SNAPSHOT_STALE | wrong local ordinal/operation, replay, time/stdout/history/observation regression |
| 6 | CLOSURE_UNCONFIRMED | stage RELEASED, any `close` history, or close/release/observation-after-close issue, even if older output was COMPLETE |
| 7 | CANCELLED | requested=true, sent differs from NOT_SENT, accepted differs from UNKNOWN, any cancel history/issue |
| 8 | TIME_LIMIT | timed_out=true, elapsed_ms>=5000 or TIME_LIMIT issue; no invented extra millisecond |
| 9 | OUTPUT_LIMIT | OUTPUT_LIMIT issue or contradictory attempted sentinel overflow; never forward trimmed output as complete |
| 10 | PROBE_EXIT_NONZERO | exit_code is a nonzero observed fake integer |
| 11 | SUPERVISOR_UNKNOWN | status UNKNOWN, any other issue/error, attempted false, or inconsistent ownership/stage/completion flags |

A clean nonterminal frame has status ACTIVE, attempted/pending=true, ownership CONFIRMED, output_complete=false, no issues/errors and no cancel/close/time-limit markers. Its stage is RUNNING with termination UNKNOWN, or TERMINATED with termination CONFIRMED and latest fake root_exited=true/active_processes0/exit_code0 but eof=false. The latter is the supervisor's normal terminated-but-no-EOF partial state and may still poll. It requests only the next bounded fake poll. Ownership UNKNOWN or setup failure stops; normal running termination UNKNOWN is a provisional frame, not accepted runtime evidence. At the configured final poll, incomplete output yields PARTIAL_RESULT (with no reader call); a complete frame on that last poll can succeed. The poll cap is finite work, not an authenticated wall-clock deadline or a test-attempt grant.

A successful conversion candidate requires status COMPLETE, stage TERMINATED, attempted/pending=true, ownership/termination CONFIRMED, exit_code0, output_complete=true, no issues/errors/cancellation/closure, elapsed_ms<5000, plus a final observation with root_exited=true, active_processes0 and eof=true. If these contradict one another, SUPERVISOR_UNKNOWN; never infer termination from root exit or BOOL cancel alone. This admits only synthetic success and does not strengthen the accepted reader/supervisor.

## 4. Exact private eight-field mapping and reader consumption

For a structurally valid bound frame, the private diagnostic receipt is:

| Receipt key | Mapping |
| --- | --- |
| request | detached copy of the exact invocation request; snapshot request must first match |
| stdout | exact snapshot.stdout bytes, no decoding/concatenated JSON repair/truncation in adapter |
| exit_code | snapshot.exit_code, retaining null/nonzero |
| ownership | snapshot.ownership, no UNKNOWN promotion |
| termination | snapshot.termination, no history-derived promotion |
| output_complete | true only for the eligible successful candidate in section3, otherwise false |
| elapsed_ms | snapshot.elapsed_ms, no reset/clamp or invented freshness |
| error_code | null for eligible success; otherwise most recent nonzero integer winerror in snapshot.errors, or synthetic sentinel -1 if none |

Invalid provenance/shape/binding/freshness produces no eight-field receipt. Other terminal diagnostic receipts remain private fake data, are retained with their provenance-bearing context, and are **not fed to the reader**. No caller can request a bare export or attach a native-looking source_ref. Only after eligible success construct the one-use private sealed runner that returns a detached exact eight-key receipt for the identical request. Its run may be called once; another/wrong request fails with no driving/native fallback.

Then call the unchanged BoundedRuntimeReader.read exactly once, with this sealed runner and source_ref exactly `fake-windows-binding:probe-adapter:<cycle>:runtime`. It alone parses its six-field ASCII JSON and applies its existing bounds, error precedence and runtime matching. Do not add prefix/base_prefix/site-packages fields or turn this into full guard Runtime/collector integration. If its result has invalid shape or a lost/different fake source_ref, stop READER_PROVENANCE_LOST and discard the result. If its issue is non-null (including OUTPUT_INVALID or RUNTIME_MISMATCH), outer status STOPPED with that issue; retain a valid result only inside the tagged fake_reader_result. A synthetic mismatch may therefore have an internal OBSERVED Fact with issue RUNTIME_MISMATCH; it is never current evidence.

## 5. Public outer result, invariant across all outcomes

The outer collect returns only this detached structure, never a receipt or standalone Fact:

```text
{
 adapter_id: "ocr31210-fake-probe-receipt-adapter-v1-20261011-01",
 status: DISABLED | STOPPED | COMPLETE_FAKE_ONLY,
 provenance: "FAKE_PROBE_RECEIPT_ADAPTER_TEST_ONLY",
 live_binding: "UNBOUND", real_observations: false, live_authority: false,
 cycle_id: valid input cycle | null,
 current_quiescence: "UNKNOWN", current_child_termination: "UNKNOWN",
 current_runtime: {state:"UNKNOWN", value:null, source_ref:null},
 issue: null | primary issue string,
 fake_reader_result: null | {
   provenance:"FAKE_PROBE_RECEIPT_ADAPTER_TEST_ONLY",
   real_observations:false, live_authority:false,
   result:<unchanged reader fact/issue/diagnostic result>
 },
 diagnostic: null | {
   supervisor_status, stage, pending, elapsed_ms, stdout_size,
   supervisor_issues, errors
 },
 calls: ["begin", zero or more "poll", optional "reader.read"],
 execute:false, admission:false, cleanup:"NONE", partial_candidate:"KEEP_IF_PRESENT"
}
```

DISABLED has cycle_id=null, issue=null, no fake result/diagnostic/calls. Enabled invalid input stops INPUT_INVALID; invalid services stops SERVICES_INVALID, both with no calls/diagnostics. A consumed instance stops ADAPTER_CONSUMED without more calls. Each result's calls is for that collect invocation, not historical/native/test-run counts. Diagnostics are from the last validated frame; an invalid frame does not replace a validated diagnostic with hostile/unbounded data. No accepted frame means diagnostic=null. Exceptions in explicit bridge begin/poll stop SUPERVISOR_UNKNOWN and are not retried; preserve prior bounded diagnostics.

COMPLETE_FAKE_ONLY requires reader issue=null and an OBSERVED-shaped synthetic result under the tagged nested envelope. Only fake_reader_result.result.fact may be OBSERVED. Every outer current field remains UNKNOWN, including after success, timeout, cancellation or fake confirmed termination/closure. Consumers and artifact writers must require the exact outer schema and invariant fake labels/flags, not unwrap a bare receipt/Fact into current collectors, guard input, admission or a release decision. Dropping that envelope fails provenance validation; it is not an authenticated capability boundary against malicious Python. Keep the eight-key receipt private to its one-call fake runner, not a standalone transferable API.

## 6. Independent literal NOT_RUN oracles

Fix cycle `c1`, captured token S (one inert object), and request R as the exact literal request in section1 for c1; tests copy the accepted PROBE_CODE literal rather than obtain expected results from the converter. Define these literal stdout/value fixtures:

```text
J = b'{"executable":"C:/Dev/qa-visual-automation/.venv/Scripts/python.exe","implementation":"CPython","version":"3.12.10","system":"Windows","machine":"AMD64","pointer_bits":64}'
V = {"executable":"C:/Dev/qa-visual-automation/.venv/Scripts/python.exe",
     "implementation":"CPython", "version":"3.12.10", "system":"Windows",
     "machine":"AMD64", "pointer_bits":64}
Expected success receipt = {request:R, stdout:J, exit_code:0,
 ownership:"CONFIRMED", termination:"CONFIRMED", output_complete:true,
 elapsed_ms:12, error_code:null}
Expected fake reader result = {
 fact:{state:"OBSERVED", value:V, source_ref:"fake-windows-binding:probe-adapter:c1:runtime"},
 issue:null, diagnostic:V}
```

Start with begin frame ordinal0 ACTIVE/RUNNING, exact c1/R/S, elapsed0, empty stdout/observations, confirmed ownership, unknown termination, no issues/errors and setup history `[create_job,create_suspended,assign,resume]`. Normal poll frame ordinal1 adds final observe, elapsed12, stdout J, eof/root_exited true, exit0/active0, status COMPLETE/stage TERMINATED/pending true. All existing snapshot keys/provenance/flags/cancellation use literal valid values. Test expectations are literal outcomes below, not calls to a second copy of production mapping logic. No02 behavioral execution is claimed.

| Case | Fixture change / sequence | Literal expected outcome |
| --- | --- | --- |
| 01 | default adapter, even invalid parameters | DISABLED; calls[]; no fake reader result |
| 02 | enabled invalid cycle or max_polls bool | STOPPED INPUT_INVALID; calls[] |
| 03 | normal begin then poll | COMPLETE_FAKE_ONLY; calls[begin,poll,reader.read]; exact receipt/result above; pending diagnostic true, no release |
| 04 | swap poll request_id to windows-precreate-runtime:c2 or argv[4] | STOPPED REQUEST_BINDING_MISMATCH; no reader |
| 05 | poll token is another object, even equal-looking | STOPPED SESSION_BINDING_MISMATCH; no reader |
| 06 | begin new_session has no token | STOPPED SESSION_UNCONFIRMED; calls[begin] |
| 07 | repeat ordinal0, skip to2, elapsed regression, or unchanged replay with relabeled ordinal1 | STOPPED SNAPSHOT_STALE; no reader |
| 08 | valid poll stdout b'{' with eof=false, termination UNKNOWN; max_polls1 | STOPPED PARTIAL_RESULT; stdout_size1; no reader; retain fake partial state |
| 09 | same valid partial first poll then complete second poll, max_polls2 | COMPLETE_FAKE_ONLY; calls[begin,poll,poll,reader.read]; receipt contains exactly J |
| 10 | poll elapsed5000/timed_out=true/TIME_LIMIT, even exit0/EOF | STOPPED TIME_LIMIT; private receipt elapsed5000/output_completefalse/error-1; no cancel/reader |
| 11 | cancellation requested=true, even accepted and fake termination confirmed | STOPPED CANCELLED; no cancel/release/reader calls by adapter |
| 12 | poll status UNKNOWN/issues[OBSERVE_FAILED], current termination UNKNOWN | STOPPED SUPERVISOR_UNKNOWN; retain issues; never reuse earlier confirmed result |
| 13 | final fake root exited but active_processes1 and termination UNKNOWN | STOPPED PARTIAL_RESULT at cap; no root-only promotion |
| 14 | fresh terminal-refusal frame with a new close issue and close history/stage RELEASED or CLOSE_FAILED, even retained complete stdout | STOPPED CLOSURE_UNCONFIRMED; no close retry/reader |
| 15 | missing/wrong provenance or real_observations=true | STOPPED FAKE_PROVENANCE_LOST; no receipt/reader; current fields UNKNOWN |
| 16 | eligible complete raw stdout b'{' | STOPPED OUTPUT_INVALID from reader; nested UNKNOWN fake Fact; calls[begin,poll,reader.read] |
| 17 | eligible JSON otherwise V but version3.12.14 | STOPPED RUNTIME_MISMATCH; internal OBSERVED only tagged fake result; current_runtime UNKNOWN |
| 18 | reader result loses exact fake source_ref/tag before public return | STOPPED READER_PROVENANCE_LOST; fake_reader_result=null |
| 19 | second collect on consumed bridge | STOPPED ADAPTER_CONSUMED; new calls[]; no retry/reset |
| 20 | timeout and cancel and close markers coexist in a structurally valid fresh terminal-refusal frame with a new issue | STOPPED CLOSURE_UNCONFIRMED by stated priority |
| 21 | complete normal result exactly at configured last poll | COMPLETE_FAKE_ONLY; do not mistake final permitted poll for failure |
| 22 | literal snapshot ownership UNKNOWN/setup failure | STOPPED SUPERVISOR_UNKNOWN (unless absent session gives higher SESSION_UNCONFIRMED); no reader |

For every case assert exact eight-key set where mapping is permitted; no eight-key object for provenance/binding/freshness failure; all outer invariant fields, diagnostic preservation and fake call log; zero native/factory/automaticcancel/release/retry calls. Inspect private mapped failure receipts only inside a fake test envelope. Add bounded size/type and envelope-loss assertions within these cases, not a new general execution policy.05's newly pinned fake test purpose uses necessary1/max2 invocations after activation; old consumed supervisor/binding trials and counts/NB01 remain unchanged.02's oracles, runtime/native/host/DB/API/launcher/installation/model/automation actions are **NOT_RUN/0**. Source+fake acceptance does not establish a physical probe, global termination, profile AVAILABLE, admission, fullQ0 or product acceptance.
