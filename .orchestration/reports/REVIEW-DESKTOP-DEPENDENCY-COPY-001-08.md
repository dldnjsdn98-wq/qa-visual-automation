# REVIEW-DESKTOP-DEPENDENCY-COPY-001 / Reviewer08

Date: 2026-10-01 KST. Root: `C:/Dev/qa-visual-automation`.

## Disposition and boundary

**CHANGES_REQUESTED** for the exact saved blocked-plan deliverable. Two bounded P2 evidence/contract corrections are required below. The evaluated nested candidate remains **NO-GO**: the saved graph and projection substantiate 21 shared-instance splits and four optimistic path-cap violations. These findings do not invalidate that rejection, establish a successful copy, or demonstrate universal link-free impossibility.

General alternative placement feasibility remains **UNKNOWN**. `PROOF-DESKTOP-EXPORT-001` remains **BLOCKED**. Materialization, full resolver verification, typecheck, build, export and installed-app qualification remain **NOT_RUN**. All `AC-DESKTOP-01..08` and `AC-P3-01..04` remain **NOT_RUN**; Phase3 remains IN_PROGRESS. Prior accepted r3 design and findings001/002 are not reopened. The separate Architect02 alternative is outside this review.

Authority: [PM activation](C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-01.md), [proof-only pin disposition10](C:/Dev/qa-visual-automation/.orchestration/handoffs/CR-DESKTOP-001-export-pin-copy-disposition-10.md), AGENTS and role08 prompt. The 2026-10-01 continuation resumes this already activated review; it does not authorize execution of the rejected candidate or retry any historical denial.

Difficulty: high. Requested model/reasoning: `gpt-6.1-sol/high`. Actual model/reasoning and resumed-agent routing application: **unverified**. Branch/commit: null/null; no Git operations performed.

## Exact inputs and integrity

All three primary SHA256 values independently matched:

| Input | SHA256 |
| --- | --- |
| [Owner04 plan](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md) | `17107a2cf82402cc1bb662aa9482cf2281dd3b084f8893432e8266db1f4505af` |
| [Owner04 handoff](C:/Dev/qa-visual-automation/.orchestration/handoffs/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md) | `c084f0abe08a5c4973f9f252080f9ad739c37e4a15b97b6db0d4474bdf6160b1` |
| [Evidence manifest](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/evidence-manifest.json) | `62af2ef98e8dc800250891fdd1662e30f5aca994a4c51bcc88c1b953c1dca976` |

Evidence root: `C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/`. All 16 manifest entries independently matched byte size and SHA256. Entry names are unique leaf names; resolved paths stayed in this directory. Each file and the evidence ancestors through `C:/Dev` were checked for reparse attributes, with none observed. This verifies saved-artifact confinement, not race-proof future copy isolation.

| Evidence entry | Bytes | Matched SHA256 |
| --- | ---: | --- |
| bind-lock.mjs | 4114 | `f7904bdc7ef89389270f296835c6e9180a1560ac088c79b0bb960a25a58855f5` |
| collect.mjs | 10315 | `7ea8ed0d73087b1d296123f03c9f0206a0448513fccdb30395dc49e7a71bfad7` |
| commands.md | 4703 | `f4127b1d88714ea98bb07c148b0f4dcc13c8099cda4702c0b5192de7bceadea5` |
| empty.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| files.json | 6935572 | `03bccebc8bba5a9ea6742190bb99cf514701a8c65d720fc795802af2b5c80473` |
| git-check.txt | 251 | `029a51880b19c6993de3ca50876da41743bd12d0ba97914f10a341d631f7c229` |
| graph.json | 447944 | `12f2941ced2d561c57bf8c8c2c770a71d76c4345b54d3b72268128ea1361d543` |
| lock-binding-initial.json | 23162 | `2d32a379e44e3a2be5cd5a4985b86d18442b6d9c6d80fcac4b7ab455a5b74545` |
| lock-binding.json | 62020 | `040205835b919da693858ca758e087bcf34bace47c45ba3de9bf8f099f82a8f4` |
| project.mjs | 5539 | `f146f36364faa4b7f0ad504602cc1f1062fc52f86018086ba9641bedb09c3ad6` |
| projection.json | 215510 | `f6431c06efdd77dee9711ba5bd25ff3146917f55bfd2b9eb0aef0d55bf4163a0` |
| proposed-files.json | 5910003 | `01036801beafb55cf42ff3b65b4cc9efeb445748e799a41801d116bb5e1f5646` |
| sidecar-inputs.md | 3370 | `7cb80097525721b62d9bffa14610baff0363f93159d658d482065033730fde7d` |
| summary.json | 4097 | `7cad7ded997df6d30a464b1393c5431b53f5bbc991078ef6601d6f04fb228be5` |
| validation.json | 487 | `42bc4eaca1bb81d0a616779be41e9608fe71cb845a3acc7e81276b0923b8568d` |
| verify.mjs | 4972 | `f487aba20994ce7a78f0dc8b6e7a89043510e7349a2d169dc933a9e9bb164039` |

The saved graph controls match disposition10's proof-only lock `3ead58a377d1728351dc23bde6bcc6c64c666de020cf213c69c2ec08b2701d18` and module metadata `41f81f64cf5dc35d28f28f9f126a0afce116bb357e4a5756192107c3f3ee6653`. No new scan/hash of the original dependency tree was performed. The npm-lock mismatch remains unresolved for product/release reproducibility; this review does not adopt the exploratory pin as release policy. Earlier blocked-proof preservation checks in validation.json remain owner-attributed, not a new Reviewer08 preservation audit.

## Findings requiring correction

### R08-DESKTOP-DEPENDENCY-COPY-001 — P2 — False source hardlink baseline

Status: OPEN. Sources: [plan line39](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md:39), [transaction step2 line101](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md:101), [first saved file record](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/files.json:3), [nlink62 record](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/files.json:15837).

The plan says all 14,099 source files have `nlink=2` and describes source `nlink2` as the permitted copy case. Saved files.json contradicts the first claim and leaves the second insufficiently explicit for the actual inventory. Exactly **12,670** records have nlink2; **1,429** have nlink3..62. All 14,099 are hardlinked (`nlink>1`), which is what summary.json's `hardlinked:14099` actually establishes; it does not establish equality to2.

Failure trace from saved evidence only:

```text
files.Count = 14099
Count(nlink == 2) = 12670
Count(nlink != 2) = 1429
All(nlink == 2) = false
first record: n000, @testing-library/jest-dom/LICENSE, nlink="3"
n007, next/dist/build/adapter/setup-node-env.external.d.ts, nlink="62"
```

Complete saved distribution, `nlink:record-count`:

```text
2:12670, 3:1038, 4:132, 5:32, 6:5, 7:12, 8:14,
9:32, 10:9, 12:22, 15:14, 20:19, 40:39, 62:61
```

Impact: a uniform two-link prerequisite/baseline is not supported by the source inventory. Hardlink counts must be preserved **per file**; a later verifier must not replace recorded counts with2, treat higher counts as inherently uncopiable, or infer alternate hardlink names were inspected. The existing text's exact-manifest and source-preservation requirements are appropriate, but cannot make the false inventory statement true. This is a planning/evidence correctness failure, not an observed unsafe copy.

Required correction: submit a versioned plan/handoff or explicitly pinned correction changing the inventory claim to all records having nlink>1 with the actual distribution, and state that inventoried regular source files with higher link counts may be read while their individual link-count/identity/ACL baseline remains unchanged. Destination files must still have nlink1 and distinct volume/file identities. Preserve raw evidence and prior hashes; no collector/source rescan, link manipulation or permission change is required to close this finding.

### R08-DESKTOP-DEPENDENCY-COPY-002 — P2 — Unobserved optional binding labelled as observed absence

Status: OPEN. Sources: [plan line41](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04.md:41), [command ledger line12](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/commands.md:12), [binding record line2113](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/lock-binding.json:2113), [Sharp declaration line3684](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/graph.json:3684), [binder line40](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/bind-lock.mjs:40).

The report and ledger classify all57 skipped optional snapshot entries as observed absences. Saved binding records contain **56 `observedAbsent:true` and one `observedAbsent:false`**. The latter is `from=n048` (`sharp@0.35.4`), `name=@types/node`, `value=24.13.6`, `optional=true`. No corresponding declared graph edge exists: the saved Sharp node has empty `peers`, optional peerMeta for `@types/node`, and no dependency/optionalDependency slot for that name. The binder distinguishes missing observation from an observed negative edge, but the prose erases that distinction.

Failure trace from saved evidence only:

```text
binding.skipped.Count = 57
Count(optional == true) = 57
Count(observedAbsent == true) = 56
Count(observedAbsent == false) = 1
n048 -> @types/node: observedAbsent=false
graph.edges matching from=n048,name=@types/node: 0
```

Impact: the positive 121 context assignments/160 bindings do not prove this extra snapshot slot is absent. Neither its presence nor absence is established by this saved declared-graph observation. Treating it as a negative lookup would incorrectly narrow the future closure/verifier requirement. The separate83 observed graph optional absences remain supported; 57 snapshot skips and58 metadata-skipped packages are different populations.

Required correction: describe57 optional snapshot skips as56 observed absences plus one **UNOBSERVED / UNKNOWN** optional binding, explicitly retain `n048 -> @types/node` as an unresolved closure/negative-resolution disposition before materialization, and align the plan/ledger/handoff claims. Do not invent a provider, infer absence from a missing graph edge, or rerun the original collector to close this document correction. Preserve the raw `observedAbsent:false` record and initial parser-defect evidence.

## Supported rejection and reviewed limits

Saved-JSON arithmetic and disjoint support checks establish:

| Check | Result / limit |
| --- | --- |
| Declared graph | 121 reachable source nodes;243 edges=160 present+83 observed optional absences;172 unique link entries;0 required absences;0 cycles |
| Corrected binding | 121 unique full-context assignments;160 matched positive snapshot/version/instance bindings;0 conflicts/unbound;57 skips classified as in finding002 |
| Initial binding | 12 assigned,109 unbound,0 checks;INCOMPLETE, preserved |
| Saved source contents | 14,099 file records;417,985,270 bytes;largest106,190,336 bytes;hardlinks as in finding001 |
| Assessed destination | 160 occurrences;15,468 proposed files;425,858,880 proposed bytes;21 split source instances;4 payload path conflicts |
| Execution result | NO_GO_FOR_THIS_PROJECTION;materialization NOT_RUN |

The actual shared-instance counterexample is [n013](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/projection.json:4761), `@testing-library/dom@10.4.2`: one source instance becomes separate `node_modules/@testing-library/{jest-dom,react,user-event}/node_modules/@testing-library/dom` destinations. Equal bytes do not preserve the required shared resolved module path. Twenty other source instances also split. [n008](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/projection.json:54) is the single reused root React placement; this is not a React-root split finding.

The four [payload path conflicts](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/projection.json:5198) have symbolic absolute lengths243,241,245,242 versus the selected240-character cap. `project.mjs` uses a70-character prefix including six-character `<uuid>`; replacing it with a36-character UUID adds30 characters, so these are optimistic lower-bound conflicts only. No exact real root was materialized, no real-root success was demonstrated, and no measured Windows error is claimed. Shared-instance rejection independently prevents execution.

[Final-edge rechecking](C:/Dev/qa-visual-automation/.orchestration/reports/PLAN-DESKTOP-DEPENDENCY-COPY-001-04/project.mjs:52) evaluates all saved present/absent graph edges against the final planned tree: nearer wrong providers cause FINAL_EDGE_MISMATCH and changed negatives cause OPTIONAL_ABSENCE_CHANGED. This is package-directory simulation, not exhaustive Node CJS/ESM, exports/imports/subpath/self-reference, TypeScript/typesVersions, Webpack/browser or relative-asset verification. Computed/undeclared lookups remain UNKNOWN. Finding002 retains one concrete additional unknown slot.

Nine saved source shims contain absolute source NODE_PATH references and are excluded from copied execution. Six saved native payloads are inventory evidence only, not ABI/DLL/load acceptance. Direct copied tsc/Next CLI paths and pinned host Node are proposed entrypoints; sanitized task-child environments, destination-only dependency/child scripts, no-egress/no-download enforcement and writable cache/temp/output confinement remain prerequisites. Telemetry disable alone is not isolation proof.

The specified future byte-copy design requires regular CREATE_NEW destination files, nlink1, source/destination and pairwise destination file-ID separation, exact bytes/layout, stable ancestor/file handles, no unsupported reparse/race/escape, unchanged per-file source metadata/ACLs, atomic COPY_VERIFIED only after independent verification, and retained INCOMPLETE journal on failure without cleanup/retry. The actual collector uses pathname/lstat/realpath and metadata comparisons; it does not implement these Windows handle/ACL/race guarantees. `verify.mjs` was read as text, not rerun; its saved14114 original metadata checks are not a second content hash or ACL proof.

Finite proposed limits include256 source nodes/4096 edges,512 destination occurrences/80000 files/4GiB,128MiB per file,depth24,240 path characters,32 live handles and600s end-to-end; projected bytes+8GiB free-space reserve with128MiB checkpoints. The largest saved payload fits128MiB. Unsupported handle semantics, budget breaches or unknown resolver/isolation behavior must stop execution. These are proof-process proposals, not qualified product/OS budgets. No valid revised placement, materializer or executable verifier exists in the reviewed package.

The initial scalar indentation bug and corrected binder are retained separately. This is an owner parser repair over static inputs, not a repeated denied collector/copy/build or compiler retry.

## Actual operations, results and attribution

All review shell operations were PowerShell text reads, metadata/hash reads or arithmetic over **saved** JSON. No stored script was executed. Actual command families and invoked fragments:

1. `Get-Content -LiteralPath 'AGENTS.md','docs/prompts/08_reviewer.md','.orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-01.md'`; bounded plan/handoff/manifest/disposition10 reads; `rg -n -C 3` for the three scoped task IDs in PROJECT_STATE/TASKS and desktop/P3 AC/decisions. PASS: authority and activation confirmed; no registry mutation.
2. `Get-FileHash -LiteralPath $reviewPin.path -Algorithm SHA256` for the exact three pinned inputs; `Resolve-Path`, `Get-Item`, `Get-FileHash -LiteralPath $reviewPath -Algorithm SHA256` for each of16 manifest entries, asserting in-directory paths/reparse status/size/hash. PASS:3+16 matches. Ancestor metadata and unique leaf-name checks PASS.
3. `Get-Content -LiteralPath ... -Raw | ConvertFrom-Json` for saved graph/files/binding/initial-binding/projection/proposed-files/summary/validation; numbered text reads of saved scripts and command ledger. PASS for the bounded counts/positive bindings/rejection; scripts only inspected as text.
4. `$reviewFiles | Group-Object nlink`; `Measure-Object size -Sum` and `-Maximum`; `$reviewProjection.conflicts | Group-Object code`; filtering saved n013/n008 placements and calculating `plannedPrefix.Length + destination.Length`. FAIL for uniform source nlink2 claim; PASS for file/byte totals and rejection/path arithmetic.
5. `$reviewBinding.skipped | Where-Object observedAbsent` and `Where-Object {-not $_.observedAbsent}`; filtered saved `n048 -> @types/node` declaration/edge comparison. FAIL for57 observed-absence claim; actual classification56 observed+1 unobserved.
6. `rg -n` and bounded numbered `Get-Content` slices located finding/source evidence. `Test-Path` confirmed both own output targets absent before creation. Only `apply_patch` creates the own report/handoff; final own-file readback, whitespace/fence checks and SHA256 are publication checks, not product tests.

Reusable own Reviewer08 support agents, no new chats/agents:

- Darwin `01a0d64b-4724-7721-b323-4c767fa2474b`: saved graph/context slice; independently checked reachability/topological zero-cycle result,121 contexts/160 positive bindings and exact grouped21 splits; reported finding002, which parent independently confirmed from raw saved JSON. No edits/source scan/runtime.
- Kierkegaard `01a0d64b-478c-7693-a934-b6fe39c8f2b9`: saved path/negative-resolution slice; confirmed15468 destinations/425858880 bytes and four path lengths, final-tree negative handling and resolver/wrapper limits; no substantive additional finding. No edits/source scan/runtime.

Both resumed/sent without model override: requested high `gpt-6.1-sol/high`, actual model/reasoning and rerouting **unverified**. Support conclusions are bounded checks; Reviewer08 parent owns these findings and disposition.

NOT_RUN: original14k inventory/collector/binder/projector/owner verifier reruns; dependency imports; materializer; copied tool/compiler/SWC/native/runtime; typecheck/build/test/export; services/Electron/API/PG/OCR/uploader; downloads/installations; link/hardlink creation; source/config/lock/security/ACL changes; Git/data operations. No prohibited action or prior denied request was retried/bypassed. Product acceptance is not inferred from static PASS.

## Handoff and next gates

Only NEW own report and `C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-DESKTOP-DEPENDENCY-COPY-001-08.md` are authored. No Owner04 evidence, product sources, PM registry or accepted review bytes are changed.

Next: PM records exact CHANGES_REQUESTED and routes findings001/002 to Owner04 for a narrow saved-evidence document correction; a versioned exact package and explicit reconsideration are required to close them. No duplicate implementation/source inventory is requested. Keep candidate NO-GO, general alternative UNKNOWN, proof BLOCKED and all desktop/P3 AC NOT_RUN. A distinct future alternative needs its own independent review and PM disposition; none is adopted here.

Output report SHA256 is computed after saving and recorded in the paired handoff. Final report/handoff paths and full hashes will be sent once to PM under standing in-scope authorization. This saved report does not assert delivery, PM acknowledgement, correction commencement or completion; the tool receipt distinguishes those events. If transmission fails, preserve exact new failure in the own handoff and do not retry/bypass it.
