# REVIEW-HYPERV-READINESS-001 / 08 / r3 implementation review

2026-10-04 Asia/Seoul. Root C:/Dev/qa-visual-automation. Existing reviewer 01a06d9e-1f60-74e0-b8f2-c5af626c0f32. Independent static implementation review, not a new task or a reopening of DONE r3 contract acceptance. Branch/commit: null/null. Difficulty high: local admission, transport lifetime, hidden execution and one-shot consequences. Requested gpt-6.1-sol/high; actual model/reasoning unverified.

## Verdict

**CHANGES_REQUESTED / NOT_EXECUTABLE. Seven required findings: one P1 and six P2.** The PowerShell payload can dispatch a selected read after its own post-writer clock gate returns false. The current fakes do not model the PowerShell success-stream aggregation that causes this bypass. Human-reported 186 passed/0.53s does not resolve this static counterexample or certify the reviewed source's execution.

This verdict applies only to the exact implementation candidate below. Accepted r3 policy/contract remains accepted; no external latch, hard32/64MiB, full-stop or cancellation-ack certificate is reinstated. Approved same-attempt internal continuation after an external deadline/receiver loss remains possible only under the retained actual payload-local gates. Fixes belong to 03; PM owns resubmission/activation/state disposition. No product/owner code or shared state was edited by 08.

Actual management launch/R1/R2/R3/input/poll: 0/0/0/0/0/0. One-shot grant UNCONSUMED. FullQ0 NO_GO; 12 desktop/P3 AC NOT_RUN; PROOF BLOCKED; Phase1/2 ACCEPTED and Phase3 IN_PROGRESS remain unchanged. This is neither PREP DONE nor actual-query activation.

## Authority and exact input identity

Read live AGENTS.md, docs/prompts/08_reviewer.md, handoff template and current relevant TASKS/PROJECT_STATE/ACCEPTANCE/DECISIONS sections. Current state admits static independent review, not execution. Frozen activation: `.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-r3-implementation-01.md`, SHA256 `7ec15a616e62637dc8f0c13f07e32a91a91b6228604527c953251ba4d10477be`, 6606 bytes. Approved policy: `.orchestration/handoffs/PM-hyperv-internal-read-policy-20261004-01.md`, `f2fcf62244007cd25d9038387e5c303a5842f053293b6d0b0f615501cf252cf7`, 4305 bytes.

Frozen 22-input manifest: `.orchestration/reports/PM-hyperv-implementation-review-inputs-20261004-01.json`, SHA256 `62d72866cceeafb1afe84efccc217bbe07c4e1248b2904fea8364ab3f999cf74`, 4520 bytes. Initial independent 22-file hash/size check receipt 7b0010 MATCH/300614 bytes is reused. Resumed prepublication continuity check 176a2d exit0 again matches all22/300614 with no mismatches and matches activation/manifest/policy pins. Integrity is not behavioral PASS.

Package paths in the table are relative to `.orchestration/reports/PREP-HYPERV-READINESS-001-03/` unless stated otherwise; this does not authorize executing these files.

| Frozen artifact | SHA256 | Bytes |
|---|---|---:|
| readiness.ps1 | 3dea0d9e74810df766f4e089773471d4b15225ba2a8c6f7dcb0bab0f84ff5ca4 | 12034 |
| agent-binding.js.txt | 4be8eb83f481f127538d429cd9c5873c775b5314719f1258c6067f62207c08de | 20347 |
| readiness_policy.py | 3b849f0add477cb4dcb7156f943dfc38727ea2dcd845f99a8ba7b69759b518a8 | 36307 |
| test_readiness_policy.py, current | 0cee1488acb9a50f8163c504e973a51d9ee99439c8b43a820a8bc2e59dab56bf | 44209 |
| payload_source_fake.py | a10e2e5d4fc48343e86146c54f691d24315e04a55190216a0f887eca9f6095e1 | 10086 |
| invocation.json | 472f820b590f5b24ab3903b3d3afad7d0c05c27cbc9c43fff95a8e892467520f | 10567 |
| fake-results.json, historical | 4ea7a8d0193779050bcc690886626a3e66e5fec5bec7dd8cd9c39cc10225984c | 7201 |
| docs/architecture/hyperv-readiness-amendment.md, root-relative | f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4 | 35831 |
| ../PREP-HYPERV-READINESS-001-03-console186-01/user-console-receipt.json | ccaf3a641853ad6bebd5e26f6cd6228fb2ad56ebab0a60c197f0cbd4486f3489 | 1708 |

The accepted prior own r3 contract report/handoff are pinned in that manifest as `59dda481a01f75829464054053ab63f3bed589a81e65c7346e7a46c145a61793`/16433 and `99ad87d48f8e6275c2dc34d744c1b32818ff67dd0881d4c30b671e86fc82ad93`/7514. Reused as contract authority, not rerun or reopened.

## Required findings

### HYI08-001 / P1 — mixed PowerShell output bypasses the local post-writer denial

Anchors: readiness.ps1:55-75, especially Write-Output at68; Enter-Read:114-128, especially123/126/127; caller176; R1 dispatch184-185, R2 dispatch200-201, R3 dispatch211-212. Accepted contract62 requires a newly expired/invalid clock after admission writing to deny entry.

PowerShell functions return all success-stream objects, not only the explicit return expression. `Write-ScalarRow` emits the admission string inside `Enter-Read`. On a post-writer clock denial, this function therefore produces the admission-row string followed by `$false`. The caller evaluates `if (-not (Enter-Read ...))`; a multi-object array is truthy, so the denial branch is skipped. The returned evidence string is also consumed by that conditional rather than independently emitted to the receiver.

Static counterexample, NOT_RUN: valid p0=10/deadline=300000010, first clock=20; admission output succeeds; second clock=deadline. Check-LocalClock sets stop/LOCAL_TARGET_REACHED and returns false, Enter-Read emits `["R1_admission=...", false]`, caller176 takes the dispatch path and R1 starts at185. The next local stop test is only after that query. An invalid/backward post-writer sample has the same mixed-result problem. This is not the accepted non-atomic clock-to-dispatch gap: the explicit denial is already observed before dispatch and then ignored by boolean conversion.

Required: separate the single control result from success-stream evidence; preserve independent row publication and writer-fault semantics; consume an unambiguous scalar boolean at the branch. Add source-coupled regression coverage for post-writer expiry/backward/error and successful admission with emitted output. Do not merely retest the extracted clock predicate. No fix or runtime counterexample was executed by 08.

### HYI08-002 / P2 — operative PS/JS control flow is not meaningfully covered by predicate/string checks

Anchors: test_readiness_policy.py:334-360 manually calls the extracted predicate after a fake writer;374 checks ordering against a comment, not the actual second gate. payload_source_fake.py:185-197 extracts condition/literal returns and ignores intervening statements and success-stream output. JS tests754-783 and878-888 inspect strings/ordering, not branches or returned-row projection.

Static mutation counterexamples, NOT_RUN: removing the actual PS check126 while retaining its comment does not change those post-writer assertions; inverting JS269 `if (timerReady)` leaves the JS anchors present while changing timer-input behavior. The adapter cannot detect HYI08-001 or faithfully respond to an inserted unconditional return/throw outside its extracted conditions. These are missing source-coupled checks, not evidence that the existing JS branch is currently inverted.

Required: make the operative post-writer admission/caller, JS timer/session/one-input/disarm/await and returned-record projection branches test-sensitive to removal/inversion; document any deliberately restricted adapter semantics and fail closed outside them. Include output aggregation, missing selected/terminal rows, local writer faults and absence of successors. Preserve the no-native/no-host pure-fake scope. Do not label static strings as actual routing/timer/runtime PASS.

### HYI08-003 / P2 — controller model's integer domain disagrees with the actual binding

Anchors: readiness_policy.py:518 accepts any Python int as exit,548 accepts any positive int as session. Actual JS240/255/261 requires safe integers.

Static counterexample, NOT_RUN: session_id=9007199254740992 (2**53) is accepted by ControllerModel and can admit modeled input at30000ms; actual JS rejects it as NO_SESSION/input0. Unsafe positive/negative integer exits also differ between the model and binding. Existing simple int/type cases do not close this boundary.

Required: align model session and exit validation with Number.isSafeInteger (session additionally >0), including the exact safe edge and edge+1, booleans/nonintegers/null/error-response precedence. Cover F05/F07/F13. This is a fake-fidelity defect; the actual JS safe-integer guards are present.

### HYI08-004 / P2 — pure evidence projection can publish OBSERVED without selected values

Anchors: readiness_policy.py:432-436 copies an OBSERVED completion with missing value as None;732 checks outcome/execution only. Current test helper564-568 always supplies normal selected values. Contrast actual JS147-162, which rejects missing selected rows and inconsistent OBSERVED terminals.

Static counterexample, NOT_RUN: each R1/R2/R3 receives a visible E actual_entry and complete/outcome=OBSERVED without value, with record overall=OBSERVED and empty raw. The Python projector sets START_OBSERVED/OBSERVED for all three and value=None; serializer can retain overall OBSERVED. Wrong field types, schema/name and R3 cardinality likewise have no validation at this projection boundary. This does not demonstrate the actual JS parser has the same missing-value bug.

Required: validate step-specific selected fields/types/cardinality before retaining OBSERVED in the fake evidence representation; missing/malformed values must become UNKNOWN/NOT_ESTABLISHED without inventing entry absence or additional queries. Add F09 omission/malformed-value cases coupled to actual selected-row projection. Keep visible ERROR precedence.

### HYI08-005 / P2 — pure serializer fails to apply the event-count cap including its own events

Anchors: readiness_policy.py:678-683 validates provenance/visibility but not count;746 appends publication_accounting and786 appends raw_prefix_omission. Frozen invocation production_schema.events (206) and actual JS35-42 specify at most64 with omission/incompleteness marking; the fake schema note distinguishes representation but does not establish equivalent cap behavior.

Static counterexample, NOT_RUN: a small list of64 visible C events is within the metadata byte reserve, yet publication_accounting produces65 published events; raw clipping can add another. No event-count incompleteness marker is set for that excess. Byte limits alone do not enforce event limits.

Required: account for generated accounting/omission/terminal metadata in the common64-event budget, mark event loss/incompleteness, preserve already observed primary ERROR and retained provenance, and keep payload row budgeting distinct from event budgeting. Exercise63/64/65 inputs and generated-event combinations. The actual JS event guard is present; this finding is about the fake serializer's unsupported equivalence claim.

### HYI08-006 / P2 — further raw clipping overwrites an already known omission count

Anchors: readiness_policy.py:734-741 initially preserves prior omitted_bytes, but780-781 replaces both total omitted_bytes and omitted_returned_raw_bytes with only this publication's new clipping amount.

Static counterexample, NOT_RUN: returned ASCII raw950273 bytes; supplied evidence source_total_bytes=950373, omitted_bytes=100, completeness=EVIDENCE_INCOMPLETE. Reserved raw budget=983040-32768=950272, so one more byte is clipped. Serializer publishes total omitted_bytes=1 rather than101. The returned-raw omission of1 is correct; it is not the cumulative known omission. Unknown totals must remain unknown.

Required: separate cumulative source omission from current returned-prefix omission; preserve/add known prior loss where its provenance establishes a cumulative total, otherwise publish null with explicit scope. Include already-incomplete+additional-clipping, unknown-source-total and escaped UTF8/UTF16 cases. Keep all final JSON/summary bytes counted and no uncounted raw sidefile.

### HYI08-007 / P2 — resubmission needs a current, explicitly attributed candidate/evidence binding

Anchors: invocation.json implementation_pins still names test a97afe3489dcf69155ec20f9dba92e739fc61628b5e59bce0377ccf9573b234a/44085 and tests.status NOT_RUN_ENVIRONMENT_PROCESS_CREATION_FAILED; frozen fake-results/publication-integrity/initial paired report describe that historical submission. Corrected current test is0cee...56bf/44209. New console receipt explicitly leaves executed hash, exit, raw receipt and execution time null. Current manifest supplies accurate review inputs but is not a retroactive run binding.

Required: after 03 corrections, submit NEW versioned combined candidate metadata that binds the current PS/JS/model/test/map/invocation and evidence provenance to one reviewable revision. Preserve all historical files and receipts; do not rewrite old results or invent missing run data. Explicitly resolve the meaningful source-coupled F/T verification gate and its execution attribution before executable admission. If facts cannot be recovered, keep them UNKNOWN and state what verification/PM decision remains necessary; the reported186 cannot silently substitute for that gate. This is not a demand to rerun tests or ask the human again in this static review. No execution/retest is authorized here.

## Fixed commands, flow and assurance boundaries

The pinned JS invocation matches the frozen future_launch contract: functions.exec -> tools.exec_command, command invoking only the named readiness.ps1, workdir C:/Dev/qa-visual-automation, login=false, tty=true, yield_time_ms=10000, max_output_tokens=2000, no shell override or escalation. One optional tools.write_stdin uses the same initial-response positive safe session, chars U+0003, yield_time_ms=250 and max_output_tokens=2000. There is no empty poll, retry, fallback, successor launch or cleanup query.

Exact selected cmdlets appear once and in R1/R2/R3 order:

```powershell
Get-Service -Name vmms -ErrorAction Stop
Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop
Get-CimInstance -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -Filter "Name = 'vmms'" -Shallow -Property Name -ErrorAction Stop
```

PS static positive observations: fixed identity/order/count admission predicates; positive signed Int64 p0/range before deadline arithmetic; UTC wall-clock expiry/backward checks; writer validation/throw latch; immediate count increment before each selected query; result/cardinality checks; returned-entry versus caught-error entry UNKNOWN; no output retry after writer fault; first ERROR retained. Advancement226 is conditional on writer/stop/prior outcome. However, those predicates do not repair the actual caller bypass HYI08-001. Header/admission/selected/error/clip/omission/terminal writers increment the common row counter before output. String.Length enforces UTF16 units256/257; label regex uses absolute end `\z`, not historical `$`; JSON-string non-ASCII UTF16 units are escaped to ASCII. Runtime support of these primitives remains unverified.

JS static positive observations: prelaunch admission205 and store reservation217 precede launch; relative30000ms timer248 immediately precedes sole dispatch251; owned initial response only; explicit exit0 prevents late input; safe session check261; early-overflow/timer share input reservation229 before dispatch234; failed input consumes it; tool errors stop further calls; disarm finally settles timerGate even if clearTimeout throws; launch, timer and input lifetimes are awaited, including finally279. Capture/row parser verifies string/256-unit/ASCII rows and duplicate/count bounds. Project ignores admission/intent as entry, guards selected values, terminal and exact OBSERVED consistency. Publication reserves metadata, counts serialized UTF8 bytes, marks raw prefixes/incompleteness and stores no sidefile. No mandatory actual JS-control finding was established in this static lane; this is not live JS/tool qualification.

c0 is controller timer arm and p0 is payload initialization after startup; no shared/certified monotonic origin, elapsed mapping or atomic dispatch exists. An in-flight query may exceed the local target, and fixed eligible continuation can outlive the external timer/receiver. Session/exit/input success does not certify provider/full-domain termination. Unknown handles/memory/peaks/upstream capture/native history remain UNKNOWN. Model-local counts, intent and exit0 do not fill receiver-visible per-read counts or NOT_RUN. Selected visible ERROR survives raw/event evidence loss; hidden errors are not imported into receiver truth.

## F01-F13 / T1-T5 coverage adjudication

All behavior below is **NOT_RUN by08**. These rows describe static test/source coverage, not individual PASS results inferred from186. Existing case-map IDs and support analysis were reused; current explicit-ID correction preserves input/assertion order and only inserts124 bytes. Support count arithmetic39 unparameterized +147 parameter instances =186 establishes consistency, not execution coverage.

| Requirement | Static mapping and limitation |
|---|---|
| F01 | Model prelaunch/wrong identity and extracted state predicates; actual JS admission inspected. No runtime/pin qualification. |
| F02 | Modeled selected callbacks/order and explicit exit0; actual fixed dispatch/await/disarm inspected. JS source branch coverage gap002. |
| F03 | Injected29999/30000 timer and one-input reservation; actual arm/wait source present, no live timing/routing proof.002. |
| F04 | Separate origins, late completion and delayed R2 modeled; actual p0 and late explicit-exit branch present. Local actual bypass001/002 limits these traces. |
| F05 | No-session/missing-exit modeled; JS safe-session guard present. Model unsafe integer mismatch003. |
| F06 | Failed/missing-exit input consumes model reservation; actual shared input reservation/catch inspected. No cancel-effect certificate. |
| F07 | Tool-error/disarm/invalid exit models and actual catches inspected. Unsafe exits003, JS branch fidelity002. |
| F08 | Non-running R1/selected error/schema denial modeled; actual priorOk/writer/error branches inspected, no provider execution. |
| F09 | Cardinality/schema selected-result tests exist. Actual JS missing-value/terminal safeguards inspected; Python projection gap004 and static-only parser coupling002. |
| F10 | Scalar/label/row64/UTF16/JSON escaping and evidence983040+summary65536 limits modeled. Pure event cap005 and cumulative omission006 not established. |
| F11 | Receiver loss versus local writer throwing callbacks modeled. Actual writer catch/stop and receiver-overflow source present; no actual output-fault or full-stop proof. |
| F12 | Extracted signed clock/range/equality/backward predicates tested in source, but reconstructed post-writer path misses actual control behavior001/002. |
| F13 | Reentrant reservations, intent/entry/actor/visibility/conflict models exist; actual entry UNKNOWN and shared input source inspected.002/003/004 affect equivalence. |
| T1 | Fake prelaunch rejection yields model no-start/count0; actual grant/routing missing-state proof is not a native certificate. |
| T2 | Delayed origin/R2 continuation modeled independently of controller; hidden execution remains UNKNOWN. Actual local gate fidelity001/002 unresolved. |
| T3 | Receiver-loss continuation and usable entry-only projection modeled; hidden remaining reads UNKNOWN, not assumed absent. |
| T4 | Modeled expiry/local denial visibility versus hidden denial; source-coupled denial at actual call boundary fails001/002. |
| T5 | Late exit0/input0 and writer-fault-with-time remaining modeled; lost no-start/terminal leaves receiver UNKNOWN. No provider-stop proof. |

## Provenance and metadata judgment

Read exact correction report/handoff/diff and console supplement/receipt. The old test pin a97...234a/44085 is retained by test-before.py.txt; current0cee...56bf/44209 adds seven short ASCII literal IDs, not weakened test inputs. Case-map comments describing a historical trailing-newline `$` issue are historical; current PS uses `\z`. Do not reopen that corrected issue or falsely treat a stale note as current code behavior.

Human message01a1069b-3d32-75d1-90b6-185c926fbbac is attributed by PM_DIRECT_HUMAN_READ in receipt ccaf...3489 to context turn01a1069a-bf50-7831-9741-24729ff4056e/root and `.venv/Scripts/python.exe -m pytest .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py -q --tb=short`. Reported186 passed/0.53s is **USER_REPORTED**, not08/PM/agent behavioral PASS. Execution source SHA256, exit, raw receipt and execution time are UNKNOWN. Current pin continuity cannot retroactively establish the execution hash. Historical failed app launches d1c637/ca065f and old NOT_RUN fake-results are preserved, not overwritten by this attribution. No environment/permission diagnosis or runtime substitution was made here.

Review entry is satisfied for static review; executable admission is not. Static defects alone warrant CHANGES_REQUESTED, independently of missing runtime evidence. Metadata corrections must be NEW and exact revision-bound, not historical receipt edits. No raw session collection, permission recreation, alternate App Server/CLI or fresh human retest request was used in the resumed implementation review.

## Actual static checks and support disposition

Reused initial22-pin PASS_STATIC receipt7b0010. Resumed actions were named Get-Content/rg text reads, one-based source excerpts, Get-FileHash/Get-Item and Test-Path, followed by apply_patch of only own NEW publications. Exact continuity command pattern: `Get-Content -Raw -LiteralPath <frozen manifest> | ConvertFrom-Json`; for each explicit manifest.files entry, `Get-FileHash -LiteralPath <root/path> -Algorithm SHA256` and `(Get-Item -LiteralPath <root/path>).Length`; compare to recorded sha256/bytes and sum. Result176a2d:22 files/300614 bytes/mismatches[]; activation/manifest/policy pins match; both output targets absent before creation.

Main source adjudication receipts: d5df14 fullPS numbered read;89d5c4 model/predicate/projection excerpts; c73bb1 JS source excerpts; afd891 case-map/invocation/diff and capture read;9a419c tests/adapter branch anchors;560ce4 current state excerpts;146b14 exact task statuses and accepted contract anchors. These are source reads/manual semantic deductions, not executed owner code. An earlier over-broad text output was truncated; the operative PS/JS/model/test/state anchors were reread in bounded excerpts. No behavioral result was inferred from truncated output.

Existing disjoint supports all completed and were closed, without respawn/reassignment:

- JS/transport: Parfit01a106a9-2795-7fd1-9395-af11e3eb137d, requestedgpt-6.1-sol/high, actualunverified. No mandatory JS-control defect; static-anchor qualification caveat retained.
- Fake coupling: Leibniz01a106a9-2893-7ea3-894f-617ab98c5da5, requestedgpt-6.1-sol/high, actualunverified. Findings independently adjudicated into002/003; restricted-predicate limitations retained.
- Evidence/serializer: Maxwell01a106a9-29dc-7842-b9e7-6b4094e34e8b, requestedgpt-6.1-sol/high, actualunverified. Findings independently adjudicated into004/005/006 with explicit fake-versus-actual-JS boundary.

Parent owns001,007 and the integrated verdict. Support recommendations are advisory; every mandatory finding above was checked against its operative source anchors. Support source/hash checks are static only; management/file/message changes by supports0. No duplicate completed contract review or new user task was created.

NOT_RUN: pytest collection/rerun, Python start/import/AST execution, ownerPS/JS/agent execution, PowerShell parser, runtime/clock/host/native/provider queries, PTY/cancellation probes, installs/venv/environment/security changes and alternative runtimes. No Commit/Push/deploy/data/DB/fixture/copy/build operation. New paired review publications must remain <=65536 combined UTF8 bytes and <=1MiB total; final readback/hash/size and postpublication frozen-input continuity are supplied with the external handoff receipt, avoiding self-hash cycles.

## Next owner and completion boundary

Return001-007 to existing PM for scoped03 correction and a new exact-pinned resubmission. Required code/evidence changes are not implemented here. A corrected candidate needs meaningful source-coupled fake evidence under separate authority, then independent08 review and PM's exact one-attempt activation. Do not populate the admission store, consume the grant, mark PREP DONE or promote any phase/AC from this report. Paired handoff pins this report; PM notification includes final hashes/sizes. Delivery, PM intake/adoption and any later execution are distinct and are not implied by publication.
