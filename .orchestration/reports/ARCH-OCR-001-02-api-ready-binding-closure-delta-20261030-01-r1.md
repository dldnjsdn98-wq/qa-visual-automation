# ARCH-OCR-001 /02 - binding/closure r1: two contract corrections

2026-10-30 Asia/Seoul. Revision api-ready-binding-closure-delta-20261030-01-r1.
READY_FOR_MATCHING_DELTA_REVIEW, DESIGN_ONLY; neither finding self-accepted.
Root C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified. PM Astra/medium; temporary policies expired. Branch/commit null/null.
Original thread01a06f38-6916-7d00-998d-649ed5482d43; PM01a06f36-8c18-7e01-8783-34f726415b9b.

This amends ONLY BIND-CALLBACK-01/P1 and BIND-FINISH-01/P2 of the original binding plan. These contracts replace its direct completion/error mapping and simple final-cleanup delegation; other sections retain their original scope. Original submission and08 review remain immutable. Four proposed03 files, parent protocol2 behavior, historical closure policy and all other boundaries remain as submitted.

## Inputs and retained scope

Whole-read/hash matched08 CHANGES_REQUESTED DESIGN_ONLY:
.orchestration/{reports,handoffs}/REVIEW-OCR-001-08-api-ready-binding-closure-delta-20261030-01.md:
report14458/8d4085750303964eded026dcd6c7f5de8dc0a8d7fd6233ce62bcfbc37c8d254f;
handoff5091/3bebea523b49260dbe732475504e1f8831334cab914c2c1c9062af1c5693eb1f.

Original02 pair .orchestration/{reports,handoffs}/ARCH-OCR-001-02-api-ready-binding-closure-delta-20261025-01.md remains10523/81a38df820f8b4c38e82daa8df8f497abd8aa58feb339a86f7d57baf66a35472 and4237/664ca3572a97c47e22b93a283a7cefb96309c0f5ae808d6168f7eacdeb286c03.
r1 gate source17566/757d0f35144e3bafb4f09bdb753e1086afcb8d79e443f558fab7f0e83894ed5b; r2 decision source3437/e3dd336d8901e46cb455511de18478e5ee88cb85263275862f039d23901aae25. Definitions read as text, never imported/evaluated.

03 proposal still ONLY:
- backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py
- backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1
- tests/backend/test_prototype_ready_runtime_binding_delta.py
- backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1
plus its own new evidence/pair. No04/05 files; PM alone edits shared4. No accepted r1/r2 source changes, clone, general runner, real entry, old test replay or new runtime authority.

## BIND-CALLBACK-01: operation ownership, not an unconditional finish callback

All reservations below are binding-local; wire53 gains no keys. Keep strong object references for identity, not integer id() alone. A bounded operation table retains retired execution-context identities for this one-request/one-checkout lifetime; no recycling a context into a fresh operation. Generation numbers only increase; never reset to admit another attempt.

Each operation token contains binding identity, phase, operation generation, raw identity when available, SQLAlchemy connection identity, connection-record/checkout generation and, for SQL, execution-context plus cursor identities. A token also records whether its matching gate.sql begin returned SUCCESS. Token equality is identity/phase/generation equality, not equality of user-supplied values.

Phases include CONNECT_VERIFY_HANDOFF, CHECKOUT, SQL_BEGIN, SQL_ACTIVE, SQL_COMPLETING, CHECKIN, MANAGED_IDLE and FINALIZING. A reservation exists before releasing the gate lock for a base call. No other callback may steal or clear it during that gap.

Begin/completion algorithm:
1. Under the shared gate lock, require matching raw/checkout ownership, idle operation phase and open finalization admission. Reserve a new token in SQL_BEGIN before calling anything. Attach a successful token to its execution context only AFTER gate.sql returns normally. A rejected second before-callback cannot replace/remove A's token, even if it reuses A's context.
2. Release locks, then call gate.sql(raw, many=actual_many, allowed=eligibility(actual_statement)). many must be the observed exact bool; statement must be an observed string. Eligibility retains the current bounded SELECT/SHOW prefix rule and statement-count limit. Pass actual many=True as True for rejection; never substitute False or allowed=True. Unknown/malformed arguments reject before base/foreign work. This is the retained read-only envelope, not a new general SQL parser.
3. Reacquire and revalidate token/generation. Normal return marks begin_success and SQL_ACTIVE. If begin raises, its wrapper may retire ONLY that unsuccessful reservation after the base call returned; it NEVER calls sql_finished. If base busy/ownership is unexpectedly inconsistent, quarantine as UNKNOWN without forcing it clear.
4. After-cursor or SQL-error may complete ONLY an attached successful token with the same raw, SQLAlchemy connection, checkout generation, execution context and cursor. An error uses its actual execution_context/connection and that context's cursor; missing/unverifiable identity is uncorrelated, not a guessed match. Atomically reserve SQL_COMPLETING so exactly one after/error wins.
5. Release locks, call gate.sql_finished(failed=observed_matched_error), then reacquire/revalidate and retire that token. Only this path releases that SQL busy. Unexpected failure during completion leaves ownership/quiescence UNKNOWN; no speculative second completion. A later duplicate is rejected.

Error routing:
- CONNECT_VERIFY_HANDOFF is owned by the wrapper around gate.connect. Only its own returned call can retire that binding reservation; the accepted gate handles connector/auth/proof/handoff failure and its owner close. handle_error with no matching begun SQL token must not call sql_finished.
- Rejected before, duplicate/late after, non-SQL error, mismatched raw/context/generation or disposal error may latch failure/uncorrelated-UNKNOWN, but never release another phase. Preserve an existing first DBfailure; an unknown non-DB/lifecycle error must not invent a specific driver diagnosis.
- A known SQL failure latches SQL_RAISED only through the matched completion rule. Failure recording takes the same gate lock; use a binding-local non-DB failure latch where r1 mark excludes failure. Do not overwrite an earlier failure or mask an unknown state with a successful later callback.
- A checkout lease is tied to the one raw plus connection_record and monotonically assigned checkout generation. Checkin requires this same lease, no SQL/connect reservation and no finalization/disposal in progress. Reserve CHECKIN, release locks for gate.checked_in(raw), and publish checked-in only after exact successful return/revalidation. Duplicate, premature or mismatched checkin does not call the base method, clear busy or grant cleanup.

Lock rule: shared reservation/state updates are atomic under the existing nonreentrant gate lock. NEVER call lock-taking gate methods, driver properties, callbacks, socket functions, dispose or any foreign code while holding it. Reservation remains owned while locks are released, then publication revalidates the same token. Do not directly clear base _busy in adapter exception handlers.

Finalization admission uses the short control lock described next. Where both locks are needed, order is control -> gate, never reverse; release both before a base/foreign call. Ordinary operation completion needs only the gate lock. No method recursively reacquires that lock.

## BIND-FINISH-01: monotonic finalization and one dispose reservation

Add binding-local finish state OPEN -> CLAIMED -> TERMINAL, a dispose reservation/entered/result slot and an immutable published outcome slot. These are NOT new wire keys and close_attempts is NOT a dispose counter.

A short control mutex atomically claims finish once. It is not held during gate/foreign work. Admission checks/reservations take control -> gate together briefly so a new begin cannot race past the claim. Completion of an already owned operation can still settle its own token, but cannot reset finish or republish a terminal result.

The existing proposed finish_observation entry owns this finish_once contract; there is no second independently callable finalizer.

finish_once behavior:
- First call claims irreversibly BEFORE trying the gate lock. Reentry/concurrent repeat sees CLAIMED: no foreign work; return non-authoritative pending/UNKNOWN (childnull) unless a terminal immutable outcome is already published.
- If gate lock cannot be obtained nonblockingly, terminalize NO_VALID_SNAPSHOT with childnull/acceptedfalse/lifecyclefalse/healthUNKNOWN. No r1 record may be fabricated from defaults or unlocked fields. The control outcome can be stored under its own mutex without the gate lock. Repeat never retries lock acquisition or disposal.
- If an operation/request is active, ownership unresolved, SQL completion pending, an existing checkout is not safely checked in or shutdown unconfirmed, terminalize DEFERRED_UNKNOWN. No dispose/explicit close/listener close. If a valid locked snapshot can be obtained through the accepted snapshot path after releasing locks, it may preserve observed partial health with UNKNOWN completion; otherwise childnull. No implicit later finish retry even if that work subsequently ends.
- If quiescent prerequisites are confirmed, reserve FINALIZING and the single disposal decision under locks, then release locks. Call gate.outer_cleanup with a guarded dispose callback AT MOST ONCE. Record separately reservation, actual callback entry and observed result; base may decline disposal (no handle/prior explicit close/deferred). A prior explicit close never creates a new dispose right.
- Guarded callback permits one foreign dispose entry only. Reentry sees CLAIMED/FINALIZING and cannot start it again. Preserve returned-open/raised/observation-error as failure/UNKNOWN. Never call explicit raw.close as fallback. No second outer_cleanup even when its first result is deferred, lock-unavailable or raised.
- After success/failure, finish owns only the still-safe listener/storage observations below, then freezes one detached r2 public outcome. Any ownership mismatch or publication-lock failure yields childnull UNKNOWN, not reconstructed success. Terminal repeat returns a detached copy of the SAME published outcome with no callbacks/metadata reads/close/dispose. No terminal UNKNOWN is upgraded.
- Once terminal, reject new begins and ignore stale/rejected releases. Record late violations only as binding-local diagnostics; do not mutate the already published historical outcome or start cleanup. Existing genuine owners may finish their pending work after a deferred publication; that is not a second finalization.

No shared locks are held across gate.outer_cleanup, its foreign dispose, socket.close/fileno, storage probes, accepted snapshot/resolver calls or injected hooks. Before public commit revalidate generation/phase and freeze admission. If intervening state prevents a consistent result, terminal UNKNOWN rather than retry. This adds adapter idempotence without changing accepted r1 cleanup or protocol53.

## Final field ownership missing from legacy observe

No prefilled final flags. Each value below requires an actual observation from its owning boundary, or a controlled fake of that same boundary:

| Fields | Sole evidence owner |
| --- | --- |
| config_confirmed / engine_target_confirmed / repository_head_confirmed | Existing fixed-target/settings/engine/repository setup checks through injected setup seams; false if not observed. No real setup calls in this design/fake scope. |
| socket_bound | Binding's injected exclusive bind result, verified owned endpoint; never inferred from response. |
| storage_absent_before / storage_absent_after | Injected bounded no-link path/absence observations before setup and after safe final work, preserving dedicated storage and root boundary. Failure/unknown keeps flag false and failure latched. |
| lifespan/startup/response/client/server/transports/loop and timeouts | Original observe through scoped fake I/O/server seam, with locked record adapter. Ownership of these flags stays with their actual callbacks/completion observations. |
| connection_checked_in / connection_closed / engine_disposed and DB enums/counters | Accepted gate plus the correlated adapter above; dispose returning alone cannot invent handle closure. |
| listener_closed | Binding final owner, not observe: reserve one listener-close attempt; only after owned server/transports are confirmed stopped (or setup proves no server ever started), with no unresolved operation. Call owned socket.close once and observe fileno==-1. Raised close/property/unknown ownership leaves false/failure. Never close someone else's listener. |
| stage | Setup owns ENV/RUNTIME/SETTINGS/IMPORT/BIND; observe owns STARTUP/REQUEST; finish records SHUTDOWN. COMPLETE only by final owner after all required observations and operation/finalization/dispose results are coherent. |

Dispose failure does not authorize another dispose. If server/listener safety is independently confirmed, the first finalizer may still make its single reserved listener-close observation after DB disposal failure; it must publish failure overall. Deferred/lock-unavailable finalization performs no such foreign action.

For COMPLETE, form a detached candidate with stage COMPLETE ONLY after all positive prerequisites are genuinely observed, no failure/timeout/unknown remains and all operation tokens are settled. Require the accepted r2 complete decision on that candidate, then commit the stage under ownership/generation revalidation. Otherwise retain the real last stage (normally SHUTDOWN) and partial/UNKNOWN outcome. No new field values are filled to make the validator pass.

## Minimum focused fake conditions; all NOT_RUN here

Use the same proposed validate-binding-fake.ps1 and focused pytest child from the original plan. Pure in-process PS parent assertions remain sufficient; no old matrices/nine exit processes or native/app/DB/HTTP probes.

Install the ACTUAL new callbacks into a fake event registry. Drive fake app/socket/server plus scoped asyncio client/clock/read/write operations through legacy observe and the locked adapter. Restore substituted functions after each case; unmatched socket/network/driver/thread/process calls trap. Fixed synthetic setup/storage/bind observations are function results checked by the new glue, not assignments to final record.

Required new cases:
1. Matched before/after and matched SQL error: correct actual many/statement/raw passed; exactly one owned completion, SQL error first-failure retained.
2. SQL A pending; reject B before then invoke B error, duplicate/stale A after and mismatched/premature checkin. None releases A or allows dispose/close. Only A's first matched completion retires it; duplicate after remains inert.
3. Error/after during CONNECT_VERIFY_HANDOFF, SQL_BEGIN rejection and FINALIZING; wrong raw/context/cursor/checkout-generation and many=True/invalid/read-only-ineligible statement. No unconditional sql_finished; first failure preserved, unresolved cleanup deferred.
4. Repeat finish after success and reenter from dispose: foreign dispose<=1, explicit close not added, listener close<=1; all repeated complete public outcomes equal the immutable first terminal result.
5. Repeat finish after dispose raise/returned-open, busy/deferred and injected lock-unavailable: zero additional calls, no UNKNOWN upgrade; unavailable-lock childnull is not a fabricated53-key record.
6. Drive setup failure, listener-close exception/fileno failure, storage-after unknown, normal observed shutdown and missing final prerequisite. Stage COMPLETE only on fully observed successful path; parent compares full child/all four outcomes.

These are glue-specific counterexamples, not a new acceptance of the underlying gate. Necessary1/max2 per fixed new purpose only after PM exact fake activation; stop after sufficientPASS. Fixed inputs/commands/env/process counts/termination/result evidence remain required. The53-key resolver/parent full/partial/UNKNOWN and separate exit-layer conditions of the original plan remain unchanged.

## Residual scope, evidence and handoff checkpoint

02 addressed both findings in design;08 closure verdict is pending. No actual callback implementation, fake run or concurrency measurement is claimed. Historical actual01 remains CONSUMED/closureUNKNOWN; unchanged check49 rejects it; actual02 NOT_AUTHORIZED/readinessFAIL/Phase3BLOCKED. No query, supplementary-evidence override, new path or grant can bypass it. CALLER-REAL and real binding/termination remain unqualified.

Actual work: source/data-only named reads, current pins, liveAGENTS/02/template and bounded shared4 identifiers; finite destination ancestry/absence. Initial combined display truncated; direct gate/role and long-chat rule reads filled the needed portions. No source edit/import/compile/parser/test/Python/native/HTTPDB/host/process/credential operation, install/delete/ACL/security/commit/push/deploy. Only this NEW r1 report/handoff. Shared4 and prior submissions/reviews untouched.

AGENTS26260/d3e029a6eb589fd91cdf8e90f0e87471d6bd1f7c69e741b640f1e201072d0e73. Keep this owned MD checkpoint with exact paths/pins, completed design, pending08 review ->PM adoption ->exact03 implementation/fake activation, all NOT_RUN and consumed rights above. Current thread has no running product process. No new chat/helper or simultaneous writer is needed; if later handoff becomes necessary, whole-read/update this MD first, stop original writer at a safe boundary and let PM update registry/watch targets. Delivery, review closure and implementation/runtime activation stay distinct.
