# BACKEND-OCR-001 /03 — binding source candidate

2026-10-30 Asia/Seoul. SOURCE_IMPLEMENTED / FIXED_FAKE_CANDIDATE_PREPARED. New source is ready for the minimum independent source review and PM exact fake activation; imports, compilation, pytest, product-parser and runner execution are NOT_RUN. This submission does not close implementation findings or claim a fake/runtime PASS. High/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium unchanged. Branch/commit null/null.

Authority: C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-source-activation-20261030-01.md. Original02 binding plan, accepted architecture20261030r1 and08 matching review are reused. BIND-CALLBACK-01/BIND-FINISH-01 are CLOSED_DESIGN only. No new design round, old suite replay or duplicate helper was started.

## Actual four-file implementation

All four destinations were absent before authoring. Only these NEW files and own bounded evidence/pair were written:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py |27805|32e7b42863f5e42a191095d2115a05a22f6a4e4ccfb0658d46835e80cea6efb8|
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1 |2336|31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0|
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1 |8398|0e81d2bdf96962297816208ec8bae2fa9e3f2341b5c1987a588a612ec160d9a2|
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py |23382|478245fc0cd8a14ee6c501ebd5347eda59bacf0af0d729cc652b081ea537cb9c|

runtime-binding.py has definitions only and explicit loaders for the pinned r1 gate, r2 decisions and legacy observe definitions. It never invokes legacy run() or automatically imports an application/driver. bind_engine_events registers the actual new do_connect/checkout/checkin/before/after/error callbacks. do_connect validates fixed5434 target parameters before the accepted gate.connect path; the accepted gate remains the sole connector/proof/handoff/owner-close implementation. No duplicate verifier/open path was added.

SQL reservations hold binding identity, phase, monotonic generation, raw/connection/record/checkout lease and execution-context/cursor identities. Strong context references and retired entries are retained for the bounded lifetime. A reused context is permanently ambiguous for that binding: neither the current attached token nor otherwise matching raw/cursor can authorize completion. Rejected B never replaces/removes A's attachment or calls sql_finished. Matched after/error atomically reserves SQL_COMPLETING and only that successful generation may call the base completion once. A failed begin retires only its own settled reservation; unexpected busy state is quarantined. Actual exact-bool many and actual string SELECT/SHOW eligibility are passed to the base guard. Checkin requires the one matching raw/record lease, idle operation and exact successful base return.

Every adapter reservation/state update uses control->gate order. Base calls, connection properties, context attachment, driver/proof, dispose, listener and storage functions run outside shared locks. Unknown/non-SQL/late events cannot release connect/SQL/dispose ownership or invent a first driver diagnosis. Legacy active property assignments forward to the gate.active method outside locks under a separate request-transition reservation; its method is not overwritten. Finish cannot race past that reservation.

finish_observation owns OPEN->CLAIMED->TERMINAL. It claims before trying the gate, returns pending/null UNKNOWN on reentry and detached copies of the same immutable terminal result on repeats. Lock failure/deferred/unresolved ownership terminalizes UNKNOWN without retry or guessed cleanup. A distinct cleanup-decision reservation and disposal entry/result track whether the base declined, the foreign callback entered, returned or raised. No second outer_cleanup/dispose or explicit-close fallback is introduced. Listener close has one independent reservation and a single fileno observation after shutdown safety is confirmed. Storage/setup/bind/lifecycle values come from their actual injected observation owners, not prefilled flags. A detached COMPLETE candidate must pass the retained r2 resolver and revalidated publication before stage COMPLETE commits. Late violations remain local diagnostics after publication.

caller-binding.ps1 exports fixed descriptors and a fabricated completion bridge. The nested public outcome retains all53 child fields or null plus accepted/health/lifecycle. Actual outer, wrapper and native exit values stay separate; completion_verified/completion_accepted add aggregate exit consistency without rewriting that observed outcome. Fake exit capture is exact-int only and never generalizes the old fixture-only caller into a real launcher. There is no process-launch/credential/real-entry branch.

## Prepared focused verification — NOT_RUN

The test file contains23 test functions and four finite parameter lists (planned31 pytest cases). They install the actual callbacks in a fake registry and drive the actual legacy observe coroutine through scoped fake server/socket/reader/writer/asyncio/clock behavior. Standard network/process/thread starts, real application/driver imports, credential-file open and file mutations are trapped; substitutions restore after each case. No actual event loop/socket/driver is needed. These are written assertions, not execution evidence.

Prepared cases cover normal full53 output, matched SQL error, A pending/B rejected/error, duplicate/stale completion, reused context retaining A's current attachment without releasing it, wrong raw/cursor/connection/generation, premature/mismatched/duplicate checkin, real many/statement eligibility, CONNECT/SQL_BEGIN/dispose errors, unexpected busy after failed begin, finish repeat/reentry/deferred/lock/publication failure, observed setup/storage/listener failures, missing idle proof, partial HTTP and immutable terminal history. Foreign-work assertions use injected nonreentrant locks. They do not claim real threaded concurrency or DB termination.

Prepared parent PS checks use only four selected existing synthetic full/partial/busy/null records, full public-outcome comparison, exit mismatch and five exact-int/null/bool/string/sentinel fabricated exit cases. Planned25 in-process assertions, one fixed pytest child, no extra PS children and no old matrix or nine-exit-fixture replay. No new generic runner or real binding execution entry was created.

## Fixed candidate and exact future command

Candidate file: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01/candidate-pins.json,6972 bytes/SHA256 **8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1**. It binds26 public source/dependency/design/activation/executor inputs with regular-file/full-ancestor nonreparse checks, the environment, fixed result paths and process/output/time limits. It is a source candidate, not execution authority. Existing source/manifests/claims/results were not regenerated or edited.

The following payload is fixed except for the later PM activation hash; **NOT_RUN**:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1' -PinsSha256 '8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1' -ActivationSha256 '<PM_EXACT_FAKE_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

Fixed executor C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe, loginfalse, cwd C:/Dev/qa-visual-automation. One outer PS process includes the pure parent assertions; it starts exactly one project Python child, no additional PS/process/baseline. Fixed child argv:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short
```

Cleared child environment receives only pinned existing SystemRoot/WINDIR/PATH/TEMP/TMP/USERPROFILE/LOCALAPPDATA/APPDATA/PROGRAMDATA and PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, empty PYTEST_ADDOPTS/PYTEST_PLUGINS. Environment hash **2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99**. It is rechecked before testing; drift STOPs. No environment setting was changed for this preparation.

The preserved owned-child monitor is definitions-only reuse:20s run target plus3s owned-exit allowance,512-character reads,4096 retained characters per stream,10ms polling, at most one kill of that owned handle. Exit/drain/timeout/cancel/output-limit/native exit are recorded separately. Unconfirmed termination/drain prohibits overlap/retry. These are finite monitor rules, not a hard OS/tree/descendant guarantee. Tool outer output/exit and final receipt must be compared after any authorized run.

Future exact activation path: C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-fake-activation-20261030-01.json, not created by03. Harness requires its externally supplied hash, scope BINDING_FOCUSED_FAKE_ONE, execution_authorized booltrue, the exact candidate hash, attempt=1/maximum_this_dispatch=1 and32-lowerhex grant_id. Without that later exact binding it cannot import the new bridge, run parent assertions or launch pytest. This is the PM internal next step; no routine user approval question is introduced.

Future fixed own paths, currently not written: evidence parent above/fake-01.claim and fake-01.result.json. CreateNew claim precedes tests. A sufficient first PASS stops testing; a claimed/preflight failure is not a free retry. Any justified remaining allowance needs separately reviewed exact scope and evidence; no reset/reuse of prior claims or grants. Current planned validation starts2; actual starts0.

## Actual work, inputs and checkpoint

Actual checks: named source/design/role/AGENTS text reads, bounded filename lookup, static source review and26 public size/hash/nonreparse bindings. Candidate publication0fc4d4 exit0. No source import, syntax compilation, pytest collection, product parser, harness or fake execution occurred. Consequently every prepared test is NOT_RUN, not PASS. No claim/result or real activation was generated. Current4-file syntax/interface behavior still needs the minimum independent source review and fixed fake evidence.

Accepted input report12601/602fa48b5873960d225b1b2b6627c9081f4c7bd861ef3743b93415989b09d49e and handoff4754/4d621c3a5555a5ccdf7d30d338b972203912c5961ccf6152ec7b9fe34deee255 match. Architecture r1 report17543/729b6e670fa86bf0ea364859927214fed9b9b55dc844fc4d6461896e8825b6d6 and handoff4870/b3fec8f6c1e98642a38a76e6ac9f115f87b4efda80f4780df2a3928079aeeb14 are bound alongside the original plan and preserved gate/r2/legacy code. The initial combined design display truncated; targeted lines53–112 filled the finish/field ownership/test contract before implementation. No design reopening or independent-review self-acceptance.

No actual DB/HTTP/host/Docker/credential read-stat-hash-decrypt/nativeOCR, installation/settings/ACL/security/deletion/commit/push/deploy. No shared4/other-role edit, old test replay, duplicate agent or new chat. actual01 CONSUMED/readinessFAIL/DBclosureUNKNOWN; original check49 unchanged and rejects its predecessor; actual02 NOT_AUTHORIZED; Phase3 BLOCKED. Source progress does not resolve those historical unknowns or qualify a real caller/app/driver/ASGI execution.

MD-first checkpoint: original owner thread01a06f50-21ad-7d41-9c55-676bf7d3d4fd, existing PM01a06f36-8c18-7e01-8783-34f726415b9b. Source/harness and fixed candidate are complete; source review, exact fake activation and independent result review remain. No process is running or approval wait transferred. Current writer stops at this candidate boundary after submission. Any later necessary successor must first whole-read this own MD/handoff, preserve pins/consumed rights/NOT_RUN and coordinate PM registry/single writer; no successor was created here.
