# Owner06 desktop queue remaining feature / 2026-10-30

- Task/owner: existing desktop queue follow-up / 06 Screenshot Upload Agent Engineer. Original thread remains the author; no new chat or duplicate task.
- Status: `SCOPE_PROPOSAL_READY_FOR_PM`; this assignment authorizes reading and this own handoff only. Implementation/tests await PM's concrete scope activation.
- Requested model: `gpt-6.1-sol/high`; actual served model/reasoning `unverified`. Difficulty high because stop boundaries interact with immutable upload intent and durable queue progress.
- Changed file: this handoff only. Branch/commit: null/null; no Git mutation.

## Finding and recommended first feature

Implement **cooperative uploader checkpoint stop at existing safe boundaries**, including interruptible RETRY_WAIT, as one small source-and-test batch. This is an explicit unimplemented desktop requirement, not a new product feature or a rewrite of Phase2 recovery.

Authority: `docs/architecture/desktop-local-contract-r3.md:288` requires U checkpoint <=135s, cooperative waits between attempts and no mid-file-replacement interruption; its sections3/6/8 require U exit before B acquires the actual spool lock. The Owner06 contract's uploader-checkpoint section identifies the absent stop hook and retry-wait cancellation. r3 is independently accepted as design composition only. Existing `UPLOAD-001` is DONE/ACCEPTED; `CONTRACT-DESKTOP-QUEUE-001` is DONE/ACCEPTED_DESIGN_INPUT_ONLY in current TASKS. No newer accepted desktop stop implementation was found in the current owned source/handoffs.

This batch needs no live spool, DB, HTTP, TLS certificate, OCR/model/native runtime, installer or development environment setup. E7 blocks the real integration path, not this in-memory control-flow implementation. The live 2026-10-09 prototype-first rule supersedes the old 2026-10-06 note's whole-Phase3-before-prototype condition; source work still needs exact ownership and PM activation.

## Current absence, precisely located

| Source | Current behavior / missing piece |
| --- | --- |
| `agent/screenshot_upload/worker.py:141` | `_wait_until` sleeps in <=1s slices until a persisted deadline, with no stop predicate. A long Retry-After can keep the uploader alive past the desktop drain budget. |
| `agent/screenshot_upload/worker.py:154` | `run` consumes all supplied items without a stop boundary. |
| `agent/screenshot_upload/worker.py:160` | `run_item` loads/initializes/recovers state and loops attempts; no cooperative checkpoint outcome exists. |
| `agent/screenshot_upload/runtime.py:30` | `run` creates components, discovers and processes every item under ProcessLock; no private caller stop input or clean checkpoint exit. |
| `agent/screenshot_upload/state_store.py:35` | `load` may publish a missing initialized marker. A stop check must precede load, not merely precede HTTP, when a request is already pending on entry. |
| `agent/screenshot_upload/worker.py:220` | `_attempt` already preserves durable IN_FLIGHT before HTTP and the reviewed classification/ACK ordering. Keep this core sequence intact for ordinary cooperative stop. |

## Exact proposed source claim and behavior

Only claim these files after PM activation:

1. `agent/screenshot_upload/worker.py`: optional injected stop predicate, default inactive; a distinct cooperative checkpoint control outcome; safe checks before item load/recovery, between items, during retry-wait slices, and immediately before beginning the next attempt.
2. `agent/screenshot_upload/runtime.py`: optional private caller stop input propagated to worker; stop before discovery/components when already requested; catch only the cooperative checkpoint outcome at the runtime boundary and exit existing client/lock context managers normally. Do not route checkpoint through invalid-item quarantine or last_error/FAILED.
3. NEW `tests/upload/test_checkpoint_stop.py`: pure deterministic checks using in-memory store/spool/client/guard/clock doubles. Reuse existing immutable state/ACK types and small helpers where suitable; no production filesystem calls or live client.

Implementation choices inside that claim:

- An already-pending request prevents item initialization, recovery, network calls and retry-counter changes. The public runtime precheck must run before acquiring ProcessLock, whose first use can create its lock file.
- A stop arriving during RETRY_WAIT returns at the next <=1s injected wait slice without changing the stored deadline, state revision, ID, total/epoch counters or ACK.
- Once an attempt begins, complete its existing durable outcome handling. A stop during a successful response must not interrupt ACKED -> move -> UPLOADED. A transport-unknown result must first retain the ordinary durable retry/failure outcome, then stop before another attempt. No fabricated ACK or counter reset.
- Recheck stop after the retry wait and before a new attempt to avoid starting one at the deadline boundary. A newly requested stop during an existing persistence/recovery sequence is honored at the next safe boundary; do not claim byte-zero changes for a request that races already-started work.
- Preserve original exceptions, binding checks and CLI behavior when the optional predicate is absent. A predicate failure must propagate fail-closed; it is not a successful checkpoint.
- A local checkpoint outcome is not a cross-process ACK, process-exit proof, authentication grant or updater authorization. No new v1 persisted state, schema field, retry epoch or wire body field is introduced.

This batch adds an injectable seam to the real worker/runtime, rather than a detached demonstration state machine. It does not wire OS signals, private IPC, producer admission or a desktop supervisor.

## Short new tests, proposed execution and limits

Use five behavioral groups (parameterization allowed), all on new stop branches:

1. Stop pending on entry: no store load/init/recovery, client send or move; runtime precheck invokes none of the lock/components/client factories.
2. Long RETRY_WAIT interrupted by a fake-clock callback: bounded return, exact pre/post serialized state equality, no attempt consumption. Test stop at the deadline boundary as well.
3. Stop raised during a fake successful send: finish validated ACKED/move/UPLOADED once, then no next item/send. Verify event order and unchanged identity/original facts.
4. Stop during a fake unknown transport outcome: one attempt only, ordinary persisted retry deadline/counters retained, no stop-induced FAILED/ACK or reset; no next send.
5. Runtime checkpoint unwinds injected client/lock contexts without quarantine or processing a second item; inactive stop follows the existing normal path; callback errors remain errors.

Proposed fixed command after implementation activation, repository cwd `C:/Dev/qa-visual-automation`:

```powershell
.\.venv\Scripts\python.exe -B -m pytest tests/upload/test_checkpoint_stop.py -q -p no:cacheprovider
```

The project interpreter path exists (read-only Test-Path); pytest/import/dependency availability was NOT probed and remains unverified. The current `tests/upload/conftest.py` imports PIL and defines spool fixtures; new tests must not request those fixtures. No install or alternate runtime is implied. Use available project dependencies or report the exact missing prerequisite.

One necessary invocation, maximum two within the same fixed-purpose development cycle after a meaningful correction; stop after first PASS. Record source pins, command, launches, actual result/exit and any remaining process/session. No execution in this read-only assignment. Existing Phase2 suites/live-response-loss tests and completed fake batches are not rerun. An independent reviewer should assess the changed worker/runtime boundary plus these new tests; native/DB/TLS/installed-desktop acceptance remains separate.

## Remaining queue scope after this batch

| Requirement | Current classification / next owner gate |
| --- | --- |
| Immutable binding, original retention, strict ACK and same-ID response-loss recovery | Phase2 accepted; preserve. No repeat implementation or test requested. |
| Cooperative uploader stop/retry-wait interrupt | Source gap; selected batch above, independent of E7. |
| Producer admission leases/epoch and frozen participant set | Still a source/integration gap, not intrinsically DB-blocked. B/P ownership and admission IPC must be concretely claimed with02/07 before a later batch; do not add a second feature now. |
| Binding/read-only candidate probation | Existing pure readers can be reused, but runtime discovery/state loading can mutate. A later scoped inspection adapter needs the supervisor/grant contract; current batch grants no probation authority. |
| Global auth-loss halt, private bootstrap and same-connection TLS pin | Separate client/control gap. Pin API fit, authenticated API/private channel and token lifecycle need joint03/04/06 source claims. No certificate/network experiment here. |
| Positive U process exit and B spool-lock custody | Existing OS lock is reusable; real owned-process/supervisor wiring and Windows proof are external to pure worker tests. An injected context-exit check proves only Python cleanup control flow. |
| Persistent roots, journal, WRITE_ENABLE_INTENT, slot/rollback decisions | B/03/02 ownership and durable platform integration. r3 prohibits automatic rollback after possible-write intent; old06 shorthand is superseded by r3. No stale spool/DB snapshot restore. |
| Real local API/receipt/DB response-loss path | Subject to E7 and exact new runtime/source/admission activation; historical DBclosureUNKNOWN and consumed attempts stay intact. |
| Installed update, native shutdown/durability and full desktop ACs | Later runtime/platform/release qualification, not established by source or memory-only tests. |

## Exact named input identities

All SHA-256 values below were read in this assignment. Mutable operating files are observations, not retroactive replacements for historical pins.

| Path | SHA-256 |
| --- | --- |
| `AGENTS.md` | `fec37aba3c94b8a4cb2f25b961160907ffa7470935fd5b2695290062468fde00` |
| `docs/prompts/06_screenshot_agent.md` | `b0feaeb89891f6162b4137515ceeb5114cde9d061a99340295ba3263ad37420d` |
| `.orchestration/TASKS.yaml` | `dfd8dfc0a36544d3de7f00d245ccccf1e63d1867b7145281aaed2acfb4c260c9` |
| `docs/architecture/desktop-local-contract-r3.md` | `2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3` |
| `.orchestration/handoffs/REVIEW-DESKTOP-CONTRACT-001-08-r3.md` | `cbccf033efea2fe6ecd0c891fa70af3630800f877bc2fcafe8ff8f64aa14266e` |
| `.orchestration/reports/CONTRACT-DESKTOP-QUEUE-001-06.md` | `166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025` |
| `agent/screenshot_upload/runtime.py` | `988488d8198a018af7032350d91e27798c5f75cbed53338bb31cc292c09dc0a7` |
| `agent/screenshot_upload/worker.py` | `4581595313ba3c340ceb9f148d0eeffc50f90d1e8ef8b8e3c06012597375b7aa` |
| `agent/screenshot_upload/producer.py` | `a10789d1cf040fc4c9369638d0acf6855b64d9208e59acffbec26320e1d8fda1` |
| `agent/screenshot_upload/lock.py` | `bd1f9525504b03dc73958aaf9aad4da5b6cf484446f0aed08c458d815ca53113` |
| `agent/screenshot_upload/state_store.py` | `0c6e3583201fd985c5e8f9f295fe8ab51843dcdc36304e4211c3f18ada058771` |
| `tests/upload/test_worker_recovery.py` | `d7e8048c4586f1972540d4f4da9f557a1efadc6d7c8e5f1a57242c3fccc57926` |
| `.orchestration/handoffs/PHASE-2-acceptance-01.md` | `17c524e2bfcad078080e15f04d53dd9713e0c281a396e13f048b1b64b6f1358c` |

## Execution and next step

Actual operations: named Get-Content/rg/Get-FileHash/Test-Path reads and own handoff write/readback only. An attempted console-output encoding assignment returned `Cannot set property. Property setting is supported only on core types in this language mode.` This is a PowerShell language-mode restriction, not evidence of a file permission denial; it was not repeated or bypassed. Large TASKS output was truncated; subsequent inspection used bounded owner/task sections and named contract/source files. Known denied report directories were not traversed; no report-tree scan, ACL action or environment repair was performed.

Product tests, Python imports, real spool/DB/HTTP/native/model operations, runtime launch, build/install/download and live qualification: `NOT_RUN`. Old source/owner/reviewer pins and Phase2 acceptance are preserved. This handoff changes no phase or desktop AC result.

Next: PM confirms the three exact file claims and the single stop/checkpoint behavior-and-test batch, rechecks no concurrent writer, and activates Owner06 with `gpt-6.1-sol/high` (actual unverified). Owner06 then implements and runs the short new tests under the fixed cycle, records concise source/result deltas, and submits the risk-appropriate independent review. No whole-Phase3 acceptance, live DB recovery or package installation is a prerequisite for this source batch.
