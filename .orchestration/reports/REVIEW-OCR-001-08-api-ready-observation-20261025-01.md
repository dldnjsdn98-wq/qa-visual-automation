# REVIEW-OCR-001 / 08 — API_READY observation source and recorded finite fake review

Verdict: **CHANGES_REQUESTED — NEW_SOURCE_AND_RECORDED_FAKE_SCOPE_ONLY**.

DIAG-SNAP-01 is CLOSED for the new inert observation seam. DIAG-EXIT-01 is CLOSED for the pinned fixture-only `-File` caller. Two new source findings remain OPEN: DIAG-TRANSPORT-01 and DIAG-WIRE-01. The recorded tests really passed their submitted assertions; those assertions do not cover these gaps. This review does not accept a real application/driver binding or prove the historical `-Command` exit discrepancy resolved.

Owner: independent reviewer08, existing REVIEW-OCR-001. Requested model gpt-6.1-sol/high; actual unverified. PM requested Astra/medium. No new chat, helper, repeated completed review or runtime dispatch. Branch and commit: null. PM owns shared status promotion and source owner03 owns fixes.

## Scope and activation

The PM's original observation activation and subsequent exact remaining-scope restoration authorize public source/evidence/original-tool reads and this NEW own report/handoff only. Successful prior report/source reads are reused; the unrelated historical MCP diagnosis final was not observation acceptance. This review resumes the observation anchor without repeating that diagnosis or the failed twelve-file Read-DiagPin bundle. The latest restoration dispatch is in current conversation from PM thread01a06f36-8c18-7e01-8783-34f726415b9b.

Root: C:/Dev/qa-visual-automation. AGENTS/08 instructions and bounded relevant shared4 status reads were used; shared4 are unchanged. REVIEW-OCR-001's final Phase3 task remains BLOCKED; this scoped source review is separately activated. The handoff follows `.orchestration/handoffs/TEMPLATE.md`. Expired temporary policies are not inherited.

Reviewed NEW source directory: `C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/` (ready.py, policy.ps1, caller.ps1, exit-cases.ps1, parser-cases.json as data, validation-common.ps1, validate-python.ps1, validate-fake.ps1, public-pins.json). Also the new Python test and fixed ready_exit_stub.ps1 fixture, owner report/handoff, public claims/receipts/stdout/capture/dispatch/seal. The missing fixture target remains absent. No submitted script or product parser was executed by08.

## Findings and closure

### DIAG-SNAP-01 — CLOSED, new inert seam only

ready.py:189–209 takes the same lock nonblocking for a coherent snapshot, returns None when unavailable, and returns an empty wire rather than an invented/default/cached exact53-key record. The failure path neither updates counters nor replaces the first failure latch. Both parsers map no valid record to child=null, health UNKNOWN, accepted=false and lifecycle_complete=false. Coherent busy snapshots retain current values, suppress closure proof and keep DB completion UNKNOWN.

Recorded Python tests cover prior local0 with hidden shared1, prior AUTH_REJECTED, no prior snapshot and close IN_PROGRESS contention. They assert the dictionary remains unchanged and disposal is not invoked. Callback-raised/no-returned-handle state records DBAPI boundary entry and NO_HANDLE_UNKNOWN, never inferring DB completion from physical_connections=0.

Ownership review: connection budget and busy state are reserved under the same lock before foreign calls; connector/auth/identity/handoff/close/dispose/property observation occur outside the state lock. Explicit owner close reserves once before the foreign close; first failure is retained; raised close, open return or failing closed-property observation remain unconfirmed and do not trigger a second owner close/dispose. Outer cleanup defers active/busy work and distinguishes checked-in managed disposal from explicit owner close. The recorded fake assertions include reentrant outer cleanup and duplicate gate/callback rejection. These establish the submitted deterministic seam behavior, not real threaded scheduling or server/DB termination.

### DIAG-EXIT-01 — CLOSED, fixed fixture-only caller

caller.ps1:88–128 checks the literal fixed fixture source, pin and topology, holds a read-only fixture handle, then replaces any stale/unset global LASTEXITCODE with a nonnumeric sentinel immediately before ONE fixture invocation. Immediate capture requires an exact integer in the fixed allowlist. Catch/disposal uncertainty emits UNKNOWN, verified=false, forwarded_exit=null and outer91 rather than a stale success.

exit-cases.ps1 pins nine fresh child argv arrays using `-NoLogo -NoProfile -NonInteractive -File <fixed caller.ps1>`. The finite harness restricts inherited environment, bounds streams/time, owns only each started Process handle and confirms exit/drain before proceeding. Saved observations show:

| Cases | Actual outer exits | Result |
| --- | --- | --- |
| Explicit0, Explicit2, Explicit4, Explicit7 | 0, 2, 4, 7 | EXPLICIT_EXIT, verified=true, matching forwarded exit |
| Stale7Explicit2 | 2 | Fresh2 replaces stale7 |
| UnsetReturn, Stale0Return, Stale0Missing, Stale0Throw | 91 each | UNKNOWN, verified=false, forwarded_exit=null |

All9 started, exited, drained and matched; target_invocations=1 in each caller. This closes freshness for the controlled no-native fixture. Arbitrary/native targets, the actual ready target and the historical outer `-Command` topology are outside this closure. No cause for actual01 outer1/receipt2/child2 is established here.

### DIAG-TRANSPORT-01 — OPEN / P2: retain cancellation and stream-count prerequisites

Locations: ready.py:136–149; policy.ps1:69–80. Retained original boundary: api-ready-20261023-01/policy.ps1:43 calls Test-IsolatedDbTransport; start-20261018-01/policy.ps1:50–65 requires typed cancel_requests/stdout_chars_capped/stderr_chars_capped, cancel_requests=0, bounded text and exact recorded character counts.

Both new resolvers check start/exit/drain, error flags, stderr and exit-to-child agreement, but never inspect those three transport fields. The saved positive fake record itself omits all three: test_prototype_ready_observation_delta.py:299–302 and validate-fake.ps1:21–23. Therefore its PASS cannot establish retained original transport prerequisites, contrary to owner report line25.

Concrete static counterexample (NOT_RUN): take the recorded `full` success wire, native_exit=0 and the otherwise positive transport fixture; add cancel_requests=1, or inconsistent/missing/wrong-typed capped counts. Neither new resolver reads these values, so the successful child can still be returned with accepted=true. Missing counts are already accepted by the submitted positive fake. Parsing a wire under4096 does not prove parent stream accounting agrees or that no cancellation occurred.

Required delta: restore the original required typed fields, zero cancellation and exact bounded stream accounting in both language resolvers, preserving the current positive/failed/exit/drain predicates. Add finite focused fake cases for absent/wrong-typed/nonzero cancellation and absent/wrong-typed/mismatched/out-of-cap stream counts, plus a fully populated valid transport. Update the preservation claim. This is an acceptance blocker for the new inert transport seam; no live incident or new runtime authorization is claimed.

### DIAG-WIRE-01 — OPEN / P2: align integer-token handling in both parsers

Locations: ready.py:58–63,110–122; policy.ps1:35. Python json.loads normalizes the JSON integer token `-0` to int0 and validates its value/range. PowerShell requires the raw count token to match `\A(?:0|[1-9][0-9]?)\z`, which rejects `-0`.

Concrete static counterexample (NOT_RUN): replace only `"rejected_scopes":0` with `"rejected_scopes":-0` in parser-cases.json's `full` wire. Python's value/type/positive predicates still see0; PowerShell returns child=null/UNKNOWN at the raw-token check. The same discrepancy applies to close_attempts=0. Existing172 cases omit this token boundary, so their actual PASS is compatible with this uncovered language divergence.

Required delta: choose and document one integer-token policy, implement it consistently in both parsers and add matching boundary cases. Retaining the current strict PowerShell policy and rejecting noncanonical negative-zero count tokens in Python is the minimal conservative choice. Compare complete public outcomes (child/accepted/health/lifecycle), including valid partial and busy records; current matrix assertions compare health/lifecycle only when child=null. No product-parser reproduction was run by08.

## Source contract and privacy assessment

Both validators visibly enforce the53-key protocol2 shape, fixed identity/mode/target/endpoint, enum/boolean/count types and ranges, duplicate/extra/missing fields, and the added DB-stage/close/completion relations. The positive and failure predicates agree in their inspected value logic. Duplicate keys and invalid/empty/oversized wire fail closed; output uses fixed stage/enum/counter fields without raw exceptions, connection strings or credential material. Serialization is bounded by the fixed enum/count domain; the existing max-size fake covers the submitted representation. These observations are subject to DIAG-WIRE-01's lexical gap and DIAG-TRANSPORT-01's parent-accounting gap, not a blanket parity or universal ABI claim.

The unchanged predecessor close conjunct still rejects connect_attempts>0 with connection_closed!=true, including physical_connections=0 and fabricated diagnostic completion. Both recorded null-child predecessor checks reject. No diagnostic field may override oldcheck49, manufacture closure or reset a consumed grant. Original source/pure/health/schema/failed-evidence/design reviews are reused, not repeated.

## Original execution evidence, independently traced

Read only the connected owner03 turn01a1734b-6777-77c3-a150-2c84f927f1d2 with outputs; no other chat history collection. read_thread returns direct commandExecution records below; both completed without a live yielded validation session and neither output was truncated.

| Component | Original record / owner chunk | Actual recorded result |
| --- | --- | --- |
| A | exec-4094f9ab-45b9-415b-b63b-c23e1d071585 / 4d8a4a | Outer0; Python1 start/exit0/drain;24 passed in0.12s |
| B | exec-8e237cde-7687-4fc9-9429-6d6197e6a895 / c7cc1f | Outer0;172 parser +8 transport + predecessor rejection;9/9 exit cases match and drain |

Original payloads (recorded commands, NOT re-executed):

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validate-python.ps1' -PinsSha256 'e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a'
exit $LASTEXITCODE
```

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validate-fake.ps1' -PinsSha256 'e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a'
exit $LASTEXITCODE
```

Independent string comparisons in this review: each complete direct original stdout equals its saved stdout file, capture.output and final result.json text plus CRLF. A timestamps13:55:46.7847167Z→13:55:47.8776089Z; B13:55:55.6968264Z→13:55:59.8368857Z, sequential. A wrapper elapsed1084ms; direct A/B duration1226/4275ms (capture wall1.2267394/4.275653s), distinct from Python test time.

Validation process count is12: two tool outer PS shells (B shell is the one harness), one Python child and nine fresh exit PS children. The nine in-process fixture script calls are not additional OS starts. The connected turn has one A and one B dispatch; no validation retries/baseline probes appear there. This is validation-domain accounting, not a host-wide audit.

Before dispatch, original metadata record exec-bddc2d7d-53c9-48e5-a680-99b585e55b6b completed0 with17 input pins and matching manifest/environment/dispatch hashes. Dispatch UTC13:55:20.1792566Z precedes both starts. Source validation writes CreateNew claims after pin/environment checks and before Process.Start; saved claim timestamps equal the wrappers' start timestamps with+09:00 normalization. Source orders the actual claim publication before child start. Original preceding exec-cb027418-f279-4ec7-80b6-2556dce9fd11 / authoring0a955d is an explicit parse-time quoting error; no statements or validation ran, so it is not an A/B retry or environment diagnosis.

Original postvalidation exec-51b46dba-548c-42d4-8ef4-ee4ec07abff6 / e9e85d completed0 with17 unchanged input pins,26 sealed files, output equality and seal hash. This review additionally checked all26 sealed selected files plus seal and owner pair (29 size/hash/nonreparse bindings) against current public files. All17 pre-pins match their unique seal entries. The old check and actual01 receipt remain hash-identical. This does not assert every historical project file is unchanged.

Environment hashes are fixed in the pre-pins and checked by the recorded wrappers before validation: Python da8b2ac50c171de3feb4228a1254e744497a260e8d256786f01e612c372c7db6; exit PS5c23ad405a77687a6bf26118d75675488be61e6fd66db9e731a023256cf96e81. Python disables plugin autoload/cache/conftest and clears ambient child environment before allowlisted values; exit children allow only SystemRoot/WINDIR/TEMP/TMP.08 did not inspect current environment values or rerun these checks.

## Input audit pins

All paths below are beneath C:/Dev/qa-visual-automation unless explicitly stated above.

| Public artifact | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-01.md |13380|9696982ce148dccd872472fefa9d7b90b822ee62611e10e62d74823fe2f59fc2|
| .orchestration/handoffs/BACKEND-OCR-001-03-api-ready-observation-20261025-01.md |5797|089d740acc27270d6af088c25571b5a9b34c38836950a96b15efbabc29372326|
| backend/dev/isolated-db/api-ready-observation-20261025-01/public-pins.json |8511|e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a|
| observation evidence/source-evidence-seal.json |6079|55d6dec8e2f1869ad280140464bb33e3824ef911ab5272b361d7863b1ee71075|
| observation evidence/python-01.result.json |493|a112dfd1c1eed34f879abbe776c76b46cc92c68d84c32f252c0d1f3fef60bac9|
| observation evidence/ps-01.result.json |5729|573c14b8bd43a5f50d8eb069423f443141622241bb606fcb52485d9621ab78b6|
| observation evidence/original-tool-observations.json |7804|d83cd303e4a6fc201cec68373b05e84769036e4ea1c554064c356d256fb166f7|

`observation evidence/` abbreviates `.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-01/`. Remaining per-file pins are in the verified seal, including source/test/fixture/claims/stdout/original check/receipt. The seal is a content binding, not a signature or independent proof that every assertion is covered.

## Actual reviewer checks and limits

PASS: targeted numbered source/test/evidence reads; connected original owner command/output inspection; both original-output equality checks;17 pre-pin/26 seal cross-binding and29 current public size/hash/nonreparse matches; original check/receipt preservation; fixed missing-target absence; own destination absence before authoring. Static counterexamples are source deductions and remain NOT_RUN. Own final whole-read/size/hash are recorded in the PM submission accompanying this pair.

An incidental read-only filename inventory reported access denied for historical temp directories (backend-review-rework-03-full-tmp/full-final-tmp/targeted-tmp/risk-tmp/regression-tmp; observer-validation-evidence-12/primary/basetemp; native-diagnostic-evidence-03/windows-identity-03-mokoyye2). Those unrelated targets were not retried, diagnosed or used as observation proof. Targeted authorized observation reads succeeded; no ACL/runtime workaround was attempted.

NOT_RUN by08: tests/pytest, product parsers, fixture/caller/harness, Python/native child launches, HTTP/DB/app/driver/OCR, host/Docker probes, credential read/stat/hash/decrypt, actual02, old grant replay, failed12file bundle. No installation, ACL/security/settings change, deletion, source/shared4 edit, commit, push or deployment. Evidence JSON decoding and public hashing only; no loaded source evaluation.

Acceptance status: this scoped source/fake review requires the two new fixes and matching minimal independent review. AC-P3-01..04 and desktop/product acceptance are not promoted. actual01 remains CONSUMED; readiness FAIL; DB completion UNKNOWN; actual02 NOT_AUTHORIZED; final Phase3 BLOCKED. No new grant, run activation, guard relaxation or predecessor bypass.

Next owner: PM adopts this scoped disposition and coordinates owner03's minimal transport/parity source delta with new finite evidence as needed under the existing execution gates. Preserve this original PASS evidence; do not rerun unchanged successful suites or reset old claims/grants. After those fixes, real application/driver binding and actual caller topology still need their own evidence and authorization.08 does not activate that work.
