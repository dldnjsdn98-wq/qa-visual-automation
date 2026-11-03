# REVIEW-OCR-001 / 08 — binding/closure design delta

2026-10-30 Asia/Seoul. **CHANGES_REQUESTED — DESIGN_ONLY**.

The proposed four-file source/fake slice is appropriately limited and preserves the historical closure block. Two binding-local contracts need clarification before03 activation: ownership of callback completion and one-shot finalization. This is a review of the new design against existing interfaces, not a reopening of accepted r1/r2 source/fake behavior or a claim of a live defect.

Existing task REVIEW-OCR-001 / independent08. Difficulty high (cross-thread callbacks, ownership and unconfirmed termination); requested gpt-6.1-sol/high, actual unverified. PM Astra/medium. Branch/commit null/null. Root C:/Dev/qa-visual-automation. Current exact PM design-review dispatch is the authority; PM alone writes shared4 or activates implementation. No implementation or runtime work is authorized by this verdict.

## Inputs and review boundary

Whole-read architecture submission:

| Path relative to C:/Dev/qa-visual-automation | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/ARCH-OCR-001-02-api-ready-binding-closure-delta-20261025-01.md |10523|81a38df820f8b4c38e82daa8df8f497abd8aa58feb339a86f7d57baf66a35472|
| .orchestration/handoffs/ARCH-OCR-001-02-api-ready-binding-closure-delta-20261025-01.md |4237|664ca3572a97c47e22b93a283a7cefb96309c0f5ae808d6168f7eacdeb286c03|

The input filename retains its10/25 revision identifier; its completion and this review are10/30. Relevant static interfaces were read at:

- backend/dev/isolated-db/api-ready-observation-20261025-01/ready.py:156–387 — gate mark/active/snapshot/connect/close/checkin/SQL/outer cleanup.
- backend/dev/isolated-db/api-ready-20261023-01/ready.py:76–89,159–225,241–324 — legacy RequestGate/observe, registration and orchestration boundaries. No import or run().
- backend/dev/isolated-db/api-ready-observation-20261025-r2/ready.py:6–12 — explicit r1 dependency and decision exports. Its accepted behavior is reused, not re-reviewed.
- backend/dev/isolated-db/api-ready-20261023-01/check.ps1:49 — immutable predecessor rejection.

Live AGENTS (including the10/30 long-chat handoff procedure),08 role and handoff template were read. Bounded relevant entries in PROJECT_STATE.yaml/TASKS.yaml/ACCEPTANCE.yaml/DECISIONS.md agree that this design review is dispatched and not completed. No broad inventory, past MCP diagnosis, failed twelve-file pin bundle or historical denied-directory retry was performed.

## BIND-CALLBACK-01 — OPEN / P1: correlate completion with the operation that owns busy

Design report lines32–35 map cursor/error callbacks to gate.sql()/gate.sql_finished(), with one checkout latch and same-lock field updates. Line58 asks for late-callback tests. This does not yet specify which callback may release which in-flight reservation.

The reused gate has one _busy bit covering connector, verification/handoff, SQL and disposal. Its sql_finished() at r1 ready.py:346–350 unconditionally clears that bit; it takes no raw/operation token. A failed sql() at337–344 can reject a second or mismatched callback while leaving an earlier operation busy. checked_in()329–335 and outer_cleanup()352–365 subsequently rely on that bit. A lock makes each update atomic but cannot establish completion ownership.

Static interleaving permitted by the proposed direct mapping (NOT_RUN): operationA has reserved busy; a second/mismatched before-cursor event is rejected; an error handler for that rejected operation calls sql_finished(failed=True) and clears A's busy. If request activity ends and a later checkin arrives, the adapter could expose a disposable state while A has not completed. Similarly, an uncorrelated error/late after event must not release a connect/verify/dispose reservation. This is a missing adapter guarantee, not proof that this sequence occurred in actual01 or that the inert gate's previous tests failed.

Required design delta, within runtime-binding.py:

1. Define binding-local operation identity/phase (and generation or equivalent correlation), including raw/connection identity and whether the matching before-callback successfully reserved SQL ownership. Only that completion/error may call sql_finished(). A rejected, duplicate, stale or non-SQL callback must not clear someone else's busy state or mark checkin/closure safe.
2. Define error routing for connect/proof/handoff, SQL and disposal phases. An uncorrelated lifecycle/error observation may latch failure/UNKNOWN under the same lock; it must not invent a DB diagnosis, overwrite the first DB failure or release unrelated work.
3. State how the SQL callback passes actual raw/many/read-only eligibility into gate.sql(), and how checkout/checkin ownership remains correlated. No default allowed=True/many=False substitution for observed callback arguments. Preserve the retained bounded read-only statement contract.
4. Reserve/check binding-local state under the existing lock, release it before invoking lock-taking base methods or foreign code, and revalidate ownership when publishing. No nested acquisition of the nonreentrant lock and no r1 source edit are required.

Minimum new fake criterion: drive the installed adapter callbacks through rejected-before/error, duplicate/late-after and mismatched-checkin interleavings while another operation remains pending. Assert the earlier reservation is retained, cleanup is deferred/UNKNOWN, no foreign close/dispose occurs and the first failure is preserved. Include a normal matched before/after and a genuine matched SQL error. Deterministic injected callbacks suffice; no real DB/thread/HTTP probe is requested.

## BIND-FINISH-01 — OPEN / P2: make finalization and disposal attempts one-shot

Design report line36 prescribes outer_cleanup(dispose), wire and r2 decisions, with no second speculative close/dispose. It does not assign a binding-local finalization/dispose-attempt reservation or specify repeated finish behavior. The reused primitive is not itself an idempotent finalizer.

Static trace (NOT_RUN): after normal managed checkin, _active/_busy=false and close_attempts=0. outer_cleanup()352–387 calls dispose, observes raw.closed and resets busy. A second call still has managed/checkin state and close_attempts=0; it can call dispose again. close_attempts protects explicit owner close and must not be repurposed as a disposal count. Merely delegating finish to this primitive does not implement the design's no-second-dispose condition.

Required design delta, within the same new binding:

1. Specify finalization ownership and a monotonic attempt/result state reserved before foreign disposal. A repeated/reentrant finish must not trigger another dispose or explicit close. Preserve the distinct explicit-close and managed-dispose meanings without adding keys to protocol53 or modifying the accepted r1 primitive.
2. Define repeat/late/error behavior for successful, raised, busy/deferred and no-valid-snapshot outcomes. No implicit retry or reinterpretation of UNKNOWN as completion. If a binding-local result is reused, it must be an already published immutable result, not a fabricated authoritative53-key snapshot after lock failure.
3. Map final record responsibilities explicitly: legacy observe does not close the injected listener, set listener_closed or choose COMPLETE; those occur in original run():314–318, which is excluded. The new adapter/owner boundary must state which verified observations set listener/storage/setup flags and COMPLETE, keeping unobserved fields false/UNKNOWN. A fake must not fill them with constants merely to obtain a positive53-key result.

Minimum new fake criterion: repeated finish after success, failure and deferred/UNKNOWN, plus reentry during dispose; count foreign disposal/close attempts and compare complete public outcomes. Cover listener-close observation failure and final-stage selection. These are new glue cases, not reruns of closed snapshot/once-close/exit suites.

## Feasibility and exact03 scope after correction

The following choices are sound and do not require expanding the four-file plan:

- Explicitly load the pinned r1 ConnectionGate because r2 exports decisions, not the gate; retain r2 protocol2,53-key record/strict transport/wire decisions and child/health/lifecycle meanings.
- Adapt legacy RequestGate's .active assignment to the gate's active(bool) method rather than overwriting that method. Use a bounded mapping/property adapter for lifecycle/request fields, including a locked non-DB failure latch; never expose an unlocked authoritative dict or mutate a detached snapshot.
- Keep real imports and old run() out of the new module's definitions. An injected event API/engine and injected app/socket/server interfaces can be exercised with fakes. Any need to broaden legacy observe reuse must be reported as a precise interface conflict.
- Keep parent resolution on r2; do not feed protocol2 to the old protocol1 resolver. Preserve actual outer exit, wrapper decision and native exit separately. A fabricated exit adapter is not historical -Command proof or permission to generalize the closed no-native fixture.

After02 supplies the two small contract corrections and matching review/PM adoption, proposed03 ownership remains ONLY:

1. backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py
2. backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1
3. tests/backend/test_prototype_ready_runtime_binding_delta.py
4. backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1
5. Own new source/evidence report/handoff; bind dependencies in NEW evidence, preserving old pins/results.

No04/05 changes, accepted-source edits, old manifest regeneration, general launcher or actual entry. No03 activation follows this review's delivery alone. Future fake execution still needs PM's exact activation with fixed input/payload/environment/process/count/result/termination bounds; a maximum of2 is a ceiling, not authority to rerun unchanged sufficient PASS.

Minimal future validation must exercise actual new callback/record/parent glue, including both findings' cases, target rejection before connector, connector-no-handle UNKNOWN, returned-handle failure/first-latch/once-close mapping, normal checkin/SQL and full/partial/UNKNOWN protocol2 parent outcomes. For legacy observe's internal asyncio server/client operations, specify a scoped fake I/O/server seam or equivalent deterministic harness so network tripwires remain active. Do not bypass the new callbacks with prefilled final records. This is a testability condition within the fixed fake scope, not a new network/driver permission. One fixed project pytest child plus pure in-process PS assertions is sufficient in principle; no old matrices or nine exit processes are needed.

## Historical closure and policy assessment

The closure section, report64–78, is consistent with retained check49. actual01 remains consumed with connect_attempts1, physical0, closedfalse and DB completion UNKNOWN. physical0 means no normally returned handle observation; it does not establish no authentication/network/DB contact. Parent exit/drain, engine.dispose, elapsed time, absent logs or fake PASS do not establish past attributable handle closure or global/server quiescence.

check49 has no supplemental-evidence input, and its rejected immutable predecessor cannot become safe because a new adapter/path or a current session observation exists. No live collector is necessary for this source/fake work. Retaining actual02 NOT_AUTHORIZED/readinessFAIL/finalPhase3BLOCKED is correct. A different treatment of irrecoverable historical UNKNOWN would need a separate exact policy decision and independent review; this review proposes none and does not ask to reactivate consumed grants.

## Actual checks, pins and NOT_RUN

PASS: full design report/handoff read; targeted current source-interface reads; live operating/role/template and bounded shared4 reads; own destination absence. Command b78e96 completed0 with7 targeted expected size/hash/full-ancestor nonreparse matches: architecture pair, accepted08 r2 pair, r1 gate, r2 decision module and oldcheck49. This checks dependency identity, not a new r2 acceptance review. No tests were run to produce either static trace above.

Additional current read-source pins (no new claim about all historical files): AGENTS.md26260/d3e029a6eb589fd91cdf8e90f0e87471d6bd1f7c69e741b640f1e201072d0e73;08role2740/28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951; original ready.py20252/d10a2efa22b1cc1c7e3c295e39491a77472a8dd8bab2812fc0bd924564be01fe. Accepted08 r2 pair remains14274/eb306ec770f74d977951b73ec05e44cbe68a49baea0ed4acd5cd92c638882913 and5265/a0dae524e5447e1b7ae24b00d0770de32456f362e246612a75ee7dec44deda51. r1 gate17566/757d0f35144e3bafb4f09bdb753e1086afcb8d79e443f558fab7f0e83894ed5b; r2 ready3437/e3dd336d8901e46cb455511de18478e5ee88cb85263275862f039d23901aae25; check7004/3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e.

NOT_RUN: implementation, module import/compile/evaluation, product parsers, tests/pytest/fixtures, Python/native/HTTP/DB/OCR, credentials read/stat/hash/decrypt, host/Docker/process probes, actual02 or old grants. No installation/settings/ACL/security/deletion/commit/push/deploy. Only this NEW own report/handoff are written; shared4/other-role/history unchanged. Own final whole-read/UTF8/bytes/hash are supplied in the PM handoff message.

## Next action and context checkpoint

PM routes the two targeted contract amendments to existing02; matching small delta review then PM exact03 activation, not a general architecture rewrite. Source/fake completion remains separate from ACT01-CLOSE(UNKNOWN), CALLER-REAL(unproven) and Phase3 product acceptance. No user product decision is required for these binding-local corrections.

Original reviewer thread01a06d9e-1f60-74e0-b8f2-c5af626c0f32; PM thread01a06f36-8c18-7e01-8783-34f726415b9b. Current work ends with this pair/PM delivery; next owner is PM/02. The10/30 long-chat rule is retained: if later continuation needs a new chat, first update/read the owned MD with exact remaining scope/pins/NOT_RUN/consumed authority, stop the original writer at a safe boundary and coordinate registry updates through PM. No successor chat or simultaneous writer is needed for this completed review.
