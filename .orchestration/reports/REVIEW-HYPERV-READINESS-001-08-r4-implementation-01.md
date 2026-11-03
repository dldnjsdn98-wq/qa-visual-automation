# REVIEW-HYPERV-READINESS-001 — r4 independent implementation review

Date: 2026-10-04. Owner: Reviewer08. Root: C:/Dev/qa-visual-automation.
Result: **CHANGES_REQUESTED / NOT_EXECUTABLE** for the exact frozen r4 candidate.
HYI08-001/003/004/007 CLOSED; HYI08-002/005/006 OPEN (three remaining P2 defects).
This is static implementation and saved-data review, not a native attempt or phase acceptance.
Branch/commit: null/null. Next owner: PM, then Owner03 for narrowly scoped corrections.

## 1. Authority, provenance and scope

Activation `.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-r4-implementation-01.md`: SHA256 `0036c9c59909205a6504ae83fb29b6db110aa752b0aea527a85e2bbaf1bd7243`, 6515 bytes.
Input manifest `.orchestration/reports/PM-hyperv-r4-review-inputs-20261004-01.json`: SHA256 `f4ff6383e9c8b01a57affd5d2d67c8378b9be37459352c9c44eeec7fe2a4d7d0`, 13945 bytes.
Its `inputs` array contains 62 files, 1008543 bytes. Independent SHA256/size checks MATCH all 62; aggregate with manifest 1022488 bytes. Initial receipt60cebf incorrectly iterated `.files` (zero entries); it is not a successful pin check. Receipt0811bb used `.inputs`; final continuity receipt400e26 independently confirms 62/1008543/no mismatches and unchanged activation/manifest pins.

Candidate `.orchestration/reports/PREP-HYPERV-READINESS-001-03-r4-01/candidate.json`: SHA256 `b4dae85f12d6440c0c6c4a2f90e1c3b49395d47114aa5ee5860d6d2f03215720`, 19276 bytes.
Current `invocation-r4.json` in that directory: SHA256 `0cc559b2a9322e688e8eca22a214a9cd80b0738d7ffb5c63d555200eb3a95f6a`, 13822 bytes.
Accepted architecture `docs/architecture/hyperv-readiness-amendment.md`: SHA256 `f25122df0d90d03a76c9d64d7df216f8b90de048ea954738ce062864308da0a4`, 35831 bytes.
Policy `.orchestration/handoffs/PM-hyperv-internal-read-policy-20261004-01.md`: SHA256 `f2fcf62244007cd25d9038387e5c303a5842f053293b6d0b0f615501cf252cf7`, 4305 bytes.

Live AGENTS, docs/prompts/08_reviewer.md, exact activation and relevant PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS context were read. Accepted r3 observational policy is unchanged: no restored external latch, hard32 handles, hard64MiB, guaranteed provider/full-domain stop or cancel acknowledgement prerequisite. Contract118 nevertheless requires lost prefix/suffix to remain EVIDENCE_INCOMPLETE, overall NOT_ESTABLISHED unless primary ERROR takes precedence.

Difficulty high; requested gpt-6.1-sol/high; actual unverified. Completed disjoint independent supports were reused and closed: Banach `01a1073e-e456-7d53-8688-ecdcc43d788b` (PS001/002), James `01a1073e-e57e-7730-adfa-38bd08049c86` (Python003–006), Archimedes `01a1073e-e7b9-7220-82e8-6d51bcb83c44` (JS002/007). Each requested sol/high, actual unverified, read-only/no execution. Parent independently read operative source/tests and adjudicated; support recommendations are not substituted for final review. No new support or duplicate work was created.

Only this new report and the paired new handoff are publications. No owner artifacts, historical evidence, shared state or product source were edited. The review does not claim PM adoption or owner correction.

## 2. Individual dispositions

| Finding | r4 disposition | Independent reason |
| --- | --- | --- |
| HYI08-001 | CLOSED | Denial no longer becomes truthy success-stream control; standalone admission plus reset scalar governs dispatch. |
| HYI08-002 | OPEN / P2 | PS lowering still admits mixed logical expressions with Python rather than PowerShell grouping. JS portion CLOSED. |
| HYI08-003 | CLOSED | Safe integer/boolean/finite-integral domain and session/exit precedence corrected. |
| HYI08-004 | CLOSED | Selected schemas/cardinality fail closed and visible ERROR is preserved. |
| HYI08-005 | OPEN / P2 | Common current/generated event cap fixed, but prior event loss can be erased. |
| HYI08-006 | OPEN / P2 | Known100+current1 accounting fixed, but a prior raw-prefix flag with a known total can be normalized to complete. |
| HYI08-007 | CLOSED | Current source/candidate/external receipt binding and whole-source JS grammar restriction satisfactory within supported subset. |

### HYI08-001 — CLOSED, original P1 denial bypass fixed

`readiness.ps1:114–128` uses bare denial returns and sets `script:readAdmitted=true` only after both clocks and writer gate. Caller177 resets the scalar,178 invokes Enter-Read standalone (emitted rows are output),179 tests the scalar; R1 dispatch188 is not controlled by truthiness of `[row,false]`. Subsequent fixed calls retain the same separation.
`test_payload_stream_regression.py:48–85` checks scalar denial, no dispatch/count increments, emitted row, stop reason, clock calls and unreachable successors for expiry/backward/null/bool/overflow/throw. Historical test112 retains the old counterexample. Parent source adjudication62ef73/a7950e; no PS execution by08. This closure does not close PS grammar fidelity002.

### HYI08-002 — OPEN / P2, remaining accepted PS grammar misinterpreted

Source: `payload_source_fake.py:192–195`,210–213,563–571,720. `_translate` maps `-and/-or` directly to Python `and/or` and parses a Python AST. Mixed BoolOps are accepted. SavedAdmission accepts broad writer-condition text and restricts variable names, not PS operator grouping.

Static source mutation, replacing only Enter-Read's writer condition:

```powershell
$script:writerOk -or $script:stop -and $false
```

With writerOk=true, stop=false and successful clock values20/21, PowerShell equal-precedence logical operators group left: `(true or false) and false` is false, so this denial condition does not deny and dispatch can proceed. Python groups `true or (false and false)` as true, so the admitted fake denies. Both booleans/constants are within the supported token/AST/variable restrictions. This is an analytically derived, **NOT_RUN** counterexample, not a reported native observation.

Impact: source-coupled mutation tests can disagree with the PS program they claim to model. The current saved PS writer condition itself is unaffected; this is not a recurrence of001's original production bypass. Existing inversion test `test_payload_stream_regression.py:290–300` uses an unmixed logical expression and does not distinguish the semantics.

Required correction: preserve PowerShell grouping for every accepted expression, or reject unsupported mixed grammar before lowering; add a regression distinguishing this mixed expression or proving fail-closed rejection. Do not execute PS/parser/runtime to repair this review evidence. Parent adjudication62ef73/a7950e, final source read3533e1/test anchor d6b0dc. JS grammar/operative-source component of002 is CLOSED as detailed under007.

### HYI08-003 — CLOSED, safe integer domains

`readiness_policy.py:54–62` rejects bool, permits safe ±(2**53−1), and normalizes finite integral floats consistently with JS Number. Exit566–579 and session598–606 use the shared check; sessions must be positive; explicit exit/error precedence remains visible.
`test_evidence_regression.py:55–138` covers edges/edge+1, bool/fraction/nonfinite/null, launch/input exit and no-successor assertions. Parent0370d9/b9c7f6. Saved external cases are execution evidence, not an08 rerun or live tool qualification.

### HYI08-004 — CLOSED, selected values/cardinality

`readiness_policy.py:65–84` validates exact R1 Name/Status, R2 Name/Namespace and singleton-list R3 Name with UTF16<=256. Projection481–486 lowers missing/bad selected values to UNKNOWN while retaining observed entry/count; visible ERROR precedence477 remains. A nonrunning R1 can remain an observation but overall841 is NOT_ESTABLISHED.
`test_evidence_regression.py:141–173` and subsequent cases cover missing/type/cardinality/extra-field/257-unit/nonrunning/conflict/error paths. Parent0370d9/b9c7f6. This is schema correction within the accepted information-only policy, not proof that Hyper-V is available.

### HYI08-005 — OPEN / P2, prior event-loss evidence erased

`readiness_policy.py:726–731` now reserves generated publication records inside the common64-event cap. This fixes the original current-generated overflow. However incompleteness795–800 ignores prior `event_prefix_only`/`omitted_events`;861 overwrites them with false/0;926–932 recognizes only loss in this publication.

Static input: normal six selected entry/completion events from `test_evidence_regression.py:25–35`, overall OBSERVED, controller counts launch1/input0/poll0, raw `"abc"`, summary_bytes0, and only this prior evidence:

```json
{"source_total_bytes":3,"event_prefix_only":true,"omitted_events":1}
```

No current clipping/overflow occurs. The existing branches erase the prior event-loss markers and allow RETURNED_RECORDS_COMPLETE/OBSERVED. Current returned-event count scope cannot justify erasing earlier known incompleteness under contract118. This isolated counterexample is **NOT_RUN**, analytically derived; do not describe it as an observed live loss.

Required correction: preserve prior event loss/incompleteness separately from current-publication counts, or reject contradictory evidence. Add isolated prior-prefix/loss tests without relying on a second incompleteness marker. Existing tests203–245 prove newly generated loss/primary ERROR handling, not this prior-loss path. Parent0370d9; final reads3533e1/d6b0dc. Preserve visible primary ERROR precedence and bounded64 cap.

### HYI08-006 — OPEN / P2, prior raw-prefix evidence erased

`readiness_policy.py:703–705` notices raw_prefix_only, but when source_total_bytes is supplied,708–719 derives prior_loss from total minus current raw size. Incompleteness795–800 does not retain the independent raw-prefix flag;858 unconditionally sets it false. Without new clipping, completion can be reported.

Use the same valid six events/counts/overall OBSERVED/raw `"abc"`/summary0, with only:

```json
{"source_total_bytes":3,"raw_prefix_only":true}
```

Known total3 and returned size3 yield prior_loss0, erasing the prefix evidence and allowing RETURNED_RECORDS_COMPLETE/OBSERVED. Whether this represents prior incompleteness or contradictory accounting, silent normalization to complete violates fail-closed completeness preservation. This is **NOT_RUN**, not native behavior evidence.

Required correction: preserve conservative incomplete state/unknown accounting, or reject the contradiction; add an isolated regression for raw_prefix_only with a supplied known total, without another redundant incomplete flag. Original100+1 defect is fixed at692/921–922 and tested249–264; do not claim the old cumulative overwrite still exists. Parent0370d9, final3533e1/d6b0dc.

### HYI08-007 — CLOSED, scoped source/evidence binding

Current candidate and invocation-r4 bind all nine current source/test artifacts. The external execution receipt matches that candidate, sources, map and exact command, with47 candidate before/after pins. Historical candidate/map/fake-results NOT_RUN fields are source-submission snapshots; separately pinned new execution receipt is a legitimate binding. They must not be rewritten. No NEW metadata resubmission is required solely to replace those historical labels. Current combined prospective invocation pins are satisfactory; no stale-current native-manifest defect was found. This closure does not authorize execution or close002/005/006.

`agent_source_fake.py:81–112` validates whole source against an exact historical reference SHA/size, allowing only one payload-hash replacement and four timer productions. Unknown insertions/reorder/return/throw fail closed, rather than merely satisfying anchor presence. Parent independently compared full supported operative branches with the JS support.
`test_agent_source_regression.py:138–168` covers timer mutations/call-await traces;171–207 rejects altered control/order;368–404 covers missing selected/terminal projection;416–429 preserves UNKNOWN for hidden remaining reads. Supported ASCII/plain-integer/scheduler subset only: Unicode/ANSI/fractional metadata/getters/custom-promise races remain unsupported, not qualified. Parent98b91c; fixed future launch/input arguments unchanged and reverting the sole PS digest restores exact prior JS bytes (df04d6). c0-relative30000ms versus p0-UTCticks, R1–R3 gates, launch/session/input/earlyoverflow/disarm/await-lifetime boundaries remain within the unchanged scope.

## 3. Current source pins

All paths below are under `.orchestration/reports/PREP-HYPERV-READINESS-001-03/`; full input provenance is the62-file manifest above.

| File | SHA256 | Bytes |
| --- | --- | ---: |
| readiness.ps1 | 165d01e64a931ae874ee4892aeda2cc7ac1343075a07b83846364f5c40e87670 | 12167 |
| readiness_policy.py | 5b8fd3043a4bdd6fc40afb3824ba08b5d6c7c2bcc8fb074897df7bd593a1c2d5 | 44600 |
| payload_source_fake.py | 509af3b8a875682274dd5870bf252770bcd58daa071432bc4aea886be912a332 | 36983 |
| test_readiness_policy.py | dcfc59ed2360a37509bad4acc6cb510d67ce48fb9149d5dc956efd7e9fb9f91c | 44824 |
| agent-binding.js.txt | a08c2045a52ea8b39e4e6ea8a357527f033f03c48033c13fd669fc6e531e9260 | 20347 |
| test_payload_stream_regression.py | 53e705e5e1cb067792981f8d01ad9a031320fdbfe2f96f0e9302a94d1036424e | 17482 |
| test_evidence_regression.py | f0b159bc8bc2073c1ff4bb5c24aebd844b78151f715ba06b751d9a26df4f2a94 | 19075 |
| agent_source_fake.py | 377cb018969d34b2698b8e1cfb41becfce28edb06342bb67f8748d6a9d3debfb | 31973 |
| test_agent_source_regression.py | d008bc55310f63d2e3bc450784494808090cb5c08d187c909eb01305e910c77c | 26134 |

## 4. Recorded execution, not tests executed by08

Run root `.orchestration/reports/PM-hyperv-r4-pure-verification-20261004-01/run-20261004T134532716Z-cc838af614dd48bd91bd4f471fadd220/`:

| Saved evidence | SHA256 | Bytes |
| --- | --- | ---: |
| receipt.json | a82393b556aaffa3f26b3c40ff30ba633d2e994f4ff8af159cb7a5a88e73821b | 42717 |
| stdout.txt | c9b251085668fba94584e2ce6875175cd3ecd081e05f3927f563acdaa95f77f9 | 588 |
| stderr.txt | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 | 0 |
| pytest.xml | 328756b1eafa892f25a068ca441c3ec51d1da19536401bb4eadb9f7d27c48a87 | 111362 |

Aggregate154667 bytes. Approved `verify-r4-utf8.ps1`: SHA256 `460e605261ce5cae80e6f5c5cb3038075f086d277f9ec28b5938b7e7501bd0b7`,16586 bytes; read as source only, not executed by08.
HUMAN_EXTERNAL_POWERSHELL receipt records process_started=true, attempt1, exit0, UTC2026-10-04T13:45:32.9834823Z through13:45:35.3583370Z, stdout480passed2.07s, empty stderr, complete raw streams, error=null, killNOT_SENT. Recorded PowerShell5.1.26100.9444; Python/pytest actual versions null. Collected count null (no collection header); executed480 is separately observed.

Exact recorded target (not run by08):

```text
C:\Dev\qa-visual-automation\.venv\Scripts\python.exe -m pytest .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py -q --tb=line -p no:cacheprovider --junitxml=C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-r4-pure-verification-20261004-01\run-20261004T134532716Z-cc838af614dd48bd91bd4f471fadd220\pytest.xml --confcutdir=C:\Dev\qa-visual-automation\.orchestration\reports\PREP-HYPERV-READINESS-001-03 -c C:\Dev\qa-visual-automation\pyproject.toml
```

Receipt records unchanged test selection and child-only plugin/autoload/bytecode/user-site/safe-path/UTF8 controls. No global setting was changed by08. Forty-seven candidate before/after pins exactly match expectations/current frozen manifest; five runtime before/after pins agree. Current-runtime continuity is attributed to saved PM intake, not independent08 runtime-binary reads.
Parent DTD-prohibited saved XML parse (813e20) confirms one suite/480unique cases/0failure/0error/0skip/no testcase child nodes. Alias correspondence (a39532) resolves137aliases/all480nodes and all18maps, with no missing/dangling refs. Groups:64main/23PS/17evidence/33JS aliases;186/62/114/118nodes. Requirement union118aliases/415nodes, plus19unlabelledaliases/65nodes. Maps overlap: per-requirement numbers cannot be added or treated as separate PASS proofs. Names do not establish assertion adequacy; remaining static defects demonstrate why480PASS is insufficient for acceptance.

Predecessor186/0.53s stays USER_REPORTED historical evidence, not current corrected execution. Original failed wrappers/receipt and sidecar shell access denial remain history; no retries/fallback/permission workaround were performed or inferred.

## 5. Actual review checks and limitations

Actual commands/routes: `Get-Content -LiteralPath`/bounded line reads and `rg -n` of named source/tests/state; `Get-Item` and `Get-FileHash -Algorithm SHA256` on named frozen inputs; `ConvertFrom-Json` of saved manifests/candidate/receipt/maps; DTD-prohibited XmlReader/XmlDocument saved-data processing. No owner imports/evaluators were called. Final source checks3533e1/d6b0dc confirm operative remaining defects and contract118.

| Check | Result and attribution |
| --- | --- |
| Root/activation/62input SHA256+size continuity | PASS_STATIC_INTEGRITY;0811bb/400e26,1008543bytes; no zero-entry shortcut. |
| Full supported operative PS/JS branches, schemas, selected projection, event/omission source review | COMPLETED_STATIC; four closures, three mandatory remaining defects;62ef73/0370d9/98b91c and parent integration. |
| Candidate47 before/after/current manifest correspondence, runtime5 saved correspondence | PASS_DATA_BINDING;813e20; runtime current attribution PM only. |
| Raw evidence4 pins, source root imports/regression aliases | PASS_DATA_INTEGRITY;353113;154667bytes. |
| XML cases and137aliases/18maps | PASS_DATA_CORRESPONDENCE;813e20/a39532; not assertion acceptance. |
| Sole PS pin substitution and unchanged prospective launch/input arguments | PASS_STATIC_DATA;df04d6; no tool invocation. |
| Three remaining counterexamples | STATIC_REASONING_ONLY / NOT_RUN; no owner adapter or native evaluation. |
| Current pure tests | EXTERNAL_RECORDED480PASS; NOT_RUN_BY08. |
| Management launch/R1/R2/R3/input/poll | NOT_RUN_BY08; actual read0, grantUNCONSUMED. |
| Live provider, host/runtime/races, full-domain resource/stop guarantees, fixture/copy/build/export/product AC | NOT_RUN; outside activation and/or blocked; no PASS inference. |

No pytest/collection/Python start, PS/JS/wrapper execution, restricted parser retry, native/host/service/VM/network invocation, environment/dependency/ACL/security change, Commit/Push/deploy/DB reset/data deletion. Intent/known-start/actual-entry/count distinction, visible primary ERROR, receipt loss versus writer fault, bounded selected fields/UTF16/JSON escaping remain required; unobserved behavior stays UNKNOWN. Static source review and external fake tests do not demonstrate live routing or hard-resource certification.

## 6. Disposition and next gate

No source-snapshot NOT_RUN rewrite is required solely for007: current execution is separately bound and accepted as evidence. Nevertheless002/005/006 remain mandatory, so this candidate is NOT_EXECUTABLE. PM may adopt these four closures and three OPEN dispositions, request narrow Owner03 corrections and meaningfully bound evidence, then explicitly activate an independent rereview.08 did not modify PM-owned review_result/state or activate corrections.

Even a later independent EXECUTABLE verdict still requires PM's separate exact one-shot native admission/activation under the accepted policy. This publication consumes no native grant and performs no management calls. FullQ0NO_GO,12 desktop/P3 AC NOT_RUN,PROOF BLOCKED,Phase3 IN_PROGRESS,Phase1/2 accepted history are unchanged. No phase acceptance or VM/feature/security authority is created.

Paired report/handoff final readback, hashes and UTF8 byte totals are supplied by the paired handoff and final delivery; publication integrity is not product qualification. PM delivery, PM adoption, owner start, correction completion and future execution must remain distinct.
