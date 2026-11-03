# ARCH-OCR-001 /02 - next Desktop slice: producer lease state

2026-10-30 Asia/Seoul. READY_FOR_PM_FEATURE_ASSIGNMENT, MAPPING_ONLY.
Root/cwd C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Branch/commit null/null.
Original02thread01a06f38-6916-7d00-998d-649ed5482d43; PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Select one settled feature

Implement the in-memory producer lease state for ONE externally supplied admission epoch: acquire while locally open, close admission, retain existing leases and release each owned handle once. This is source work independent of DB E7. It does NOT issue actual B authority, start P, freeze the global participant set or prove process quiescence.

Authority: accepted desktop-local-contract-r3.md:57-59 (external durable epoch/old-epoch rejection/P checkpoint),:288-294 (admission closes first, existing work may settle, frozen generation/participants and positive exit separately); CONTRACT-DESKTOP-QUEUE-001-06.md:76-84 requires lease before UUID-directory creation, existing lease through final ready.json sync, one release, no switch while leases remain.06's existing-requirement-followup explicitly leaves this source/integration gap.

Current Producer.publish performs BindingGuard checking and marker-last publication without a producer admission lease. Current retry_epoch counters are upload retry accounting, not coordinator epochs. PM's accepted cooperative checkpoint/15-memory-test result is reused; no checkpoint/04IPC/native/F1 revalidation or second implementation.

## Exact owner and two NEW claims

PM can assign existing06:
- agent/screenshot_upload/producer_lease_state.py
- tests/upload/test_producer_lease_state.py

Both absent at inspection.06 owns this producer library; no B runtime-owner appointment is required for the isolated memory helper. Do not edit producer.py/worker.py/runtime.py, persistedv1 schemas, ACK/originals,04IPC,07automation or shared4. PM should verify/claim the two paths before source activation.

B still owns durable epoch allocation, committed/root/session/release binding, authenticated admission, frozen registry/digest, process supervision and spool-lock custody; its concrete source writer remains unassigned. Actual P/capture owner and private B/P IPC remain unassigned.06 is assigned ONLY the bookkeeping helper, not B/P runtime authority. Phase4/07 TODOs remain inactive.

## Implementable internal API/invariants

Proposed stdlib-only ProducerLeaseState(epoch, initially_open=False):
- epoch exact int excluding bool, range r3u63 (0..2^63-1); initially_open exact bool. These are supplied observations, never proof of durable commit. No IO/clock/epoch generation/persistence.
- acquire(epoch): same epoch + local admission open -> one opaque in-memory LeaseHandle; otherwise local error/no mutation. Handles are bookkeeping objects, not wire tokens/signatures/business IDs or execute permission.
- close(epoch): same-epoch irreversible seal; active handles remain unchanged. Repeated same-epoch close is idempotent. No reopen/reset/epoch-update method.
- release(handle): require this ledger's issuer/epoch and the exact issued active object. Success removes it once; copied/foreign/stale/duplicate rejects with no decrement. Internal monotonic serial + retained object identity is sufficient; no random/UUID or new public schema.
- snapshot(): immutable detached local admission_open/active_count only; no mutable collection, global_quiescent/process_exited/update_ready/authorized flag.

Caller-serialized methods form memory transitions, with no callback/await/effect. Do not claim GIL or these tests prove cross-thread/process atomicity. Future B must supply its actor/lock linearization before integration. A new object is not a permitted reset/recovery/discard of an unresolved old ledger.

Existing handles remain active after closure until a genuine completion is delivered. Future release point is the existing final ready-directory sync or positively owned producer exit; the core itself does not observe either. No automatic release on timeout/time/epoch/error/UNKNOWN. Zero local count is only local accounting and cannot prove a frozen writer set is drained or a process exited.

These are internal implementation choices for already specified lease semantics, not new persisted lifecycle states, IPC fields, lease TTLs/renewal rules or grant policy.

## Done and short new test batch

Done: real two-file memory implementation, invalid events preserve full before/after snapshots, effect-free dependencies, scope/authority limits explicit. No runtime/Producer.publish behavior changes or claim that production admission is implemented.

Tests: default closed; synthetic initial open; multiple owned acquisitions; stale/bool/out-of-range epoch; acquire-before-close versus close-before-acquire; retain active leases across repeated close; exact-once release; copied/foreign/different-ledger handles; detached immutable snapshots; no reset/time auto-release or global-ready result. Use deterministic event order, no threads/processes/spool.

Proposed exact command after PM activation, repository root:
~~~text
.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest tests/upload/test_producer_lease_state.py --tb=short
~~~
Clean pytest no-autoload/no-bytecode/empty extra controls. Existing package __init__.py imports Producer/image dependencies; load ONLY the named new stdlib file via explicit file-spec/register-module helper, avoiding package initializer/PIL and existing spool fixtures. This is scoped source-unit loading in the same project interpreter, not another runtime/permission bypass. Trap real FS/spool/network/process/clock effects.

Necessary1/max2 for this new fixed purpose, stop after sufficientPASS; record source pins/actual result/termination and preserve failures. Do not rerun checkpoint15,04IPC or old suites. No dependency install/fallback. PM handles ordinary internal test decisions under existing autonomy.

## Remaining integration fields and gates

No additional contract decision is needed for the isolated core. PM can activate existing06 feature+test, then08 independently reviews that delta as one batch.

For REAL producer admission, still settle precisely: B/P owner/source claims; authenticated private lease/session representation and issuer proof; root/epoch/admission-generation binding; frozen participant identity/digest representation/canonicalization and atomic freeze boundary; actual marker-last/positive-exit release wiring. This mapping invents none of those wire/digest/capability rules and cannot close that full requirement.

WholePhase3/DB E7/native/installer proof is not a prerequisite for the two pure files under10/09 prototype-first and10/30 feature policy. Actual B/P/07 automation/native/update/shutdown/DB execution remains separately gated. Source/helper PASS does not resolve historicalUNKNOWN or consumed grants.

## Evidence, NOT_RUN and handoff

Read named r3/06proposal/06contract/producer/role/package-init/test-fixture source and liveAGENTS; bounded epoch/admission source search; finite path absence/ancestor checks. No completed behavior revalidation. Initial combined display truncated; targeted producer-lease/initializer reads supplied boundaries. A guessed06_desktop_agent.md was absent; one finite prompt listing identified06_screenshot_agent.md. No denied/broad history scan.

Pins: r3:84523/2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3;06proposal:12942/d6aaeaff0e493fa7335ceba2e60910e5c632458995304af3d719696213cdd1c7;06contract:25393/166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025;producer:5022/a10789d1cf040fc4c9369638d0acf6855b64d9208e59acffbec26320e1d8fda1; liveAGENTSSHA01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4.

Only this NEW owned MD written. Whole-read/bytes/hash delivered to PM. Implementation/import/test/Python/runtime/probe/native/DB/HTTP/install/ACL/delete/commit/push/deploy NOT_RUN/0; PMshared4/otherrole files unchanged. No new helper/chat/task. Preserve role/requirements/exactpaths/pins/done(mapping)/pending06+08/NOT_RUN/consumedrights/models/originalthread before any MD-first handoff; no parallel writer. Delivery is not06 start/completion.
