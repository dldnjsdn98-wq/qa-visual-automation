# Independent exact expected-case inventory review — 08

## Disposition and identity

**ACCEPTED_STATIC_EXPECTED_CASE_INVENTORY_ONLY_WITH_BEHAVIOR_NOT_RUN**.

Task: REVIEW-DESKTOP-ISOLATION-PREPARATION-001. Readiness revision: management-exact-case-readiness-20261009-01. Accepted source revision: immutable wrapper-20261009-03. Root: C:/Dev/qa-visual-automation. Reviewer: existing role 08 / 01a06d9e-1f60-74e0-b8f2-c5af626c0f32; next owner: PM01 / 01a06f36-8c18-7e01-8783-34f726415b9b. Date: 2026-10-09 Asia/Seoul. Branch / commit: null / null.

Difficulty high; requested model gpt-6.1-sol, reasoning high; actual model unverified. Reason: complete nested registration-domain, invocation-order and skip review must prevent falsely treating an expected set as an executed set. No new agent, chat, TaskID, helper, source revision or runtime was created.

All 828 saved expected ID rows and all 78 registration units were compared against the named immutable registration text and finite saved domains, including the previously completed validation read. No missing, extra, duplicate, misspelled, misordered or incorrectly source-bound expected identity was found. This is an independent static transcription judgment, not adoption of the owner's count or PM's integrity-only PASS.

The expectation is conditional on preparation, fixture construction, calls and record encoding reaching each registration. It is NOT proof that a run registers 828 cases, that any assertion passes, that Python imports/syntax work, that final output fits, or that a user command is authorized. Behavioral tests executed: 0; actual behavioral results: null / NOT_RUN.

## Activation, continuation and frozen binding

The original named activation and the same-unfinished-review resume handoff/README were read in full. Live AGENTS.md, docs/prompts/08_reviewer.md and TEMPLATE.md were read in full. Earlier whole owner report/handoff/README reads and inventory/validation progress were reused, not restarted as a new source review. The completed historical send audit is separate history and is not this review's result; it was not reopened during this resume.

Exact authority and packet anchors, bytes / SHA256:

- Original review activation, .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-exact-cases-20261009-01.md: 7563 / 9f70fc12d5717e7e9268c96e005c6e2bafacc63ac7a14b85641534a82dc37baa.
- Frozen index, .orchestration/reports/PM-exact-cases-intake-20261009-01/review-inputs.json: 8272 / 3bee88706bf132a178ac793ac6090f82494bc9d38a4db839f124d88ae4ebc8a0.
- PM integrity-only intake receipt in that directory: 2939 / b6482015c753f94273811c780ddc8b07a292ff31bea6679c308959de7ef08222.
- Previous R3 frozen index, .orchestration/reports/PM-wrapper-r3-intake-20261009-01/review-inputs.json: 23752 / e51d1da3f909e5d7caeb099490a0f15f9c6ac08fb9754d570b69a2d298d600f3. Only the 13 current source-pin metadata rows were compared; the other historical inputs were not re-audited.
- Constant provenance addendum, .orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-exact-cases-constants-20261009-01.md: 2466 / c8b536960a6710263d4855a852b91ca163b27e8fd54615f4d4adda24d5a9f634.

All 30 frozen files matched their exact index bytes/hash: 13 source + 12 context + 5 owner publications, 2173175 bytes total. Strict UTF-8, regular-file status, root containment, full ancestor nonreparse checks and two sequential byte reads passed. Source13 metadata also matched inventory.sourcePins, owner integrity.sourceInputs and the preceding frozen R3 index. Twelve owner context observations matched the current index via either their stable path or original_path mapping; the four externally described owner outputs matched too. No self-hash cycle was introduced.

Five read-time context snapshots are deliberately NOT current live shared state. Index snapshot_mapping maps the old PM README and PROJECT_STATE.yaml, TASKS.yaml, ACCEPTANCE.yaml, DECISIONS.md to their exact owner-read bytes/hash. The original mutable live paths were not compared to those historical hashes. Current shared4 were separately read for the relevant embedded saved JSON record: PROJECT_STATE.yaml:3260, TASKS.yaml:4733, ACCEPTANCE.yaml:1470, DECISIONS.md:552. At observation, each current static_case_readiness_20261009 record reported SAME_UNFINISHED_INVENTORY_REVIEW_RESUMED_NO_VERDICT, review resume RESUMED_IN_PROGRESS, runtime_authorized=false and user_command_activated=false. PM remains sole shared-state writer.

The five new owner publications are unchanged:

| Publication | Bytes | SHA256 |
| --- | ---: | --- |
| expected-case-inventory.json | 111470 | 485df78fd03f7674ffc58a74ea1b1b616c59e5c951e69264680591f94499cd96 |
| README.md | 5183 | e71016bb2b7544014fdb4a8789190bf173ac2158b6f464683e553ceea33a7495 |
| publication-integrity.json | 13203 | caadc90723bcedfebefe1ff2854daf506b35b9e8cce7678e34942c059f1013c7 |
| owner report | 18961 | 5db9ba034c101a3378f3e98c5e0bf959a55f1a7ee242c5bf8a15c7ee4d4e63be |
| owner handoff | 4853 | dcb3558c6ecbef197237f5d95f4345e819fefb01ceaf04cb5bb8c10fe0f11965 |

The first three are under .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-exact-cases-20261009-01/. The report and handoff are the matching stem .md in reports/ and handoffs/. These five total 153670 bytes. Inventory 111470 <= 131072, integrity 13203 <= 65536, owner pair 23814 <= 32768 and owner five <= 1048576. The frozen review context total has no invented global 1 MiB cap.

The exact source13 names and hashes are carried by the verified frozen index, not redefined here. Plaintext registration provenance was read only in run_fake.py, test_validation.py, test_ledger.py, test_control.py, test_core.py, test_observation.py, with shared.py catalogue and fixtures.py fact-copy lineage. observation.py semantic scope was header/imports and literal declarations at lines 11/12; the whole file was hashed without reviewing its other functions.

## Complete manual registration coverage

Saved row order follows actual caller order, not definition line order. run_fake.py:79-80 calls validation, ledger, control, core; :81 calls observation; :87-104 then registers P01; :107-112 O01/O05; :114-132 retained positives and their mutants. The first row is I01-A-valid-full-scenario; the last is fix010-MANAGEMENT_DOMAIN_RESULT-misbound-peak.

| Group | Units reviewed | Expected IDs | Global ordinals |
| --- | --- | ---: | --- |
| test_validation | V01–V26 | 140 | 1–140 |
| test_ledger | L01–L04 | 44 | 141–184 |
| test_control | C01–C03 | 46 | 185–230 |
| test_core | K01–K10 | 48 | 231–278 |
| test_observation | O01–O22 | 436 | 279–714 |
| runner_P01 | P01–P09 | 51 | 715–765 |
| runner_O01O05 | S01 | 2 | 766–767 |
| runner_retained | F01–F03 | 61 | 768–828 |

Every saved ID was displayed in bounded per-unit lists and compared with its literal or dynamic family. Earlier receipt 8938d3 covered the complete validation saved-ID display and source108-270; resumed checks covered the remaining validation and every other group. No sample-only acceptance or execution of ID formulas was used.

### Validation: all 26 units

Per-unit counts V01–V26: 2,7,1,21,4,21,8,1,7,1,8,2,3,11,5,4,5,1,4,2,4,8,5,2,2,1 = 140.

- V01/V02/V03: literal valid/size tests and seven invalid_raw names (size-over, utf8, duplicate, depth-nine, nan, infinity, bom), followed by exact-malformed; source111-122.
- V04/V05/V06: all 21 tuple125-147 I01-A names; four tuple151-156 names; all 21 literal call sites161-226. Tuple order and punctuation match; no arbitrary fixture loop contributes additional IDs.
- V07/V08/V09/V10: eight binding variants227-236; input-rejects-supplied-hardlink; seven tuple244-252 variants; unknown-pin-detailed. V11 has all eight path suffixes258-262; V12 has direct-parent-no-normalization and input-immutable.
- V13: _aggregation_test called at270 registers the three literals339-341 BEFORE V14's272+ calls. range(30)328 creates fixture nodes, not 30 registered tests. V14 has all 11 literals272-293; V15 has five code suffixes294; V16 has four297-298; V17 has all five literals301,303,305,311,317.
- Helpers318/319/320 execute in guest-management, correction, residual order. V18/V19/V20 cover fixed guest, four expected-field labels (vCpu, fixedMemoryBytes, network, originalsPreserved), guest completeness and management null peak/stamp. V21/V22/V23 cover four bounded-schema labels389-394, eight literals406-431, five UTC labels432-438.
- V24/V25/V26 cover residual003 two literals455/461, API_OBSERVATION then CERTIFICATE470, and unselected-null473. Exactly five residual validator expectations; no behavior result inferred.
- Optional run_contract_tests478-483 is never invoked by this runner. Its caller-supplied *-A-declared family is correctly excluded, not counted as another nine cases.

### Ledger/control/core: all 17 units and 138 IDs

L01–L04 counts 29,5,4,6 = 44. All 29 primary/prior-correction literal calls364-415 match. The INVALID suffix tuple416-420 is BOOLEAN, OVERCONFIRM, SHORT-COMPLETE, PENDING-REPORT, PARTIAL-FULL; the ENCODER tuple423-424 is LONE-SURROGATE, NONFINITE, ARRAY65, NONSTRING-KEY. The six final literals427-435 include exact-size/plus-one/large-string/depth9/error-code-identity/unknown-is-not-loss. Later assertion helper definitions are not new registrations.

C01–C03 counts 2,6,38 = 46. T01/T02 are followed by missing, boolean, float, negative, range, regression at429-433. All 38 direct registration literals435-570 match in order, including deadline29999/30000/30001/35000, origin offset, onecancel late return, unowned-overdue, primary-retained, duplicate/regression/no-entry/after-seal, provider-error cases and final real-unavailable. These literal registrations are not expanded by their assertion factories' branches.

K01–K10 counts 23,2,2,3,1,5,5,3,2,2 = 48. All 23 direct primary calls35-140 match. _correction_tests is invoked141 before residual helper142 even though residual definitions precede correction definitions. K02 has OBSERVED_STOPPED then UNKNOWN; K03 two literals; K04 after-expiry/at-expiry/in-window; K05 provenance-subject; K06 fraction-after/fraction-before/equivalent/fine-after/fine-before; K07 five R008 return literals; K08 elapsed29999/30001/35000. Only then K09 registers the two residual direct/predispatch literals173/182 and K10 the two API_OBSERVATION/CERTIFICATE positives195. Assertion construction/comparison loops contribute no extra IDs.

### Observation: all 22 units and 436 IDs

Per-unit counts O01–O22: 3,10,2,36,24,2,26,13,12,6,11,21,36,26,9,19,18,74,15,30,40,3 = 436. O01–O21 contain 433 correction001 IDs; O22 contains three residual003 IDs.

- mutate at99-101 prefixes exactly R001- once. O01 registers three original kinds; O02 interleaves original-negative and forged-information per mismatch/null/denial/stale/guest-unqualified; O03 contains SCHEMA_INVALID then MISSING_INPUT.
- O04 uses sorted literal FULL_KEYS from observation.py:11, not a result template. Its 18-key order is admission, counts, domains, evidence, execution, executionGo, gaps, mode, operations, pins, primaryError, result, revision, schema, secondaryErrors, stop, taskId, timing. Each key has omit then malformed, totaling36.
- O05 follows the 12 operation_bad insertion keys132-134, omit then malformed per key; O06 duplicate then extra-key. O07 follows kind tuple142 and catalogue insertion order: observer3, guest16, management7 fact names (26). O08 has five fact-field pairs plus three literals; O09 five expected-field pairs plus expected-extra-key and comparison-omit-cell; O10 two comparison-field pairs plus extra/duplicate. O11 has three unjustified outcomes, four forged-MATCH kinds and four unjustified aggregate labels.
- O12 source170-177 has seven ordered pins. Omit/malformed remain for ALL seven; only not-retained is skipped for inputEnvelopeSha256 and implementationSha256. The other five have that third call. Two following literals bring this unit to21; excluded IDs do not appear in the saved set.
- O13 has full, schema-rejection, missing-rejection in that order. Each arm registers empty-gap, four omit/malformed member pairs (code, field, owner, reason), extra-key, overlong-field, overlong-reason = 12; three arms total36. Factory branches do not add a registration.
- O14 uses sorted literal REJECTION_KEYS from observation.py:12. Order: admission, counts, execution, executionGo, inputEnvelopeSha256, mode, primaryError, result, revision, schema, secondaryErrors, taskId, validation. Each key's omit/malformed pair totals26. O15 status/inputRef/gaps pairs plus three literal mutations total9.
- O16 six domain-field pairs plus seven literals total19; O17 eight metric-field pairs plus extra/duplicate total18. O18 follows counts/execution/admission/timing/stop/evidence object order, each inner insertion order, omit then malformed and one object-extra-key. Field cardinalities5/2/3/7/5/12 produce group contributions11/5/7/15/11/25, totaling74.
- O19 nine literals237-245 then six fatal reason labels246 total15. O20 provenance-omit-expected/observed, changed-source/extra-source-key, then13 source-field pairs253-258 total30. No erroneous label-by-field cross product was added.
- O21 eight error fields259-260 each register operation-omit, operation-malformed, top-omit, top-malformed in that order (32), followed by eight literals268-276 (40 total). No ninth error-field or null-specific family was invented.
- O22 _residual003_tests is invoked277; it registers forged-positive314, then API_OBSERVATION/CERTIFICATE positives324. No helper body was executed.

Constant-boundary observation: owner integrity explicitly records that its earlier header display included unused AUTHORITY_KEYS line13 beyond the permitted1-12 scope. This review does not misstate that as an exact12-line owner display. Its unused presence has no ID contribution, neither FULL_KEYS nor REJECTION_KEYS depends on it, and no other observation.py function was needed for this inventory. Reviewer read only1-12 semantically. This is a documented incidental read discrepancy, not source/runtime approval or an unresolved inventory finding.

### Runner families: all 13 units and 114 IDs

P01–P09 counts 3,6,6,6,6,6,6,6,6 = 51. Saved P01 case order is success, subject, pin, root, ancestry, hardlink, identity, writer, existing-leaf. Mutation order is realStatus, field, owner, reason, extra-key. Each base r2-* precedes its fix009-* mutants. The success expected.gaps is empty, while every denial has one gap; source97-98 therefore excludes ONLY fix009-P01-success-field/-owner/-reason. Success realStatus and extra-key remain. Eight denials each contribute base+five mutants. All saved51 identities and the three explicit exclusions match.

S01 = 2: saved expectedOutputs insertion order O01 then O05, registered at112 as r2-O01-complete-output and r2-O05-complete-output. scoped_inputs append111 is metadata, not another check.

F01/F02/F03 = 9/35/17 = 61. Kind tuple114 order is observer, guest, management. Each has schema-retained, rejection-schema, rejection-substitution, then lost/misbound pairs per expected fact. The fact-list lineage was manually traced through fixtures.py:13,32-33,54-60 and shared.py:15,21,22. Saved retained-input-goldens.json /retained/0,1,2 expectedOperation.facts and expectedEnvelope.scenario.results[0].facts have the same ordered3/16/7 keys. This is ordinary saved fact-key identity inspection, not a new semantic golden/source acceptance review or invocation of positive_observation_expected.

Observer keys: processMachine, nativeMachine, wow64Interpretation. Guest keys: guestCount, vCpu, fixedMemoryBytes, systemDiskBytes, evidenceDiskBytes, network, clipboard, sharedFolders, driveRedirect, deviceRedirect, socketBroker, hostProjectMap, hostStoreMap, hostUserdataMap, stoppedEvidenceRetained, originalsPreserved. Management keys: domain, metric, value, attribution, coverage, measuredAt, peak. Even null peak contributes lost/misbound expectations; no fact value/status-based skip exists at131-132.

No wrapper101 declarations, wire-only16 declarations or historical330/12 counts were substituted for runner identities. Those closed review subjects were not reopened.

## Saved-data checks and execution record

Observed environment: PowerShell7.6.5, FullLanguage; cwd C:/Dev/qa-visual-automation; existing08 thread identity matched. Only ordinary saved JSON/list/hash/identity bookkeeping and bounded plaintext reads were used. No Python, target parser/AST/regex/import/eval/compile/helper/model/fixture builder/registration harness/pytest/fake/probe/query or alternative runtime was executed.

Important commands/results (receipt IDs identify actual shell/tool results, not modeled tests):

| Check | Actual receipt / result |
| --- | --- |
| Resume and original activation full reads | f6431f, d461c7 / exit0 |
| PM resume README + AGENTS +08prompt +TEMPLATE +frozen index full reads | 9ca285 / exit0 |
| Initial33 exact pins including30 files/index/intake/activation; addendum and receipt read | 53ee4a / exit0, all pins MATCH; ancestor assurance strengthened below |
| Validation271-483 and V13–V26 full saved lists | 3f082c / exit0; V01–V12/complete140 prior8938d3 reused |
| Ledger340-435/unit44 lists; control415-500/unit46 lists | 887b02,3713a9 / exit0 |
| Control499-579/core1-148; core173-end/unit48 lists | 657951,7c3161 / exit0 |
| Observation registration text; permitted constant1-12; catalogue text | a5999d,25ef5b / exit0 |
| All436 observation saved IDs in bounded unit batches | ced94d,789072,7fdca8 / exit0 |
| Runner1-145/fixtures lineage; all114 runner IDs/saved fixture domains | dbd627,0b22de / exit0 |
| Current shared4 relevant savedJSON records/context notes/golden key lists | 169667 / exit0 |
| Independent saved828-row bookkeeping, pin metadata equality and list digest | 563cd5 / exit0, issues=[] |
| Final30 frozen files, strictUTF8/stable bytes/full ancestor nonreparse/root containment | 10288e / exit0, failures=[],2173175bytes |
| Saved fact-key copy equality/core helper invocation provenance; final NEWpair absence | 3467ec / exit0, three ordered key lists MATCH, both targets absent |

The saved-data check verified global ordinals1-828, withinSite ordinals, single referenced unit per row, unit/file/line-coordinate bounds, unique unit keys, 78 contiguous unit transitions in declared unit order, group row counts/ranges and explicit excluded IDs absent. These mechanical checks do not parse or generate source IDs; independent source comparison above supplies the semantic registration completeness judgment.

Classifications independently matched: MODULE_PRIMARY_OR_PRIOR_CORRECTION231, MODULE_LATER_CORRECTION38, OBSERVATION_CORRECTION001433, RESIDUAL00312, RUNNER_DECLARED_FIXTURE114. Classification labels describe provenance only, not execution status or reopening of accepted source findings. Unresolved inventory identities: 0; required inventory correction findings: none.

Sorted saved-ID digest: 828 unique ASCII IDs, ordinal sort, each followed by exactly one LF including finalLF, UTF-8 without BOM/quotes/JSON escaping. Bytes26290; SHA256 1fe805f7218f2008ee9c004d2285dcedc2d5576833ab3f670d68d47af493318d, matching the sidecar. Only saved list bytes were hashed; target bounded_json/serialization/outputfit was NOT_RUN.

Exploratory/environment issues are recorded honestly:

- a624d9: file-name discovery using rg --files .orchestration/reports -g '*PM-exact-cases-review-resume*' -g 'README.md' exited1 with access-denied os error5 for unrelated existing tmp directories. Exact PM README was located and read at its named path. The broad scan and denied targets were not retried; no ACL change/escalation/alternative runtime was used. This is not an inventory/model-capability or behavioral failure.
- 360f20: current-state contextual output was truncated because a YAML line held a large embedded historical JSON object. It did not establish the complete current record; bounded relevant savedJSON field extraction169667 recovered the required current status without treating whole YAML as JSON.
- eda2f8: an exploratory saved-golden shape projection used nonexistent inputEnvelope instead of expectedEnvelope, causing three Cannot index into a null array errors despite shell exit0. No source/target operation occurred. Key inspection169667 and actual expectedEnvelope key equality3467ec corrected the inspection. Do not call that projection PASS.
- One functions wrapper SyntaxError: Unexpected identifier 'n' occurred before shell dispatch because of a quoting mistake in a saved-list check. No command or write ran. The corrected ordinary saved-data check563cd5 subsequently completed; it was not a denied action retried or a target-runtime failure.

## Remaining limits, invariant gates and handoff

No code/config/security/shared-state change, message transmission, permissions expansion, Git action, copy/build/VM operation, deploy, DB reset or deletion was performed. Only this NEW review report and matching NEW handoff were created using apply_patch after exact absence and ancestor checks. No deletion was necessary; live inside-root Recycle Bin/outside-explicit-permission policy remains.

Current immutable wrapper-inputs.json still has completeness.status UNVERIFIED and caseIds=[]; actual=null/status NOT_RUN, runtime.status UNVERIFIED and transitiveClosureComplete=false. No future expectation was inserted there. run_fake.py:65-78 catches callback exceptions for a FAIL record, but preparation and bounded encoding outside the catch can abort registration before cases[cid] is stored. This inventory is the conditional full-path expectation, never an actual complete-path guarantee.

Unchanged: behavior0/NOT_RUN; full behavior CLOSED_NOT_RUN; user command NO_GO; actual/full Q0 NO_GO;12 acceptance entries NOT_RUN; PROOF BLOCKED; grants CONSUMED_NO_RESET_NO_RETRY; historical failedPython395970 launch1/exit1/causeUNKNOWN/noRetry; Phase1/2 ACCEPTED and Phase3 IN_PROGRESS. Runtime identity/transitive closure, future outputfit, source import/compile compatibility, assertions and native behavior remain unverified. Future196608 stdout JSON+LF/16384 stderr/32768 receipt/one1048576-byte evidence limits remain requirements, not tested claims.

PM exact intake/adoption is a separate next step; no outgoing PM or other-chat message is authorized by this publication. PM may read the local pair, verify external hashes/bytes and record the narrow inventory disposition. This disposition does not activate a runtime/user command or later role. Local publication hashes/bytes and pair<=32768/readback verification are supplied externally in the own-chat final after creation, avoiding self-hash cycles.
