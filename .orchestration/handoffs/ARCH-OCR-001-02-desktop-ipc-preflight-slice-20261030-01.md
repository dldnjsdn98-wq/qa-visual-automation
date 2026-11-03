# ARCH-OCR-001 /02 - Desktop initial slice for04

2026-10-30 Asia/Seoul. READY_FOR_PM_FEATURE_ASSIGNMENT, MAPPING_ONLY.
Root C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high, actual unverified; PM Astra/medium. Branch/commit null/null. Original02thread01a06f38-6916-7d00-998d-649ed5482d43; PM01a06f36-8c18-7e01-8783-34f726415b9b.

## Assign one feature: pure IPC envelope preflight/denial

Existing04 can implement and run a short focused test batch for a frontend-owned, effect-free request preflight module. Its concrete behavior rejects malformed/oversized/unknown closed IPC requests before any effect, and recognizes the already specified empty-payload control shapes. No Electron package/launcher/UI lifecycle behavior is implemented in this slice.

Authority: desktop-local-contract-r3 is independently accepted DESIGN_ONLY in PROJECT_STATE desktop_contract_r3_review_20260930 / final_disposition. Current contract84523/SHA2562b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3 matches. Relevant exact requirements:
- docs/architecture/desktop-local-contract-r3.md:63-65: closed versioned envelope, duplicate/unknown fields/action/version/malformed ID denial before effects, default64KiB/depth12; main sender/origin/frame/generation checks remain separate.
- :90-110: normative finite35 action names; app.status/update.status/navigation.initial/lifecycle.requestExit have empty payload. mapping.set alone has256KiB request ceiling; do not erase that exception.
- :205-209: request/cancel/result ownership and INVALID_REQUEST/NOT_SENT meanings; no new public error enum.
- :330-345: desktop runtime/main/preload claims and later execution proof are separate; this proposal claims frontend helper files only.

The10/09 prototype-first policy and10/30 feature-batch/test autonomy govern this NEW source/test unit. Old10/06 firstcut or later whole-Phase3/proof gates do not block it. DB E7 is not its dependency. Completed native/F1/fake policy and06 queue work are not resumed.

## Current gap and exact ownership

Bounded current inventory: no root desktop/, frontend/desktop/ or frontend/electron/; frontend package has Next/React/TypeScript/Vitest, no Electron dependency. rg over current frontend/lib,components,tests found no IPC/Electron/desktop/status-request implementation. Existing api.ts is a direct HTTP web client, not the closed desktop bridge. Existing pending-ocr-request.ts has a private duplicate-key scanner for a DIFFERENT domain recovery payload; preserve it and its completed tests rather than refactor/reopen them.

04 NEW file claims (both absent at inspection):
1. frontend/lib/desktop-ipc-preflight.ts
2. frontend/tests/desktop-ipc-preflight.test.ts

No shared architecture/schema, package/lock/config, existing API/UI source, desktop/main/preload or06 files change. No new task/chat. PM should claim these exact paths for existing04 before implementation and check no other current writer has claimed them.

## Implementation contract and honest partial completion

Export inspectDesktopControlRequest(raw: Uint8Array), with internal discriminated results: denied / outside-this-slice / empty-control-shape. Every result has dispatchAllowed=false. These are internal helper results, NOT a new IPC wire envelope/error schema or permission capability.

Implement:
1. Bound the raw input before decoding: global hard maximum256KiB for inspection, preserve fatal UTF-8 decoding and JSON syntax. Scan raw member tokens/decode keys BEFORE whole-object JSON.parse discards duplicates; reject duplicates at every object level including escaped-equivalent keys. Bound nesting12 (outer object container depth1), scanning braces inside strings correctly; reject malformed/trailing JSON. No stringify/re-encode to estimate the original byte size.
2. Require root object with exactly v/request_id/action/payload, no arrays/null/missing/extra keys. v must be numeric1 without coercion. request_id must at least be a nonempty string with valid Unicode; preserve raw value without trim/casefold/regeneration. action must be one of the exact35 normative names from r3 table; no wildcard, dynamic plugin or TypeScript-only registry inference.
3. Once action is known, enforce its exact request byte cap: mapping.set256KiB, all others64KiB. A syntactically valid mapping.set between64 and256KiB must be outside-this-slice, not incorrectly oversized under a universal64KiB rule. Above256KiB always denied.
4. Only app.status/update.status/navigation.initial/lifecycle.requestExit receive the additional CLOSED empty-object payload check here. Reject null/array/nonempty objects. Other recognized actions return outside-this-slice with dispatchAllowed=false, not a guessed domain payload validator and not an assertion that the action itself is invalid.
5. Nonempty string request_id is only a structural check. The cited r3 section does not settle its exact lexical codec/normal form; do not borrow client_run_id UUIDv4 rules or invent an IPC ID length/version/normalization rule. Even an empty-control-shape retains pending request-ID-codec, sender/origin/frame/generation and admission checks. It is NEVER an accepted/dispatchable request.
6. Any internal denied result uses only the already known INVALID_REQUEST/NOT_SENT meaning if those fields are included; do not invent public codes or form an outbound response with an invalid echoed ID. No raw input/logging, callbacks, fetch/IPC/process/filesystem/storage/env reads or dispatch. Result payload/status schemas remain out of scope.

The35 action identifiers and four empty payloads ARE settled enough to code this boundary now. Exact per-action domain runtime schemas, ID codec and Electron sender gate remain separate unfinished integration; this slice must not manufacture them. Raw UTF-8 fixture input is a pure preflight interface, not a selection/qualification of Electron structured-clone transport.32 pending requests/global byte/copy ledger are real main-owner requirements, not simulated production enforcement by this stateless helper.

## Done and minimum tests

Done means the two NEW files provide actual bounded scanner/shape/denial behavior, a literal finite action registry, no effectful dependencies, and explicit non-dispatchable outputs. No fake app-ready/status, shutdown effect or mock OCR result is presented as real desktop behavior.

Existing04 batch from frontend/:
- npm.cmd test -- tests/desktop-ipc-preflight.test.ts
- npm.cmd run typecheck -- --incremental false

Use existing installed tools, node test environment as in api.test.ts, no package install/build/export/Electron/OS/native/DB/server. No full suite/old tests. If another approved Vitest invocation is active, wait for its confirmed finish; do not overlap/interfere/expand its count. One necessary new fixed-purpose invocation, max2 only if justified by a real correction; retain failures and stop after sufficientPASS. Typecheck is a separate single check; no stale approval/grant reuse. PM handles ordinary test activation under current autonomy, not another general user question.

Minimum cases: valid four empty-control SHAPES with dispatchAllowed=false; exact root closure/version/action/type errors; duplicate raw/escaped keys/nested duplicate and string delimiter cases; invalid UTF-8/truncated/trailing JSON; nesting12/13; exact byte boundaries64KiB/64KiB+1 and mapping.set256KiB/256KiB+1, including multibyte UTF-8 versus JS length; nonstring/empty ID plus malformed-looking or opaque nonempty ID kept pending codec; nonempty payload rejected only in the empty-control branch; other known actions outside-slice; installed fetch/IPC/process/storage tripwires unused. Compare whole internal outcome and preserved request identity, not only absence of a thrown exception.

## True later gates and handoff

PM can now activate existing04 for this one feature+short tests, then08 independently reviews the functional delta. No new broad architecture review loop or Phase3/DB readiness prerequisite is required for these pure files.

Real main/preload/renderer wiring still needs named desktop runtime ownership, request-ID and domain runtime schemas, app://bundle origin/webContents/frame/navigation checks, fixed Electron/runtime/CSP, current ledger/owner lifetime and sender validation. Native process launch, safe status provenance/shutdown, TLS/readiness, export/build/package/OS proof remain separately gated. A helper PASS is not any of those proofs, product/AC acceptance or whole32/global-memory enforcement.

Actual02 work: named docs/source/package/config reads, bounded frontend filename/string inspection, targeted r3 acceptance state and hashes, finite missing-path checks. No tests/import/build/native/DB/HTTP/probe/install/ACL/delete/push. A guessed .orchestration/roles.yaml was absent; no retry/broad history scan followed. Current registry evidence used PROJECT_STATE's explicit r3 adoption plus exact04 role ownership. No06 queue file inspected or claimed.
Package793/d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd; Vitest265/bf3d742a3447fdb1cb11d3864801a52bb0bb1bb95f2257e020ec414d10f8e6b9.

Only this NEW owned MD is written; whole-read/bytes/hash accompany PM delivery. No source activation by02. Keep requirements/paths/pins/done(mapping)/pending04+08/NOT_RUN/old consumed rights/models/originalthread in this checkpoint; any later chat move follows MD-first/single-writer/PM registry procedure.
