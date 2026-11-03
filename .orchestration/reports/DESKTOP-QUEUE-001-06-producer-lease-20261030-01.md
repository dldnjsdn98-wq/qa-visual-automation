# Producer lease memory slice / Owner06

2026-10-30 KST. Existing DESKTOP-QUEUE-001 / CONTRACT-DESKTOP-QUEUE-001 source follow-up. **READY_FOR_INDEPENDENT_REVIEW**;08 acceptance is pending. Requested `gpt-6.1-sol/high`, actual served model/reasoning `unverified`.

## Authority and start

PM explicitly activated the single producer-lease memory feature and its short new test batch in the existing06 chat after verifying exclusive claims and absence of both paths. Actual cwd was confirmed as `C:/Dev/qa-visual-automation`; live AGENTS,06 role prompt and the complete02 slice handoff were read before editing. Start was reported to PM; no task/chat/subagent or overlapping writer was created.

Named authority:

- `.orchestration/handoffs/ARCH-OCR-001-02-desktop-producer-lease-slice-20261030-01.md`, SHA256 `cafb2e1c691dfbc473bf660c425fd881b38dc44c368a4682878742ec3b7a9355`.
- `docs/architecture/desktop-local-contract-r3.md`, SHA256 `2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3`; external epoch/close/drain requirements only, not authority for actual B/P integration.
- Live `AGENTS.md`, SHA256 `01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4`; routine file-edit autonomy, source/test ownership and independent-review gates applied. This operating input is separate from historical pins.
- `docs/prompts/06_screenshot_agent.md`, SHA256 `b0feaeb89891f6162b4137515ceeb5114cde9d061a99340295ba3263ad37420d`.

## Two new files and behavior

| File | Executed/current SHA256 |
| --- | --- |
| `agent/screenshot_upload/producer_lease_state.py` | `de9c263b8e1f1825316b013e1678da08e1b5c1a251c244bd85f4f25a89301c63` |
| `tests/upload/test_producer_lease_state.py` | `211356cb0572dc0c6772ea9d38eca6d9ae8a60bf1adb3f2ac90fdf04eb3924f4` |

`ProducerLeaseState(epoch, initially_open=False)` validates exact integer epoch excluding bool and int subclasses, range0..2^63-1, and exact bool initial openness. Default is locally closed. `acquire(epoch)` accepts only the same epoch while open and retains a new opaque frozen handle with a per-ledger issuer object, fixed epoch and monotonic local serial. No random identity is generated.

`close(epoch)` validates the epoch and irreversibly closes local admission; repeated same-epoch closure is idempotent and retains all handles. `release(handle)` validates exact handle type, issuer identity, epoch and retained active object identity, then removes only that issued object once. Copied/reconstructed/foreign/stale/duplicate/non-handle releases fail before ledger mutation.

`snapshot()` returns a detached frozen two-field value (`admission_open`, `active_count`). The module imports only stdlib dataclasses. It has no IO, callbacks, clocks, persistence, epoch allocation/update, reopen/reset, lease timeout/expiry or automatic release.

This is caller-serialized bookkeeping. It supplies neither a thread/process/GIL atomicity guarantee nor actual admission/permission. A zero count is not proof of frozen global participants or producer exit. Constructing a fresh ledger cannot adopt/clear an unresolved old ledger. Future release after final marker sync or positive owned exit is a caller integration requirement; this module observes neither event.

Both files were absent at the initial path checks; no original source was overwritten. Existing producer/worker/runtime/checkpoint tests were hashed and preserved unchanged. No package initializer, producer wiring, private IPC, B runtime,07 automation,04 IPC or PM shared file was edited.

## Source/test isolation and executed proof

The new test uses explicit file-spec loading plus registration of that one stdlib module in `sys.modules`. It never imports the agent package initializer or upload conftest. Pytest runs with `--noconftest`, plugin autoload disabled and empty extra pytest controls, avoiding PIL and spool fixtures. Only the named source file is read for loading/AST dependency inspection.

Tests cover exact-type/boundary validation; default closed and synthetic initial open; multiple outstanding handles; acquire-before-close and close-before-acquire; idempotent close retaining active handles; failed-event snapshot preservation with subsequent valid release; copy/deepcopy/dataclass-replace and same-field reconstruction rejection; foreign ledger/epoch rejection; non-handles; exact-once release protecting later leases; fresh-ledger non-adoption; detached/frozen snapshots and handles; absent reset/expiry APIs. A scoped effect-trap test blocks open/os file creation/stat, socket connection, subprocess launch and time/sleep functions during core calls. Its scope is those calls, not a universal sandbox claim.

Exact command, cwd root:

```powershell
.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest tests/upload/test_producer_lease_state.py --tb=short
```

| Field | Actual observation |
| --- | --- |
| Attempts | **1**, first sufficient PASS; no rerun or correction cycle |
| Started UTC | `2026-10-30T12:44:13.4482604Z` |
| Ended UTC | `2026-10-30T12:44:13.9263028Z` |
| Result | **61 passed in0.06s**, no skip/failure returned |
| Exit/termination | exit0; tool chunk `3c1f87`, wall0.8665405s; synchronous completion, no session ID/ongoing process |
| Environment | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`; `PYTEST_ADDOPTS`, `PYTEST_PLUGINS`, `PYTEST_DEBUG`, `PYTEST_CURRENT_TEST` empty for the invocation; inherited values restored privately in finally |
| Bytecode/cache | `-B`, pytest cache provider disabled; no test data files or cleanup created by this batch |
| Source stability | 10 named inputs matched pre/post/current,0 mismatches |

Evidence directory `.orchestration/reports/DESKTOP-QUEUE-001-06-producer-lease-20261030-01/` contains the two executed source copies, source-pin manifests, exact raw output and UTC/exit record. It was newly created with an absence guard; no prior evidence was replaced. The STARTED record was finalized to COMPLETED for this one invocation.

| Evidence | SHA256 |
| --- | --- |
| `source-pins-before.json` | `2c76cd2024284f16e128c7a926eb1680155dc25b63f7e860c29d65d4715e03e0` |
| `source-pins-after.json` | `2c76cd2024284f16e128c7a926eb1680155dc25b63f7e860c29d65d4715e03e0` |
| `test-attempt-01.json` | `ddeef685c8fb5bd17302434a77ab2993f9f9b53790a4ee9e8b0182ccae4cc377` |
| `test-attempt-01-output.txt` | `c84d3d125659a8deabc0e07da638801a4d9090ddfaae23569d7c52c8f274763c` |

The10 frozen inputs are the two new files, original producer, accepted checkpoint worker/runtime/test, pyproject,06 prompt, r3 contract and02 slice handoff. Original producer SHA remains `a10789d1cf040fc4c9369638d0acf6855b64d9208e59acffbec26320e1d8fda1`; accepted checkpoint source/test hashes remain581031fc/252bd5c5/6e4c6217. No old checkpoint or IPC tests were rerun.

## Limits, permission status and next step

Actual B/P authority/IPC/admission wiring, Producer.publish execution, global writer freeze, concurrency, OS process exit/lock custody, real spool, DB, HTTP, OCR/model/native processes, installed app, builds/install/download and desktop ACs are **NOT_RUN**. The project interpreter invocation above is the only executable proof. Phase2 acceptance, E7/DBclosureUNKNOWN and historical consumed grants are preserved. Source-unit PASS does not resolve those gates or establish producer admission in the product.

The recorded-test shell call used `require_escalated` because the sandbox is read-only and recording writes evidence. The transient waitingOnApproval state was reported to PM with exact command, target and justification; that same first call completed successfully. There was no rejection, repeated call, alternate runtime, permission bypass, ACL/security change, deletion or installation. No Git commit/push/deployment occurred; branch/commit null/null.

Next: PM exact package intake ->08 independent review of these two files plus the recorded61-case result. Reviewer should assess close ordering, issuer/object identity checks, no-mutation rejection and limited snapshot/authority claims. Owner06 awaits the independent disposition; no next slice is activated by this submission.
