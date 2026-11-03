# Q0 management admission amendment r2

ARCH-DESKTOP-Q0-SPEC-001 / management-admission-20261005-02 / Architect02 / 2026-10-05 KST. Owner disposition **READY_FOR_REVIEW**. Required findings are owner-addressed, **pending independent08 disposition**, not CLOSED or ACCEPTED. High / gpt-6.1-sol / high requested, actual unverified; r1 highest/xhigh history stays intact. All examples are static designs **NOT_RUN**.

## 1. Authority and exact inheritance

Activation `.orchestration/handoffs/ARCH-DESKTOP-Q0-SPEC-001-management-corrections-20261005-02.md`, SHA2565720a531d44ee030f0028530f9baf8c73cdebf5b2ecf07ce332accb1abccf22d /6679bytes, activates only findings001–004 and optionalC01. It adopts final r1 CHANGES_REQUESTED (report47517c3d6bac1d6d8fd004da9b4f193f303c370be9c9e3c171ae0c103d653af0 /22631; handoff0901a3ecf7db2fff5a7b62619f6ec96221b28fe442d75917d607840f1e9aa8a1 /7421).

Normative composition is the pinned r1 `docs/architecture/q0-management-admission-amendment.md` (42a7cf1fcb296a5f84cdce26f39a04199f25885320c5c02fcdf910bbc87ec619 /39043) plus only the explicit replacements below. r1's scoped base override remains; r2 takes precedence only at these anchors. r1/older publications are immutable history. All other clauses, enums, primitive bounds, catalogue keys, time/stop/result precedence, source independence and prohibitions are inherited, without re-demanding waived management guarantees.

| r2 anchor | Replaces in r1 | Scope |
| --- | --- | --- |
| §2 Refs and bindings | §3 dangling Ref meanings/records, §4 reference-valued cells |001 exact namespaces, supplied binding facts and referential integrity |
| §3 error union | §3 fact-null sentence only for error fields, §6 Error and no-error handling |002 signed/lossless codes, applicability/category |
| §4 validation | §2 validate_input row; §3 missing prerequisite rejection; §6 predispatch representation |003 success/failure/malformed union, detailed gaps |
| §5 ledger | §6 evidence record; §7 line129 every-emission predicate and allocation interpretation |004 separate ordinary/terminal predicates; C01 confirmed versus charged |
| §6 examples | Only I01/I02/O01/O05/E01/E02/E03/P01 details affected above | Complete declared static closure examples; other r1 cases unchanged |

The superseded ordinary predicate **does not apply to terminal writes**. Superseded U64-only error code wording **does not apply to signed HRESULT**. Superseded generic Ref/nullable prose cannot override the exact union arms here.

Retained explicitly: named LAUNCHER/CONTROLLER/RUNTIME/LOADER/WORKER/PROVIDER/KERNEL_HYPERVISOR and informational management UNKNOWN; waived hard32/64MiB/full-provider30s guarantees; t0 before bootstrap, every new actual modeled entry elapsed<25000ms including hidden subcalls; one exact owned cancellation request target30000ms; sent/exit0/Ctrl-C never ACK; provider lifetime UNKNOWN, no polls/late successors/retries/shared-PID kills. D1–D5 required guest effective coverage/resources/channel prohibitions, image/entitled use, exact root/identity/no-link/hardlink/sole-writer/CREATE_NEW/source independence/first primary/1MiB remain mandatory. Preparation null real facts must not prevent implementation of useful pure supplied-data core.

Only FakeTransport and UnavailableRealTransport are preparation transports; REAL_REQUEST always NO_GO_CURRENT_ADMISSION/NOT_RUN, real counts0 and executionGo=false. This is a concrete data contract, not operational host qualification. All original20 case designs and extensions here remain NOT_RUN. ActualQ0 NO_GO/NOT_RUN, both grants CONSUMED_NO_RESET_NO_RETRY, Phase1/2ACCEPTED, Phase3IN_PROGRESS,66IDs/12ACNOT_RUN,PROOF BLOCKED,NOT_MATERIALIZED and Frontend RFR/rendering unverified remain.

## 2. Exact supplied namespaces and bindings (001)

Effective schema IDs replace r1 /2 IDs: input `q0-management-input/3`, full observation `q0-management-observation/3`; fixed revision=management-admission-20261005-02. All inherited bounds remain. Add exactly top-level arrays `bindingSubjects` and `bindingRecords` (required, empty allowed) to the input key set. No arbitrary extension dictionaries or new native operation kinds. Output additionally has the distinct predispatch rejection arm in §4.

Indexed Ref primitives are Id matching `^(t|s|b|o):[A-Za-z0-9._-]+$`, ≤128 UTF8bytes. Combined unique targets+bindingSubjects+sources+bindingRecords+operations≤64; aggregate ancestry nodes≤64. Existing targets.id use t:,sources.id use s:,operations.id use o:,bindingRecords.id use b:. A bindingSubject cannot duplicate/alias a Target. Mode for bindingSubjects is inherited from the containing envelope/fixture; every Source/Binding/Target/Operation use must match it.

Exact new record shapes (all keys mandatory; no extra keys):

```text
BindingSubject = {id,kind,identity}
 kind ROOT/PATH_COMPONENT/EVIDENCE_LEAF → identity Path
 kind WRITER/ENDPOINT/OWNED_INTERACTION/DISPATCH_GATE → identity Id
BindingCommon = {id,mode,kind,subjectRef,sourceRef,status,coverageKeys}
PIN = BindingCommon + {pinSha256}
ANCESTRY = BindingCommon + {rootRef,leafParentRef,nodes}
WRITER_CREATE = BindingCommon + {rootRef,writerRef,soleWriter,createMode,leafExists}
QUALIFICATION = BindingCommon + {role}
Node = {targetRef,parentRef,sealedIdentity,currentIdentity,reparseTag,hardlinkCount,status}
```

"+" means the union of those exact keys, not an embedded free-form object. Binding kind is PIN/ANCESTRY/WRITER_CREATE/QUALIFICATION. Binding/node status=QUALIFIED/UNVERIFIED/STALE/SUBJECT_MISMATCH/OUT_OF_SCOPE. Node identities Id, reparseTag U32=0..4294967295,hardlinkCount positiveU64,flags boolean,createMode fixed CREATE_NEW. Unknown supplied binding facts use status UNVERIFIED and nullable value fields **only** pinSha256/rootRef/leafParentRef/sealedIdentity/currentIdentity/reparseTag/hardlinkCount/writerRef/soleWriter/leafExists; a null never qualifies and generates REQUIRED_UNKNOWN. Record IDs,sourceRef,subjectRef,kind,status,coverageKeys,role remain nonnull. Structural invalidity is distinct from valid-but-unqualified data.

Coverage keys are unique bounded Id labels, never references or lookup instructions. Required Binding coverage sets are exact:
PIN=[pinSha256]; ANCESTRY=[rootRef,leafParentRef,nodes]; WRITER_CREATE=[rootRef,writerRef,soleWriter,createMode,leafExists].
Qualification role/subject/coverage:

| role | subject kind | exact coverageKeys |
| --- | --- | --- |
| HOST_IDENTITY | HOST | assetIdentity |
| GUEST_CONFIGURATION | GUEST | effectiveConfiguration,channelCoverage,lifecycleCoverage |
| ENDPOINT | ENDPOINT | endpointIdentity,rights,sideEffects |
| RUNTIME_CLOSURE | RUNTIME_CLOSURE | artifactPins,runtimeClosure,loadRights,sideEffects |
| DISPATCH_GATE | DISPATCH_GATE | entryGateBinding |
| OWNED_INTERACTION | OWNED_INTERACTION | interactionIdentity,cancelBinding |

Source.coverageKeys must contain the binding's exact coverage set; source.subjectRef equals binding.subjectRef. Qualification is a supplied previously independently reviewed attestation, never a boolean discovered by core. For real use require qualified issuer/trust/identity/freshness/current coverage under inherited r1 rules in addition to labels/status. Pure data core can reject unqualified records and simulate qualification; labels or hashes alone cannot authorize real use.

| Every Ref field / reference-valued cell | namespace and subject relationship |
| --- | --- |
| Target.expectedSourceRef; Expected.sourceRef | s:, exact subject/expected key coverage; prior independently authorized expectation |
| environment.osExpected.sourceRef; environment.hypervisorExpected.sourceRef | s: on the selected HOST subject, exact independent OS tuple/hypervisor tuple coverage respectively |
| Source.subjectRef; Operation.targetRef; OperationResult.targetRef | t:, exact catalogue subject; Source.subjectRef nullable only with inherited gap |
| host.bindingRef | b:QUALIFICATION/HOST_IDENTITY; HOST Target.identity=host.assetId |
| guest.subjectRef/configurationRef | t:GUEST / b:GUEST_CONFIGURATION on same subject |
| image.subjectRef/provenanceRef/licenseRef | t:IMAGE / s: on that same image, provenance versus entitled-use coverage respectively |
| roots.ancestryBindingRef | b:ANCESTRY on EVIDENCE_LEAF whose identity=roots.evidencePath; rootRef identifies ROOT whose identity=roots.infrastructurePath |
| roots.writerOwnershipRef; binding.writerRef | same b:WRITER_CREATE on that leaf/root |
| binding.artifactRefs | unique t:ARTIFACT; each has exactly one PIN binding on that subject; matches independently expected artifactDigest from ARTIFACT_ATTESTATION_RESULT |
| binding.endpointRef/closureRef/dispatchGateRef/cancelRef | b:QUALIFICATION role ENDPOINT/RUNTIME_CLOSURE/DISPATCH_GATE/OWNED_INTERACTION respectively |
| binding.supportRef | s: on the closure's RUNTIME_CLOSURE subject, supportCoverageKeys apply |
| Binding.subjectRef/sourceRef/rootRef/leafParentRef/writerRef | t:/s:/t:ROOT/t:ROOT-or-PATH_COMPONENT/t:WRITER |
| Node.targetRef/parentRef | t:ROOT-or-PATH_COMPONENT; parentRef null only volume anchor |
| dependencyIds; Scenario.event.operationId; Error.operationId | o:; Error.operationId may null only for nonoperation events |
| Scenario.event.resultRef | o: identifying the unique results[].operationId; null only events with no result |
| Scenario.event.interactionRef | b:QUALIFICATION/OWNED_INTERACTION; null only noninteraction event |
| Fact.sourceRef; Operation.sourceRef; Error.sourceRef; stop.ackSourceRef; timing.originRef | s: retained matching observed subject and exact fact/error/ACK/clock coverage; null allowed only as explicitly inherited nonvalue/null or §3 internal error exception |
| Domain.identityRef | t:MANAGEMENT_DOMAIN or t:OBSERVER/HOST matching named participant; null retains UNKNOWN/reason |
| RUNTIME_SUPPORT_RESULT driverRef/runtimeRef/closureRef | t:ARTIFACT/t:ARTIFACT/t:RUNTIME_CLOSURE |
| LICENSE_ATTESTATION_RESULT imageRef; ARTIFACT_ATTESTATION_RESULT subjectRef | t:IMAGE / exact operation target t:ARTIFACT or t:ROOT as applicable |
| Source.documentRef/versionRef | opaque doc:/ver: labels within Id; never dereferenced; nullable only inherited gap |
| fixtureId; origin/task/revision/issuer/name/useScope/field/coverage-key labels | bounded identifiers, **not** lookup references |

OperationResult.provenance retains all Sources referenced by its facts/expected/errors. Full observations must retain every other referenced Source in a selected operation provenance record; otherwise schema-invalid dangling output. Output t:/b:/o: references resolve only against this invocation's retained validated input records, bound by pins.inputEnvelopeSha256 when available; a standalone publication must supply that exact retained input within the counted evidence, not retrieve it by path. Null digest in a synthetic in-memory example means no digest attestation, not external lookup permission. No hidden resolver or external document/file read is available. Root purpose/path syntax restrictions from r1 remain.

Resolve each reference once against its declared supplied array. Wrong namespace/kind or absent referent→SCHEMA_INVALID; present correct-kind referent with wrong subject→TARGET_MISMATCH, not silent redirection. References cannot alias references. Dependency DAG and ordered ancestry parent chains must be acyclic. Subject/Source correlations are equality foreign keys, not traversable execution edges; they cannot initiate recursive work. Declaration cannot become effective observation.

ANCESTRY covers complete supplied local volume anchor→leafParentRef; only first parent null, later parents equal the preceding node, root occurs in chain. Subject literal paths must match direct-parent segments exactly under inherited path restrictions; never normalize ambiguity or follow links. Require all node statuses QUALIFIED, sealedIdentity=currentIdentity,reparseTag=0,hardlinkCount=1. Missing chain or leafParent/root identity mismatch rejects before load/create. Infrastructure root containment and leaf's exact direct-parent relationship are supplied checks, not a filesystem probe. PIN pins an independently expected supplied attestation/loaded artifact; it does not claim that a not-yet-created evidence leaf already has contents.

WRITER_CREATE requires exact independently approved root/writer/leaf,soleWriter=true,leafExists=false. New leaf has no existing identity/hardlinks to inspect; all existing components/artifacts require retained no-link/hardlink qualification. Existing leaf always rejects CREATE_NEW, no overwrite/reset. Cases use declared binding-record fields, not extra Fact catalogue keys.

BindingRequest={subjectRef,rootRef,writerRef,expectedSourceRef,requiredPinSha256,pinRef,ancestryRef,writerOwnershipRef}; Ref kinds leaf/root/writer/source/PIN/ANCESTRY/WRITER_CREATE as above. requiredPinSha256 Sha; expectedSourceRef coverage rootRef/writerRef/pinSha256 and predates binding source; request's expected values are independently supplied expectation input, never derived from observed binding. This is a pure supplied-data binding evaluator input, not new native transport.
BindingOutcome={status,realStatus,gaps}; status QUALIFIED/REJECTED,realStatus fixed NO_GO_CURRENT_ADMISSION. Empty gaps iff qualified. Binding qualification only enables modeled admission when all other modeled prerequisites hold; real admission remains rejected.

Deterministic diagnostics: scan requested PIN subject, PIN digest, ancestry root, chain/identity, reparse then hardlink per node, writer subject/root/writer/soleWriter,existing leaf; then qualification source status/coverage in fixed binding order. Wrong subject/root/writer→TARGET_MISMATCH; wrong digest→PROVENANCE_UNVERIFIED; identity/chain/reparse/hardlink/solewriter→BINDING_ERROR; existingleaf→WRITER_ERROR; stale→STALE_EVIDENCE; other unqualified source→PROVENANCE_UNVERIFIED; missing coverage→COVERAGE_GAP; null required value→REQUIRED_UNKNOWN. Suppress redundant source-subject diagnostic after that binding's subject mismatch; retain all other distinct failures. No missing/failed binding triggers repair/discovery.

## 3. Nullable lossless error union (002)

Error keeps exact r1 keys:
{domain,operationId,codeKind,codeOrNull,categoryOrNull,messagePrefix,messageComplete,sourceRef}.
At full and OperationResult scope, ErrorState={primaryError,secondaryErrors}; primaryError=null|Error,secondaryErrors Error[0..64]. No-error **requires null and []**. These nulls explicitly mean no error and are exempt from the fact-null/reason rule. Nonempty secondaryErrors requires a primary. Preserve first trusted primary byte/value identity and provenance through later stop/writer errors.

| codeKind | codeOrNull known type |
| --- | --- |
| WIN32 | U32 exact integer0..4294967295 |
| HRESULT | signed32 exact integer−2147483648..2147483647 |
| ERROR_RECORD | original nonempty Id≤128 UTF8bytes |
| CONTRACT | inherited §6 Reason enum |

Reject boolean,float,numeric string for numeric kinds, unsigned HRESULT reinterpretation and coercion. Numeric HRESULT−2147024891 is preserved numerically with its sign; U64 conversion or string replacement is not permitted. codeOrNull/categoryOrNull may null only when original extraction is unknown/unavailable, with an explanatory EVIDENCE_INCOMPLETE Gap/messageComplete=false. CONTRACT codes are always nonnull since internal code is known. categoryOrNull null or Id; messagePrefix Text/messageComplete boolean. Null category is not a fabricated category.

domain is exactly inherited seven-domain enum. operationId o: refers to containing operation (global error may point to a retained operation); null is allowed only for a nonoperation controller/stop/writer event. Source s: must be retained trusted provenance for original error subject and code/category coverage. sourceRef=null is permitted only for internally generated CONTROLLER/CONTRACT errors. No unvalidated input/provider object can become trusted primary; malformed input uses §4's validator result and no provider error. This defines applicability without replacing original HRESULT/provider identity with CONTRACT.

## 4. Bounded validation and predispatch output union (003)

validate_input(rawBytes) returns exactly ValidationResult={status,inputRef,gaps}. status OK/SCHEMA_INVALID/MISSING_INPUT. inputRef="input:0" iff OK, else null; input:0 denotes this invocation's retained validated envelope, never an external lookup. OK has gaps=[]; failures have1..64 validator-generated Gap records. Same inherited Gap shape/code enum/Id/Text/owner bound. MISSING_INPUT is **only status**, never Gap.code.

Order: raw size/UTF8/JSON→exact keys/types/bounds→references/cycles→selected-mode prerequisites. Invalid raw/schema returns SCHEMA_INVALID, no trusted parsed-envelope values. Missing mandatory JSON key is schema failure; explicitly schema-permitted null prerequisites yield MISSING_INPUT when required by mode or selected operation. No modeled/real dispatch/cancel occurs for either failure. Input-provided gaps never suppress validator findings.

Exact additional prerequisite null permissions replace r1's implicit Ref nonnull reading only for host.bindingRef, environment.osExpected/hypervisorExpected, guest.subjectRef/configurationRef, image.provenanceRef/licenseRef, roots.ancestryBindingRef/writerOwnershipRef and binding.endpointRef/closureRef/supportRef/dispatchGateRef/cancelRef/writerRef. Present keys remain mandatory; a nonnull value has the declared Ref/tuple type. Skip nulls during referent resolution, then apply the selected-mode missing mapping. authority.reviewSha256/executionGrantSha256 and nullable top-level host/environment/guest/image/roots/binding/scenario keep their existing null permission. All other inherited nonnull value/Ref fields (including Expected.sourceRef and target.identity) stay nonnull. Empty artifactRefs is a valid array but a real prerequisite gap.

For raw failures use field="$raw",owner03,codeSCHEMA_INVALID; parsed structural failures use first failing bounded logical path in schema order, owner03. Emit one structural gap and stop validation; fixed bounded reason describes failure, no raw input echo. Raw invalid UTF8/duplicate key/oversize/depth9/unknown key/nonfinite/bool-as-int must not be repaired. The malformed-input output itself is valid under its independent bounded schema.

Required REAL_REQUEST groups in fixed order below; group null→name group field, otherwise first null member in listed order. Emit ≤one missing gap per group. No fabricated child path under null parent. References with failed supplied facts use §2's detailed codes, not MISSING_INPUT.

| group / first-member order | Gap code | owner |
| --- | --- | --- |
| authority.reviewSha256 | MISSING_EXPECTED_SOURCE |08 |
| authority.executionGrantSha256 | MISSING_EXECUTION_GRANT |PM |
| host / assetId,bindingRef | MISSING_TARGET |ENVIRONMENT |
| environment / osExpected | MISSING_VERSION_BINDING |ENVIRONMENT |
| environment.hypervisorExpected (omit duplicate if environment=null) | MISSING_VERSION_BINDING |ENVIRONMENT |
| guest / subjectRef,configurationRef | MISSING_TARGET |ENVIRONMENT |
| image / subjectRef,path,sizeBytes,sha256 | MISSING_TARGET |ENVIRONMENT |
| image.provenanceRef (skip if image=null) | MISSING_EXPECTED_SOURCE |ENVIRONMENT |
| image.licenseRef (skip if image=null) | MISSING_LICENSE |IMAGE_LICENSE |
| roots / infrastructurePath,evidencePath,ancestryBindingRef,writerOwnershipRef | MISSING_ROOT |PM |
| binding / artifactRefs,closureRef,supportRef | MISSING_RUNTIME_CLOSURE |03 |
| binding.endpointRef,dispatchGateRef,cancelRef,writerRef (skip if binding=null) | UNSUPPORTED_BINDING |03 |
| scenario=null for SYNTHETIC_FIXTURE (not applicable to REAL_REQUEST) | MISSING_EXPECTED_SOURCE |03 |

Empty required artifactRefs counts as missing. r1 required nonnull fields remain structurally nonnull; this mapping does not silently loosen their schema. A missing image emits its group gap, not an extra entitlement child gap. A present image with licenseRef=null emits MISSING_LICENSE. Null environment emits one environment gap covering both tuples. Array diagnostic paths use bounded index0..63, not arbitrary raw IDs.

SYNTHETIC_FIXTURE requires only its selected supplied operation/expected/source/binding scenario records, mode-consistent fixture identities and preparation authority pins. Null review/grant/host/environment/guest/image/roots/binding for unselected real capabilities remain input gaps/context and do not force MISSING_INPUT. Validation OK establishes structural/selected-model input validity only, never real readiness. UnavailableRealTransport still rejects even otherwise complete REAL_REQUEST with REAL_TRANSPORT_UNAVAILABLE.

A failed validator produces the exact alternate top-level rejection object:
{schema,taskId,revision,mode,inputEnvelopeSha256,validation,admission,execution,counts,primaryError,secondaryErrors,result,executionGo}.
schema fixed q0-management-rejection/1,taskId/revision fixed current; mode=null for SCHEMA_INVALID, validated mode for MISSING_INPUT. This arm inherits the bounded observation UTF8/depth/array/primitives constraints and all bytes emitted remain subject to §5. inputEnvelopeSha256 Sha|null (null if no trusted supplied digest, never invented). validation is the failure arm above. admission uses inherited keys with preparationStatus INVALID_INPUT for structural error or RECORDS_VALIDATED for missing prerequisites, realStatus NO_GO_CURRENT_ADMISSION, reasons=["SCHEMA_INVALID"] or ordered deduplicated detailed gap codes. execution={modelState:BLOCKED,realState:NOT_RUN}; counts all0; primaryError=null,secondaryErrors=[],result=NO_GO,executionGo=false. No operation/provenance/domain/timing fields inferred from malformed input. This is a separate schema arm, not an incomplete full observation.

For validation OK, caller retains input:0 and continues the inherited observation/3 model path; it need not emit a rejection object. Full observation/null/error/ledger rules above apply after successful validation. An internal contract validation diagnostic is not a provider primary error.

## 5. Ledger: separate allocations, charges and actual publication

Replace r1 evidence with exact keys:

```text
{completeness,ordinaryAllocatedBytes,terminalAllocatedBytes,
 ordinaryReservedBytes,terminalReservedBytes,totalChargedBytes,
 confirmedPublishedBytes,totalPublishedBytes,rawSourceBytes,omittedBytes,
 truncated,writerState}
```

Retain completeness RETURNED_RECORDS_COMPLETE/EVIDENCE_INCOMPLETE, writerState NOT_STARTED/OPEN/SEALED/FAILED/PARTIAL, rawSourceBytes/omittedBytes nullableU64 and truncated boolean. Unknown source totals remain null. Counters exclude booleans.

Fixed allocations: ordinaryAllocatedBytes=N=1032192; terminalAllocatedBytes=R=16384; B=N+R=1048576. Allocation protects capacity and is neither published bytes nor a consumed charge. Initially O=ordinaryReservedBytes=0,T=terminalReservedBytes=0,Q=totalChargedBytes=0,C=confirmedPublishedBytes=0,P=totalPublishedBytes=0. Require 0≤O≤N,0≤T≤R,Q=O+T≤B,0≤C≤Q. P is exact aggregate actual emitted bytes when known (P=C), otherwise null. C is the positively confirmed lower bound and must never be replaced by Q.

Internal write-attempt record has exactly {kind,reservedBytes,confirmedBytes,outcome}: kind ORDINARY/TERMINAL; reservedBytes=n positive integer≤B; confirmedBytes integer0..n; outcome PENDING/COMPLETE/PARTIAL_KNOWN/UNCERTAIN. COMPLETE requires confirmedBytes=n; PARTIAL_KNOWN requires exact actual confirmedBytes<n (including0); UNCERTAIN records only a confirmed lower bound. All attempt arrays obey inherited64 bound; implementations may retain counters and bounded pending state instead of unbounded historical attempt objects.

Single logical writer atomically admits fully serialized encoded size n using:

```text
ORDINARY: O+n≤N AND Q+n≤B
TERMINAL: T+n≤R AND Q+n≤B
```

Both require a valid bounded encoded record and an already approved available channel. Only the finite terminal summary from r1§7 qualifies as TERMINAL; ordinary material cannot be relabeled. Charge O or T **before emission**; update confirmation only after positive evidence. Completion never charges again. Rejected requests make no sink call/change no counters. Retain the whole n charge after partial, uncertain or known-zero failure; no refund, reuse, overwrite or retry.

Protected remainder=R−T. Held capacity=O+T+(R−T)=O+R≤B. A terminal reservation transfers n out of protected remainder into T: held capacity stays constant while Q grows. **Do not compute charge as O+R+T.** At O=N, ordinary1 rejects but terminal1 with T=0 fits; full terminalR gives Q=B exactly.

P=null while a write is pending or after any unresolved uncertainty. Known partial publication may retain exact P=C while completeness is EVIDENCE_INCOMPLETE. A pending terminal snapshot includes its charge but cannot confirm its own bytes; its stored evidence snapshot has P=null and C only from confirmed prior writes. The supplied settled writer outcome may report final C/P through an already approved, separately charged evidence channel; no recursive self-publication requirement or extra uncounted report. In-memory settled example outputs below are not claims that the terminal knows its own successful emission in advance.

Measure bounded fully serialized UTF-8 including escaping, braces, delimiters, headers/newlines, raw excerpts, stdout/stderr excerpts, summaries/integrity/handoff and all side streams/files. Source/test inputs cannot hide output. No unbounded staging followed by truncation. Preflight worst-case admitted terminal variants≤R before modeled dispatch; minimal mandatory>R rejects before dispatch. Optional message prefix may be reduced/omitted with messageComplete=false and EVIDENCE_INCOMPLETE; mandatory primary identity/classification/STOP_UNCONFIRMED survive. Do not truncate original code identity to force fit.

Quota rejection/partial/uncertain/writer death closes new request admission and marks evidence incomplete. Already eligible owned cancellation is independent. Finite finalization through remaining protected capacity on an already approved available channel is permitted after ordinary admission closes; no replacement/fallback writer. Dead/partial writer may leave absent/unparseable terminal. A preparation fake sink certifies no real filesystem confinement. Retain r1 result precedence: unresolved owned lifetime→STOP_UNCONFIRMED; other attempted evidence failure→NOT_ESTABLISHED; predispatch failure→NO_GO.

## 6. Static closure examples (NOT_RUN)

### 6.1 P01: complete supplied binding fixture set

Exact authoring fixture records: P01FixtureSet={subjects,sources,cases}; P01Case={caseId,bindings,request,expected}. Each case is a separate invocation consuming its own complete bindings plus common subjects/sources; the combined authoring set is not a multiplexed input envelope. All Id/array/input bounds apply per invocation. Paths/identities/hashes are synthetic symbols. None opens C:\\q0 or creates a leaf. Success means supplied-model qualification only. Every negative has modeledDispatch=realDispatch=cancelAttempts=realCancelAttempts=confirmationPolls=0; no repair/write. Unknown/null or wrongcreateMode follow §2/§4, not an inferred filesystem state.

```json
{
  "subjects": [
    {
      "id": "t:volume",
      "kind": "PATH_COMPONENT",
      "identity": "C:\\"
    },
    {
      "id": "t:root",
      "kind": "ROOT",
      "identity": "C:\\q0"
    },
    {
      "id": "t:otherRoot",
      "kind": "ROOT",
      "identity": "C:\\other"
    },
    {
      "id": "t:leaf",
      "kind": "EVIDENCE_LEAF",
      "identity": "C:\\q0\\out.json"
    },
    {
      "id": "t:writer",
      "kind": "WRITER",
      "identity": "fixture-writer"
    }
  ],
  "sources": [
    {
      "id": "s:expected",
      "mode": "SYNTHETIC_FIXTURE",
      "sourceKind": "DECLARATION",
      "issuer": "fixture-expectation",
      "documentRef": "doc:expected",
      "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "subjectRef": "t:leaf",
      "coverageKeys": [
        "rootRef",
        "writerRef",
        "pinSha256"
      ],
      "versionRef": "ver:fixture-1",
      "observedAt": "2026-10-05T00:00:00Z",
      "validUntil": "2026-10-06T00:00:00Z",
      "validity": "QUALIFIED",
      "fixtureId": "P01"
    },
    {
      "id": "s:binding",
      "mode": "SYNTHETIC_FIXTURE",
      "sourceKind": "CERTIFICATE",
      "issuer": "fixture-attestor",
      "documentRef": "doc:binding",
      "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "subjectRef": "t:leaf",
      "coverageKeys": [
        "pinSha256",
        "rootRef",
        "leafParentRef",
        "nodes",
        "writerRef",
        "soleWriter",
        "createMode",
        "leafExists"
      ],
      "versionRef": "ver:fixture-1",
      "observedAt": "2026-10-05T00:00:01Z",
      "validUntil": "2026-10-06T00:00:00Z",
      "validity": "QUALIFIED",
      "fixtureId": "P01"
    }
  ],
  "cases": [
    {
      "caseId": "P01-success",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "QUALIFIED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": []
      }
    },
    {
      "caseId": "P01-subject",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:root",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "TARGET_MISMATCH",
            "field": "bindings.PIN.subjectRef",
            "owner": "03",
            "reason": "Pin binding subject differs from the required subject."
          }
        ]
      }
    },
    {
      "caseId": "P01-pin",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "PROVENANCE_UNVERIFIED",
            "field": "bindings.PIN.pinSha256",
            "owner": "03",
            "reason": "Supplied pin differs from the independent required pin."
          }
        ]
      }
    },
    {
      "caseId": "P01-root",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:otherRoot",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "TARGET_MISMATCH",
            "field": "bindings.WRITER_CREATE.rootRef",
            "owner": "03",
            "reason": "Supplied root differs from the approved root."
          }
        ]
      }
    },
    {
      "caseId": "P01-ancestry",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 256,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "BINDING_ERROR",
            "field": "bindings.ANCESTRY.nodes.reparseTag",
            "owner": "03",
            "reason": "A supplied ancestor has a nonzero reparse tag."
          }
        ]
      }
    },
    {
      "caseId": "P01-hardlink",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 2,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "BINDING_ERROR",
            "field": "bindings.ANCESTRY.nodes.hardlinkCount",
            "owner": "03",
            "reason": "A supplied node has a hardlink count other than one."
          }
        ]
      }
    },
    {
      "caseId": "P01-identity",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-changed",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "BINDING_ERROR",
            "field": "bindings.ANCESTRY.nodes.currentIdentity",
            "owner": "03",
            "reason": "Supplied current identity differs from the sealed identity."
          }
        ]
      }
    },
    {
      "caseId": "P01-writer",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": false,
          "createMode": "CREATE_NEW",
          "leafExists": false
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "BINDING_ERROR",
            "field": "bindings.WRITER_CREATE.soleWriter",
            "owner": "03",
            "reason": "Exclusive writer ownership is not affirmed."
          }
        ]
      }
    },
    {
      "caseId": "P01-existing-leaf",
      "bindings": [
        {
          "id": "b:pin",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "PIN",
          "coverageKeys": [
            "pinSha256"
          ],
          "pinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        },
        {
          "id": "b:path",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "ANCESTRY",
          "coverageKeys": [
            "rootRef",
            "leafParentRef",
            "nodes"
          ],
          "rootRef": "t:root",
          "leafParentRef": "t:root",
          "nodes": [
            {
              "targetRef": "t:volume",
              "parentRef": null,
              "sealedIdentity": "volume-1",
              "currentIdentity": "volume-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            },
            {
              "targetRef": "t:root",
              "parentRef": "t:volume",
              "sealedIdentity": "directory-1",
              "currentIdentity": "directory-1",
              "reparseTag": 0,
              "hardlinkCount": 1,
              "status": "QUALIFIED"
            }
          ]
        },
        {
          "id": "b:writer",
          "mode": "SYNTHETIC_FIXTURE",
          "subjectRef": "t:leaf",
          "sourceRef": "s:binding",
          "status": "QUALIFIED",
          "kind": "WRITER_CREATE",
          "coverageKeys": [
            "rootRef",
            "writerRef",
            "soleWriter",
            "createMode",
            "leafExists"
          ],
          "rootRef": "t:root",
          "writerRef": "t:writer",
          "soleWriter": true,
          "createMode": "CREATE_NEW",
          "leafExists": true
        }
      ],
      "request": {
        "subjectRef": "t:leaf",
        "rootRef": "t:root",
        "writerRef": "t:writer",
        "expectedSourceRef": "s:expected",
        "requiredPinSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "pinRef": "b:pin",
        "ancestryRef": "b:path",
        "writerOwnershipRef": "b:writer"
      },
      "expected": {
        "status": "REJECTED",
        "realStatus": "NO_GO_CURRENT_ADMISSION",
        "gaps": [
          {
            "code": "WRITER_ERROR",
            "field": "bindings.WRITER_CREATE.leafExists",
            "owner": "03",
            "reason": "CREATE_NEW cannot admit an existing leaf."
          }
        ]
      }
    }
  ]
}
```

### 6.2 O01/O05: complete scoped operation outputs and primary retention

Exact authoring fixture scope OperationFixture={target,sources,operation,expectedOutputs}. ExpectedOutputs contains complete inherited OperationResult records (not abbreviated full observations). This selected single operation uses all three required architecture fields, immutable prior expected nativeMachine and separate observed provenance. If control/other required facts/evidence complete, O01 aggregate INFORMATION_ONLY with realDispatch0/executionGo=false. O05 aggregate NOT_ESTABLISHED; ACCESS_DENIED/null is never OBSERVED_ABSENT. Scoped modeled entry count1 is not native entry proof. Neither output claims OS/guest readiness.

```json
{
  "target": {
    "id": "t:observer",
    "mode": "SYNTHETIC_FIXTURE",
    "kind": "OBSERVER",
    "identity": "fixture-observer",
    "expectedSourceRef": "s:archExpected"
  },
  "sources": [
    {
      "id": "s:archExpected",
      "mode": "SYNTHETIC_FIXTURE",
      "sourceKind": "DECLARATION",
      "issuer": "fixture-expectation",
      "documentRef": "doc:archExpected",
      "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "subjectRef": "t:observer",
      "coverageKeys": [
        "nativeMachine"
      ],
      "versionRef": "ver:fixture-1",
      "observedAt": "2026-10-05T00:00:00Z",
      "validUntil": "2026-10-06T00:00:00Z",
      "validity": "QUALIFIED",
      "fixtureId": "O01-O05"
    },
    {
      "id": "s:observed",
      "mode": "SYNTHETIC_FIXTURE",
      "sourceKind": "API_OBSERVATION",
      "issuer": "fixture-observation",
      "documentRef": "doc:observed",
      "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "subjectRef": "t:observer",
      "coverageKeys": [
        "processMachine",
        "nativeMachine",
        "wow64Interpretation",
        "error.code",
        "error.category"
      ],
      "versionRef": "ver:fixture-1",
      "observedAt": "2026-10-05T00:00:01Z",
      "validUntil": "2026-10-06T00:00:00Z",
      "validity": "QUALIFIED",
      "fixtureId": "O01-O05"
    }
  ],
  "operation": {
    "id": "o:arch",
    "kind": "OBSERVER_ARCH_RESULT",
    "targetRef": "t:observer",
    "expected": [
      {
        "key": "nativeMachine",
        "type": "U16",
        "value": 34404,
        "sourceRef": "s:archExpected",
        "requirement": "REQUIRED_FACT"
      }
    ],
    "requiredKeys": [
      "processMachine",
      "nativeMachine",
      "wow64Interpretation"
    ],
    "sourceRef": "s:observed",
    "dependencyIds": []
  },
  "expectedOutputs": {
    "O01": {
      "operationId": "o:arch",
      "kind": "OBSERVER_ARCH_RESULT",
      "targetRef": "t:observer",
      "mode": "SYNTHETIC_FIXTURE",
      "execution": "ENTRY_OBSERVED",
      "expected": [
        {
          "key": "nativeMachine",
          "type": "U16",
          "value": 34404,
          "sourceRef": "s:archExpected",
          "requirement": "REQUIRED_FACT"
        }
      ],
      "provenance": [
        {
          "id": "s:archExpected",
          "mode": "SYNTHETIC_FIXTURE",
          "sourceKind": "DECLARATION",
          "issuer": "fixture-expectation",
          "documentRef": "doc:archExpected",
          "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
          "subjectRef": "t:observer",
          "coverageKeys": [
            "nativeMachine"
          ],
          "versionRef": "ver:fixture-1",
          "observedAt": "2026-10-05T00:00:00Z",
          "validUntil": "2026-10-06T00:00:00Z",
          "validity": "QUALIFIED",
          "fixtureId": "O01-O05"
        },
        {
          "id": "s:observed",
          "mode": "SYNTHETIC_FIXTURE",
          "sourceKind": "API_OBSERVATION",
          "issuer": "fixture-observation",
          "documentRef": "doc:observed",
          "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
          "subjectRef": "t:observer",
          "coverageKeys": [
            "processMachine",
            "nativeMachine",
            "wow64Interpretation",
            "error.code",
            "error.category"
          ],
          "versionRef": "ver:fixture-1",
          "observedAt": "2026-10-05T00:00:01Z",
          "validUntil": "2026-10-06T00:00:00Z",
          "validity": "QUALIFIED",
          "fixtureId": "O01-O05"
        }
      ],
      "facts": [
        {
          "key": "processMachine",
          "type": "U16",
          "status": "OBSERVED",
          "valueOrNull": 0,
          "sourceRef": "s:observed"
        },
        {
          "key": "nativeMachine",
          "type": "U16",
          "status": "OBSERVED",
          "valueOrNull": 34404,
          "sourceRef": "s:observed"
        },
        {
          "key": "wow64Interpretation",
          "type": "WOW64",
          "status": "OBSERVED",
          "valueOrNull": "NOT_WOW64",
          "sourceRef": "s:observed"
        }
      ],
      "comparisons": [
        {
          "key": "nativeMachine",
          "outcome": "MATCH"
        }
      ],
      "primaryError": null,
      "secondaryErrors": [],
      "reasonCodes": []
    },
    "O05": {
      "operationId": "o:arch",
      "kind": "OBSERVER_ARCH_RESULT",
      "targetRef": "t:observer",
      "mode": "SYNTHETIC_FIXTURE",
      "execution": "ENTRY_OBSERVED",
      "expected": [
        {
          "key": "nativeMachine",
          "type": "U16",
          "value": 34404,
          "sourceRef": "s:archExpected",
          "requirement": "REQUIRED_FACT"
        }
      ],
      "provenance": [
        {
          "id": "s:archExpected",
          "mode": "SYNTHETIC_FIXTURE",
          "sourceKind": "DECLARATION",
          "issuer": "fixture-expectation",
          "documentRef": "doc:archExpected",
          "sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
          "subjectRef": "t:observer",
          "coverageKeys": [
            "nativeMachine"
          ],
          "versionRef": "ver:fixture-1",
          "observedAt": "2026-10-05T00:00:00Z",
          "validUntil": "2026-10-06T00:00:00Z",
          "validity": "QUALIFIED",
          "fixtureId": "O01-O05"
        },
        {
          "id": "s:observed",
          "mode": "SYNTHETIC_FIXTURE",
          "sourceKind": "API_OBSERVATION",
          "issuer": "fixture-observation",
          "documentRef": "doc:observed",
          "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
          "subjectRef": "t:observer",
          "coverageKeys": [
            "processMachine",
            "nativeMachine",
            "wow64Interpretation",
            "error.code",
            "error.category"
          ],
          "versionRef": "ver:fixture-1",
          "observedAt": "2026-10-05T00:00:01Z",
          "validUntil": "2026-10-06T00:00:00Z",
          "validity": "QUALIFIED",
          "fixtureId": "O01-O05"
        }
      ],
      "facts": [
        {
          "key": "processMachine",
          "type": "U16",
          "status": "ACCESS_DENIED",
          "valueOrNull": null,
          "sourceRef": "s:observed"
        },
        {
          "key": "nativeMachine",
          "type": "U16",
          "status": "ACCESS_DENIED",
          "valueOrNull": null,
          "sourceRef": "s:observed"
        },
        {
          "key": "wow64Interpretation",
          "type": "WOW64",
          "status": "ACCESS_DENIED",
          "valueOrNull": null,
          "sourceRef": "s:observed"
        }
      ],
      "comparisons": [
        {
          "key": "nativeMachine",
          "outcome": "UNESTABLISHED"
        }
      ],
      "primaryError": {
        "domain": "PROVIDER",
        "operationId": "o:arch",
        "codeKind": "HRESULT",
        "codeOrNull": -2147024891,
        "categoryOrNull": "PermissionDenied",
        "messagePrefix": "Access denied.",
        "messageComplete": true,
        "sourceRef": "s:observed"
      },
      "secondaryErrors": [],
      "reasonCodes": [
        "ACCESS_DENIED"
      ]
    }
  }
}
```

A later supplied internal writer failure gives this complete ErrorState without changing the primary. Writer failure additionally produces EVIDENCE_INCOMPLETE/NOT_ESTABLISHED (or retained STOP_UNCONFIRMED if lifetime unresolved); no provider code normalization:

```json
{
  "primaryError": {
    "domain": "PROVIDER",
    "operationId": "o:arch",
    "codeKind": "HRESULT",
    "codeOrNull": -2147024891,
    "categoryOrNull": "PermissionDenied",
    "messagePrefix": "Access denied.",
    "messageComplete": true,
    "sourceRef": "s:observed"
  },
  "secondaryErrors": [
    {
      "domain": "CONTROLLER",
      "operationId": null,
      "codeKind": "CONTRACT",
      "codeOrNull": "WRITER_ERROR",
      "categoryOrNull": "WriteError",
      "messagePrefix": "Bounded writer failed after payload denial.",
      "messageComplete": true,
      "sourceRef": null
    }
  ]
}
```

Invalid alternative codeOrNull=2147942405 or string "-2147024891" rejects HRESULT encoding; it is not silently rewritten. Error-free primary=null plus secondary=[] does not create an UNKNOWN fact or evidence gap.

### 6.3 I01/I02: complete validation/rejection outputs

Validation success return is exactly:

```json
{
  "status": "OK",
  "inputRef": "input:0",
  "gaps": []
}
```

For selected complete synthetic operation context in §6.2, real-only host/root/license/grant nulls remain preparation gaps and do not invalidate pure data transformation. OK does not dispatch automatically and cannot defeat UnavailableRealTransport. Invalid encodings remain strict rejections irrespective of mode.

I01 raw input is the **10 bytes** hex `7b22736368656d61223a`, incomplete text `{"schema":`. No parsed mode/source/error is trusted. validate_input returns the validation member below; exact complete predispatch output is:

```json
{
  "schema": "q0-management-rejection/1",
  "taskId": "ARCH-DESKTOP-Q0-SPEC-001",
  "revision": "management-admission-20261005-02",
  "mode": null,
  "inputEnvelopeSha256": null,
  "validation": {
    "status": "SCHEMA_INVALID",
    "inputRef": null,
    "gaps": [
      {
        "code": "SCHEMA_INVALID",
        "field": "$raw",
        "owner": "03",
        "reason": "JSON ended before the schema value was supplied."
      }
    ]
  },
  "admission": {
    "preparationStatus": "INVALID_INPUT",
    "realStatus": "NO_GO_CURRENT_ADMISSION",
    "reasons": [
      "SCHEMA_INVALID"
    ]
  },
  "execution": {
    "modelState": "BLOCKED",
    "realState": "NOT_RUN"
  },
  "counts": {
    "modeledDispatch": 0,
    "realDispatch": 0,
    "cancelAttempts": 0,
    "realCancelAttempts": 0,
    "confirmationPolls": 0
  },
  "primaryError": null,
  "secondaryErrors": [],
  "result": "NO_GO",
  "executionGo": false
}
```

All other I01 malformed fixtures (invalid UTF8/lone surrogate,duplicate key,depth9,65537bytes,unknown key/kind,nonfinite/bool-as-int) take the same SCHEMA_INVALID arm with first structural field or $raw and a bounded corresponding reason; they dispatch0.65536bytes permits validation only if every other bound holds; equality alone is not validity.

I02 input below is a complete structurally representable REAL_REQUEST with null real prerequisites. amendmentSha256 is symbolic illustrative input, not an attestation or self-hash; no input digest or qualification is claimed. Existing saved probes and consumed grants cannot fill these values. Empty supplied operations cannot bypass real-mode prerequisites.

```json
{
  "schema": "q0-management-input/3",
  "taskId": "ARCH-DESKTOP-Q0-SPEC-001",
  "revision": "management-admission-20261005-02",
  "mode": "REAL_REQUEST",
  "authority": {
    "preparationActivationSha256": "5720a531d44ee030f0028530f9baf8c73cdebf5b2ecf07ce332accb1abccf22d",
    "baseSpecSha256": "a71c5cd6e97e468d1aac4554e10edb76a79be3273b7984577c3a93671c0bbafd",
    "amendmentSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "reviewSha256": null,
    "executionGrantSha256": null
  },
  "host": null,
  "environment": null,
  "guest": null,
  "image": null,
  "roots": null,
  "binding": null,
  "sources": [],
  "targets": [],
  "operations": [],
  "bindingSubjects": [],
  "bindingRecords": [],
  "gaps": [
    {
      "code": "MISSING_EXPECTED_SOURCE",
      "field": "authority.reviewSha256",
      "owner": "08",
      "reason": "REAL_REQUEST requires applicable independent review."
    },
    {
      "code": "MISSING_EXECUTION_GRANT",
      "field": "authority.executionGrantSha256",
      "owner": "PM",
      "reason": "REAL_REQUEST requires a separate unconsumed execution grant."
    },
    {
      "code": "MISSING_TARGET",
      "field": "host",
      "owner": "ENVIRONMENT",
      "reason": "REAL_REQUEST requires an independently supplied host identity and binding."
    },
    {
      "code": "MISSING_VERSION_BINDING",
      "field": "environment",
      "owner": "ENVIRONMENT",
      "reason": "REAL_REQUEST requires exact independently supplied OS and hypervisor expectations."
    },
    {
      "code": "MISSING_TARGET",
      "field": "guest",
      "owner": "ENVIRONMENT",
      "reason": "REAL_REQUEST requires an independently supplied guest subject and configuration binding."
    },
    {
      "code": "MISSING_TARGET",
      "field": "image",
      "owner": "ENVIRONMENT",
      "reason": "REAL_REQUEST requires an independently supplied image subject, integrity, provenance and entitlement inputs."
    },
    {
      "code": "MISSING_ROOT",
      "field": "roots",
      "owner": "PM",
      "reason": "REAL_REQUEST requires the approved roots and supplied ancestry/writer bindings."
    },
    {
      "code": "MISSING_RUNTIME_CLOSURE",
      "field": "binding",
      "owner": "03",
      "reason": "REAL_REQUEST requires the reviewed artifact/runtime/support and endpoint/gate/cancel/writer bindings."
    }
  ],
  "scenario": null
}
```

Exact complete predispatch output (validation member is the complete validator return):

```json
{
  "schema": "q0-management-rejection/1",
  "taskId": "ARCH-DESKTOP-Q0-SPEC-001",
  "revision": "management-admission-20261005-02",
  "mode": "REAL_REQUEST",
  "inputEnvelopeSha256": null,
  "validation": {
    "status": "MISSING_INPUT",
    "inputRef": null,
    "gaps": [
      {
        "code": "MISSING_EXPECTED_SOURCE",
        "field": "authority.reviewSha256",
        "owner": "08",
        "reason": "REAL_REQUEST requires applicable independent review."
      },
      {
        "code": "MISSING_EXECUTION_GRANT",
        "field": "authority.executionGrantSha256",
        "owner": "PM",
        "reason": "REAL_REQUEST requires a separate unconsumed execution grant."
      },
      {
        "code": "MISSING_TARGET",
        "field": "host",
        "owner": "ENVIRONMENT",
        "reason": "REAL_REQUEST requires an independently supplied host identity and binding."
      },
      {
        "code": "MISSING_VERSION_BINDING",
        "field": "environment",
        "owner": "ENVIRONMENT",
        "reason": "REAL_REQUEST requires exact independently supplied OS and hypervisor expectations."
      },
      {
        "code": "MISSING_TARGET",
        "field": "guest",
        "owner": "ENVIRONMENT",
        "reason": "REAL_REQUEST requires an independently supplied guest subject and configuration binding."
      },
      {
        "code": "MISSING_TARGET",
        "field": "image",
        "owner": "ENVIRONMENT",
        "reason": "REAL_REQUEST requires an independently supplied image subject, integrity, provenance and entitlement inputs."
      },
      {
        "code": "MISSING_ROOT",
        "field": "roots",
        "owner": "PM",
        "reason": "REAL_REQUEST requires the approved roots and supplied ancestry/writer bindings."
      },
      {
        "code": "MISSING_RUNTIME_CLOSURE",
        "field": "binding",
        "owner": "03",
        "reason": "REAL_REQUEST requires the reviewed artifact/runtime/support and endpoint/gate/cancel/writer bindings."
      }
    ]
  },
  "admission": {
    "preparationStatus": "RECORDS_VALIDATED",
    "realStatus": "NO_GO_CURRENT_ADMISSION",
    "reasons": [
      "MISSING_EXPECTED_SOURCE",
      "MISSING_EXECUTION_GRANT",
      "MISSING_TARGET",
      "MISSING_VERSION_BINDING",
      "MISSING_ROOT",
      "MISSING_RUNTIME_CLOSURE"
    ]
  },
  "execution": {
    "modelState": "BLOCKED",
    "realState": "NOT_RUN"
  },
  "counts": {
    "modeledDispatch": 0,
    "realDispatch": 0,
    "cancelAttempts": 0,
    "realCancelAttempts": 0,
    "confirmationPolls": 0
  },
  "primaryError": null,
  "secondaryErrors": [],
  "result": "NO_GO",
  "executionGo": false
}
```

If only host=null and roots=null and all other applicable prerequisites are valid, the same exact output arm has just the MISSING_TARGET/host and MISSING_ROOT/roots gaps above, and reasons=[MISSING_TARGET,MISSING_ROOT]. A present image with licenseRef=null instead maps exactly MISSING_LICENSE/image.licenseRef/IMAGE_LICENSE. No MISSING_INPUT Gap.code is emitted. No provider primary can be inferred from a malformed/missing input.

### 6.4 E01/E02/E03 ledger examples

A complete ledger state is tuple (O,T,Q,C,P); fixed allocation fields N/R, rawSourceBytes=null,omittedBytes=null,truncated=false unless noted. These are injected pre-existing confirmations and byte-size premises, not measured serializer runs. Each expected state must also satisfy §5. Successful writes alone do not establish source completeness.

| Case / complete starting state | Supplied action | Complete expected ledger / effect |
| --- | --- | --- |
| E01 equality (N−1,0,N−1,N−1,N−1) | ordinary1 COMPLETE | (1032192,0,1032192,1032192,1032192); admitted |
| E01 ordinary overflow (N,0,N,N,N) | ordinary1 | unchanged (1032192,0,1032192,1032192,1032192); sink calls0; admission closed/EVIDENCE_INCOMPLETE |
| E01 protected reserve (N,0,N,N,N) | terminal1 COMPLETE | (1032192,1,1032193,1032193,1032193); admitted, including permitted bounded finalization after ordinary overflow |
| E01 full terminal (N,0,N,N,N) | terminal16384 COMPLETE | (1032192,16384,1048576,1048576,1048576); admitted/equality |
| E01 terminal overflow (N,0,N,N,N) | terminal16385 | unchanged; sink calls0; EVIDENCE_INCOMPLETE |
| E01 exhausted terminal (N,R,B,B,B) | terminal1 | unchanged; sink calls0; EVIDENCE_INCOMPLETE |
| E01 UTF8 (N−8,0,N−8,N−8,N−8) | JSON line literal `"😀"\n`,7bytes COMPLETE | (N−1,0,N−1,N−1,N−1); admitted |
| E01 multibyte (N−8,0,N−8,N−8,N−8) | JSON line `"😀é"\n`,9bytes | unchanged; no emission |
| E01 escape (N−8,0,N−8,N−8,N−8) | encoded JSON line `"\u0000"\n`,9bytes | unchanged; no emission; character count unusable |
| E02 race (N−8,0,N−8,N−8,N−8) | two producers ordinary8 each | one atomically reserves (N,0,N,N−8,null); loser no sink/charge; gate closes on quota failure |
| E02 full winner | winner8 COMPLETE | (N,0,N,N,N) |
| E02 known partial winner | winner8 PARTIAL_KNOWN confirmed3 | (N,0,N,N−5,N−5); PARTIAL/EVIDENCE_INCOMPLETE, all8 charged |
| E02 uncertain winner | winner8 UNCERTAIN confirmed3 | (N,0,N,N−5,null); PARTIAL/EVIDENCE_INCOMPLETE; actual between N−5 and N |
| E03 preflight (0,0,0,0,0) | mandatory variant R then ordinaryN and terminalR COMPLETE | (N,R,B,B,B); preflight allows modeled preparation, never real admission |
| E03 oversize (0,0,0,0,0) | minimal mandatory variant R+1 | unchanged; modeledDispatch0/NO_GO/NOT_STARTED/EVIDENCE_INCOMPLETE |
| E03 reduction (N,0,N,N,N) | full variant>R; permitted reduced variant128 COMPLETE | (N,128,N+128,N+128,N+128); reduced variant only; messageComplete=false/omitted reason, EVIDENCE_INCOMPLETE |
| E03 known partial (N,0,N,N,N) | terminal128 PARTIAL_KNOWN confirmed32 | (1032192,128,1032320,1032224,1032224); PARTIAL/EVIDENCE_INCOMPLETE |
| E03 uncertain (N,0,N,N,N) | terminal128 UNCERTAIN confirmed32 | (1032192,128,1032320,1032224,null); PARTIAL/EVIDENCE_INCOMPLETE; remaining16256 is not retry authority |
| E03 dead channel (N,0,N,N,N) | unavailable before terminal reservation | unchanged; FAILED/EVIDENCE_INCOMPLETE; terminal absent, no fallback |

Boundary1 is a ledger-unit example, not a claim that a full semantic terminal can serialize to1byte. Actual terminal variant lengths require future03 tests and independent08 review.

## 7. Owner closure map and remaining gate

| Finding | Owner correction / anchors | Closure evidence (static only) | Independent disposition |
| --- | --- | --- | --- |
| R08-Q0-MGMT-001/P1 | §2,§6.1 exact Ref namespaces/supplied facts | P01 success plus subject/pin/root/ancestry/hardlink/writer/existing-leaf negatives | PENDING08; r1 OPEN retained |
| R08-Q0-MGMT-002/P2 | §3,§6.2 error union | O01 primaryError=null/secondaryErrors=[]; O05 exact numeric HRESULT−2147024891 and later writer error | PENDING08 |
| R08-Q0-MGMT-003/P2 | §4,§6.3 validation union | I01 malformed raw/schema outputs; I02 deterministic missing-input gaps and no dispatch | PENDING08 |
| R08-Q0-MGMT-004/P2 | §5,§6.4 separate admission/charge | O=N terminal1 admitted/ordinary1 rejected, equality/overflow/race/partial/preflight examples | PENDING08 |
| C01 optional | §5,§6.4 Q/C/P distinctions | Known partial exact P versus uncertain P=null, no actual-byte fabrication | PENDING08; nonblocking |

These are owner correction rationales, not executed closure tests or Reviewer08 approval. No source/runtime implementation is authored. Useful pure core remains implementable with null real preparation facts; exact future03 package claims are PM's responsibility after independent acceptance/adoption. No role08/03 activation by02. Next gate: PM exact r2 intake → existing08 narrow independent re-review using independent support → only if ACCEPTED and PM adopted, separate03 pure package/fake implementation →08 source and actual-fake review. N1/N2/N3 and nonwaived request/control/writer prerequisites for any real route remain unresolved; current transport rejects even fully supplied REAL_REQUEST.
