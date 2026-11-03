# Reviewer08 — NEW wrapper independent static review

2026-10-08 Asia/Seoul. Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001; revision management-wrapper-preparation-20261008-01. Root C:/Dev/qa-visual-automation. Existing08 chat01a06d9e-1f60-74e0-b8f2-c5af626c0f32; PM01 sole shared-state writer. Difficulty high/requested gpt-6.1-sol/high; actual model unverified. Branch/commit null/null.

## Outcomes

**Static source verdict: CHANGES_REQUESTED. Two required findings: P1 x1, P2 x1.** They concern NEW wrapper output acceptance and privacy, not the accepted model/architecture or unresolved real guest/resource gates.

**Future exact external user-command readiness: NO_GO / NOT_AUTHORIZED.** No executable command is supplied or activated. Current preparation-only, runtime and exact-case gates remain closed. Correcting these source findings alone will not establish runtime closure, full result fit, behavior, execution authority or Phase3 acceptance.

R3 management-implementation-20261006-03 remains adopted ACCEPTED_STATIC_SOURCE_ONLY_WITH_BEHAVIOR_NOT_RUN.003/prior9/C01 CLOSED_SOURCE_ONLY history is preserved. No closed-finding/architecture/Hubble oracle semantic re-review. No new support/chat/task/successor; no repeated old notfound lifecycle call.

## Entry, inputs and publication policy

Read live AGENTS, docs/prompts/08_reviewer.md, TEMPLATE and the complete exact wrapper activation:

- .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-20261008-01.md
- SHA256178d58809ca26cef5c7e8247172017428b3f2e4af1ac4ad368cdb4b05585e05a /9637 bytes.

Named shared3/DECISIONS files were read as saved text and relevant common JSON fields extracted. Current stage WRAPPER_INDEPENDENT08_STATIC_REVIEW_IN_PROGRESS_BEHAVIOR_NOT_RUN; implementation CLOSED_BEHAVIOR_NOT_RUN and actual_q0_execution_authorized=false. No global state/dependency validation or shared write is claimed. PM attests direct human daytime resume/deletion policy; historical nighttime cutoff does not govern this new activation. Effective sandbox/model identity is not inferred from user reports.

Fresh personal intake cd910f/exit0 checked every106 unique named saved files (all87 current-known inputs and19 historical-context inputs): expected SHA256/size, strictUTF8, root containment, regular/nonreparse leaves,17 finite nonreparse ancestors and hash/read/hash consistency. Current87=1509394 bytes; history19=424210; union106=1933604. These are saved-input bytes, not execution memory, actual runtime reads, resource closure or a global1MiB input claim.

- Frozen index .orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-inputs-20261008-01.json:2ab504eeafe550ea043de2b1ae8df3c623cbeac7044ba463fbe8d83e22f09edb /21453.
- PM intake receipt matching directory/wrapper-intake-receipt.json:a7f6bd95d9951223d6390cf895b58a39643c459fb9d9685272c11482b590bdc1 /1692.

Only this NEW08 report and matching handoff are authored under CREATE_NEW/no-overwrite policy. Both were absent at intake and immediately before authoring. No owner/source/policy/shared/history/user file changes; no deletion/cleanup. Necessary future exact inside-project deletion must use Recycle Bin; outside needs explicit human approval; unavailable means preserve. No deletion is needed here.

## Required findings

### R08-WRAP-001 — P1 OPEN: retained input contents can be discarded without losing COMPLETE

File C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01/wrapper.ps1, lines131-137; acceptance/publishing consumers333-334,369,403-405. Related authored cases W33/W37.

ValidateResult checks scopedOperationInputs.Count ==2 but never examines either record. For the three retained invocations it checks only one operation's kind and equality between retained.observation and the corresponding caseResults.actual. It does not bind the retained inputEnvelope contents, inputEnvelopeSha256 or the two scoped supplied input/result records to their independent pinned source/fixture and relevant cases.

Concrete static counterexample (NOT_RUN): start with any otherwise valid complete result under a later properly reviewed activation/runtime/exact-case set. Replace only scopedOperationInputs with `[{},{}]`; leave every case, summary, source pin, retained observation, manifest label, exit0 and other field unchanged. Count remains2, and no subsequent validation reads either empty record. The source flow therefore reaches complete=true and COMPLETE_PURE_FAKE_PASS and publishes the lost-input result. This does not require changing a producer's expected/actual comparison or any closed R3 oracle. It demonstrates a NEW consumer's insufficient evidence validation, not a claim that the fixed current producer emitted such bytes.

The same incomplete binding leaves retained input facts/provenance and digest inconsistent with the retained observation without a check, as long as the single operation kind is kept. Losing independently reviewable supplied evidence must not become a complete candidate merely by preserving array length. External independent review being PENDING does not satisfy the wrapper's own advertised full retained-input prerequisite.

Minimum correction: validate exact required row fields/types/unique IDs, both scoped rows' supplied input/result identities and contents against independent sealed fixture/oracle expectations, and all three retained input envelopes/digests against their retained operations/observations. Use independently pinned expected data, not self-consistency between two attacker/producer-controlled copies. Preserve all supplied facts/provenance. Do not change the accepted model or run it to manufacture expected values.

Closure criteria: add independently fixed NOT_RUN mutation oracles for two empty scoped rows, correct-count but missing/replaced fields, duplicate/wrong IDs, changed supplied facts/provenance and retained input/digest mismatch. Each must select incomplete/no raw stdout publication. Intact three positives/two operation inputs and honest complete exit1 remain source-supported. Then finite source re-review; behavioral execution remains separate.

### R08-WRAP-002 — P2 OPEN: JSON escaping bypasses private-path rejection

Same wrapper.ps1, lines96-101 (raw text check),119-124 (self-consistent case check),333-334 and403 (complete/publication). Related authored case W34.

Privacy checks run against JSON wire text before ReadJSON. `$text.Contains($Root)` tests the single-backslash Windows root, while valid JSON encodes each backslash as two characters. The alternative tests only the forward-slash root. The Users/home/traceback regex does not cover the project root or JSON Unicode escapes. Parsed string values/keys are never walked for privacy.

Concrete static counterexample (NOT_RUN): in an otherwise valid payload, make an ordinary nonspecial case's expected and actual both the string C:\Dev\qa-visual-automation\note.txt, retaining PASS and consistent summary/exit0. Its valid JSON fragment is:

```json
"actual":"C:\\Dev\\qa-visual-automation\\note.txt"
```

The wire fragment has doubled backslashes, so it contains neither the single-backslash Root literal nor its forward-slash version, and it has no Users/home/traceback marker. ReadJSON then yields a private path, but EqualValue sees matching expected/actual and does not inspect it for privacy. All other complete-result gates can stay intact. JSON Unicode escaping of path letters/separators similarly evades raw-text-only matching, including personal Users paths. Existing direct `actual.exception` suppression is not a recursive privacy check.

Impact: a payload the wrapper labels complete can disclose a path it expressly promises to withhold in stdout.json. Fixed synthetic C:\q0 identities may legitimately remain allowed; the issue is decoding-aware enforcement, not banning that accepted fixture.

Minimum correction: after strict duplicate-safe JSON decoding, inspect all relevant nested string values and keys with a finite bounded privacy walk and normalized Windows separators/case, while retaining the precise synthetic-identity exception. Keep the raw-byte/depth/UTF8/newline bounds. Reject before complete=true/publication; never print the rejected content in an error or receipt.

Closure criteria: independently fixed NOT_RUN fixtures for normal JSON backslash escaping, equivalent Unicode escapes, separator/case variants, nested fields/keys and a legitimate synthetic C:\q0 positive. Private variants must remain incomplete/raw withheld with fixed safe codes. No reviewed-source parser/serializer/runtime was run to demonstrate this reasoning.

## Source paths reviewed without additional required findings

Read complete final wrapper.ps1/preflight.py/run_fake.py source as numbered text, not just search hits or owner assertions. No target parse/import/AST/compile/eval/serializer execution.

- Default fail-closed: outer200-218 checks explicit activation/digest form, fixed wrapper path/cwd, manifest scope/executionStatus, runtime closure/controller version and exact-case readiness before launch. Current manifest STATIC_PREPARATION_ONLY, runtime UNVERIFIED/false/empty and completeness UNVERIFIED/empty reject. A switch or caller digest alone cannot activate this submitted manifest. Caller seals authenticate byte equality only; future exact PM-reviewed command/approval must supply the trusted seals and authorized revision. No independent approval is inferred merely from caller-provided hashes.
- Outer221-265 binds core60, current authority3, exact20 artifacts,22-leaf inventory, externally sealed integrity and its23 package/pair records; checks package/pair caps.266-275 requires exact project executable/config and authorized runtime files. Fixed argv289-290 selects project .venv interpreter, -I/-S/-B, exact bootstrap and two digest options. No arbitrary command, successor or retry.
- Bootstrap84-179 rechecks exact cwd/interpreter/flags/config/search path/runtime identity, core60/authority3/20artifacts/integrity/ownpair before first reviewed import.180-226 validates startup modules, installs a finite import finder, pins reviewed13 module paths/runtime origins and supplies the binding to run_fake. Returned post-test module checks are supplemental; startup/controller/loader/stdlib closure remains unresolved and is not established by metadata.
- Runner6-7 refuses missing bootstrap marker before sibling imports;48-63 consumes the sealed derivative and all60 mapped inputs;134-142 adds19 supplemental source pins and whole JSON+LF cap196608. These after-test pins never rescue pre-import failures. The marker is an integration precondition, not an unforgeable execution approval token.
- Capture162-178 keeps cap+one sentinels, completed-task-only GetResult, one bounded read buffer per stream. Loop312-338 checks monotonic30000ms target, overflow, direct exit plus bothEOF, stderr/UTF8/newline, coherent result and exit0/1. Complete exit1 remains FAIL; timeout/overflow/output faults remain incomplete. No claim of actual timing or final serialization fit.
- Owned cancellation347-365 has one Kill call on the stored object/ID/handle/starttime guard; no tree kill, PID lookup, second launch/kill or retry. Configured observation5000ms and no pending-reader/Process-disposal wait are explicit. OS calls/start/read/cancel/kill/scheduling can still delay; source target settings are not wall-clock/full-stop proof. Unknown ownership does not authorize termination.
- Writer180-197 uses CreateNew/FileShare.None and configured1000ms asynchronous write/close completion waits; incomplete tasks are left unconfirmed without repeat disposal. Publication403-409 is stdout-if-complete, fixed stderr notice, receipt last; failure preserves partial bytes and emits fixed partial status, not PASS. Directory emptiness/receipt-last/sequential pinning are not atomic ownership, hardlink exclusion or a transaction.
- Receipt reserves ordinary stdout+1024+128 and full terminalR16384, independently caps receipt at32768 and additionally16384, and checks aggregate evidenceB1048576. Prefix hashes remain prefix evidence. Fixed <=128 status and withheld raw stderr are included. Any later reproduced inputs/reports/handoffs/integrity output must consume the same B, never source/authority budgets. These source assurances remain subject to the two output findings and later behavior.

## Independently checked lineage, domains and declarations

96169c/exit0 personally compares all original59 manifest identities, mapping ONLY historical AGENTS to its exact9012-byte snapshot and retaining other58 identity/size/hash values. Current liveAGENTS11071/hash7435c8025eff810c1278d24081cdb87a1d700d2971e16160d9109b7ef2e3ed3a is separate input60. Current authority3 and20 artifact records match the pinned index; integrity23 outputs match actual indexed saved files. Exact package22 leaves verified.

| Domain | Fresh saved-byte total | Limit |
| --- | ---: | ---: |
| Core60 + manifest20254 | 1021613+20254=1041867 | 1048576 |
| Authority3 + same manifest | 19139+20254=39393 | 65536 |
| Package22 + ownerpair | 446397+22245=468642 | 1048576 |
| Ownerpair | 18030+4215=22245 | 32768 |
| Known unique future87 | 1509394 | No global1MiB assertion |
| Historical context19 | 424210 | 1048576, separate context |

Same manifest is charged in each domain and once in the unique union. Unresolved runtime identities are additional required material, not observed zero. Core/authority/package/pair predicates are present in BOTH outer and bootstrap; a one-byte excess cannot launch/import through those predicates. Some equality-only budget examples are conditional predicate declarations, not fully reachable admitted configurations with today's fixed byte sums/gates. Runtime33554432 reader ceiling is a declared future identity-input limit, not actual management64MiB/resource proof or authorization.

Fresh data proof preserves14 byte-equal accepted modules/fixture/interfaces and the comparator/positive and complete cases={}..names= plaintext regions. It is NOT old behavioral PASS. Current46 unique W01..W46 cases and coverage counterparts are actual=null/status=NOT_RUN, behavior0/PASS0/FAIL0. They are independently authored expected declarations, not executable tests or actual coverage. W33/W34 lack sufficient source enforcement for the concrete mutations above; add precise fixed variants during correction, not runtime-derived goldens. Historical330 and9/12 counts stay declarations only.

Key final seals checked from actual files:

- Package prefix .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-01/.
- wrapper.ps1:ff6be0957614b902a05f75d93e83f7ef32b81eeb57178a05581939c72342ca9a /25542.
- preflight.py:58c6f151861efbdd71b54df473974e5b3933448094ca4fa742928fb982510117 /11893.
- run_fake.py:5ad34902cd668c236ef763ae5f691240053038f2d23fa2270ec986703c3667e9 /9923.
- wrapper-inputs.json:b8e7f7c95b64014f725857fb528b5eeb65665f1940b7e499f833d8202ca1cd3d /20254.
- publication-integrity.json:0a94d784c2ade0d1015415facfc744c9ea408e960ec6b2eef59f0162cc7f7c31 /25150.
- Owner report:ffa0e64a844ebb991f11d778b50e39e1287d32d22c30996d01400d0fc592284f /18030; matching handoff9e1709fffe54ea213868c5830cbb75ed355f8e58a86c630b872c0b7a4f8d5fe1 /4215.

## Actual checks, limitations and next owner

Actual normal exec_command receipts, all exit0:5e7742 full live rules/TEMPLATE/activation/cwd;ed073a saved index/receipt/ownerpair/shared reads;cd910f all106 named pins+activation/receipt/absence; e5743e entire numbered wrapper;6a453d entire numbered bootstrap;6cf678 runner and manifest controls;d46752 full cancellation/arrangement/README/46case declarations;3b06e7 recovered full owner report/history index/receipt;96169c lineage/index/integrity/package/domains/plaintext preservation/current shared fields;71d586 coverage/current finding anchors/immediate output absence. ed073a output was truncated; recovered necessary owner/index fields in subsequent named reads. No conclusions rely on truncated display. No current command denial or runtime failure occurred.

Commands used named Get-Content/Get-Item/Get-FileHash, native saved bytes/strictUTF8/SHA256, ConvertFrom-Json of saved data, finite Get-ChildItem of the one authorized22-leaf package, and plain string region equality. No reviewed source was interpreted. Counterexamples above are static reasoning and were NOT_RUN. Own finalpair postwrite full readback/UTF8/nonreparse/hash stability/format/cap and all106 pin recheck receipts accompany external delivery, avoiding self-hash cycles.

Owner provisional authoring errors were corrected before the pinned submission and are not model-capability/permission/behavior failures. No provisional seal is substituted. Old Python395970 launch1/exit1/startupunobserved/causeUNKNOWN/no observedAuto-review is preserved, never retried. Seven unrelated denied legacy directories were not queried or bypassed. No source import/AST/parse/compile/eval/pytest/harness/serializer/estimator/runtime/fake/Q0/native/VM/hostquery/probe/repair/alternate-runtime/security/install/operationalcopy/build/export/Git/push/deploy/DBreset/user-data deletion. No approval/config change.

Readiness remains NO_GO until finite source corrections and independent re-review/PM exact intake; a separately authorized trusted source/runtime/controller/loader/config/stdlib/DLL/searchpath closure; independently fixed complete case set and approved seals; a new reviewed execution-enabled revision and separate exact human choice. Full output JSON+LF196608 fit/completeness, bounded IO/cancel behavior and independent behavior review are unverified. These are later gated conditions, not activated work or a demand to repeat real N2/N3/waived management hardresource specification.

Phase1/2 ACCEPTED,Phase3 IN_PROGRESS; AC-P3-01..04 and AC-DESKTOP-01..08 NOT_RUN;PROOF BLOCKED;fullQ0 NO_GO;executionGo=false;grantsCONSUMED_NO_RESET_NO_RETRY;full behavior CLOSED_BEHAVIOR_NOT_RUN. No shared promotion by08.

Next owner PM01: independently intake this exact NEW08 finalpair, then route only R08-WRAP-001/002 to03 within existing ownership for finite correction/resubmission. Sent/submitted/reviewed/adopted/actual started are distinct. No direct owner allocation, user command or later execution is activated by this report.
