# ARCH-OCR-001 /02 - connect existing Desktop inspectors through one request-ID contract

2026-10-30 Asia/Seoul. READY_FOR_PM_NARROW_CONTRACT_DECISION, not implementation/runtime activation.
Root/cwd C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Branch/commit null/null. Original02thread01a06f38-6916-7d00-998d-649ed5482d43; PM01a06f36-8c18-7e01-8783-34f726415b9b.

## One recommendation

Settle the IPC request-ID codec, then wire that ONE rule into BOTH existing request-preflight and control-error paths. Do not add another independently unused helper/module.04 owns the existing frontend paths; no B/P runtime owner is required for this source dependency.

Why this is the smallest connected change: inspectDesktopControlRequest currently accepts arbitrary nonempty Unicode IDs and returns pendingChecks containing request-id-codec. inspectDesktopControlError independently accepts any nonempty Unicode expectedRequestId and compares it exactly. Their accepted partial scopes intentionally leave this same dependency unresolved. Binding them closes one real shared-code requirement while leaving sender/admission/domain gates explicit.

B/P authority is a larger dependency: concrete bootstrap/capture source owners, authenticated lease/session issuer/representation, root/epoch/admission-generation and frozen-set digest/canonicalization/linearization remain unspecified.06 lease memory state is not any of those. Do not invent them or wire a bool as authority to justify a producer integration now. Other31 domain/success schemas remain unqualified; do not select one without its specific source schema/owner contract.

Reuse accepted04 request129PASS/controlerror144PASS+typePASS and06 checkpoint/lease61PASS as historical source/result acceptance. No completed parser/control/lease redesign or unchanged test replay.

## Proposed exact contract supplement - NOT yet adopted

r3 section4:65 requires malformed IDs denied and exact request/response correlation, but does NOT specify this grammar. The following is an engineering proposal for narrow08 review/PM selection, not a claim r3 already chose UUIDv4:

1. For renderer/preload CONTROL IPC request_id, the decoded string is EXACTLY36 ASCII characters, lowercase hyphenated UUID version4/RFC variant:
xxxxxxxx-xxxx-4xxx-[89ab]xxx-xxxxxxxxxxxx, every x in0-9a-f.
Require length36 AND whole-string match; do not let a regex final-newline anchor loophole accept a37-character value.
2. Reject uppercase, braces, whitespace, nil, other versions/variants, Unicode lookalikes, wrong type and length. Never trim/lowercase/normalize or regenerate invalid IDs. JSON escape spelling may differ if it decodes to the exact same canonical string; compare decoded values exactly.
3. The same rule governs outer error/success response IDs; response still must equal the exact active expected ID. Future request.cancel target IDs and result.release IDs alias an IPC request ID and must use the same codec when those action payloads are implemented. No new lifetime action or ledger is introduced now.
4. Correlation identity is NOT business idempotency/authentication. Keep client_upload_id/client_run_id/root/transaction IDs, opaque snapshot/file handles, private B/P session nonce/digest and persisted domain data unchanged. No newID retry/migration or rewrite of pending intents.
5. This batch defines validation only. Future runtime request construction must use qualified cryptographic UUIDv4 generation and existing correlation/owner lifetime; no weak/random/time fallback. It adds no generator/transport/global ID registry now.
6. Passing this codec removes ONLY request-id-codec from pendingChecks. dispatchAllowed stays false; sender-origin-frame-generation/admission stay pending; outside-slice actions also keep domain-payload-schema. Error UNKNOWN/retryable and unusable-response semantics remain unchanged.

PM internal decision: choose this concrete private/unreleased IPC representation and exact04 source claims. It changes no user-facing feature, persisted QA schema, install/security configuration or actual admission, so no new general user question is needed. Actual product scope decisions would arise only if existing external IPC consumers or persisted control-ID compatibility must be supported; no such deployed binding was found in the inspected source. Do not silently add a migration to make this choice fit.

This handoff is the versioned proposal; original r3 and prior acceptance remain immutable.08 should review ONLY compatibility of this codec/correlation rule and the limited binding plan. PM must explicitly adopt/select it before04 uses it as a normative source requirement. Do not reopen the whole r3 contract.

## Exact04 coupled source/test scope after that decision

Existing files:
- frontend/lib/desktop-ipc-preflight.ts: export isDesktopRequestId(value:unknown) implementing the one codec; use it on the current parsed request path; remove ONLY the now-fulfilled pending label.
- frontend/lib/desktop-control-error.ts: import/use that SAME export for expected ID, retain existing exact response equality. No copied second codec, new raw parser, response schema or outcome behavior.
- frontend/tests/desktop-ipc-preflight.test.ts
- frontend/tests/desktop-control-error.test.ts

NEW:
- frontend/tests/desktop-request-id-binding.test.ts

No new production helper. Existing module import is pure and acyclic; do not extract/rewrite their accepted JSON scanners, action/code tables, byte/depth/message limits, readonly DTOs or side-effect boundaries.04 preserves exact before bytes in its new evidence before modifying source/fixtures. Old acceptance is not relabeled FAIL; it proved the old deliberately partial version.

Existing tests need only ID fixtures/ID-specific assertions adjusted to the NEW decision (valid canonical fixture IDs; earlier opaque-positive cases become new codec denials). Preserve their unrelated parser assertions; no weakening to conceal breakage. Record this exact semantic delta rather than rerunning/redeclaring the old129/144 baseline.

## Done and focused new verification

Done = the existing request and error inspection paths call the same predicate, not just a standalone exported function. A canonical request yields its preserved ID -> error with that same ID validates; different canonical ID is unusable. Invalid codec input is denied on request and expected-error paths. Required pending markers/dispatchfalse and UNKNOWN semantics remain.

New/changed ID cases are grouped under the exact test name prefix desktop request-id binding. Include all invalid classes above, version/variant edges, UUID ending plus newline, escaped canonical ID, rejection without normalization, cross-module same/different ID, and all remaining pending markers/no effects. Use fixed fixtures, no random/native/generator call.

After exact04 source/test activation, frontend cwd:
~~~text
npm.cmd test -- tests/desktop-request-id-binding.test.ts tests/desktop-ipc-preflight.test.ts tests/desktop-control-error.test.ts --testNamePattern "desktop request-id binding"
npm.cmd run typecheck -- --incremental false
~~~
Run only the NEW codec/coupling and changed ID cases, not the unchanged whole request/error suites. Report skipped old cases as NOT_RUN, not newPASS. One necessary invocation/max2 only for a meaningful correction, stop on sufficientPASS; one typecheck. Existing tools/no install/build/Electron/OS/HTTP/DB. Exact source/env/result/termination evidence still belongs to04/PM test activation.

Sequence: PM narrow codec proposal ->08 independent supplement/binding review ->PM choice/file claims ->04 one coupled implementation+short test batch ->08 minimal source/result review. No repeated approval/document cycle for each small source edit. Actual Desktop routing/main/preload/private IPC remains separately blocked; this closes only its shared request-ID dependency.

## Current checks, residuals and checkpoint

Current root verified. Read liveAGENTS/02/04, accepted control-error handoff, two current modules, bounded ID-fixture lines and r3 sections3/4/8. No test/results re-audit or execution. NEW test/handoff absent at inspection; finite output ancestors nonreparse. Own NEW handoff only; product/architecture/shared4/other-role files unchanged.

Pins: r3:84523/2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3; preflight:5506/57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec; controlerror:5714/2993e3610a834dd343cbe6b44c8011911e91981f27a0db8782ce45f9d3254b4a; accepted08error handoff2833/218324089eed75e99c22ffb3d1d9417f21d669e290cacd6b89ef99bbe3a1cb71. LiveAGENTSSHA01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4.

No implementation/import/test/runtime/process/DB/native/actual admission/probe/install/ACL/delete/commit/push. sandbox_permissions omitted; no setting change or permission bypass/retry. E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED and consumed rights persist. No new chat/helper/task. Whole-read/bytes/hash go to PM; role/requirements/paths/pins/done(proposal)/pending08+PM+04/NOT_RUN/model/originalthread are the MD-first checkpoint. Delivery is not contract adoption or04 start/completion.

