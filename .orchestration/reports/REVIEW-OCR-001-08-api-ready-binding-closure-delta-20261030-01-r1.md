# REVIEW-OCR-001 / 08 — matching binding design delta r1

2026-10-30 Asia/Seoul. **ACCEPTED — MATCHING_TWO_CONTRACT_DESIGN_DELTA_ONLY**.

BIND-CALLBACK-01 and BIND-FINISH-01 are CLOSED at the design-contract level. r1 replaces the ambiguous direct completion mapping and cleanup delegation with explicit ownership, lock order, monotonic finish state and observed-field responsibilities. No residual design blocker was found within these two amendments. Implementation, fake execution and implementation/result acceptance are still pending separate PM activation and review.

Existing REVIEW-OCR-001, independent08. Difficulty high, requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Root C:/Dev/qa-visual-automation; branch/commit null/null. Current PM exact matching-review dispatch is the authority. Accepted r2 and the separate11 review are reused as completed work, not repeated or mixed into this disposition. No new chat/helper/concurrent writer.

## Pinned inputs and actual reads

Architecture r1 pair, whole-read as text:

| Relative path under C:/Dev/qa-visual-automation | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/ARCH-OCR-001-02-api-ready-binding-closure-delta-20261030-01-r1.md |17543|729b6e670fa86bf0ea364859927214fed9b9b55dc844fc4d6461896e8825b6d6|
| .orchestration/handoffs/ARCH-OCR-001-02-api-ready-binding-closure-delta-20261030-01-r1.md |4870|b3fec8f6c1e98642a38a76e6ac9f115f87b4efda80f4780df2a3928079aeeb14|

Live AGENTS/08/template were checked, including the MD-first long-chat procedure. Bounded r1 entries in shared4 show this review dispatched with findings not yet closed and implementation/actual02 not authorized; PM alone updates those states after disposition. Prior findings/source-interface reads are reused. Targeted r1 gate lines329–387 were additionally read to check completion/disposal interfaces, without importing or evaluating the source.

Reviewer24bbab completed0:9 expected regular-file size/hash/full-ancestor nonreparse matches for the new architecture pair, original02 pair, prior08 CHANGES_REQUESTED pair, r1 gate, r2 decision module and original check49. Own NEW destinations were absent. This is input identity verification, not a rerun of old source acceptance or tests.

## BIND-CALLBACK-01 — CLOSED, design only

Matching provisions: architecture r1 lines29–50,56,93–98.

- Strong identity references plus binding/phase/monotonic generation, raw/SQLAlchemy connection, checkout lease, execution context and cursor establish who owns each reservation. Retired contexts are not recycled into new operations. This makes a completion claim about an operation, rather than a free-standing request to clear a shared busy bit.
- SQL_BEGIN is reserved before the lock is released for gate.sql. Only a normally returned begin acquires successful SQL_ACTIVE ownership. A rejected second callback cannot replace the current token; an unsuccessful begin never calls sql_finished. Completion reserves SQL_COMPLETING atomically so after/error can win only once.
- Matching after/error must verify the complete successful token. Missing/unverifiable correlation is explicitly uncorrelated. Connect/proof/handoff and disposal errors do not take the SQL completion route; late/rejected/mismatched events cannot clear another phase. Preserve the first DB failure and latch non-DB failure/UNKNOWN without inventing driver diagnosis.
- Checkout/checkin require the same raw/connection-record lease/generation and an idle state; premature or mismatched checkin does not call the base method. Actual many and observed statement/raw eligibility are passed to the retained read-only/count envelope, rather than defaulting to allowed=True/many=False.
- Control->gate is the only nested order for admission/finalization; ordinary completion uses gate only. All base calls, driver properties and foreign callbacks run with shared locks released, then ownership/generation are revalidated. Reservations remain present during that unlocked interval. No direct _busy reset or recursive nonreentrant acquisition is permitted.

These provisions address the prior static A-pending/B-rejected/error and late-completion counterexamples. The implementation must not infer correlation merely by reading whichever token is currently attached to an execution context. In the explicitly discussed reused-context case, if the event cannot be attributed to the successful generation, it is uncorrelated/UNKNOWN and cannot release A. This follows the amendment's identity/unverifiable-event rule; it is a required implementation assertion, not a third design finding.

Feasibility: all new state and routing live in BoundObservations/new callbacks while the accepted gate retains its lock-taking methods. The adapter can check/reserve under locks, call a base method outside locks and publish only for the same reservation. No change to r1 sql_finished or protocol53 is needed. Whether actual callbacks implement this safely will be checked on the later source/fake submission; no concurrency execution proof is asserted here.

## BIND-FINISH-01 — CLOSED, design only

Matching provisions: architecture r1 lines54–69,73–87,99–101.

- OPEN->CLAIMED->TERMINAL is irreversible and claimed before accessing the gate. A separate short control mutex closes new-operation admission; it is never held over base/foreign work. The design identifies finish_observation as the sole finalization entry.
- Reentry while CLAIMED performs no foreign work and returns a nonauthoritative pending/null UNKNOWN. Terminal repetition returns a detached copy of the same immutable outcome. A lock-unavailable first attempt terminalizes null UNKNOWN without invented counters, future lock retries or disposal rights.
- Active/unresolved/not-checked-in/shutdown-unknown conditions terminalize deferred/UNKNOWN without disposing or closing the listener. An already owned operation may later settle, but cannot reopen finish, upgrade the terminal outcome or trigger another cleanup.
- Quiescent finalization reserves exactly one outer_cleanup decision and separately records whether the guarded dispose callback actually entered. Foreign dispose entry is at most once; a decline, raise or unconfirmed close never authorizes another attempt or explicit raw.close fallback. close_attempts remains the explicit-owner-close counter, not a disposal latch.
- Publication revalidates phase/generation; inconsistency or publication-lock failure yields null UNKNOWN. No detached default/stale record is converted into an authoritative completion. Late violations stay binding-local diagnostics after publication and do not alter its historical result.

This supplies adapter idempotence that the reused outer_cleanup primitive does not provide itself. The design does not claim to have changed or retested that primitive.

The missing-field ownership table is also explicit: injected verified setup owns configuration/engine/head, bind owns endpoint, bounded no-link observations own storage absence, observe owns lifecycle/request/server observations, accepted gate owns DB fields, and the finalizer owns one listener close plus fileno observation. Listener work requires independently confirmed stopped transports/server (or verified no server start), no unresolved operation and owned socket identity. Failures retain false/failure, not assumed closure. COMPLETE is selected only after genuinely observed prerequisites and settled tokens, a successful r2 decision on a detached candidate and a revalidated commit. Otherwise retain real stage/partial UNKNOWN. No constants may be inserted simply to satisfy a positive fake.

## Exact03 scope and minimum future verification

Design acceptance permits PM adoption and preparation of a separate exact implementation activation; it is not that activation. The03 scope stays four NEW files plus own bounded evidence/pair:

1. C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py
2. C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1
3. C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py
4. C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1

No accepted-source edits, old manifest regeneration, general runner, real executable entry or04/05 files. Preserve the r2 strict53-key decisions/full parent outcomes and separate actual outer/wrapper/native exits. The old fixture proof is not generalized into real-caller acceptance.

Minimum implementation evidence, all NOT_RUN now:

- Install the actual new callbacks in a fake event registry. Exercise normal successful SQL begin/completion and a matched SQL error using observed raw/many/statement arguments.
- Keep A pending while B is rejected and then errors; deliver duplicate/stale/reused-context completions, wrong raw/context/cursor/checkout generation and premature checkin. They must not release A or grant disposal. Cover non-SQL/connect/SQL_BEGIN/dispose phase errors and malformed/many=True/read-only-ineligible inputs. Any ambiguous event must fail closed.
- Repeat finish after success, raise/returned-open, busy/deferred and lock-unavailable; reenter during dispose. Count base cleanup decisions, foreign dispose/explicit close/listener close separately. Verify repeats perform no work and preserve the first terminal outcome; distinguish nonterminal pending from terminal UNKNOWN without upgrades.
- Drive actual lifecycle/record glue through legacy observe with scoped fake server/socket/asyncio I/O/clock. Restore substitutions and trap unmatched network/driver/thread/process activity. Setup/storage/bind values must be observed fake function results consumed by the new glue, not direct final-flag assignments. Cover listener/property failure, storage-after unknown, missing final prerequisite and normal COMPLETE selection.
- Compare child(all53 fields or null), accepted, health and lifecycle in parent full/partial/UNKNOWN and exit-layer mismatch cases, preserving original closure constraints.

Use the retained fixed validate-binding-fake.ps1 purpose, one fixed project pytest child and in-process PS assertions, with exact inputs/payloads/environment/counts/termination/results bound by PM's later activation. Necessary1/max2 is a ceiling; stop on sufficient PASS, no unchanged repeats/reset. No24/172/9 or8/120 matrices and no nine exit processes are reopened. These tests target the new glue only. Actual runtime/caller/DB termination remains a separate unqualified boundary.

## Preserved blockers and actual review work

actual01 remains CONSUMED/readinessFAIL/DBclosureUNKNOWN; check49 is unchanged and still rejects its immutable predecessor. No new path/token/fake result/supplementary observation grants actual02. actual02 NOT_AUTHORIZED, finalPhase3BLOCKED and product AC remain unchanged. No live collector, DB query or policy override is proposed. The separate11 findings remain outside this disposition.

Actual reviewer PASS: architecture r1 pair whole-read; targeted interface read and contract matching;9 expected pin/nonreparse matches; live operating/role/template and bounded shared4 reads; own destination absence. Static interleaving/once traces are reasoning only, NOT_RUN. Own final full read/UTF8/bytes/hash are included in PM submission.

NOT_RUN: implementation, import/compile/evaluation, parsers/tests/pytest/Python/native/fixture, HTTP/DB/host/process probes, credentials read/stat/hash/decrypt, actual02/old grants. No deletion/install/ACL/settings/security/commit/push/deploy. Only this NEW own report/handoff are written;02 originals/shared4/product source and historical evidence are untouched.

## Handoff checkpoint

Next owner is PM01a06f36-8c18-7e01-8783-34f726415b9b: adopt the two design closures, then issue exact03 source/fake activation if prerequisites hold, followed by minimum independent implementation/result review. No further02 design amendment is required for these two contracts. Delivery, PM adoption, implementation start and runtime approval remain distinct.

Original reviewer01a06d9e-1f60-74e0-b8f2-c5af626c0f32. MD-first10/30 long-chat rules remain; this completed checkpoint contains current scope/paths/pins/completed/pending/NOT_RUN/consumed rights/models/original thread. No new chat/helper/archive/concurrent writer is needed. If later continuation needs a successor, update/read the owned MD first, stop the original at a safe boundary and coordinate registry/watch targets through PM.
