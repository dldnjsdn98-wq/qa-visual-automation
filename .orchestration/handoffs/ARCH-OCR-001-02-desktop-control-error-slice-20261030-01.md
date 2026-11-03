# ARCH-OCR-001 /02 - next Desktop feature: closed control-error inspection

2026-10-30 Asia/Seoul. READY_FOR_PM_FEATURE_ASSIGNMENT, MAPPING_ONLY.
Root/cwd C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Branch/commit null/null.
Original02thread01a06f38-6916-7d00-998d-649ed5482d43; PM01a06f36-8c18-7e01-8783-34f726415b9b.

Select04's pure Desktop CONTROL ERROR RESPONSE inspector as one new implementation+short-test batch. No runtime/admission/DB authority is activated by this mapping.

## Why this unit is ready

Reuse06 lease61PASS/08 ACCEPTED_SOURCE_AND_RECORDED_MEMORY_RESULT requiredfix0 and04 preflight129PASS/08 ACCEPTED_PARTIAL_PURE_PREFLIGHT_AND_RECORDED_RESULTS. No old test/review replay. Accepted source remains unchanged.

B/P live integration still needs concrete bootstrap/capture owners, private lease issuer/representation, root/session/epoch/admission-generation binding and frozen-set digest/canonicalization. The memory ledger does not settle them.04 request preflight intentionally leaves request-ID codec, sender checks and other31 domain schemas pending; do not invent those next.

The negative CONTROL response is already closed by accepted r3:
- docs/architecture/desktop-local-contract-r3.md:65 exact response {v:1,request_id,ok:false,error:{code,retryable,outcome,safe_message}}, outcome NOT_SENT|REJECTED|UNKNOWN; duplicate/unknown fields invalid.
- :171 safe broker-selected message<=1024 UTF-8 bytes, total public error envelope<=8KiB; malformed response cannot prove noncommit or permit new-ID mutation retry.
- :312 exact17 public CONTROL error codes; HTTP/domain codes retain their separate contract. No new enum or private IPC is required to implement this inspector.
Existing frontend/lib/desktop-ipc-preflight.ts exports request inspection only; no control-error inspector or safe_message handling was found in bounded frontend/lib/tests search. Existing ApiError is the different Backend HTTP envelope and stays unchanged.

##04 exact NEW claims

- frontend/lib/desktop-control-error.ts
- frontend/tests/desktop-control-error.test.ts

Both absent. PM checks/claims them for existing04 before feature activation. No completed preflight source/test edits, helper extraction/refactor, API/UI wiring, package/config changes,06/07/bootstrap files or shared4 writes.

Proposed inspectDesktopControlError(raw: Uint8Array, expectedRequestId: string):
1. Reject raw>8192 BEFORE decode; fatal UTF-8; duplicate decoded keys at all object levels and JSON syntax/depth<=12 before whole-object parse loses duplicates. No truncation/prefix parse. Implement only this bounded response path; do not modify or use a request-preflight denial as proof of response validity.
2. Root has exactly v/request_id/ok/error; v numeric1, ok literalfalse. error is a nonnull/nonarray object with EXACT code/retryable/outcome/safe_message.
3. request_id equals the supplied expected nonempty valid-Unicode string EXACTLY; no trim/casefold/new ID or guessed UUID codec. Correlation is settled without claiming that the sender's ID codec is qualified.
4. code is one of r3 section9's17 CONTROL codes; retryable exactbool; outcome exact3 enum. safe_message valid Unicode and<=1024 UTF-8 bytes, preserved exactly. Do not accept generic HTTP/domain error codes, unknown/extra fields or coercions.
5. Return a detached readonly internal validated-control-error DTO or unusable-control-error discriminator. These are helper outcomes, not a new wire/public enum. Neither starts effects, sends responses, logs raw data, retries or changes admission/operation state.
6. Preserve UNKNOWN, retryable and all valid fields; do not reinterpret retryable=true as automatic resend permission. Malformed/mismatched responses return unusable, NEVER synthesize NOT_SENT/success or a new request identity. Caller must retain existing post-send mutation uncertainty/reconciliation.
7. Validation establishes closed shape/correlation/limits only. It does not prove sender authenticity, actual request outcome, secret redaction inside otherwise valid text or dispatch authority; trusted broker safe-message selection and later sender/ledger integration remain mandatory.

No success-result/action schemas are invented. This feature is distinct from the accepted REQUEST preflight; it does not upgrade its dispatchAllowed=false.

## Done, short tests and next owner

Done = actual pure module behavior plus focused tests of its negative-response path; no network/runtime fixture. Test all17 codes/three outcomes/booleans, wrong version/ok/missing/extra/root/error fields, wrong ID and identity-preservation, raw/escaped duplicate keys, malformed UTF-8/JSON/depth,8192/8193 envelope bytes,1024/1025 message UTF-8 bytes with multibyte text, unknown/domain-only codes, immutable outputs and zero IO/log/retry side effects. A genuine UNKNOWN error remains UNKNOWN; unusable after-send errors never manufacture NOT_SENT.

Existing04, cwd frontend:
npm.cmd test -- tests/desktop-control-error.test.ts
npm.cmd run typecheck -- --incremental false

Use existing node/Vitest tools, no dependencies/build/export/Electron install/OS/DB/native. One necessary fixed-purpose test invocation, max2 only for a justified correction, stop on sufficientPASS; single typecheck. No old preflight/checkpoint/lease or full-suite replay; confirm no active test overlap. PM ordinary test decisions remain internal under liveAGENTS.

Sequence: PM exact04 feature+test activation ->08 minimum independent new-delta review ->PM scoped adoption. Source batch requires neither B/P assignment nor DB E7/fullPhase3/native gates; actual Desktop routing still requires them where applicable. No new task/chat/helper. UI/HTTP/error-rendering and main/preload integration are separate future claims.

## Checks and handoff state

02 read accepted06/04 handoffs, current request module and targeted r3 paragraphs; no raw original-test audit or completed acceptance reconsideration. Bounded filename/string search found no selected implementation; finite destinations absent/ancestor nonreparse. Test/import/runtime/HTTPDB/native/probe/install/ACL/delete/commit/push NOT_RUN/0. E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED unchanged. Only this NEW narrow handoff written; product/shared4/prior files unchanged.

Pins: r3:84523/2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3; requestpreflight:5506/57193d96c53ddfa4eb2ba8b889604f0242f2c8f8e57593dbdf248e99d9e4e4ec; accepted06handoff:3081/499d2283f7209923d5ba36232ea95b1b65a3b41534722e13d6674dc4c34d6cad; accepted04handoff:2614/6af1cf7d6018cf6169ef7bb6a54b00d0dac75588b43c93b9457938035afc0785. LiveAGENTSSHA01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4.

Whole-read/bytes/hash go to PM. Role/requirements/paths/pins/done(mapping)/pending04+08/NOT_RUN/unknown+consumed rights/models/originalthread are the MD-first checkpoint. Delivery is not04 start/completion or actual activation.

