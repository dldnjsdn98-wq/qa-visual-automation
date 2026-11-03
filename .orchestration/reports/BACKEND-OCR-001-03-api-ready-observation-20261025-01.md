# BACKEND-OCR-001 / 03 — corrected observation source and finite fake results

2026-10-25 Asia/Seoul. Owner submission READY_FOR_REVIEW: DIAG-SNAP-01 and DIAG-EXIT-01 implemented in a NEW inert revision, required fake checks PASS. Independent08 matching source/result acceptance remains PENDING. Difficulty highest/requested gpt-6.1-sol/xhigh, actual unverified; PM Astra/medium unchanged. Branch/commit null/null, not queried.

Actual01 remains CONSUMED/readinessFAIL/DBcompletionUNKNOWN; actual02 NOT_AUTHORIZED and finalPhase3 BLOCKED. This revision has no real application/credential/DB/HTTP execution entry and grants no new runtime cycle. It exports diagnostic seams and fixture-only validation. There is no claim of real-ready PASS, old DB cleanup or historical exit-cause reproduction.

## Implemented changes

New sources under C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/:

- ready.py: coherent ConnectionGate state, same-owner connection/proof/handoff/once-close orchestration, nonblocking snapshot and outer-cleanup decisions, exact53-key protocol2 validation and transport decision. Uses injected connectors/disposal for the approved inert tests; no app/driver/OCR imports or actual route/engine wiring.
- policy.ps1: matching strict53-key parser, enum/type/relation checks, fabricated transport decision and preserved predecessor-close predicate.
- caller.ps1: only the fixed public exit fixture can be invoked; pinned full-text/no-native topology and held read-only fixture handle; nonnumeric global LASTEXITCODE sentinel before one target call, immediate exact-int capture, catch-to-UNKNOWN/exit91. Explicit0/2/4/fake7 forwarded unchanged.
- exit-cases.ps1: definitions-only finite nine-child monitor, strict five-key caller output parser, clean Windows environment, owned-process timeout/drain accounting.
- validation-common.ps1, validate-python.ps1, validate-fake.ps1: public pins/environment checks, CreateNew claims/results and exact bounded A/B validation. parser-cases.json contains172 shared cases. public-pins.json binds the17 selected public inputs, exact commands/exit payloads/environment hashes/counts.

New tests: C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_observation_delta.py and C:/Dev/qa-visual-automation/tests/backend/fixtures/ready_exit_stub.ps1. The fixed missing target C:/Dev/qa-visual-automation/tests/backend/fixtures/ready_exit_missing_target.ps1 was not created. Targets were checked absent before authoring; the subagent used CreateNew for its three disjoint files. Only the claimed new revision, tests and own evidence/pair were written. Original20261023 source/test/manifest/activation/receipts and shared4 were not edited. The original check and actual01 receipt are also bound unchanged in the new pins.

## Finding responses

**DIAG-SNAP-01:** snapshot acquires the same state lock nonblocking. Failure returns None; wire is empty/non-valid, and both parsers return childnull/UNKNOWN/acceptedfalse/lifecyclefalse. No default/stale53-key record, guessed counter or first-latch overwrite is emitted. No snapshot cache is used. Fakes cover old local0/hidden shared1, earlier AUTH_REJECTED, no prior snapshot and closeIN_PROGRESS contention; the shared dictionary remains unchanged and outer cleanup/disposal is not called. Coherent busy snapshots preserve current counters and remain UNKNOWN, not safe completion.

All state/count/latch and same-handle close reservations commit under the same lock. DBAPI, properties, proof cursor, handoff, close and disposal run outside it. Owner busy spans proof/handoff and its own failure cleanup; an unhanded owner may close after its work unwinds while the request remains active. The owner reserves close_attempts1 before foreign close and reentrant close cannot reserve again. Outer cleanup defers during busy work and never retries a failed/unconfirmed owner close through disposal. First failure stays latched while secondary cleanup failure remains visible. A no-handle connector failure remains UNKNOWN. CLOSED_OBSERVED means strictly observed same client handle closed after tracked work settles; no server/global/descendant proof.

Six new fields are db_phase, db_failure, dbapi_calls, close_attempts, db_close and db_completion; existing47 meanings remain. Exact version/key/enum/bool/int/range/relation checks, original positive/failure predicates and transport/exit/drain prerequisites are retained. Wrong/duplicate/missing/extra/type-inconsistent data and no-record replies fail closed. Fakes check bounded serialization below4096; this is no universal ABI or real scheduling proof.

**DIAG-EXIT-01:** caller invalidates the exact global exit slot with an object sentinel immediately before ONE fixed fixture/missing-target invocation. Only a newly observed exact int under this enforced script-only topology is forwarded; null/bool/string are not coerced. Missing/throw/normal-return routes publish verifiedfalse, forwarded_exitnull and outer91. The fixture is hash-bound and compared with the complete expected no-native source while held read-only. Thus no contaminating native call can supply an unrelated exit in this fixture topology. This is not an arbitrary-script freshness proof; any future real target needs a separately reviewed topology/completion witness or UNKNOWN. Nine processes launch the caller through pinned -File argv; the historical actual01 -Command boundary was not replayed or diagnosed as proven. Its1/2/2 evidence remains unchanged.

## Pinning, exact commands and environments

Before either validation, public-pins.json8511 bytes/SHA256 e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a and dispatch-01.json941/79e129c09030f48eff95da5bdb15d2bf85fa72e67c2cdbacd934ab4611981b74 were written. Seventeen selected input size/hashes and full ancestor nonreparse paths were checked; no credential path/stat/hash/decryption. Original failed twelve-file Read-DiagPin bundle was not rerun or diagnosed.

An earlier pin-authoring shell command0a955d had a parse-time quoting error, exit1. No statement/test/native child/pin file executed from that command. The authoring expression was corrected before the successful a3d5ef metadata/pin dispatch; it is not a test retry or an environment/permission bypass.

Executor for both validation tool shells: C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe, loginfalse, cwd C:/Dev/qa-visual-automation. Exact A payload:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validate-python.ps1' -PinsSha256 'e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a'
exit $LASTEXITCODE
```

Its sole Python start uses the approved exact argv:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_observation_delta.py --tb=short
```

The Python environment is cleared and populated only from the pinned existing SystemRoot/WINDIR/PATH/TEMP/TMP/USERPROFILE/LOCALAPPDATA/APPDATA/PROGRAMDATA values and PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, empty PYTEST_ADDOPTS/PYTEST_PLUGINS. Environment hash da8b2ac50c171de3feb4228a1254e744497a260e8d256786f01e612c372c7db6. No backend conftest/cacheprovider/plugin autoload. Tripwires retain any attempted forbidden effect even if caught: application/driver imports, process/network/thread starts, filesystem mutations and credential-file open are denied. Source is directly compiled inertly; no application/nativeOCR execution.

Exact B payload, after A terminal exit/drain:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validate-fake.ps1' -PinsSha256 'e73df5c197336b24c6f0ad4dd89a5925c1c8bdca2330ef093be3dc8654b49f1a'
exit $LASTEXITCODE
```

B executes172 fabricated parser cases,8 transport cases and predecessor rejection, then invokes the exit matrix once. Its nine fresh PS7 children each use `-NoLogo -NoProfile -NonInteractive -File <fixed caller.ps1> -Mode <fixed mode> -FixtureSha256 f64983e4b01782ab4f60deca00e0b5c102aa2ec6592677796970847692d6cf97`; the complete nine literal argv arrays are in public-pins.json. Their environment is cleared and contains only SystemRoot/WINDIR/TEMP/TMP, hash5c23ad405a77687a6bf26118d75675488be61e6fd66db9e731a023256cf96e81.

Each exit child has10s run limit +3s owned termination/drain allowance,4096-byte per-stream cap and10ms polling. Only that process handle may be killed; unconfirmed exit/drain/runtime failure stops remaining starts, no retry/probe. The Python monitor has30s plus3s owned termination allowance and16384-character retained-output cap. No timeout or kill was needed. These are finite monitor rules, not universal OS/process-tree guarantees.

## Actually executed results

| Validation | Count / actual outcome |
| --- | --- |
| A wrapper / Python |1 /1 start;24 tests PASS in0.12s; Pythonexit0, exitconfirmedtrue, streamsdrainedtrue; stderr empty, timeoutfalse/kill0 |
| A original tool4d8a4a |terminal outerexit0, wall1.2267394s; wrapper elapsed1084ms; UTC13:55:46.7847167→13:55:47.8776089 |
| Shared wire matrix |172 cases checked within Python's focused test and independently172 PS cases; both match declared expectations |
| B harness / transport / predecessor |1 harness;8 transport cases; old connect_attempts1+closedfalse/physical0 and childnull predecessors rejected |
| B original toolc7cc1f |terminal outerexit0, wall4.275653s; UTC13:55:55.6968264→13:55:59.8368857 |
| Exit processes |exactly9 attempts/9 starts/9 confirmed exits/9 drains/9 matches; no retry/extra baseline/probe |

UTC times above are on2026-10-25, corresponding to22:55KST that date. Distinct tool/monitor/pytest intervals are not interchangeable.

| Mode | Actual outer exit | Verified forwarding |
| --- | ---: | --- |
| Explicit0 / Explicit2 / Explicit4 / Explicit7 |0 /2 /4 /7|true |
| Stale7Explicit2 |2|true |
| UnsetReturn / Stale0Return / Stale0Missing / Stale0Throw |91 each|false; UNKNOWN, forwarded_exitnull |

The nine target-script attempts occur inside their caller processes and are not nine additional OS starts. Validation process accounting is explicit: two tool outer PS shells (B shell is its harness), one Python child and nine exit PS children =12 starts in this validation domain. Authoring/public-read tool shells are not hidden baseline tests; this is not a whole-host process audit. Sufficient first PASS closes further A/B calls; retries0.

## Evidence and remaining limits

Evidence parent: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-01/.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| python-01.result.json |493|a112dfd1c1eed34f879abbe776c76b46cc92c68d84c32f252c0d1f3fef60bac9|
| ps-01.result.json |5729|573c14b8bd43a5f50d8eb069423f443141622241bb606fcb52485d9621ab78b6|
| original-tool-observations.json |7804|d83cd303e4a6fc201cec68373b05e84769036e4ea1c554064c356d256fb166f7|
| python-01-stdout.txt |495|6e4c51c47704e78a360629c3f0b86e63782a08d1c8339e189414c691bc2ade40|
| ps-01-stdout.txt |5731|d477c9e49082e3ed3c1d572a3e6458b0908b11b00b21c238987cb794effbb96c|
| source-evidence-seal.json |6079|55d6dec8e2f1869ad280140464bb33e3824ef911ab5272b361d7863b1ee71075|

The original complete tool outputs equal their final receipts+CRLF and actual outer exits are0; both sessions completed directly without a yielded live session. CreateNew claims preceded starts. Post-validation e9e85d checked all17 pinned inputs unchanged and sealed26 selected source/evidence files; the seal contains all source/test/fixture/claim/receipt hashes. This is saved-public-file verification, not another test or dependency/ABI qualification.

Review input12898/f2f4f3816bd58f6238ba0478096c28299721e870ae036061148c7cf02388b631 and handoff4430/34e32910d69abe0a5ec4712cae57d5186117dba16126297f7c223ad49ceb1a43 were whole-read/hashed. Prior design/Peirce work was reused. Aristotle01a1734c-90a5-7391-8d71-5bd8718d21a3 authored only caller.ps1/exit-cases.ps1/stub; requestedsol/high actualunverified, execution0, completed/closed. Parent owns ready/policy/tests/integration/pins and all validation execution. This support is not independent08 acceptance.

Limitations: fake scheduling/locks and handles do not prove real driver/native thread interleavings, DB completion, ASGI/SQLAlchemy integration, server termination or general-script exit freshness. Those real paths were not activated. The53-key parser has deterministic synthetic coverage; it is not an authenticated readiness receipt. The original check49 behavior and failed predecessor remain unchanged; no observation/grant/path change repairs old UNKNOWN. Real API/HTTP/DB/credential read-stat-hash-decrypt/nativeOCR/Docker/host probes, install/settings/ACL/security/delete/commit/push/deploy: NOT_RUN. No earlier pure/health/schema suite was rerun. No actual activation/cycle was created and no acceptance ID promoted.

Next: existing PM routes this matching source/fake result to existing08 for independent review of the two findings. Any later implementation wiring/runtime/safety disposition needs its own exact scope; current DBcompletionUNKNOWN still blocks actual02/overlap. Delivery, review start/acceptance and PM adoption remain separate.
