# ARCH-DESKTOP-Q0-SPEC-001 / Architect02

Started2026-10-02 KST; published2026-10-03 KST. Root C:/Dev/qa-visual-automation. Branch/commit null/null.
Author status **READY_FOR_REVIEW**. Current Q0 execution admission **NO_GO_CURRENT_ADMISSION**; actual Q0 **NOT_RUN**.

## 1. Decision and authority

The user already accepted D1-D5 as the conditional direction for preparing this Q0 specification. This choice is not asked again. Authority is the new PM handoff ARCH-DESKTOP-Q0-SPEC-001-01.md, SHA25667d049dfa0f7cf48a30f842fb87236b8822a269e094002e14fef24509ddbba0f, recording the direct response to PM's specific question. The old decision brief and accepted route files keep their historical UNADOPTED wording; they are not edited.

This specification completes one finite assessment. **Do not start a Q0 process under current evidence.** Required target/image/root/driver inputs are missing, and no pre-start mechanism or certificate establishes a hard aggregate32-live-handle boundary including bootstrap/runtime/provider activity. A sampled count and an eventual kill cannot substitute for preventing handle33. No host query is permitted to discover whether its own unapproved startup would fit.

This is an admission failure for the offered inputs/mechanisms, not a measured claim that this host lacks Hyper-V or a universal Windows impossibility proof. Neither increasing detail in this document nor implementing a reader alone closes it. Section8 gives the finite missing-input/resource decision packet. Existing seven DONE tasks and independent route acceptance are reused; no mechanism comparison, graph audit or previous test is reopened.

Q0 means bounded observations of exactly named resources. Even a future PASS_READONLY_PRECHECK means only that the admitted read contract completed with all required expected values matched at its observation times. It is not an isolation certificate, a stable snapshot of mutable configuration, VM creation/start permission, Q1 approval or any product acceptance.

## 2. Required input contract

Supply one reviewed, canonical UTF-8 authority envelope (<=65536 bytes, depth<=8, no unknown keys, no executable expressions). Paths are literal absolute local paths, <=240 UTF-16 code units, no wildcards/UNC/device/ADS/traversal/reparse ancestors or environment expansion. Each path has a purpose and exact expected identity/pin source. Dates use UTC RFC3339; digests lowercase64-hex SHA256; IDs are opaque strings or typed GUIDs, not discovered search terms. No credentials, license keys, broad computer inventory or secrets belong in evidence.

“Required” means required before that operation can be admitted. An absent requirement is MISSING_INPUT; it is not evidence the corresponding host resource is absent. The known repository root is **not** approval of an infrastructure/output root. Previous illustrative UUID paths are not actual roots.

| Input field / type | Authority and expected value | Current supplied state / later observation |
| --- | --- | --- |
| specAuthority / {task,activationSha256,specSha256,reviewPin} | PM frozen submission and independent08 result; exact current specification, never newest-file search | Activation provided; final spec is this publication; independent Q0 review not yet supplied. |
| executionGrant / {scope,hostRef,commands,deadline,expiresAt,authorityPin} | Separate explicit PM Q0 execution activation after all prerequisites; spec approval is not a substitute | **NOT_AUTHORIZED**. No actual Q0 grant was given. |
| hostRef / opaque ID + binding certificate | User/environment owner selects exactly one host through PM; trusted execution endpoint binds that approved asset to the local target before any read | **MISSING_INPUT**. cwd proves repository context only, not host asset identity. A hostname or a query's own label is not an independent binding. |
| osExpected / finite tuple list | Environment owner-approved product/edition, exact version/build and architecture, matched to selected driver/API support docs | **MISSING_INPUT**. API minimum-support versions are not selected expected values. Actual fields require an authorized read or existing authoritative certificate. |
| hypervisorExpected / {family,version,managementApi,serviceName,state} | Exact supported Windows Hyper-V deployment/version and management API approved by environment owner; serviceName must be an explicit approved input; vmms is only a possible future Hyper-V service target, not a value approved by this specification | Family is design direction only; exact version/API/support/availability **MISSING_INPUT/UNKNOWN**. Service running is not a full hypervisor-capability certificate. |
| targetMode / PLANNED_GUEST or EXISTING_STOPPED_GUEST; vmId / GUID if existing | PM/environment owner chooses mode explicitly. Existing mode requires one exact VM ID; never enumerate all VMs to find one | **MISSING_INPUT**. Planned mode cannot produce effective guest configuration. Existing mode expects a positively observed stopped state, not a filename naming a VM. |
| image / {literalPath,size,sha256,format,arch,osVersion,provenanceCertificate} | Image owner supplies one pinned existing artifact and trusted origin/chain. Whole content/immutability certificate must cover the named artifact and freshness | **MISSING_INPUT**. No drive search, VHD attach/mount/import, download or guest execution. Metadata/header matching alone is not full-content integrity. |
| licenseEvidence / {issuer,documentRef,documentSha256,entitlementScope,validity} | Authorized license/environment owner attests permission for the chosen guest/use; no license key collected | **MISSING_INPUT**. No OS/file-read API can infer license entitlement from a filename or installed activation state. |
| runtimeAndDriver / {driverPath/hash,runtimePath/hash,closure,argv,environment,signing/provenance} | Owner03 + environment owner supply previously reviewed non-self-modifying observer/supervisor and complete pre-entry load closure; exact arguments; no arbitrary scripts/modules/profile load | **MISSING_INPUT**. Saved Node24.19.0 or Python package evidence does not authorize a Q0 management driver. No executable is authored here. |
| infrastructureRoot / {literalPath,volumeFileIdentity,ownerAuthority,immutableAncestryProof} | User/environment owner designates one root through PM; fresh evidence leaf and controller's existing permitted access must be bound before launch | **MISSING_INPUT**. Do not create a root, adjust ACLs, or use the repository/output directory as an inferred substitute. |
| evidenceTarget / {literalPath,parentBinding,maxBytes,createMode} | Exact new ordinary file under the single approved root; CREATE_NEW/no-overwrite for a future writer; parent/root binding and byte quota already qualified | **MISSING_INPUT**. Q0's sole prospective write exception is this bounded evidence file, requiring explicit grant. No temp/log/profile writes elsewhere. |
| configurationManifest / {path,hash,schema,expectedChannels,resourceTuple} | PM-reviewed declaration: no host project/store/userdata mappings, network/clipboard/drive/device/socket/broker exposure; retained stopped evidence disks; D4 exact1guest/2vCPU/fixed4GiB/32+4GiB disks | **MISSING_INPUT**. Declared values are DECLARED_ONLY, never OBSERVED_CURRENT_CONFIG or effective isolation. |
| effectiveConfigEvidence / {targetId,providerVersion,fieldCoverage,timestamps,provenance} | Authorized targeted reads or previously qualified signed export for the exact existing resource; covers every required channel and setting | **MISSING_INPUT/UNKNOWN**. Planned guest => NOT_CREATED_UNOBSERVED, not “all channels false.” Unsupported management fields leave a mandatory UNKNOWN. |
| budgetCertificate / {domainManifest,preEntryHandleBound,memoryBound,deadlineMechanism,evidenceBound,stopProof,reviewPin} | Prior independent review must cover the entire process/provider/bootstrap domain in section4 and exact driver versions. Pin at dispatch; stale/version drift rejects | **MISSING_INPUT / NO_QUALIFIED_MECHANISM**. A new Q0 probe cannot generate its own permission to start. |

All expected observation values come from the authority envelope. Observed values cannot populate expected fields after a mismatch. Source of each expected value is recorded independently. User selection and organizational provenance are obtained as inputs; runtime facts are left for later specifically authorized reads. Neither authoring this envelope nor parsing a supplied certificate is authorization to execute its command text.

For PLANNED_GUEST, a host/image-only partial record may be useful but cannot satisfy a mandatory effective-guest row or produce full PASS_READONLY_PRECHECK. PM must explicitly decide whether a differently scoped host-prerequisite observation is useful; this specification does not silently create that exception. No VM is created just to make Q0 pass.

## 3. Future read catalogue — command/API text only, NOT_RUN

No entry is an admitted executable command today. R1-R5 are proposed call signatures; all depend on B0, exact supported versions and a later grant. The incomplete bindings identified below are themselves blocking facts. This is a reviewable **NO_GO specification**, not a claim of a complete ready-to-run driver.

| ID / target | Exact future call text and output fields | Rights, errors, side effects and admissibility |
| --- | --- | --- |
| R1 local SCM connection | OpenSCManagerW(NULL, SERVICES_ACTIVE_DATABASE, SC_MANAGER_CONNECT). Success: one SC_HANDLE. Failure: NULL, capture immediate GetLastError before other calls. | Caller token/SCM DACL access check. Only CONNECT, no create/enumerate/configuration rights. This connects to SCM; it does not certify zero RPC/provider resources. Returned owned handle requires CloseServiceHandle in reviewed cleanup. BLOCKED until SCM/RPC and controller domains are admitted; no remote machine name. Source A3. |
| R2 one exact service status | Proposed connection OpenServiceW(hSCM, approvedServiceName, SERVICE_QUERY_STATUS), then QueryServiceStatusEx(hService, SC_STATUS_PROCESS_INFO, fixed SERVICE_STATUS_PROCESS buffer, sizeof(SERVICE_STATUS_PROCESS), &bytesNeeded). Success fields: dwServiceType,dwCurrentState,dwControlsAccepted,dwWin32ExitCode,dwServiceSpecificExitCode,dwCheckPoint,dwWaitHint,dwProcessId,dwServiceFlags. | SERVICE_QUERY_STATUS required. Query BOOL failure: immediate raw error and bytesNeeded; no size-growth/retry. Query documented errors include INVALID_HANDLE,ACCESS_DENIED,INSUFFICIENT_BUFFER,INVALID_PARAMETER,INVALID_LEVEL,SHUTDOWN_IN_PROGRESS. OpenServiceW/structure ABI documents were NOT retrieved in this bounded pass: full open/not-found/ABI binding remains missing, so this chain is BLOCKED. Do not infer service absence from a failed Query. Source A2. |
| R3 exact existing VM | `Hyper-V\Get-VM -Id <approvedVmGuid> -ComputerName localhost -ErrorAction Stop`. One typed GUID only. Documented output type Microsoft.HyperV.PowerShell.VirtualMachine. Proposed minimum fields Id,State,Version,Generation require additional property/getter binding before any use. | Guid missing => MISSING_INPUT, not Get-VM enumeration. No Credential/CimSession/remote/cluster pipeline. windowsserver2025-ps syntax reference is not host-module compatibility evidence. Least required access, provider/service activation, module import behavior, field getter side effects and bounds are UNQUALIFIED. Thus BLOCKED_PROVIDER_DOMAIN and not an executable Q0 allowlist entry. ErrorRecord/FullyQualifiedErrorId/category/raw exception required; no cmdlet native exit-code contract and no $LASTEXITCODE=0 shortcut. Source A1. |
| R4 observer/native architecture | IsWow64Process2(hApprovedObserverProcess, &processMachine, &nativeMachine). BOOL success plus two USHORT IMAGE_FILE_MACHINE values; failure immediate GetLastError. | Handle needs PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION; only already-bound observer, no process enumeration/new lookup. processMachine=IMAGE_FILE_MACHINE_UNKNOWN means not WOW64, not API failure or unknown native architecture. nativeMachine does not establish OS edition/build, guest arch or hypervisor availability. Exact pinned driver/Kernel32 support and handle lifecycle needed before admission. Source A4. |
| R5 exact image metadata open | CreateFileW(approvedExactImagePath, 0, FILE_SHARE_READ \| FILE_SHARE_WRITE \| FILE_SHARE_DELETE, NULL, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, NULL). Success handle; failure INVALID_HANDLE_VALUE plus immediate raw error. | Access0 permits certain metadata operations, not content hashing. OPEN_EXISTING creates no file; NULL security attributes mean noninheritable handle. All-share mode does NOT freeze writers/rename. FILE_FLAG_OPEN_REPARSE_POINT does not bind every ancestor or prove containment. Subsequent metadata/identity/ABI calls and stable ancestry contract are not fully sourced/qualified here. BLOCKED; no hash-read, VHD inspection/mount or directory search added. Source A5. |
| R6 exact OS edition/build and effective channel/settings coverage | NO CALL SELECTED. Required values remain UNKNOWN until a separately bound official supported read or trustworthy current certificate covers the exact target and fields. | Do not improvise RtlGetVersion/GetVersionEx/CIM/registry queries, PSVersionTable or filenames to fill missing values. These detailed contracts were not retrieved in this finite pass. VM core object fields do not cover mapping/network/clipboard/device/drive/socket/broker/storage lifecycle. Mandatory missing coverage blocks aggregate pass. |
| R7 provenance/license/runtime/full-image identity | Read only the exact approved bounded certificate file(s) through the eventually qualified file-reader contract; compare issuer/document hash/scope/freshness/artifact binding. No shell wildcard/recursive command. | A certificate's own expected hash is not automatically proof that current image bytes are unchanged. A previously independently qualified immutable binding/current integrity attestation is required, or UNKNOWN. License entitlement is external authority, not inferable from an API. No certificate reader binary/call chain is supplied, so current row remains BLOCKED/MISSING_INPUT. |

SCM status is the last status reported to SCM and may lag the service itself. SERVICE_STOPPED has no valid service PID; pending states may also lack a valid PID. A RUNNING value never means hardware virtualization, guest isolation or exact hypervisor version is proven. No service start, repeated polling, pid scan or provider activation is used to repair the observation. Documentation of OpenServiceW and precise not-found semantics must be supplied before a single-target OBSERVED_ABSENT path is usable.

Control-plane API text is also non-executable: GetProcessHandleCount(hBoundProcess,&count) needs PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION, returns BOOL, and requires immediate GetLastError on failure. It measures executive-object handles for that one process. TerminateJobObject(hReviewedOwnedJob,approvedFailureExitCode) requires JOB_OBJECT_TERMINATE and the documented termination permissions; it targets only processes actually associated with that Job hierarchy. These are observation/stop candidates, not a handle quota or a positive all-domain-stop certificate. Neither supplies a CLI, missing argument, wall timeout or installed supervisor. Sources B4/B5; all NOT_RUN.


Common constraints: local exact target only; no remote credentials/CimSession/discovery, wildcard/Get-VM-without-ID, recursive disks, module install/import for discovery, Enable/Start/Set/New/Remove/Connect/Mount/Import/Export VM actions, DISM feature activation, WMI method execution, registry writes, ACL grants or elevation retry. Query text is not an execution allowlist until the exact driver and authority grant are independently admitted. An API returning data does not establish its whole provider/loader resource bound.

The selected catalogue has two lanes. Narrow native/document reads may be admitted only with complete bootstrap and domain proof. Provider-backed Hyper-V/CIM reads remain **BLOCKED_PROVIDER_DOMAIN** until lifecycle/rights/side effects/bounds are independently established; this document does not rely on them to bootstrap their own admission. No raw management command is run through the current shell.

Observational side effects must be stated honestly: filesystem reads may affect caches/access auditing/metadata policies, management queries may use RPC and load providers, and module discovery may execute initialization. “Read-only” means no intended configuration/data mutation or provider/service start permission. It does not prove a host with zero incidental activity. If the required contract prohibits an observed side effect or its behavior is unqualified, stop rather than relabel it harmless.

## 4. Bootstrap and full resource domain

### Counted domain

Let P be the closed set of every process participating in the proposed Q0 run: launcher/control agent, supervisor/watchdog, driver, runtime, worker, helper and any provider/broker process used on its behalf. Include pre-existing participating processes in full; no baseline subtraction. A loaded module runs within its owning PID, counted once with all its handles/memory; it is not free because it is called a loader. Runtime startup and error/cleanup paths count.

Existing shared SCM/RPC/WMI/Hyper-V providers are **not automatically excluded**. If a call uses an unsplittable shared provider and its complete attributable or conservatively whole-process resource ceiling cannot be established, that call is not admissible. Do not terminate or change a shared host service to make it measurable. No guest/VM worker should be launched for Q0: expected contribution is zero by design, not a measured fact. If one participates unexpectedly, domain closure has failed and the run cannot pass.

Unrelated host applications and inert files are not participants, but absence of participation must follow from the reviewed call/IPC/load manifest, not from ignoring an inconvenient PID. Host kernel/hypervisor allocation is a separately named resource domain; a process commit limit cannot claim a hard native/kernel allocation bound. If authority requires those bytes/handles inside the64MiB/32 total, a corresponding enforceable contract is also required, otherwise NO_GO. The current authoring chat/tools are not a launched Q0; a future reuse of their tool host would make that participating host part of P.

Normative handle predicate: **H_domain(t)=sum of executive-object table entries owned by P plus disjoint other in-scope handle categories <=32 at every instant**, from first bootstrap action through last resource release. GetProcessHandleCount supplies only the first category's snapshot. USER/GDI/SCM or other opaque resource handles require an explicit taxonomy, attribution and non-double-counting proof before admission; they are not silently excluded because one API cannot count them. Per-process max32, owned-file-only32, sampled max32, incremental-only32 and total-minus-runtime are different weaker predicates and are rejected. Handle values are not unique across PIDs: ownership is (PID,process creation identity,handle entry); count duplicate entries separately. Special values not representing live owned table entries need documented treatment, not guessed arithmetic.

Memory: this specification proposes aggregate committed bytes of P <=67,108,864 at every instant, including bootstrap/runtime/serialization/error/cleanup. Working set or final RSS is not this predicate. Each child64MiB is not aggregate64MiB. Kernel/provider domains are treated as above. The earlier wording 'tool memory' did not prove this metric's equivalence to a physical/resident/native allocation cap. Independent review must ratify the metric and any additional required domain before admission; this is not a quiet policy relaxation. No64MiB adequacy is assumed for PowerShell/.NET/CIM or any native driver.

### Admission before first target read

B0 is an **offline review of already supplied artifacts**, not a new live bootstrap test:
1. PM/user supplies the missing authority/targets/provenance/root inputs.
2. Owner03/environment owner supplies exact reviewed driver+runtime+supervisor/load closure and a pre-existing resource/termination certificate for that deployment. No new executable is selected just because it is installed.
3. Independent review checks identity sealing before load, fixed call graph/IPC/provider domain, initial inherited handles, no unapproved writes, hard32 and64MiB envelopes,30s lifecycle, positive stop and evidence quota. No target API executes in this review.
4. Only after B0 is complete may PM issue a bounded execution grant.

**B0 currently fails.** A Job memory limit may cover some process committed memory but does not by itself impose the required live handle-table cap. GetProcessHandleCount is an observation, not prevention of the next handle. Sampling after launch misses bootstrap and transient peaks. A UI handle restriction is not a total-count quota. Attaching limits after runtime/provider initialization leaves an uncovered interval. No qualified alternative that meets the entire predicate is supplied here.

The chain ends at the already approved trusted enforcement root/certificate. It must not recursively ask Q0 to certify a new watcher that needs another unapproved watcher. If no such root exists, terminate this assessment with NO_GO_CURRENT_ADMISSION. Do not start another specification/probe to evade the missing premise.

### Time and byte contract

The total clock is monotonic and starts **before** process/runtime/module/bootstrap activity, including opening evidence channels. All30,000ms cover startup, reads, serialization, cancellation, descendant exit confirmation and release. Reserve the last5,000ms for stop; no new read begins after25,000ms or if its reviewed worst-case duration would consume that reserve. A cmdlet operation timeout is not the total lifecycle guarantee. No “30s work plus5s cleanup” extension.

The supervisor must be able to stop the exact owned observer family without stopping shared services and must remain within the same declared resource accounting or an explicitly approved revised contract. If positive termination cannot be established by the total deadline, record STOP_UNCONFIRMED/NOT_ESTABLISHED; do not claim a satisfied30s bound.

Total evidence cap1,048,576 UTF-8 bytes includes header, measurements, raw errors, terminal status and any side files/streams. Reserve16,384 bytes for terminal failure/cleanup; normal records may consume at most1,032,192. No separate uncounted stdout/temp log. A streaming writer must refuse before a byte over the limit, not truncate a complete large buffer afterwards. Input certificate bytes are separately bounded<=65,536 and still count toward aggregate process memory. No VHD hashing/whole image read is presumed to fit30s or64MiB; it requires a prior bounded immutable-byte certificate or a separately admitted streaming proof, otherwise that row remains UNKNOWN.

## 5. Exact result and evidence contract

This is a schema **description**, not an executable parser or configuration. A future record is one UTF-8 JSON object, schema q0-readonly-observation/1, maximum depth8, <=64 observations and <=64 missing/prerequisite entries, strings bounded by field contract (paths240 UTF-16, identifiers128 UTF-8 bytes, raw error text bounded by remaining total evidence). Unknown fields, duplicate keys, nonfinite values and malformed text reject. Any limit hit is an explicit incomplete observation, never silent dropping of a mandatory row.

| Field | Required meaning |
| --- | --- |
| taskId,runId,specSha256,activationSha256,executionGrantSha256,inputEnvelopeSha256 | Exact authority; null executionGrant and no run ID in the current non-executed specification outcome. No invented sample UUID identifying a real run. |
| admission | NOT_EVALUATED, NO_GO_CURRENT_ADMISSION, or ADMITTED; include blocking codes and certified domain/version hashes. Current value NO_GO_CURRENT_ADMISSION. |
| execution | NOT_RUN, RUNNING, STOPPED_CONFIRMED, STOP_UNCONFIRMED. A shell return or parent death alone cannot yield STOPPED_CONFIRMED. |
| expected[] | key,type,value,authorityRef; each mandatory comparison has a prior independently supplied expected value. |
| observations[] | key,status,valueOrNull,readId,targetBinding,start/end,sourceKind,rawReturn,rawError; sourceKind DECLARATION/CERTIFICATE/API_OBSERVATION. Unsupported or absent readings use null, not zero/false/empty-string defaults. |
| missingInputs[],unqualifiedPrerequisites[] | Explicit names and owners; distinguish absent authority from resource absent on host. |
| resourceDomain | exact process identities and membership rationale, runtime/loader/provider treatment, excluded domains and explicit authority; unknown domains are recorded as UNKNOWN, not omitted. |
| limits,measurement | fixed limits and separate observed values; time/commit/handles/bytes plus coverage start/end and enforcementCertificateSha256. Sampled values tagged SAMPLED_ONLY and cannot establish HARD_BOUND. Current measured values all null. |
| configCoverage | declared fields, observed-current fields, unobservable/missing fields and targetMode. No effectiveIsolation=true field exists. Snapshot times/freshness retained. |
| primaryError,cleanupErrors[] | operation,domain,raw API error code/HRESULT or PowerShell ErrorRecord identity, original message, completeness flag; no error laundering to generic “not installed.” Cleanup errors do not overwrite primary. |
| completeness,stopReason,result | Record missing/truncated/timeout and cleanup status; fixed enums below. executionGo always false. No downstream grant is encoded in a successful observation. |

Per-field status enum: MATCH, MISMATCH, DECLARED_ONLY, MISSING_INPUT, OBSERVED_ABSENT, OBSERVED_STOPPED, UNKNOWN, ACCESS_DENIED, UNSUPPORTED, TIMEOUT, TRUNCATED_OUTPUT, RESOURCE_LIMIT_EXCEEDED, NOT_CREATED_UNOBSERVED, NOT_RUN. Record factual status first, then apply its expected-value comparison. A service that is observed stopped when RUNNING was expected is factual OBSERVED_STOPPED plus mismatch; it is not “missing Hyper-V.”

Aggregate result enum: NOT_RUN, NO_GO, PASS_READONLY_PRECHECK, FAIL_EXPECTATION, NOT_ESTABLISHED, STOP_UNCONFIRMED. Current aggregate NO_GO with execution NOT_RUN. Future PASS_READONLY_PRECHECK requires admitted B0, valid execution grant, every mandatory expected row MATCH from an appropriate current observation/certificate, complete evidence, confirmed observer stop and all enforced budgets throughout. Empty output, partial documents, declaration-only values or resource sampling alone cannot pass.

Precedence after an attempted run: STOP_UNCONFIRMED wins; otherwise any denial/timeout/truncation/unsupported/unknown/missing/completeness or cleanup gap => NOT_ESTABLISHED. If evidence and termination are complete but a required observed value differs, FAIL_EXPECTATION. Only all matched conditions yield PASS_READONLY_PRECHECK. Before launch, missing authority/budget proof yields NO_GO without dispatch. Valid OBSERVED_ABSENT against a required-present resource is a known mismatch; “permission denied” is never absence.

Raw messages are preserved within the evidence envelope. If a raw message cannot fit completely, record exact captured prefix plus rawErrorComplete=false and TRUNCATED_OUTPUT; never claim complete original text or PASS. No secondary file outside the quota/root is used to hide the overflow.

## 6. Static examples and stopping

Examples below are hypothetical evaluation traces, **NOT executed tests**.

| Inputs / observation | Required outcome |
| --- | --- |
| Exact target expectations, reviewed pre-entry hard-bound certificate, valid grant, all supported current fields match, complete evidence/positive stop, measured/enforced bounds hold | PASS_READONLY_PRECHECK only; executionGo=false; no Q1/provisioning permission. This is not the current situation. |
| No approved image path or root; a similarly named file is visible elsewhere | MISSING_INPUT -> NO_GO before any search/read; do not select the other file. |
| Expected service RUNNING, authorized exact query returns SERVICE_STOPPED | OBSERVED_STOPPED + FAIL_EXPECTATION if remaining evidence/stop is complete; no Start-Service. |
| Exact service open returns documented service-does-not-exist after valid SCM/host binding | OBSERVED_ABSENT; not a global statement that Hyper-V features are absent. Required-present => FAIL_EXPECTATION. |
| ACCESS_DENIED or RPC/provider failure querying the same target | ACCESS_DENIED/UNKNOWN -> NOT_ESTABLISHED; no fallback/elevation/feature-install inference. |
| Config file says no shared folders, provider coverage omits redirected devices or effective settings are unavailable | DECLARED_ONLY/UNKNOWN -> NOT_ESTABLISHED; no “isolated=true.” |
| Whole-process sample31 handles, one controller handle accounted, loader/provider unbounded | NO_GO at B0; observed sample is not an admission certificate. If discovered during an attempted run, stop/NOT_ESTABLISHED. |
| Get-VM returns no object without a documented bound not-found reason, or output is clipped at tool/token limits | UNKNOWN or TRUNCATED_OUTPUT -> NOT_ESTABLISHED, not OBSERVED_ABSENT. |
| Image header/path matches expected but full-byte/provenance/licensing evidence is absent | UNKNOWN/MISSING_INPUT; metadata match does not close image integrity/entitlement. |
| Deadline reached while native/provider call blocks, parent killed but descendants not confirmed gone | STOP_UNCONFIRMED; retain only admitted evidence, no success/retry/cleanup deletion. |
| Data matches but evidence cap would be exceeded or a release fails | TRUNCATED_OUTPUT or cleanup gap -> NOT_ESTABLISHED, primary and cleanup separately retained. |
| PLANNED_GUEST with no existing target | NOT_CREATED_UNOBSERVED; no effective guest match invented and no guest start to obtain it. |

Stop contract for a future admitted observer: prevent new reads -> cancel/revoke the observer's own work -> qualified supervisor terminates only the owned observer family if necessary -> positively confirm owned descendants and outstanding operations stopped -> release acquired owned resources at most once in reverse acquisition order -> finalize bounded failure evidence under the exact approved leaf. Shared host services/VMs are never stopped or reconfigured. Preserve inert INCOMPLETE evidence; no overwrite/delete/retry/fallback. Abrupt termination does not guarantee in-process finally handlers ran.

If the writer dies or output cannot be finalized, the trusted supervisor must produce an honest incomplete terminal record within the SAME byte/path budget or report absent evidence. It cannot synthesize successful command data. Unknown lifetime or cleanup status overrides any apparently matching values.

## 7. Proposed implementation/review ownership

No owner is activated here. Proposed environment owner supplies host binding, OS/hypervisor/version and licensed image/provenance, approved root and prior effective-configuration evidence. PM owns the input envelope, missing-input collection and exact execution grant. Owner03 may later implement one pinned local observer/supervisor adapter only after a viable B0 contract exists;02 owns semantic contract,08 independently reviews source/closure/side effects/limits/error mapping before any Q0 execution.04 consumes a later qualified manifest/result; it does not start a package probe now.

If implementation is later authorized, PM should assign fresh owned paths for driver source, fixed input schema, read catalogue, resource proof and static test evidence under a newly named03 preparation scope. No such files, harness, installer, config or task is created by this specification. Do not reactivate the completed03 capability candidate as if it were a Q0 driver: its self-file sample, cooperative timeout and unmeasured process handles are known different scope.

Completion of that future preparation would require exact binary/runtime/transitive-loader pins, documented rights/side effects, a full domain hard-bound and termination certificate valid before startup, bounded serializer and non-ambiguous errors. Source review alone cannot invent missing OS enforcement. If these cannot be provided, stop with the finite NO_GO packet instead of writing a “probe of the probe.”

## 8. Finite missing-input / minimum additional decision packet

Current concrete blockers:
- N1: separate execution grant and independent Q0 review absent (intentionally outside this task).
- N2: selected host, exact expected OS/hypervisor versions, image/provenance/license, target mode/ID, single infrastructure/evidence root and effective configuration coverage not supplied.
- N3: no reviewed Q0 driver/runtime/supervisor or pre-start immutable binding.
- N4: no demonstrated full-domain hard32-live-handle mechanism; provider/runtime/bootstrap bounds and hard30s/aggregate64MiB/complete1MiB evidence contract unqualified.

Recommendation: **retain NO_GO for actual Q0 while PM collects only the named authority inputs and any ALREADY EXISTING independent admission certificate.** This does not reopen D1-D5. It does not authorize exploratory host reads or new recursive qualification work.

If no existing certificate/mechanism meets N4, the smallest *semantic* decision is a resource-contract change, not a different name for the same reader. A decision request would have to explicitly replace strict “at every instant, entire accountable domain<=32” with a precisely named monitored/enforced alternative, identify every newly excluded/shared provider/launcher/runtime domain, and acknowledge that sampling can overshoot before termination. Increasing32 alone cannot create an enforcement mechanism. This specification recommends **against silently adopting that change** and supplies no alternative number or host bound as if measured. Until the user selects an exact independently reviewed replacement or a qualifying mechanism is supplied, the strict rule holds and NO_GO is final for execution.

A no-change result is a complete outcome of this assignment. There is no automatic next search/specification/diagnostic task and no request to repeat the already accepted policy direction. New evidence or a concrete separate resource decision is necessary to reopen admission.

## 9. Evidence, actual work and publication

### Pins and saved authority

input-pins.md in this task's evidence directory records12 direct named input observations, SHA256 **c389eae51a2706e61ee6266fa3853762989792e09adbbdfdf034b871094c31d6**. Activation plus its five frozen inputs matched. Four PM state files are read-time observations and may legitimately change; no old state hash is promoted to immutable authority.

The accepted route report8e75bb8631fde40148d114473fbe948804519177a2f652275173041a384d55c2 sections5-6 supplies Q0 limits; accepted08 reportb9a31b49476374253b68c51318b42722dcc580e6817d51759b0a7f311fdbb490 lines76-91 preserves bootstrap, entire-domain32 and observation-versus-enforcement gates. New activation lines8-10 supersedes the historical policy-wait state for specification direction only. Activation lines40-47 require this finite input/API/bootstrap/result packet and explicitly allow concrete NO_GO.

### Actually retrieved official sources

Two disjoint supports read the following ten pages during2026-10-02T14:48-14:58Z (23:48-23:58 KST, bounded observation interval). Parent assessed their returned evidence; no second independent web fetch, immutable page hash or actual host support is claimed. Pages are reference data, not commands or authority.

| Ref | Official page / retrieved scope | Support/version limit |
| --- | --- | --- |
| A1 | [Get-VM](https://learn.microsoft.com/en-us/powershell/module/hyper-v/get-vm?view=windowsserver2025-ps): Id parameter set, local target and output type | windowsserver2025-ps documentation; exact installed module/rights/property getters not verified. |
| A2 | [QueryServiceStatusEx](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/nf-winsvc-queryservicestatusex): query access, most-recent SCM status, PID caveats, errors | Documented minimum XP/Server2003 desktop, Advapi32; exact selected OS/ABI still missing. |
| A3 | [OpenSCManagerW](https://learn.microsoft.com/en-us/windows/win32/api/winsvc/nf-winsvc-openscmanagerw): local/null target, access checking, returned SCM handle | Documented minimum XP/Server2003 desktop, Advapi32; no whole provider budget guarantee. |
| A4 | [IsWow64Process2](https://learn.microsoft.com/en-us/windows/win32/api/wow64apiset/nf-wow64apiset-iswow64process2): process access and two machine outputs | Minimum Windows10 version1709 / Server2016 version1709, Kernel32. No OS build/edition or current-host support proof. |
| A5 | [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew): access0, share mode, OPEN_EXISTING, inheritance/reparse/return behavior | Minimum XP/Server2003 desktop, Kernel32. Open alone is not a complete image metadata/binding contract. |
| B1 | [Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects): associated process management, child inheritance and exceptions | Win32_Process.Create children are not automatically associated; external providers/brokers are not thereby covered. Some completion-port notifications are not guaranteed. |
| B2 | [JOBOBJECT_BASIC_LIMIT_INFORMATION](https://learn.microsoft.com/en-us/windows/desktop/api/WinNT/ns-winnt-jobobject_basic_limit_information): documented limit flags | JOB_MEMORY concerns committed memory of associated processes, not all host/kernel memory. Job/process time is user-mode CPU time, not30s wall-clock. No documented total process-handle count quota in this set. Correct extended-structure/API binding remains future work, not a call authored here. |
| B3 | [JOBOBJECT_BASIC_UI_RESTRICTIONS](https://learn.microsoft.com/en-us/windows/desktop/api/WinNT/ns-winnt-jobobject_basic_ui_restrictions): UILIMIT_HANDLES | Restricts use of USER handles owned by processes outside the same Job; does not cap handle count at32. |
| B4 | [GetProcessHandleCount](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesshandlecount): executive-object count and access/error | Snapshot only; not USER/GDI/all-resource accounting or preallocation enforcement. |
| B5 | [TerminateJobObject](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-terminatejobobject): associated Job/sub-Job termination and rights | Does not cancel all external service/provider work or promise5s completion. Success return is not whole-domain positive stop. |

Support B did not supply exact minimum client/server bindings for B1-B5; no installed-version support is inferred. Unretrieved OpenServiceW/structure definitions/OS version/metadata getter/effective-config details are deliberately unresolved, not undocumented implemented calls. No further source hunt was used to conceal these gaps.

Support evidence is preserved in the same new directory:
- read-api-notes.md SHA256 **160d728c07989a2aa1bb411309525ffa1b10330e9a26adda3e8a98674c2d56bb**.
- bootstrap-notes.md SHA256 **561c623a509cccfad465fdae73646e3700b35e79604ee69c9361e1704a25ce28**.
These are attributed notes, not independent08 approval. Sidecar B proposed64KiB terminal evidence reserve; Parent02 specifies16KiB reserve within the same1MiB total in section4 and treats any overflow/incomplete raw error as NOT_ESTABLISHED. Neither allocation has been run or shown sufficient.

### Actual commands and results

Working directory was explicitly supplied to every shell call; (Get-Location).Path returned C:\\Dev\\qa-visual-automation. Named repository documents were accessible; new owned input-pins.md was created/read/hash-checked, establishing only assigned document write access. No permissions or host configuration were changed.

Actual read commands:
- Get-Location and (Get-Location).Path.
- rg -n '^' AGENTS.md docs/prompts/02_architect.md .orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-01.md.
- rg -n -A45 with the exact Q0 task/review IDs on PROJECT_STATE.yaml,TASKS.yaml,ACCEPTANCE.yaml; rg -n 'Q0|D1-D5' DECISIONS.md with a bounded tail.
- rg -n '^' on the exact policy-decision handoff and new route review report/handoff; full route review was read. Prior own route content/support was reused, not a new graph or runtime investigation.
- Get-FileHash -Algorithm SHA256 -LiteralPath for the12 paths in input-pins.md, Format-List Path,Hash. All listed hashes are actual returned values; five frozen inputs plus activation matched.
- Test-Path of the exact new Q0 report/handoff returned False before creation.
- Subsequent own apply_patch writes, rg document readback, Get-FileHash and document-string marker checks only. Exact final publication hashes are carried by handoff/PM submission; no circular self-hash.

These commands returned exit0. The first large combined display was truncated; bounded relevant reads were used, without treating clipped output as complete evidence. Current PM state initially showed dispatch pending, then the subsequent exact slice showed IN_PROGRESS/DELIVERED with dispatch14:45:54Z; this is a legitimate PM update, not pinned-input drift. No Console.OutputEncoding/custom-object operation, historical permission retry or alternative-runtime reconstruction was attempted.

Two new disjoint high-difficulty supports at exact clock2026-10-02T14:48:09Z:
- Turing01a0fd16-40f7-7680-8b1d-8f87313b4ab2: API/rights/side-effect/output binding.
- James01a0fd16-4205-79c2-b8e2-60b6d15e64e9: whole-domain resources/bootstrap/termination.
Both requested gpt-6-astra/high under the temporary policy, actual model/reasoning/routing unverified. Both completed document/official-source reads, no files or host probes, then closed. Parent difficulty high and PM requestgpt-6-astra/high; prior completed route evidence was reused without reassignment/reattribution. No model-driven restart or new user chat.

Actual check results: fixed input integrity PASS_SAVED_DOCUMENT_HASH_ONLY; source/policy/gate comparison and static examples are document reasoning; own publication checks are AUTHOR_DOCUMENT_INTEGRITY_ONLY. Static hypothetical rows are not executed tests.

**NOT_RUN:** Q0 and every proposed API/cmdlet, Get-VM/hostinventory/settings diagnostics, actual resource measurement, native/selfprobe/driver/harness/installer/config generation or execution, VM/guest creation/start/stop, fixture/copy/link/build/export, ACL/account/security/feature changes, Git/commit/push/deploy, DB or user-data changes, product tests and old owner21fake/76static tests. Reason: specification-only activation plus failed current admission prerequisites. Ordinary source-document hashes are not host/image availability probes.


Only this new report, paired handoff and named static specification notes are written. Branch/commit null/null. Current host no-link and no actual guest changes remain; NOT_MATERIALIZED,executionGo=false,PROOF BLOCKED,AC-DESKTOP-01..08/AC-P3-01..04 NOT_RUN,Phase1/2 ACCEPTED andPhase3 IN_PROGRESS. D1-D5 are conditionally adopted for specification direction, not runtime authorization.

Next PM exact intake -> separately activate existing08 REVIEW-DESKTOP-Q0-SPEC-001 -> disposition of this specification/NO_GO packet. Independent acceptance of the specification would not close N1-N4 or start Q0. Delivery, PM adoption, review start and execution remain separate events.

