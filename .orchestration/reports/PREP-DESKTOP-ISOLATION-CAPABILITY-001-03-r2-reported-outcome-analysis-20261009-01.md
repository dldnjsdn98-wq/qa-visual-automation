# Backend03 — reported r2 outcome: finite read-only static analysis

Task PREP-DESKTOP-ISOLATION-CAPABILITY-001 / revision r2-reported-result-static-analysis-20261009-01.
Root C:/Dev/qa-visual-automation. Existing03 owner chat01a06f50-21ad-7d41-9c55-676bf7d3d4fd.
Status ANALYSIS_COMPLETE_ROOT_CAUSE_UNKNOWN_READY_FOR_PM_INTAKE. Difficulty 상; requested gpt-6.1-sol/high; actual unverified. Branch/commit null.
Scope: reported new user result only; historical r2 source/command ACCEPTED remains preserved. No source correction, new package, old clause/privacy/inventory re-review, runtime call or execution activation.

## Confirmed evidence and limits

PM assignment handoff 5642/d3ab4d8730ba20108b21b8b89c3dede129e0fb4f0c8267a2d2bf73bc7f22687c; entire text read2891d2/exit0.
User text exactly WRAPPER_REJECTED_START0_OR_INCOMPLETE_NO_RETRY, read directly by PM (IDs in sealed intake); ambient browser context excluded. Owner relies on that saved receipt, not user-session inspection.
Intake .orchestration/reports/PM-first-execution-route-20261009-01/reported-r2-failure-intake-receipt.json 2988/8adbdb3be0e23bd5adc437cdb3ebe439d9493b111e26184cef8ef720286f6e41; full817156/exit0.
PM66b195 reports current index167 metadata pins/3622635 unchanged, with named execution directory/receipt/reservation/prestart absent. This is PM saved-file observation, not this owner's all167 recheck, execution trace, or continuous-existence proof.
This owner527447/exit0 read11 exact named text pins/250956 bytes. Six current source/manifest/integrity/ownerpair pins match index entries. Host version, original exception, actual start calls and reservation consumption UNKNOWN.
Reported attempt CLOSED/noRetry/noReset; current PM user gate false. Historical final-adoption JSON still has fixedLaunchtrue and accepted source-only verdict: immutable past activation, not fresh authorization after this reported attempt. It was read as saved JSON, not executed.
Actual external fake results UNVERIFIED_NO_RECEIPT; agent candidate/runtime/fake execution NOT_RUN.

## Source control flow: all anchors below are wrapper.ps1 unless marked Python

Outer835..1046 encloses pre-gates, setup, inner trial and finalization. Catch1042..1045 prints the generic status without exception/start/reservation details.
Pre-gates841..918 precede evidence New-Item925; setup925..933 precedes inner934. Exceptions there directly reach outer catch with no prestart receipt. Inner934..1016 normally maps failures to primary, then cleanup1017..1039 and FinishTrial1040 follow.
Reservation940/737..760 consumes747 before write/close confirmation; prestart publication947 and recheck948 precede ProcessStartInfo949..962. StartCalls becomes1 at967 just before Start968; confirmed return is969.
FinishTrial charge768/772..773, record777..806 and encoding826 sit outside its narrow publication catches and can propagate to outer after a possible Start. Normal receipt-cap828 or receipt-write832 failure has a different fixed output.
Both direct pre-start rejection and later propagated failure fit source1045. No branch invoked. A parser/binding failure preventing entry into835 would ordinarily not be emitted by1045; without transcript the exact invocation and other outputs remain unverified.

## Conditional hypotheses, evidence required, and prohibited inference

| Hypothesis / anchor | Condition under which it fits | Missing evidence / limit |
| --- | --- | --- |
| Initial gate or path/seal failure,841..855; helpers18..53 | Explicit flag/seal/cwd/script path/read access/link/pin differs at invocation; terminating read or Demand exception | Original exception, invocation context and execution-time file state absent. Current file pins do not prove invocation-time match. |
| Modern hash API absent,853 before first ReadJSON | ToHexString or SHA256.HashData unavailable on the user's actual loaded runtime | Actual host/runtime capabilities unknown. Agent host is not a substitute; no capability call performed. |
| JSON API/parameter unavailable,69..73 called855 | JsonDocument type unavailable, or ConvertFrom-Json rejects AsHashtable/Depth/DateKind | Most specifically, unsupported DateKind could fail before any evidence creation. User edition/version, loaded types and exception absent; not established cause. |
| Fixed input/artifact/integrity/expectation/golden gate,863..913 | A named file read, JSON property/type, set, size, seal or capacity check fails | No semantic replay of completed inventories/privacy. PM current167 unchanged does not reproduce timing/ACL or prove target functions succeed. |
| Known3 or external adoption gate,ReadTrialAdmission915;320..450 | Launcher/config/base identity, locator, adoptions or final record cannot be read or fail exact gate | No private binary/config/base locator read; no runtime requery. Historical final record sealed today does not establish user's then-read state. |
| Evidence setup,919..927 | Pre-existing path, parent/link check or New-Item/read access fails | Current absence is not then-absence or permission evidence. No ACL query/change. |
| Pre-start inner failure,934..967;737..760 | Reservation creation/write/close, prestart write/recheck or ProcessStartInfo setup fails | Directory can exist without prestart. Reservation becomes consumed747 before write/close confirmation and before Start. Start0 would not prove unused grant. |
| Child launch/capture/result failure plus later escaped cleanup/finalization,968..1040 | Inner failure is handled, then unguarded later work throws to outer | StartCalls/direct exit/streams/original exception/receipt absent. Python bootstrap567..574 has its own BOOTSTRAP_REJECTED+exit2 route; wrapper999 rejects unsupported exit codes. Generic alone cannot identify Python or its old395970 failure. |
| Final receipt preparation or encoding failure,768..806/826 | Ledger/capture/record/serialization/runtime member access throws outside narrow catches | Could follow start0 or start1. Full generic output can omit primary despite r2 preservation logic; no receipt means no branch/cause attribution. |

Current directory absence is structurally consistent with an early gate or failed directory creation, requiring no assumed removal of an already-created directory. It is not a probability estimate or proof: unobserved timing, a different execution path/host, or later file disappearance has not been checked. Cannot infer Start0, no child, unused reservation, grant freshness, full stop, or permission to retry.

## Feature prerequisites: static version-family examples only

| Source feature | General release-family knowledge / confidence | Conditional consequence |
| --- | --- | --- |
| ConvertFrom-Json -AsHashtable,73 | Introduced PowerShell6.0; high confidence, not locally feature-tested | Default Windows PowerShell5.1 lacks this parameter. |
| ConvertFrom-Json -Depth,73 | Introduced6.2; high confidence, not locally feature-tested | Older cmdlet signatures can fail parameter binding. |
| ConvertFrom-Json -DateKind String,73 | Introduced7.5; high confidence from API knowledge; no external docs fetched or target call | An otherwise modern stock7.1..7.4 host can still reject this parameter pre-evidence. |
| Convert.ToHexString / SHA256.HashData,853/894/150/358/801..802 | Modern .NET5-era APIs; high confidence for standard API availability, exact user's loaded implementation unverified | Stock Windows PowerShell5.1/.NETFramework and PowerShell7.0/.NETCore3.1 are conditional compatibility examples; first hash expression853 can fail earlier than73. |
| System.Text.Json.JsonDocument,71 | Supplied by modern .NET/PowerShell stacks; loaded type/assembly availability matters, medium confidence for customized hosts | Missing type fails ReadJSON. Version label alone does not prove its actual loaded type. |
| ProcessStartInfo.ArgumentList,956 and Environment958..961 | Modern .NET process APIs; ArgumentList belongs to .NETCore2.1+ family; high confidence for standard API history, host member availability unverified | Failure occurs after reservation/prestart, before Start. It does not imply a fresh attempt. |
| FileStream.DisposeAsync().AsTask(),729/751 | Modern async disposal; default .NETFramework lacks this API, high general confidence; no target feature call | Reservation/publication can become uncertain after CREATE_NEW, independent of child start. |

Capability hypotheses only. User host/loaded types, rights and startup remain UNKNOWN. No agent-shell observation substitutes for the user's environment.

## Minimal additional evidence disposition

No further user action required for noRetry intake/static completion.
Proposal only: if PM needs host-family narrowing, one existing original-window banner/title/known-version clue, no new command or private transcript. Title may be ambiguous; it cannot recover exception/start/reservation. No direct user question.
Fresh exception/runtime collection, if needed, is DRAFT_REQUIRED_NEW_SCOPE. No $PSVersionTable/$Error/probe/hostswitch/retry/forcedreceipt/reset/newgrant/permissions action supplied.

## Exact immutable named inputs

Pins below were independently matched527447; repeated exact readback is supplied in own final. All paths relative to the fixed root.
- .orchestration/reports/PM-first-execution-route-20261009-01/trial-source-r2-review-inputs.json: 35901/590f1f947a53a23109d850329dad9003e3dd2c773d0faf58b2ea910a389ec881
- .orchestration/reports/PM-first-execution-route-20261009-01/trial-final-adoption-receipt.json: 2134/2b90d8151c6be4367812dd98879df1909c2de8a88b0b211791549a93c3d948a7
- .orchestration/reports/PM-first-execution-route-20261009-01/reported-r2-failure-intake-receipt.json: 2988/8adbdb3be0e23bd5adc437cdb3ebe439d9493b111e26184cef8ef720286f6e41
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/preflight.py: 32298/d322ec195b037aef8b4e76bf54bbdccd73b9960bf212ac7952d9dc3663f726c7
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper.ps1: 69305/f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/wrapper-inputs.json: 26482/50aa1c930b3c1d2d03c0044e5c90ab58d97acd673367722e579b8f8dfb57bc2b
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2/publication-integrity.json: 46019/0df217303fc5c6266d70a5ddb073ff0013bcc9abe8e20d210b807beadebd9da4
- .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md: 12653/f1dc759d21aade5a7eea9592a781b9d1fed2f2f03c9004f78355d682535c3410
- .orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md: 6463/737f2ec9392a41623df6e659d10a8cfda45c5861926d8fab7d8d1b79c35ffa39
- .orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-r2-reported-outcome-analysis-20261009-01.md: 5642/d3ab4d8730ba20108b21b8b89c3dede129e0fb4f0c8267a2d2bf73bc7f22687c
- AGENTS.md: 11071/7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a
Named source6 matched index167 entries by saved-data comparison only. Index167 itself is pinned; no recursive/full167 audit performed.
Historical independent acceptance is read from sealed final-adoption JSON; the old acceptance pair is not semantically reopened.

## Actual work, checks and remaining state

Reads:2891d2 scope;817156 intake;52d3b8 AGENTS;527447 named11 plaintext/JSON/pins. Inline metadata operations: Get-Content -LiteralPath ... -Raw; QaPin via Get-Item/Get-FileHash/ReadAllBytes strictUTF8 before/after guards; ReadAllText/ConvertFrom-Json for saved JSON. Source headings/intervals displayed as stored text in orchestration JS, never parsed/evaluated as target code.
PASS concerns saved identities/anchors/index6, not behavior or all167 owner replay. Candidate/runtime/fake/parserAST/importcompile/functionshelper/harnessencoderfit/probequery/repair/retry NOT_RUN; attempts/tests/pass/fail0. No user-host/Python data gathered.
Only NEW own report/handoff,combined<=16384,whole readback/own exact pins external. No sourcepatch/newpackage/shared/oldpair writes or new support/subagent/chat/TaskID/outgoing. Rootcause/startcalls/consumption UNKNOWN; attemptclosed/noRetry/noReset/usergatefalse; source-only acceptance preserved. PM receives ownfinal; existing08 independent outcome/limits review parallel.
Phase1/2ACCEPTED3IN_PROGRESS/fullQ0NO_GO/12ACNOT_RUN/PROOFBLOCKED/oldgrantsCONSUMED/395970UNKNOWNnoRetry. No Git/CommitPush/deploy/config/security/account/ACL/DB/userdata-delete/operationalcopybuild/repair/alternate runtime. No deletion; root-approved exact targets RecycleBin/outside direct human permission/unavailable preserve.
Finite size guards stopped unpublished drafts before writes; shortened within scope. No candidate failure/permission denial; exact final saved-readback receipts external.

