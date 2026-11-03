# REVIEW-OCR-001 — API_READY diagnostic design delta

2026-10-25 Asia/Seoul. Existing Reviewer08; root C:/Dev/qa-visual-automation. Difficulty high/requested gpt-6.1-sol/high, actual unverified. PM Astra/medium unchanged. Branch/commit null/null; not queried. This completes the interrupted diagnostic-design review, not a new or duplicate review.

## Verdict and implementation disposition

**CHANGES_REQUESTED — diagnostic design only**, for DIAG-SNAP-01 and DIAG-EXIT-01 below. The six-field direction, same-owner close discipline, client-handle-only closure meaning and preservation of the predecessor guard are sound. Two boundary contracts still need an explicit fail-closed resolution.

PM can assign a bounded implementation that incorporates these corrections directly with its focused fake evidence and matching submission. A separate long design revision or extra user approval question is NOT required by this review. The as-written snapshot fallback and bare exit-forwarding template are not approved for adoption. This review itself authorizes neither implementation nor tests.

Unchanged: actual01 CONSUMED/readiness FAIL/DB completion UNKNOWN; actual02 NOT_AUTHORIZED; final Phase3 review BLOCKED. New diagnostics or fake PASS cannot recover missing actual01 facts, establish old DB cleanup, reset grants or authorize runtime.

## Reused evidence and interrupted verification

The owner's design was successfully read in the prior review segment, including full numbered report2a088e and matching handoff. PM independently whole-read/pinned:

- .orchestration/reports/BACKEND-OCR-001-03-api-ready-diagnostic-design-20261024-01.md —16934bytes/SHA256fb9a3242e1589500fa455c91ec31fef971298a28866f92d867123187b9683f51.
- Matching handoff —4233bytes/SHA256b0b392f0fbc3545ad4f6e2ea9ffe8c789ee408415b20be719de02db6884bb483.

These are PM-verified input pins, NOT a newly completed Reviewer hash audit. Prior successful reads of live AGENTS/08/TEMPLATE/shared-state excerpts and relevant source lines f6fd39 are reused; latest user-provided replacement AGENTS applies now. No fresh live-file verification is claimed on this resume. The expired10/23 model/autonomy expansion is not continued; ordinary valid10/18 scope remains. Model expiry is not a reason to restart completed support/reviews.

Reused accepted failure review:
.orchestration/reports/REVIEW-OCR-001-08-api-ready-actual-01-20261024-01.md15678/f991570cb2c6ccec5d468275e3089cbde84bfad430f8445ba27054ca6118a157 and handoff6347/a87514d576a7fdce80ae3fff066f2a32f7dac365b2d62a01a4d86a7e3b0a3279. Its outcome is not reopened. Peirce's completed source-only exit analysis is input, not independent acceptance; no helper was spawned/restarted here.

The intended twelve-file Read-DiagPin check did NOT complete. PM directly verified original command exec-2f009b42-a2ce-475d-a493-6478d05dc08a:
status failed; exitCode -1073741502; duration0; output empty; no permission-denial text.
Observed category: process-start environment failure; precise cause UNKNOWN. It is not established as an approval/ACL failure or model-capability problem. That bundle was not repeated, no alternate runtime/environment diagnosis was used, and its planned hashes are NOT marked PASS. Own-pair readback/bytes/hash, if obtainable through one independent narrow publication check, are supplied separately in delivery; no twelve-input stability seal is claimed.

## DIAG-SNAP-01 [P1] — lock failure cannot manufacture an exact 53-key snapshot

Location: design line36, proposed ConnectionGate observation/snapshot path; field/default rules lines27–32 and strict protocol predicates line42.

Invariant: a valid protocol2 record must be one coherent observation. dbapi_calls/close_attempts and the original counters must not be invented, reset to defaults or silently relabelled as current exact counts. The first shared failure latch must not be overwritten on an unavailable lock.

The design correctly forbids unlocked shared mutation and demands conservative UNKNOWN, but does not define where its local failure copy obtains truthful exact counters when no coherent snapshot is available. Consider an owner holding the lock after dbapi_calls became1 while the observer's last/default copy still says0. The observer cannot tell those histories apart without synchronization. Setting only completionUNKNOWN does not make a fabricated0 an exact count. The same issue applies to old connect_attempts and to claiming OBSERVATION_UNKNOWN as the first DB failure when an earlier latch cannot be read.

This is a missing design branch, not an observed implementation bug or evidence of a new actual connection. It matters to privacy-preserving diagnostics and predecessor safety: a nonnull fabricated child with connect_attempts0 can skip the DB-close conjunct of unchanged check.ps1:49. PM authority checks still remain; this is not automatic runtime permission.

Minimal correction, without adding wire fields or weakening check49:

1. A successfully locked coherent snapshot may produce the strict53-key/version2 child record. Primitive state/count/latch changes and ownership reservations use the same lock; no DBAPI/property/close/dispose call occurs while it is held.
2. If a coherent terminal snapshot cannot be obtained, do NOT emit an authoritative53-key child record from defaults or a stale copy. Use the existing sanitized non-success/transport-or-protocol UNKNOWN path: no valid child snapshot, acceptedfalse/lifecyclefalse/childnull at the parent. Record a caller/observation failure only in a non-authoritative local outcome; do not mutate or replace the shared first-failure latch.
3. No close/dispose based on guessed work state. Do not wait indefinitely or launch another observer/thread. Preserve separately available earlier observations without advertising them as current exact counters.
4. Python/PS handling must agree on the no-valid-record case. A coherent-but-busy snapshot remains explicitly UNKNOWN and cannot claim OWNED_HANDLE_CLOSED or safe follow-up. The legacy actual01 record stays unchanged.

Required future fake cases, NOT_RUN: deny snapshot acquisition with prior local count0 but hidden shared count1; same with an earlier latched AUTH_REJECTED; no last snapshot; lock contention during owner-close IN_PROGRESS. Assert no current53-key record/count fabrication, no shared latch overwrite, no outer close/dispose, parentchildnull/UNKNOWN and unchanged predecessor rejection. Use injected fake lock/interleavings, not real DB or threads. If a different fallback representation is chosen, its counter semantics and Python/PS predicates must be made equally explicit before adoption.

## DIAG-EXIT-01 [P2] — bare LASTEXITCODE forwarding lacks a freshness/abort contract

Location: design lines54–59 and85–89, proposed outer -Command payload and exit-fixture plan.

Invariant: an absent, stale or unestablished target exit must not become verified outer success. Immediate capture protects against later overwrites, but does not establish that this invocation produced the value.

The literal candidate invokes the script then exits LASTEXITCODE without invalidating old state or specifying an abort handler. A prior0 followed by normal return or a failed call can therefore leave a false outer0; null/unset coercion is also not an exit observation. The prose recognizes the issue, but the candidate contains no enforceable resolution. Final claim/receipt checks remain necessary and will reject several such cases; they do not make this standalone forwarding contract correct. This does not prove the cause of actual01 outer1/wrapper2/child2.

Minimum corrected caller contract for implementation, not an executed command:

- In the approved caller scope, invalidate LASTEXITCODE using an unforwardable nonnumeric sentinel before the ONE target invocation. Do not use a numeric sentinel that could equal a legitimate exit.
- Define terminating-error handling for missing target/throw and a fixed nonzero UNKNOWN caller outcome; never format a private exception. In particular, do not fall through to stale/null-to-zero forwarding.
- Capture immediately and require a newly established exact-integer exit under the pinned caller topology; no coercion from null/bool/string. Forward valid explicit0/2/4 and fake7 unchanged.
- Freshness-by-sentinel is sufficient only under an explicitly pinned topology with no other native command capable of supplying LASTEXITCODE before normal return. It is not a generic proof that arbitrary scripts reached explicit exit. If that assumption is not enforceable, require a separate completion witness or retain UNKNOWN rather than claim verified forwarding.
- Retain actual outer exit separately from reported wrapper/child exit. Never derive it from JSON or normalize actual01. Catch/unknown outcomes cannot be marked verified forwarding, even if receipt-like data exists.

A finite example matrix is NINE fresh fixed-PS7 processes: explicit0,2,4,7; stale7 then explicit2; unset then normal return; stale0 then normal return; stale0 then missing fixed target; stale0 then throw-before-exit. Stale assignments are in-process setup, not extra shell calls. Last four must yield nonzero UNKNOWN/unverified, not fallback0. The implementation must pin fixture source, exact modes/payloads/cwd/executor and exact count before any execution; equivalent finite coverage is acceptable. Do not add uncounted baseline/probe processes. Python/parent validation starts are counted separately, not hidden behind a suite name. No such process/test was run by08.

## Remaining design: retain these implementation invariants

The proposed six fields/version2/53 exact keys can remain. Fixed literals only; no exception text/repr/args/type-derived secret data/SQLSTATE/DSN/password/SQL text or parameters. Python/PS must reject wrong version, duplicate/missing/extra keys, bad enums, bool-as-int, invalid0..1 counters and contradictory relations. Preserve all old full-PASS requirements plus the new auth/closure predicates. Check normal and failure-case serialized size against4096; no limit increase assumed.

Before foreign close, atomically reserve the same unhanded handle/once-close attempt and keep its synchronous busy interval through close and closed-property observation. Release the lock for foreign calls, then commit observations under lock. The owner may close after its own proof unwinds while the request is still active; outer cleanup must defer. No speculative second close through disposal after failed/unconfirmed close. Preserve first DB failure and secondary cleanup trouble independently.

raw.closed is True after tracked work settles establishes only observed client-handle closure. It does not prove server-session, global DB or descendant termination. Engine.dispose returning, physical0, child exit and snapshotUNKNOWN cannot substitute for DB cleanup. Keep check49 byte-for-byte behavior; do not use new diagnostics to unblock old actual01.

Future fake regressions should include callback-before/after distinction; gate rejection without callback; proof rejection versus exception; handoff exception; all once-close/property outcomes; owner versus outer contention; first failure preserved across cleanup; Python/PS parity for coherent53-key and no-record UNKNOWN; maximal bounded wire size; secret-bearing exception whose string conversion fails. These are implementation acceptance cases, not tests already passed.

## Next disposition and work accounting

CHANGES_REQUESTED applies to two future diagnostic/caller contracts, not to the accepted failed evidence or a proven product API/credential defect. No long parallel design packet, new user chat, repeated historical review or extra routine approval stage is requested. PM may scope corrected implementation plus the necessary finite fake plan into the existing03 task; the matching new source/evidence review can close these exact findings. Do not adopt the two ambiguous branches unchanged.

Even corrected source/fakes do NOT authorize API_READY actual02. actual01 remains consumed, DB completion UNKNOWN, readiness FAIL and final Phase3 BLOCKED; resolving a different safety/authority decision would require its own precise scope, not a guard relaxation/cycle reset.

Actual work: earlier successful static reads/source-line interpretation, this resumed reasoning and NEW own review report/handoff only. Implementation/target import/parser/test/pure/native/HTTP/DB/host/Docker/credential read-stat-hash-decrypt/actual02/install/settings/ACL/security/delete/commit/push/deploy: NOT_RUN. The failed pin bundle remains incomplete. No deletion was needed; internal exact-boundary/recycle and external explicit-consent policy remains in force. Shared4/other-role source/history unchanged. Publication readback outcome and actual own-pair bytes/hashes are reported only to the extent obtained after writing.

