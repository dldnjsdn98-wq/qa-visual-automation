# BACKEND-OCR-001 / 03 — connection observation and exit-forwarding design

2026-10-24 Asia/Seoul. SOURCE/DATA-ONLY proposal, not implemented or executed. Owner Backend03; difficulty HIGH; requested design gpt-6-astra/high under PM's pre-01:00 dispatch, actual unverified. Branch/commit null/null. Only this new report and matching handoff are outputs. Existing08 accepted FAILED_ACTUAL01_EVIDENCE_AND_PUBLICATION_ONLY; readiness remains FAIL, DB completion/closure UNKNOWN, outer1/wrapper2/child2 unresolved, actual01 CONSUMED, actual02 NOT_AUTHORIZED, final Phase3 BLOCKED.

## What the existing trace establishes

Paths below are rooted at C:/Dev/qa-visual-automation. The fixed implementation is backend/dev/isolated-db/api-ready-20261023-01/; evidence is .orchestration/reports/BACKEND-OCR-001-03-api-ready-20261023-01/. References identify static source, not executed diagnostics.

| Boundary | Supported by actual01 | Still unknown |
| --- | --- | --- |
| Request admission | one accepted request, no rejected scope | exact HTTP status/body were discarded; do not assume503 |
| Target check / gate | connect_attempts1 means ConnectionGate.open was entered; the enclosing target check precedes it | gate.active at entry and whether its admission branch passed |
| DBAPI callback | physical_connections0 means no recorded normal-return handle | whether callback was entered, raised, or completed external work before failure; no port/auth/timeout diagnosis |
| Identity / SQL | no identity query or SA cursor event recorded; auth/identity/read-only/DBhead unconfirmed | native/dialect work and server state; repository-head confirmation is not DB-head proof |
| Cleanup | owned child exited and streams drained; engine.dispose returned | no tracked connection_closed/checkin observation; disposal/physical0 do not prove DB completion |

ready.py:95–105 increments the gate counter before admission and clears open_busy in finally. ready.py:252 calls gate.open before the verify/close try. A pre-return failure can therefore leave raw=None, physical0 and no close observation. The later can_dispose()/engine.dispose path can report engine_disposed without a returned handle. These are supported source relationships, not proof of a particular actual exception or a leaked live connection. No product API, credential or environment correction follows from these facts.

## Minimal proposed diagnostic contract

For a future independently reviewed revision of the same harness, add SIX flat fields; retain the existing47 fields and their meanings. Use child protocol_version2 with exactly53 keys. Do not reinterpret old version1 records or modify actual01. This is a private diagnostic-wire delta, not a product API/schema change. The old fixed revision stays intact; PM must claim any future implementation revision before edits. A different path/revision never resets the consumed purpose/cycle or authorizes a runtime.

| Field | Exact allowed values / meaning |
| --- | --- |
| db_phase | NOT_ENTERED, GATE, DBAPI_CALL, HANDLE, AUTH, IDENTITY, HANDOFF, MANAGED, SQL. Last entered DB boundary; cleanup does not overwrite it. |
| db_failure | NONE, TARGET_REJECTED, GATE_INACTIVE, GATE_DUPLICATE, DBAPI_RAISED, AUTH_REJECTED, AUTH_RAISED, IDENTITY_REJECTED, IDENTITY_RAISED, HANDOFF_RAISED, SQL_RAISED, CLOSE_RAISED, OBSERVATION_UNKNOWN. First failure latched; later cleanup trouble remains in db_close/cleanup_failed. |
| dbapi_calls | Exact integer0..1, increment immediately before invoking the allowed connector after gate admission. Not a count of physical/server connections. |
| close_attempts | Exact integer0..1, counts explicit owned raw.close() calls only. Does not count driver-internal or engine disposal calls. |
| db_close | NOT_ATTEMPTED, NO_HANDLE_UNKNOWN, DEFERRED_BUSY, IN_PROGRESS, CLOSED_OBSERVED, RETURNED_OPEN, RAISED, OBSERVATION_ERROR. CLOSED_OBSERVED requires reading raw.closed is True on the same tracked handle. |
| db_completion | NO_CALLBACK_ENTERED, UNKNOWN, OWNED_HANDLE_CLOSED. Last value means observed client-handle closure after tracked synchronous work returned, not server-session/global/descendant quiescence. |

Defaults: NOT_ENTERED/NONE/0/0/NOT_ATTEMPTED/NO_CALLBACK_ENTERED. Set db_completion=UNKNOWN before the connector invocation and retain it after an exception without a handle. NO_CALLBACK_ENTERED is permitted only while no callback was entered and a coherent snapshot confirms no work in flight. It is never written retrospectively into actual01 and never bypasses check.ps1:49.

## File/function deltas, proposed only

1. **ready.py:ConnectionGate.open (95), RequestGate.admit/finished (79/88).** Preserve connect_attempts and the original budget. Under the existing lock, set GATE and latch the precise rejection enum; increment dbapi_calls/set DBAPI_CALL+UNKNOWN only after admission and just before calling the connector. Catch BaseException solely to latch DBAPI_RAISED and re-raise; never inspect/format the exception. On normal return, atomically record the same raw handle, physical_connections and HANDLE. Clear open_busy only on that call's actual unwind. Use the same lock for active transitions and primitive observation snapshots; never hold it over DBAPI, property access, close or disposal. A nonblocking snapshot that cannot acquire the lock publishes only a conservative local failure copy with completionUNKNOWN, not a partial success snapshot or unlocked mutation of shared work state. Latch OBSERVATION_UNKNOWN only if no earlier failure is known. No new thread or generic runner.

2. **ready.py:connect (246), verify_connection (110), checkout/checkin/before/after/error (281–296).** Put AUTH, IDENTITY and HANDOFF markers immediately before the existing operations. Separate explicit rejected proofs from exceptions by code position, not exception type/message/SQLSTATE. Preserve strict row typing and all original target/read-only/head tests. The same raw handle must be registered before proof starts. Extend the synchronous busy interval through verification and autocommit/managed handoff, avoiding an untracked interval between cursor_busy clearing and handoff completion. SA failures latch SQL_RAISED; existing SA counters retain their limited cursor-event meaning. Extract only the small connection/proof orchestration seam if needed for fake testing; do not change app/db/credential helpers.

3. **ready.py:connect exception cleanup and final cleanup (259–263,306–313).** A failed gate.open with no returned handle must NOT run raw.close, fabricate connection_closed, or infer safe completion. Publish NO_HANDLE_UNKNOWN/UNKNOWN if a DBAPI call entered. Distinguish the synchronous owner's failure cleanup from outer/final cleanup: after its connector/proof call has unwound, the owner may close its same-identity, not-yet-handed-off raw handle once even while the request is active. Keep its busy interval asserted through this close so an outer observer cannot race it. Outer/final cleanup defers while request/open/cursor/handoff work is active, recording DEFERRED_BUSY/UNKNOWN without close/dispose. Record the owner's close IN_PROGRESS then outcome; returning alone is insufficient, so read raw.closed strictly. Property failure gives OBSERVATION_ERROR; close failure remains failure even if a later property observation says closed. A failed/unconfirmed explicit close does not trigger another speculative close through disposal. For the existing nonbusy/no-handle engine disposal path, engine_disposed may still mean its method returned, but db_completion remains UNKNOWN and connection_closed remains false. Do not expect disposal of an empty pool to close an unmanaged handle that was never returned to the engine. After owner-close or normal managed checkin/disposal, only a same-handle closed observation plus settled tracked work can yield OWNED_HANDLE_CLOSED. Preserve existing request/transport/cleanup flags; do not claim server termination.

4. **ready.py:new_record/decision (37/54); policy.ps1:Resolve-ReadyReply (40), key lists and predicates.** Parse protocol2/53 exact keys in Python and PS; reject duplicate/missing/extra keys, non-enum strings, bool-as-int and contradictory transitions. Separate enum keys from the seven original free-form identity strings. Carry the six sanitized fields into parent child observations. Retain all original full-PASS requirements and add dbapi_calls1, db_failureNONE, db_closeCLOSED_OBSERVED and db_completionOWNED_HANDLE_CLOSED. Require HANDLE/proof/managed/SA observations to follow a DBAPI call; close_attempts0 cannot claim an explicit close return. Engine-disposal closure can legitimately have close_attempts0. Pure fake coverage must check Python/PS agreement and maximum serialized size under the existing4096 limit; do not raise that limit by assumption.

5. **check.ps1 and invocation boundary.** Only the future matching parser/input pins would bind the new diagnostic revision. Keep line49's previous-attempt rejection unchanged and the original publication/exit0/2/4 meanings. No new activation or actual02 is proposed here. The outer command change below belongs to a separately reviewed dispatch payload, not a product fix.

All markers are assigned fixed literals at code boundaries. No exception object, message, repr, args, SQLSTATE, DSN, SQL text/parameters, password, host-derived free text or raw private log enters diagnostics. The new markers improve future discrimination; they cannot recover discarded actual01 facts.

## Outer exit boundary

The saved payload invokes the .ps1 with `&` and has no final outer exit statement. check.ps1:66/67 selects failure2 and :75 requests that exit; captured outer/tool exit is1 while child and receipt report2. A pwsh -Command caller may map final command success/failure to0/1 unless the script's LASTEXITCODE is explicitly forwarded. This is consistent with the evidence, not a proven cause on this host. Outer LASTEXITCODE was not captured. Changing to -File is a separate caller topology; it is unnecessary for the smallest candidate and is not proposed as an alternate runtime now.

Minimal candidate for the future reviewed -Command payload, NOT_RUN and deliberately without a reusable old grant:

```powershell
& '<PM_PINNED_FUTURE_ENTRY>' -ActivationSha256 '<NEW_EXACT_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

Forward immediately, before any intervening native command. LASTEXITCODE is valid for this purpose only if the target script reached its explicit exit. A normal return, missing target or terminating exception can leave stale/unset state or prevent forwarding. Therefore outer0 alone still cannot imply success: require exact claimed invocation, final stdout/receipt/claim, declared wrapper exit and observed outer exit consistency. Do not reconstruct the outer exit from JSON or overwrite historical1/2/2. A stale/unset/aborted forwarding path is STOP/UNKNOWN, not fallback success. These failure paths require fake evidence before adopting the candidate.

## Small future test plan — all NOT_RUN

| Case family | Minimal distinguishing assertions |
| --- | --- |
| Target/inactive/duplicate gate | exact rejection enum; callback count0 for denied first entry; second admission never adds a callback; budget unchanged |
| Connector raises before return | DBAPI_CALL/DBAPI_RAISED, calls1, physical0, no explicit close, NO_HANDLE_UNKNOWN/UNKNOWN; disposal cannot supply closed/PASS |
| Proof/handoff failure | fake handle: auth rejection versus auth access exception; identity cursor/execute/fetch exception versus row rejection; handoff setter failure; correct first-failure latch and one owned close |
| Close outcomes | returns+closedtrue, returns+closedfalse, raises, closed-property raises; no fabricated closure, no repeat close, secondary cleanup failure preserved |
| Busy/snapshot boundaries | manually controlled in-flight connector/cursor/handoff and lock contention: no OUTER close/dispose, UNKNOWN, no false PASS; synchronous owner may close its unhanded handle after proof unwinds while request remains active; no real threads needed |
| Normal synthetic path | same raw handle/proof/checkin/disposal, old acceptance predicates retained plus new diagnostics; no API/driver imports |
| Wire/privacy/predecessor | Python/PS exact53-key/version2 parity, malformed enums/types/relations, bounded output; secret-bearing exception whose string conversion fails must never be formatted; current version1 predecessor still rejected by unchanged line49 |
| Outer exit fake only | explicit exits0,2,4 and7 forwarded unchanged; stale7 followed by explicit2 yields2; normal return/missing file/throw-before-exit is not accepted as verified forwarding |

Reuse existing test_prototype_ready_slice.py's inert loader, fakes and retained effect-tripwire pattern; do not rerun its already sufficient old suite. Proposed NEW focused file only after implementation authorization: C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_observation_delta.py. Planned pure command from project cwd, NOT_RUN:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_observation_delta.py --tb=short
```

Use PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, empty PYTEST_ADDOPTS/PYTEST_PLUGINS and the reviewed clean environment. Bind future source/test pins before one necessary validation (maximum2 under its own exact approved fixed-purpose plan); no runtime grant is renewed by that validation. Matching PS parser checks use fabricated reply dictionaries only, not check.ps1, credentials or actual01 execution.

Exit-boundary cases need a separate explicitly scoped fake process test because in-process pure functions cannot establish shell exit behavior. Proposed small fixture C:/Dev/qa-visual-automation/tests/backend/fixtures/ready_exit_stub.ps1 would only accept a fixed test mode and execute exit/return/throw; no imports or project access. Example future -Command payload, fixed existing PS7/project cwd, NOT_RUN:

```powershell
& 'C:/Dev/qa-visual-automation/tests/backend/fixtures/ready_exit_stub.ps1' -ExitCode 2
exit $LASTEXITCODE
```

The fixture does not exist from this work. PM must pin its source, modes, exact finite process count and command payloads before execution; one suite label must not conceal unlimited shell calls. Never substitute the consumed real entry for this fixture. This turn ran no fake, parser, Python, native or runtime test.

## Runtime remains blocked

Required next steps are independent design review, PM-scoped implementation with preserved historical revision, and the bounded fake evidence above. These are not sufficient for a real successor: actual01 still has DBcompletionUNKNOWN and fails unchanged check.ps1:49. A new observation schema cannot retroactively establish closure. While that uncertainty remains, no actual02/overlap is eligible. Any further evidence collection or alternative disposition must have its own precise PM-reviewed scope; no such probe, guard relaxation, environment change, grant reset or new cycle is requested/authorized by this proposal. If resolving the old unknown requires a different safety/contract decision, report that exact decision rather than implementing it.

## Work and evidence

Actual work: static source/public-data reads, bounded source searches and selected public size/hash comparisons. Tests/reproduction/imports/DB/HTTP/native/Docker/host probes/credential read-stat-hash-decrypt/install/settings/ACL/deletion/commit/push/deploy: NOT_RUN. Only this own pair written; shared4 and fixed inputs untouched. No acceptance ID promoted.

Reviewer input pair was whole-read, including the initially truncated leading section via bounded follow-up, and size/hash matched: report15678/f991570cb2c6ccec5d468275e3089cbde84bfad430f8445ba27054ca6118a157; handoff6347/a87514d576a7fdce80ae3fff066f2a32f7dac365b2d62a01a4d86a7e3b0a3279. Owner actual pair and six source/test pins matched their existing records. Key static source pins: ready20252/d10a2efa22b1cc1c7e3c295e39491a77472a8dd8bab2812fc0bd924564be01fe; policy6483/e07d976d20b18c93aeeaa0444499b3493f6e07dc03dc945767755eb943212dbe; check7004/3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e. Receipt1636/e3e918d14505b35d1ed4ec57d11e2c8c912121d3dcc8165211ae9e99dd158d4a; tool capture2882/3a5738d740274d3b9815e72a03a01d5b0814f6ea7a69da796566d63497bbc240.

Peirce01a1696e-2229-7d43-8974-a47fb7fec2bc independently read only the outer-exit source/evidence, requested gpt-6.1-sol/high, actual unverified. Returned bounded findings, wrote/executed nothing, completed/closed; parent retained DB design ownership and integrated the exit caveats. This support is not Reviewer08 acceptance. Next owner: existing PM routes this pair to existing08 for risk-proportionate independent design review; no new user approval question or runtime activation.
