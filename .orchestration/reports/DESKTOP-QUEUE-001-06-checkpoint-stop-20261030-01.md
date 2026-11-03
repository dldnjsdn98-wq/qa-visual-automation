# Desktop cooperative uploader checkpoint / Owner06

2026-10-30 KST. Existing CONTRACT-DESKTOP-QUEUE-001 follow-up source slice. **READY_FOR_REVIEW**, not independent acceptance. Requested `gpt-6.1-sol/high`; actual served model/reasoning `unverified`.

PM activated exactly the proposal `.orchestration/handoffs/DESKTOP-QUEUE-001-06-existing-requirement-followup-20261030-01.md` (SHA256 `d6aaeaff0e493fa7335ceba2e60910e5c632458995304af3d719696213cdd1c7`) in the existing06 chat. This implements only the cooperative wait/checkpoint portion of accepted desktop r3:288. Phase2 acceptance is preserved.

## Change and behavior

Only three production/test files changed:

- `agent/screenshot_upload/worker.py`: optional inactive-by-default stop predicate, checked before item load, between items/attempts, at every <=1s retry-wait slice and after attempt preparation before durable IN_FLIGHT. `UploadCheckpointReached` is an internal control outcome; it adds no queue state or schema field.
- `agent/screenshot_upload/runtime.py`: stop input propagates to worker; a preexisting stop returns before lock/components/discovery. Additional checks follow lock entry and component construction. Worker checkpoint breaks processing while existing client/lock context managers unwind, retaining already-completed results.
- NEW `tests/upload/test_checkpoint_stop.py`: 15 parametrized cases in five requested behavioral groups, all in memory. Actual v1 state serializer and strict ACK validation are exercised through fake store/spool/client/guard/clock/context dependencies.

Once an attempt begins, ordinary classification and ACKED -> move -> UPLOADED remain uninterrupted. Unknown transport outcomes first retain the existing durable classification; stop prevents a subsequent attempt. Deadlines, counters, IDs, ACK and metadata are not reset by a checkpoint. The retry budget's existing terminal classification remains unchanged.

Predicate exceptions are wrapped as `UploadStopCheckError` with the original exception as cause. This avoids the existing runtime's item-error handler quarantining an item when a control callback happens to raise AckMismatch/another item-error type. The error propagates; it is not successful checkpoint completion. The tests specifically cover this collision.

Default CLI signature/behavior and requeue, disk/wire-v1 schemas, original preservation, binding validation and existing response handling remain unchanged. No IPC, supervisor, producer lease, auth/TLS, updater or process-control feature was added.

## Original preservation and exact source pins

Evidence directory: `.orchestration/reports/DESKTOP-QUEUE-001-06-checkpoint-stop-20261030-01/`.

The original worker/runtime bytes were copied before editing. Both baseline hashes were checked before the copy and matched afterwards:

| Original copy | SHA256 |
| --- | --- |
| `worker-before.py.txt` | `4581595313ba3c340ceb9f148d0eeffc50f90d1e8ef8b8e3c06012597375b7aa` |
| `runtime-before.py.txt` | `988488d8198a018af7032350d91e27798c5f75cbed53338bb31cc292c09dc0a7` |

Executed/current source identities:

| File | SHA256 |
| --- | --- |
| `agent/screenshot_upload/worker.py` | `581031fc6d59370f9a6e95eaa9c301e6522300ccd58f43d0f142ad1650abb9c6` |
| `agent/screenshot_upload/runtime.py` | `252bd5c5b7d32212f879c69431e832400e6122914a7726ccac00770ac2889b3c` |
| `tests/upload/test_checkpoint_stop.py` | `6e4c6217c063fd522c4e3600315aca62df17ca29075a95927b75515e76c87b72` |

The executed snapshots `worker-executed.py.txt`, `runtime-executed.py.txt`, `test-executed.py.txt` were saved before launch. `source-pins-before.json` and `source-pins-after.json` each bind 16 named source/config/contract inputs; both SHA256 are `42af2b566afa00d81a075409ec37fed8e4e35689175973be33494bcf07f08e0e`. Post-execution/current comparison: **16 matched, 0 mismatches**. Historical original uploader manifest remains untouched; this intentional two-file source delta is separately identified above.

## Exact execution

Command, cwd `C:/Dev/qa-visual-automation`:

```powershell
.\.venv\Scripts\python.exe -B -m pytest tests/upload/test_checkpoint_stop.py -q -p no:cacheprovider
```

Environment delta: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`; `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` empty for this invocation only. Original inherited values were privately restored in finally. No dependency installation, alternate interpreter or configuration edit. `-B` and disabled pytest cache avoid bytecode/cache output; no test-created data files required cleanup.

Source collection audit before launch: no root/tests-level conftest; upload conftest only defines lazy image/spool fixtures and the opt-in live flag. New tests request none of those data fixtures. Production lock/client/components factories are blocked by an autouse fixture and replaced only with memory contexts for runtime tests. No Path.open/spool store, socket/client construction, subprocess, DB/model engine or native process call exists on these test paths. Imports use the project's existing dependencies; no image decoding/inference is performed.

| Execution field | Observed value |
| --- | --- |
| Launches | **1**; first PASS; no retry or second invocation |
| Start UTC | `2026-10-30T12:18:02.9383199Z` |
| End UTC | `2026-10-30T12:18:03.9716083Z` |
| Test result | **15 passed in 0.10s** |
| Shell exit | **0** |
| Tool chunk | `c0ddf1`, completed, wall 1.4389703s; no session ID/ongoing process returned |
| Pre/post/current pins | 16 match, 0 mismatches |
| Scoped diff whitespace | `git diff --check -- agent/screenshot_upload/worker.py agent/screenshot_upload/runtime.py` exit0; Git emitted only LF-to-CRLF advisories |

Saved raw output `test-attempt-01-output.txt` SHA256 `e5cd3278f876cafe09e506fa15f167116070a678b0d5f7df511da55fde740ade`.
Saved invocation/UTC/exit record `test-attempt-01.json` SHA256 `1c240d6a6946efcf78f450287fa8ee436ab7776d7017120d23b0948fa354defd`.

## Tested scope and remaining risk

New behavior evidence covers: pre-entry stop before any load/initialization/lock/discovery/send; long retry-wait and exact-deadline stop with identical state bytes; stop during validation before IN_FLIGHT; successful active-attempt completion with ACK/move ordering and no second item; unknown-send existing retry outcome and exact counter/deadline preservation; runtime context cleanup/partial result retention without quarantine; inactive predicate behavior and failing predicates, including an item-error-type collision.

This is **memory control-flow evidence only**. It does not prove actual process exit, OS-held spool lock transfer, native 135s enforcement, producer drain/admission authority, pinned TLS, IPC, installed desktop shutdown, or update/rollback. An asynchronous stop races an already-started sequence and is honored at its next cooperative boundary. A blocking predicate or stalled I/O is not made time-bounded by this slice.

Existing Phase2 suite/live response-loss, old completed fake suites, DB, real spool, HTTP, OCR/model/native runs, build/install/download and desktop AC execution were **NOT_RUN**. E7/DBclosureUNKNOWN, consumed grants and all unrelated holds remain as recorded. No shared PM files, other-role source, ACL/security settings, user data, commit/push/deployment or deletion changed.

Original preservation and test recording used the product approval path for filesystem writes in this read-only sandbox. Both first calls completed exit0; no permission rejection, bypass or retry occurred. The transient waitingOnApproval state was reported to PM with its exact target and then the successful completion; it was not classified as a denial.

Next: PM verifies the saved pair and routes this exact source/results package to08 for independent risk review. Reviewer should focus on stop/attempt persistence boundaries, predicate-error isolation, default behavior and test isolation. Owner06 does not self-accept or activate the next feature. Branch/commit null/null.
