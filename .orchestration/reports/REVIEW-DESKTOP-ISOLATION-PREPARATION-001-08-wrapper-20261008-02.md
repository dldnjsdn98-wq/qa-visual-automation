# Reviewer08 — finite R2 static correction review

Task REVIEW-DESKTOP-ISOLATION-PREPARATION-001; revision management-wrapper-preparation-20261008-02. Root C:/Dev/qa-visual-automation. Existing Reviewer08 chat 01a06d9e-1f60-74e0-b8f2-c5af626c0f32; PM01 remains sole shared-state writer. Completed remaining source review on 2026-10-09 Asia/Seoul. Difficulty high (retained-data integrity and privacy false acceptance); requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null; no Git operation.

## Disposition

**CHANGES_REQUESTED / STATIC_SOURCE_ONLY / BEHAVIOR_NOT_RUN.**

| Finding | Independent disposition | Reason |
| --- | --- | --- |
| R08-WRAP-001, prior P1 | CLOSED_SOURCE_ONLY | Complete typed retained inputs, fixed digests and independent observation/scoped expectations are now bound before result completion/publication. |
| R08-WRAP-002, P2 | OPEN, residual correction required | Secondary literal Unicode escaping loses its detection marker before inspection; an alphanumeric prefix suppresses nonwhitelisted absolute-drive detection. |

This is a finite reviewer source verdict, not PM adoption, runtime acceptance, a new execution grant, or a Phase3 approval. Findings are independent of the historical transmission audit. No historical call was retried/re-audited; no messages were sent, settings changed or permissions expanded. Only this assigned NEW08 report and its matching handoff are authored. Owner source, live policy, shared state and history remain read-only.

## Authority, intake and preservation

Read live AGENTS.md, docs/prompts/08_reviewer.md, the handoff template, full original activation and full resume addendum. Reused the earlier personal shared3/DECISIONS reading, 136-pin intake and complete wrapper reading; independently finished the affected consumers and source-DATA comparison. No broad architecture, accepted R3, closed findings, Hubble support or old-model re-audit.

Original activation C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-20261008-02.md: 10225 bytes, SHA256 914fa3f1e061f4c5c1bda72cc1453f9f16d46658df74ca3c29dc606c409b922a.

Resume addendum C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-wrapper-r2-resume-20261009-01.md: 4378 bytes, SHA256 c2d36e445c2b161a48e4815d25927f8abca05022064237d2a4411b245bcc5353. It limits this continuation to local publication; it is not a runtime manifest or a replacement for the frozen source packet.

Frozen index C:/Dev/qa-visual-automation/.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-review-inputs-20261008-02.json: 27275 bytes, SHA256 5ce9b816cf6c5af3ba2e6c659f640a6a75fa4bac96e3e9d393f9a25d20363ce6. Earlier personally checked intake receipt wrapper-r2-intake-receipt.json in that directory: 2146 bytes, SHA256 2d13b175504ee9df7767a2787d968f8de5a12e271bfd6e63333066c96f4f6f9f.

Fresh personal prepublication check 782a0b/exit0 rechecked all 136 unique frozen files: inputs89/1656188 bytes and history_context47/940046 bytes, total2596234. All expected SHA256/byte sizes, strict UTF8, root containment, regular nonreparse leaves and finite ancestors, hash/read/hash consistency matched. Fresh walk recorded20 unique ancestor paths. These are sequential checks, not atomicity, hardlink exclusion, exclusive ownership or continuous containment proof. Index and original activation remained exact.

The old60 core identities and prior3 authority identities remain exact, with only the authorized fourth authority input added. Fourteen unchanged accepted modules/fixture/interfaces hashes match R1 byte identities. The runner comparator, positive-observation checker and entire case-construction region from def comparable up to the names metadata block are exact text matches. All frozen R1 publications/reviewer pair and adopted R3/003/prior9/C01 history remain immutable; these preservation checks do not reopen their semantics. Hubble history is reused with no new support/lifecycle call.

Primary source package: C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02/.

| Leaf | Bytes | SHA256 |
| --- | ---: | --- |
| wrapper.ps1 | 35127 | 4131b7b6d55c51b99f052f8f071600fb7e04deaa8a7df1fd838ee8c544a03e9c |
| preflight.py | 12413 | 126f3ac2dd3f275da61fb106e857d2ccff9705e31c90618ff3f50407709fd721 |
| run_fake.py | 9953 | 09d3464b6cdd94eded6208ddc011e41d2ba89515c74aed41495b115c15ba95bc |
| retained-input-goldens.json | 110209 | e8aa326ec8c183a94758b83872432aab2b1bd4354a05ccfc198514f37d99a6fd |
| wrapper-inputs.json | 21649 | 62030023601e33c534471faecff9519069b1ec0544e10c12b7094c2bd7c1eaaa |
| publication-integrity.json | 26857 | 3d8923ded78a6636e35fd065b58017d4c3741c21dfcd1454a6cfc10754d9ce50 |

Owner report17120/48c83489335ea95354323f6c077071d653eb1a1b6fafb759c02b9cae8ecfde34 and handoff5060/fe06fd6f40682cea6b1279176afe70801fad5cf069bd799c533e5157dbb2c28e were read in full. Their claims are not substituted for this independent judgment.

## R08-WRAP-001 — CLOSED_SOURCE_ONLY

Wrapper source anchors: ExactKeys92–95; ExactJSON96–117; ReadBoundGoldens155–184; BoundObservation185–202; BoundRetained203–253; ValidateResult254–314. The golden is manifest-pinned and read before launch at422. ValidateResult488 must return before complete=true489; outcome527 and stdout publication561 depend on that completion.

ExactKeys demands a dictionary with exactly the named ordinal keys. ExactJSON checks full dictionary membership, array shape/order, scalar reader types, nulls and case-sensitive strings. These checks are not producer-copy equality alone.

Three retained rows are required with exact inputEnvelope/inputEnvelopeSha256/observation fields. Their entire envelope data and string digests are compared to fixed independent goldens at213–215. BoundObservation ties every field to the sealed observation template, authority/input digest/implementation-null pins and complete expected operation; corresponding case.expected is independently verified and case.actual must equal the bound observation at220–221. Altering both producer copies cannot change the independent expected fact/provenance/digest.

The two scoped rows require exact caseId/retainedInput/suppliedOperationResult fields, unique fixed IDs, complete independently sealed input/stimulus data and corresponding case.expected at225–234. Thus [{},{}], partial rows, duplicates, wrong IDs, extra keys, type changes, digest changes and jointly forged retained/case copies do not satisfy the source checks. Actual scoped case output retains every non-comparison field, including facts, provenance, expected cells, IDs and errors, at237–240. Only full typed comparison cells with fixed keys and MATCH/MISMATCH/UNESTABLISHED outcomes may differ at243–250.

The existing exact case-status/summary/failedIds/exit relationship at275–290 remains before completion. An intact ordinary case FAIL/exit1 remains meaningful complete FAIL. A scoped comparison regression with all supplied facts retained also remains complete FAIL, not complete PASS. Loss of required retained positive data is incomplete evidence and cannot masquerade as a complete positive. This is source reasoning, not executed mutation coverage.

### Independent golden transcription

Personally read the named fixtures.py/shared.py source declarations as text and the saved contract-fixtures.json data. No source helper, builder, model or target encoder was invoked. The golden provenance pins accepted fixtures/shared/contract-fixtures and the immutable R1 runner; the current byte-identical fixture/shared copies and preserved runner construction supply the same statements.

Manual source-to-data inspection confirms empty-envelope field/insertion order, schema/task/revision/mode, authority a/b/c plus null review/grant, null host/environment/image/roots/binding, source catalogue order, target/operation IDs, expected requirements, observations, events0–3 and complete scenario results. All three envelope fixtureIds are O01, as the declared default requires.

Observer values are processMachine0/nativeMachine34404/NOT_WOW64, with one nativeMachine expectation. Guest has the five U64 values1/2/4294967296/34359738368/4294967296, nine prohibited-channel booleans false and preservation booleans true, all16 ordered expectations. Its third qualified configuration source and stopped-guest binding retain all three coverage keys. The original input scenario result has only its two original provenance entries, whereas expectedOperation has all three retained envelope sources, as positive_observation_expected specifies. Management retains PROVIDER/HANDLE_COUNT/value47/SHARED_UNATTRIBUTABLE/SAMPLED_ONLY/time01Z and peak=null/status UNKNOWN; only domain/metric are expected. No resource/runtime observation is invented.

Full saved-data comparison independently confirms observationTemplate equals saved retainedPositiveExpected; both scoped expectedCaseResult objects equal saved O01O05 expectedOutputs; supplied operation stimuli equal those outputs except the explicitly empty comparison array; scoped sources/target/operation match their saved fixture declarations. Retained expectedOperation non-comparison fields match the declared input result, comparisons are fixed ordered MATCH cells1/16/2, and complete expected-operation provenance equals all envelope sources. The template's informational result, unknown metrics/clock gap and real NOT_RUN state are retained.

| Kind | Literal UTF8 bytes | SHA256 |
| --- | ---: | --- |
| OBSERVER_ARCH_RESULT | 4082 | b65ebaf4c86dd315e2529ac5a65460147b3d87a8bebe88f7f515c7a463cbc43b |
| GUEST_EFFECTIVE_RESULT | 10942 | dcec2d91e3c6496c459a90b1c2b03d771f0b16dd691d6948926ef468ee71cb4e |
| MANAGEMENT_DOMAIN_RESULT | 4849 | 6c7e4b4ade05ff48f78ec14d34e7420cce533b0e1fbfbc78fd0c3e3f717507d3 |

Personal check9dd4c3/exit0 hashed only the saved literal text bytes, checked printable ASCII/no BOM or LF and decoded complete equality to expectedEnvelope. Manual transcription follows the declared insertion-order compact comma/colon, ensure_ascii=True, allow_nan=False rule. This establishes fixed source-DATA identity, not that the target canonical encoder produced those bytes or that a complete result fits196608. Actual target encoder equality, syntax/runtime compatibility and result fit remain NOT_RUN.

## R08-WRAP-002 — P2 OPEN

The original wire-text-only project-path hole is corrected in source: strict decoded JSON at260 precedes recursive key/value privacy at261; WalkPrivacy140–154 covers dictionary keys and nested values. Normally JSON-escaped or JSON-Unicode-spelled actual private paths now reach normalized private-root/home/drive checks. Do not reuse the old direct-path counterexample as though unchanged.

The whitelist is appropriately restricted to four whole independently sealed P01 identities: C:\, C:\q0, C:\other, C:\q0\out.json. Both raw separator/case normalization and NFKC form must equal the entire identity at132–133. The opaque fixture-writer label is not a fifth path. However, failure to match that whitelist does not guarantee the subsequent detector rejects every required negative case.

### Residual A — secondary literal Unicode escapes lose their marker

[wrapper.ps1:122](C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02/wrapper.ps1:122) replaces every backslash with a slash before line123 searches for a literal backslash-u escape. Therefore the literal Unicode-escape arm cannot see its original marker.

Static counterexample decoded string (literal characters, NOT an already decoded drive path): `\u0043:\u005cUsers\u005cplaceholder\u005citem`. Its JSON wire spelling doubles those backslashes. Line122 yields `/u0043:/u005cusers/u005cplaceholder/u005citem`. This has no remaining backslash-u, percent or HTML encoding marker; no control/bidi code point; no whole synthetic match; no actual project-root substring, drive-letter-colon-slash token, UNC token or /users/ segment. Thus the depicted StringPrivacy source path does not raise the required DECODED_PRIVACY_ENCODING. This directly contradicts R2-P08's secondaryliteralUnicode declaration. No decoder, regex helper, consumer or mutation was executed to demonstrate it: counterexample behavior NOT_RUN.

### Residual B — embedded prefix suppresses drive detection

[wrapper.ps1:138](C:/Dev/qa-visual-automation/.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-wrapper-20261008-02/wrapper.ps1:138) uses `(?<![a-z0-9])[a-z]:/` after a failed whole-identity whitelist lookup. The negative lookbehind prevents matching a drive token preceded by an alphanumeric character.

Static counterexample decoded string: `prefixC:\q0\out.jsonsuffix`, normalized to `prefixc:/q0/out.jsonsuffix`. It is not one of the four whole synthetic identities. Nevertheless c:/ is preceded by x, so this detector excludes it; the other private-root/home/UNC/control/encoding arms also do not match. A nonwhitelisted string such as `prefixC:\sensitive\note.txt` has the same gap. R2-P07 expressly requires embedded text prefixes and unknown absolute drive strings to reject. Counterexample behavior NOT_RUN.

### Reachability, consequence and minimal correction

Both are ordinary decoded strings reachable through WalkPrivacy from nested values or keys, not malformed JSON. An otherwise valid within-cap future result can put the string in matching expected/actual of a non-retained/non-scoped ordinary case (for example the declared fix010-OBSERVER_ARCH_RESULT-rejection-substitution case). BoundRetained independently secures only its fixed retained/scoped groups and does not inspect that ordinary expected string against a sealed oracle. The unchanged equality/status/summary logic does not compensate for privacy's missing rejection. Consequently the future conditional result-acceptance path can reach complete/publication without the intended rejection. This is a source-path counterexample, not a generated complete result, current manifest exploit, observed leak or target serialization-fit proof.

The fixed safe-code catch at494–503 correctly withholds rejected content, and publication requires complete at561. Those safeguards are reached only when a detector actually throws; neither residual supplies that missing throw. The current closed execution manifest still prevents running this path now.

Minimal owner correction, not implemented by08:

- Detect secondary literal Unicode escape syntax on the bounded NFKC string BEFORE replacing backslashes for path matching. Keep percent/HTML/control checks bounded; do not add iterative decoding, file access or URI resolution.
- After the exact whole synthetic exception, recognize absolute drive tokens even with an alphanumeric textual prefix; removing this negative lookbehind is the localized option. Keep exact whole raw/NFKC identity membership, so descendants, embedded strings, traversal and confusable/encoded variants do not inherit a synthetic exception.
- Preserve the repaired independent retained/scoped binding, default-closed gates, fixed rejection messages, caps and all legitimate source fixtures. Update affected NOT_RUN declaration/wire coverage in a new owner packet; do not overwrite the frozen R2 source/history.

Source closure criteria: independently review the changed normalizer/detector and reachable key/value consumers so both counterexamples take their intended fixed rejection branch before completion/publication. Recheck original ordinary/Unicode-spelled private-root negatives, nested keys/values, embedded-prefix/traversal/secondary-encoding negatives and the four exact legitimate whole synthetic identities (including legal JSON Unicode spellings). Require bounded processing and no rejected-content publication; preserve honest complete FAIL and independent001 bindings. Source-only closure must not claim executed cases; behavior remains separately gated.

## Affected wiring, bounds and declarations

Outer source380–419 and bootstrap129–185 agree with the sealed inventories: core60/1021613; authority4/29579; artifacts21; package23; integrity22 nonself package leaves+ownerpair=24 records. Golden cap131072 is checked before outer consumption and bootstrap reviewed imports. Runner sourcePins134–138 and wrapper292–305 agree on20 supplemental result identities, including the golden. Integrity domain membership matches the frozen source index. The externally sealed integrity file avoids a self-hash cycle.

| Separate input domain | Actual static bytes | Cap |
| --- | ---: | ---: |
| Core60 + manifest21649 | 1043262 | 1048576 |
| Authority4 + same manifest21649 | 51228 | 65536 |
| Package23/582816 + ownerpair22180 | 604996 | 1048576 |
| Ownerpair alone | 22180 | 32768 |
| Finite history47 | 940046 | 1048576 |

Known future source union is89 paths/1656188 bytes; additional required runtime identities remain UNKNOWN, not observed0. The same manifest is charged in each input domain and once in the unique union. No global1MiB input or memory-use proof follows from these caps. All produced/reproduced future evidence still uses ONE aggregate B1048576/N1032192/R16384; source-input/golden/history allowances add no output budget.

WalkPrivacy enforces depth100, value nodes65536, each decoded string196608chars and aggregate key/value262144chars; wire remains196608bytes. The source uses inclusive <= checks, so one above each corresponding bound takes rejection. This is static boundary reasoning, not measured boundary/runtime tests or peak-memory proof. Fixed privacy failures are selected without raw content; changed wiring does not open a new publication path.

Saved old46 records are data-exact against R1. New29 consist of R2-I01..17 and R2-P01..12, all actual=null/status NOT_RUN; six wire declarations are separate metadata, not extra executed cases. Saved coverage behavior attempts/tests/passed/failed are all0. The declarations cover the approved integrity/privacy positive/negative categories, but P07/P08 are not completely enforced for the residuals above. Neither75 nor historical330/9/12 is executed coverage. No claim that a declaration passed or failed behaviorally.

## Actual checks, NOT_RUN and handoff

Resumed static commands used only exact named Get-Content text reads, saved JSON ConvertFrom-Json -AsHashtable, Get-Item/Test-Path finite leaf/ancestor checks, Get-FileHash, strict UTF8 byte reads/literal SHA256 and plain-text/saved-data comparisons. No reviewed source was imported, parsed as source/AST, compiled, evaluated or run.

- c1345f/exit0: full live policy/reviewer/template/original activation/addendum reads.
- 9e6992/exit0: full owner report and source text reads; combined display truncated later. b99a40/exit0 recovered full owner handoff and bootstrap1–186; remaining bootstrap/runner text had already been displayed. No conclusion relies solely on a truncated section.
- fd7ccc/exit0: all three retained envelope/expected-operation saved data displayed; cc1278/exit0 and cb7797/exit0: affected full typed/privacy/binding consumers, bootstrap/outer/default-closed and completion/publication anchors read as text. Earlier source reading and fixtures/shared reading reused; truncated template/scoped sample was superseded by full saved-data equality.
- 02aa00/exit0: exact saved case/coverage declarations, including P07/P08, and named history paths.
- 9dd4c3/exit0: saved template/scoped/literal equality, literal hashes/bytes, four independently sourced synthetic identities, old46/new29/wire6, stable14 and exact runner comparator/positive/case-construction region.
- 782a0b/exit0: fresh136 unchanged pins and domain/count/cap/integrity/historical-input/default-closed checks described above; NEW08 pair absent.
- 57cfb5/exit1: own publication-precheck command used an incompatible Split-Path parameter combination; no write occurred. Corrected same-shell read-only directory-name check4deabb/exit0 immediately reconfirmed absent assigned pair and finite nonreparse parents. This is a bookkeeping command error, not product behavior failure, permission denial or model-quality evidence.

Final NEW08 pair readback/strictUTF8/hash/bytes/format/pair-cap and frozen-input unchanged checks are reported externally in this chat after publication, avoiding report/handoff self-hash cycles. Publication does not itself establish PM intake/adoption. No outgoing send_message_to_thread will be called; PM must intake the local pair independently.

Target source syntax/parser/AST/import/compile/eval/pytest, fixture builder/model/harness/target serializer/estimator/fake, privacy helper/mutation/runtime/Q0/native/VM/query/probe, timing/cancellation/stop/publication behavior and full outputfit: **NOT_RUN**, prohibited by this finite static activation. No repair/alternate runtime/install/security/config/operational copy/build/export/Git/delete was performed. No new support/chat/task/automation/evidence directory was created.

Separate future exact-user-command readiness: **NO_GO**. Published manifest remains STATIC_PREPARATION_ONLY, runtime UNVERIFIED/transitiveClosureComplete=false with no pinned runtime files/modules, controller/config/searchpath closure unresolved, completeness UNVERIFIED/caseIds empty. Source acceptance alone cannot supply any of these or enable a user command. No executable command is provided.

Retain full behavior CLOSED, Q0 NO_GO,12AC NOT_RUN, PROOF BLOCKED, Phase1/2 ACCEPTED and Phase3 IN_PROGRESS, grants CONSUMED/noRetry, historical failedPython395970 cause UNKNOWN/startup unobserved/noObservedAutoReview. No old failure/call was retried; no cleanup or deletion was needed.

Next owner PM01: independently intake this exact NEW08 pair and final external pins; adopt the finite disposition if warranted and route only the residual002 normalization/boundary correction to existing owner03. Do not reopen001 or adopted R3/003/prior9/C01 absent a new actually affected defect. Any later runtime/user command/Phase3 decision remains separately gated. This review does not grant new execution, activate waiting work or authorize transmission.
