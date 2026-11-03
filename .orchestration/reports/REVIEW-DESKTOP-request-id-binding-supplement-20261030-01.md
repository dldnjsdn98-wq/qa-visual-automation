# CONTROL request_id supplement and coupled binding plan — independent08

2026-10-30 / existing ARCH-OCR-001 + FRONTEND-OCR-001 follow-up.
**ACCEPTED_NARROW_CONTRACT_SUPPLEMENT_AND_BINDING_PLAN / required corrections0.**
상/requested gpt-6.1-sol/high, actual unverified; branch/commit null/null.
Root/cwd C:/Dev/qa-visual-automation; source08 01a06d9e-1f60-74e0-b8f2-c5af626c0f32 → PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Review boundary and verdict

Whole-read02 proposal9249/SHA2568da565a5688fe1389cd5fff2b7aae55121cb96ef0de93a8aa8acda25454affd6 matches the exact final input supplied by PM. Current cwd/liveAGENTS checked; both current modules read and ID-related existing test slices/package/r3 correlation/lifetime clauses inspected using named paths only. This is a new narrow decision review, not reconsideration of accepted parser/lease/control-error source or recorded baseline tests.

The proposal can be selected by PM as an internal contract supplement for the unreleased CONTROL IPC representation. **It is not an assertion that r3 already defines a UUIDv4 grammar.** r3's existing malformed-ID/correlation requirement leaves lexical form undecided. Historical r3 and prior partial acceptances remain immutable; this versioned supplement plus explicit PM adoption would provide the future normative rule.

No implementation is accepted or activated by this verdict. No test/typecheck/selector run occurred. Required corrections0 applies to this proposed rule and bounded binding plan only.

## Grammar and correlation

The proposed decoded request_id is exactly36 ASCII characters: lowercase hyphenated UUID version4 and RFC variant, with4 in the version position and8/9/a/b in the variant position. Combining exact string type, length36 and a full ASCII-only match is coherent and rejects uppercase/braces/leading or trailing whitespace/nil/other versions or variants/Unicode lookalikes/wrong types or lengths. Explicit length is necessary alongside a JavaScript end anchor that can otherwise match before a final line terminator.

No trimming/casefold/normalization/repair/regeneration is permitted. JSON escape spelling may differ only when decoded characters are exactly the same canonical value. The response must still equal the active expected ID exactly; two different valid UUIDs do not correlate.

Applying the same outer codec to future success responses and aliases request.cancel target request_id / result.release result_id is consistent with r3's stated lifetime aliases. Those payloads/success schemas/ledger are not implemented in this batch. Snapshot/file handles and business/root/transaction/private-session identities are different contracts and must not be recoded.

Validation of this format neither creates unpredictability nor verifies origin/ownership. Future generation must use a qualified cryptographic UUIDv4 implementation without time/weak-random fallback, but generator implementation, entropy/runtime qualification and global registry/replay ownership are explicitly outside this source claim.

## Compatibility evidence and exact semantic delta

Current request preflight structurally admits arbitrary nonempty scalar-valid Unicode IDs and keeps request-id-codec pending. Current control-error inspector accepts any nonempty valid-Unicode expected string and compares it exactly. Existing tests intentionally exercise whitespace/NUL/non-UUID/mixed Unicode/long strings as structurally accepted. That is the earlier deliberately partial contract, not proof that deployed consumers need those forms forever.

The named inspected modules are pure helper exports, the tests are local synthetic callers, and the supplied frontend package is private Next/React/Vitest with no Electron dependency.02's source inspection reports no deployed external IPC/persisted control-ID binding. No such consumer or persisted compatibility obligation is evidenced by the named inputs reviewed here. This is sufficient to treat the change as a PM internal implementation choice in this limited source stage, **not a project-wide proof that no external caller can exist**.

If a real external consumer, persisted CONTROL correlation ID or live unresolved request using the old representation is discovered before integration, that concrete compatibility case requires separate disposition. This acceptance does not permit silent migration, rewriting pending intents, translating old IDs to new ones or resolving uncertainty by new-ID retry. Persisted client_upload_id/client_run_id and raw immutable payload/business identities remain unchanged.

The post-adoption source will intentionally reject old opaque-positive CONTROL fixtures; historical129/144/type acceptance stays valid for the old source/partial scope. It must not be relabeled a failure or used to claim the future source already passes. User-facing/persisted QA schemas, security/install settings and actual admission remain outside the change.

## Coupled implementation plan

The exact claim is four existing files plus one new test:
- frontend/lib/desktop-ipc-preflight.ts exports isDesktopRequestId(value:unknown), uses it on the actual decoded request path and removes ONLY request-id-codec from pendingChecks.
- frontend/lib/desktop-control-error.ts imports that same predicate for expectedRequestId and retains strict echoed equality. The existing message Unicode validation still serves safe_message and must not be weakened when ID rules change.
- frontend/tests/desktop-ipc-preflight.test.ts and frontend/tests/desktop-control-error.test.ts adjust canonical base fixtures and ID-specific expectations.
- NEW frontend/tests/desktop-request-id-binding.test.ts directly exercises cross-module use.

This import direction is pure and acyclic in the inspected current source. It is a connected change to actual exported inspectors, not a third unused production helper. Do not copy another regex into the error module, extract accepted scanners or invent success/domain payload schemas.

After a valid codec, dispatchAllowed remains false. sender-origin-frame-generation/admission remain pending, and outside-this-slice keeps domain-payload-schema. Control error UNKNOWN/retryable/frozen DTO/unusable semantics and byte/depth/message/code limits are unaffected. A malformed/mismatched error never becomes NOT_SENT/success or resend permission.

Only source review of the future implementation can establish that both actual paths call the predicate. Testing an exported function alone is insufficient.

## Focused verification plan and selector

Proposed exact command after separate PM source/test activation, cwd C:/Dev/qa-visual-automation/frontend:
npm.cmd test -- tests/desktop-request-id-binding.test.ts tests/desktop-ipc-preflight.test.ts tests/desktop-control-error.test.ts --testNamePattern "desktop request-id binding"
Separate npm.cmd run typecheck -- --incremental false.

The selector is viable if all new codec/coupling and changed ID-behavior tests have that exact title prefix in their full Vitest name. Include canonical valid ID through request→same-ID error, different valid ID rejection, wrong types/length/case/braces/version/variant/nil/Unicode lookalikes/UUID+newline, escaped canonical decoded identity, no normalization, remaining pending labels/dispatchfalse and unchanged UNKNOWN/retryable/no effects. No random generator calls are needed.

The new binding test is absent now and current ID test names do not have this prefix. Therefore **actual inclusion/selected counts are not yet verified**. The proposal expressly requires the grouping in the forthcoming patch; current lack of tests is not a defect in this design-only submission. Future source/result review must correlate changed ID groups with selected executed names/counts and retain skipped unchanged cases as NOT_RUN. Do not relabel an entire old suite with the prefix just to run unchanged baseline cases, or claim all273 old cases reran.

Existing positive helpers currently use opaque Unicode or literal id, including raw escape and size/depth probes. After the new rule, valid non-ID/parser probes must use a canonical ID so early ID rejection cannot make their assertions vacuous. Preserve their original boundary meaning: UTF-8 byte-versus-string-length assertions may need their multibyte content in an otherwise permitted field/payload rather than a now-invalid Unicode ID. This is the proposal's existing instruction to preserve unrelated assertions, not a new broad test assignment. Such unchanged behavior is not promoted to fresh PASS by a filtered run that skips it.

One necessary fixed-purpose invocation/max2 only after a meaningful correction and first sufficientPASS stop, one separate typecheck remain PM exact activation matters. This report does not spend/reissue old cycles or activate them. No dry-run collection, node/test import or testNamePattern execution was performed.

## Reviewed pins and performed operations

| Named input | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/handoffs/ARCH-OCR-001-02-desktop-request-id-binding-20261030-01.md |9249|8da565a5688fe1389cd5fff2b7aae55121cb96ef0de93a8aa8acda25454affd6|
| frontend/lib/desktop-ipc-preflight.ts |5506|57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec|
| frontend/lib/desktop-control-error.ts |5714|2993e3610a834dd343cbe6b44c8011911e91981f27a0db8782ce45f9d3254b4a|
| frontend/tests/desktop-ipc-preflight.test.ts |10212|a9e42043e11e3aa74ecc8f5f23d3956d406752d4bf1eae07f5f2625967cc2b5a|
| frontend/tests/desktop-control-error.test.ts |14249|b9726cafbc8c4ae585c5fcb1e31bd6b0df05bf13972f26f44fc6c93f6c3f4193|

Only named docs/source/test text/metadata/hash/existence reads and own NEW review pair writes. Existing four files unchanged and new binding test still absent at review. No broad directory search, Backend denied-temp access, permission investigation or old output audit. Actual never context: sandbox_permissions omitted; no ACL/settings/escalation/bypass request.

## Next PM and residual gates

PM may internally adopt/select this exact supplement before04 uses it as a source requirement, preserve existing bytes, claim the exact4+1 paths and separately activate one coupled implementation/short test batch. PM adoption, source implementation, actual selected tests and source/result acceptance are distinct. No new general user approval question is needed on the current limited evidence; verified external/persisted compatibility cases remain a separate product decision.

This verdict is a contract/binding-plan acceptance, **not implementation or test PASS**. No production source changed, no tests/typecheck/build/browser/runtime/DB/native/HTTP/permission delegation/install/ACL/delete/commit/push executed; no shared4/master/other-role modification. Own NEW report/handoff only. No generator, new production helper, success/domain/action implementation, actual main/preload/renderer routing, sender/admission/ledger/B/P/global-drain authority is activated.
Prior completed source reviews and E7/DBclosureUNKNOWN/actual02 NOT_AUTHORIZED/Phase3 BLOCKED/historical consumed rights are preserved. No new chat/task or duplicate work. PM handles contract adoption and next owner handoff.

