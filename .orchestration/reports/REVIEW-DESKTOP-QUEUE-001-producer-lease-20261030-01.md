# Producer lease memory slice — independent08 review

2026-10-30 / existing DESKTOP-QUEUE-001 / CONTRACT-DESKTOP-QUEUE-001 follow-up.
**ACCEPTED_SOURCE_AND_RECORDED_MEMORY_RESULT / required corrections0.**
상/requested gpt-6.1-sol/high, actual model/reasoning unverified; branch/commit null/null.
Root/cwd C:/Dev/qa-visual-automation; source08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Intake and accepted boundary

Actual cwd, liveAGENTS all-role file autonomy and docs/prompts/08_reviewer.md were checked first. Targeted project/task/acceptance/decision records and02 named lease mapping were read without taking shared-writer ownership. Complete current source/test and final owner report/handoff were read. Owner final pair existed at first intake; no pending document poll was needed. PM's subsequent final-pair notice exactly matches the hashes below.

Accept only the two NEW files and recorded61-case memory result:
agent/screenshot_upload/producer_lease_state.py3217/SHA256de9c263b8e1f1825316b013e1678da08e1b5c1a251c244bd85f4f25a89301c63;
tests/upload/test_producer_lease_state.py9785/SHA256211356cb0572dc0c6772ea9d38eca6d9ae8a60bf1adb3f2ac90fdf04eb3924f4.

02 mapping SHA256cafb2e1c691dfbc473bf660c425fd881b38dc44c368a4682878742ec3b7a9355 defines a caller-serialized single-epoch local helper. Relevant original06 producer-lease contract and r3 durable-epoch/admission/drain slices confirm that actual B/P authority and runtime wiring remain separate. This patch does not change Producer.publish or establish producer admission in the product.

No required source defect or test weakening was found. Existing checkpoint/04IPC reviews and completed behavior suites were not reopened.

## Source risk review

**Exact input domain.** _validate_epoch uses type(epoch) is int, rejecting bool/int subclasses and all other types, then bounds0..2^63-1 inclusively. Constructor additionally requires type(initially_open) is bool. acquire/close validate type/range and equality with the fixed ledger epoch before any mutation. Default is closed.

**Fixed lifetime and closure ordering.** Epoch is set at construction with no public epoch-update/reset/reopen API. acquire only while open stores a fresh handle with a per-ledger issuer object, fixed epoch and monotonically increasing local serial. close validates first then sets admission false; repeated matching close is idempotent and retains all active handles. Once closed, subsequent acquisition is rejected even after the count becomes zero. Releasing existing work remains possible after closure.

**Exact handle ownership and no decrement on invalid release.** release requires exact LeaseHandle type, identical issuer object, matching epoch, and dictionary entry is the very issued object. Only after all checks does it delete that serial. Frozen eq=False/slots handle avoids treating matching field values as identity. Copies, dataclass replacements/reconstructions, foreign ledgers including the same epoch, stale epoch and already released handles cannot decrement live work. Retained object identity and non-reused serial protect a later lease from duplicate release of an earlier one.

**Snapshot and uncertainty.** snapshot constructs a new frozen slots value with only admission_open and active_count. Values are detached from later ledger transitions and expose neither mutable active collection nor global readiness/exit/authorization flags. Closure never drains or forgets unresolved leases. No wall-clock expiry, callback, await, persistence, epoch allocation, timeout release or exception-triggered automatic release is introduced.

**Authority and concurrency limits.** Private Python state/frozen dataclasses are ordinary trusted in-process API invariants, not protection against arbitrary same-process introspection or memory modification. There is no claim of cross-thread/process atomicity, GIL linearization, durable restart recovery or genuine B/P issuer authentication. Caller serialization and genuine completion notifications are mandatory. A fresh object does not confer permission to discard an unresolved old ledger, even though independent memory objects can be constructed. Local count0 cannot prove a globally frozen writer set or process exit.

These limits are explicitly documented in source and final submission. Actual release after final ready.json sync or positively owned producer exit is a later integration obligation; this helper cannot observe either event.

## Test substance and effect boundary

61 parameterized cases exercise the actual loaded core:
-8 invalid constructor epoch types including bool/int subclass;2 out-of-range values;6 non-bool openness values; default-closed at both u63 endpoints.
- acquire/close invalid types/ranges/stale epochs on an open ledger with a live handle: before/after snapshot equality plus successful original-handle release proves invalid events did not discard existing work.
- multiple acquisitions, acquire-before-close/close-before-acquire, repeated close retains3 handles, denied post-close acquisition and out-of-order genuine releases.
- shallow/deep copy and dataclass replace; same-field forged object and stale epoch; foreign same/different epoch issuers; non-handle arguments; duplicate release both before and after a later lease.
- fresh ledger cannot adopt or clear old active handle; detached immutable two-field snapshots retain earlier observations after subsequent changes; handle freezing and absent reopen/reset/expiry APIs.
- AST import check and scoped filesystem/socket/subprocess/time traps during real core method calls.

Tests check both rejection and preservation; they do not merely count raised exceptions. All intended parameter groups have assertions and the recorded61 count is consistent with the collected parameterization. The normal acquire→close→release path under effect traps uses the same implementation.

Unit collection explicitly loads only this stdlib source via file-spec and sys.modules registration required by dataclass annotation lookup. It does not import agent package initializer/PIL or upload conftest. --noconftest, plugin-autoload disable and empty extra pytest controls keep old fixtures/plugins out. The source file read/AST inspection is an explicit test-loader allowance; traps apply only to core calls. There is no universal runtime sandbox or proof that pytest itself performs zero file reads.

No new tests, imports or simulations were run by reviewer. No real spool/network/DB/native process is involved in the reviewed test paths. Clock/module imports in tests support traps and do not create a lease expiry policy.

## Actual command, collection and terminal evidence

Original06 thread01a07128-2c2d-71a1-a66e-ab654305170b; turn01a18cd2-963c-7b60-83b4-f19f49546cd6; exact command itemexec-9601fd0d-ab83-4b88-b22d-e4dd4309b734. Direct read_thread shows completed exit0 and truncated=false. The exact command/wrapper uses the project interpreter and one selected test file:
.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest tests/upload/test_producer_lease_state.py --tb=short
cwd C:/Dev/qa-visual-automation.

UTC2026-10-30T12:44:13.4482604Z → 2026-10-30T12:44:13.9263028Z; chunk3c1f87;61passed in0.06s; exit0/no session. Reported tool wall0.8665405s, pytest duration and UTC interval are different measurements. Attempt1/firstPASS stop; no rerun. No ongoing session returned; this is not a global host-process absence claim.

Original stdout exactly equals saved test-attempt-01-output.txt followed by the corresponding LEASE_TEST_STARTED_UTC, ENDED_UTC and EXIT=0 lines. This links collection/result/termination to the correct command, rather than another earlier checkpoint run.
The wrapper privately saves PYTEST_DISABLE_PLUGIN_AUTOLOAD, PYTEST_ADDOPTS, PYTEST_PLUGINS, PYTEST_DEBUG, PYTEST_CURRENT_TEST; sets no-autoload and clears the other controls; restores in finally. -B/no:cacheprovider suppress project bytecode/cache. No inherited environment values were printed or accessed by reviewer.

One successful recorded-test product approval-path call is documented; no actual rejection is present in this evidence. Historical checkpoint approval/execution is separate. No retry/bypass/alternate runtime is inferred or needed.

## Pins and final owner intake

10 before/after/current pins MATCH; executed source2 snapshots match current source/test. Both before/after manifests have equal bytes and SHA256. producer.py and accepted checkpoint worker/runtime/test remain unchanged. No old suite rerun or acceptance reopening is implied by preservation checks.

Owner final report8110/e65dd009f1fb6b6eaf52fa2521c4b64d54b2362f018721a756cf355a6a521f0b;
owner final handoff3330/143d93340bbbc3426a66333c7ffa09b464068c9656aa796dd16eccd8f546e7e4.
Both were whole-read and hashed before final verdict, matching the added PM notice.

Evidence root C:/Dev/qa-visual-automation/.orchestration/reports/DESKTOP-QUEUE-001-06-producer-lease-20261030-01:

| Evidence | Bytes | SHA256 |
| --- | ---: | --- |
| producer-lease-executed.py.txt | 3217 | de9c263b8e1f1825316b013e1678da08e1b5c1a251c244bd85f4f25a89301c63 |
| test-executed.py.txt | 9785 | 211356cb0572dc0c6772ea9d38eca6d9ae8a60bf1adb3f2ac90fdf04eb3924f4 |
| source-pins-before.json | 1509 | 2c76cd2024284f16e128c7a926eb1680155dc25b63f7e860c29d65d4715e03e0 |
| source-pins-after.json | 1509 | 2c76cd2024284f16e128c7a926eb1680155dc25b63f7e860c29d65d4715e03e0 |
| test-attempt-01.json | 622 | ddeef685c8fb5bd17302434a77ab2993f9f9b53790a4ee9e8b0182ccae4cc377 |
| test-attempt-01-output.txt | 101 | c84d3d125659a8deabc0e07da638801a4d9090ddfaae23569d7c52c8f274763c |

All six evidence files and checked ancestors are nonreparse. Current input bindings:

| Path relative to root | Bytes | SHA256 |
| --- | ---: | --- |
| agent/screenshot_upload/producer_lease_state.py | 3217 | de9c263b8e1f1825316b013e1678da08e1b5c1a251c244bd85f4f25a89301c63 |
| tests/upload/test_producer_lease_state.py | 9785 | 211356cb0572dc0c6772ea9d38eca6d9ae8a60bf1adb3f2ac90fdf04eb3924f4 |
| agent/screenshot_upload/producer.py | 5022 | a10789d1cf040fc4c9369638d0acf6855b64d9208e59acffbec26320e1d8fda1 |
| agent/screenshot_upload/worker.py | 14300 | 581031fc6d59370f9a6e95eaa9c301e6522300ccd58f43d0f142ad1650abb9c6 |
| agent/screenshot_upload/runtime.py | 2900 | 252bd5c5b7d32212f879c69431e832400e6122914a7726ccac00770ac2889b3c |
| tests/upload/test_checkpoint_stop.py | 13927 | 6e4c6217c063fd522c4e3600315aca62df17ca29075a95927b75515e76c87b72 |
| pyproject.toml | 1064 | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |
| docs/prompts/06_screenshot_agent.md | 2684 | b0feaeb89891f6162b4137515ceeb5114cde9d061a99340295ba3263ad37420d |
| docs/architecture/desktop-local-contract-r3.md | 84523 | 2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3 |
| .orchestration/handoffs/ARCH-OCR-001-02-desktop-producer-lease-slice-20261030-01.md | 8290 | cafb2e1c691dfbc473bf660c425fd881b38dc44c368a4682878742ec3b7a9355 |

## NOT_RUN and next PM disposition

Actual producer admission, B/P private authority/session binding, durable epoch allocator, root/release/admission-generation identity, global participant freeze/digest, serialization actor/lock integration, Producer.publish marker-last/exit release wiring, concurrent/process lifecycle, OS spool-lock custody, global drain/slot activation, DB/native/OCR/HTTP/app/build/install/update and desktop AC qualification remain NOT_RUN or unimplemented here. No local count or immutable handle is promoted to those proofs.

Reviewer actions: named docs/source reads, relevant state slices, saved pin/hash/ancestor comparisons and original06 command retrieval only. Own NEW report/handoff only; product/06/04/07/shared4/master/code/test/config/ACL/install/delete/commit/push0. No new test/runtime/browser/host/DB/credential execution. Live file autonomy applies inside own review ownership; it does not change product permissions or runtime gates.

Phase2 acceptance and historical failed/UNKNOWN/consumed records remain; E7/DBclosureUNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED unchanged. PM may adopt the exact source+recorded-memory result and separately assign an existing next feature with concrete ownership. This reviewer does not self-activate actual admission or a follow-up execution. Delivery/adoption/real start are separate; no new chat/task/duplicate assignment.

