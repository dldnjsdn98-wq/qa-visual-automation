# ARCH-OCR-001/02 — Electron sender API feasibility supplement

- Date/access date: 2026-10-30 Asia/Seoul.
- Role/source thread: 02 / 01a06f38-6916-7d00-998d-649ed5482d43.
- PM recipient: 01a06f36-8c18-7e01-8783-34f726415b9b.
- Requested model: gpt-6.1-sol/high; actual: unverified.
- Branch/commit: null/null (Git not inspected or changed).
- Status: API evidence preparation complete; implementation NOT_READY; independent08 review and PM adoption pending.
- Scope: own NEW handoff only. Previous mapping was completed with no pending own write/test; this is the new bounded preparation. No process/host inspection used to establish task-level idle.

## Recommendation

Recommend exact Electron **45.1.0** as the review candidate, not an installed or adopted dependency. Official release page calls it latest stable, released 2026-10-27, Chromium 156.0.8078.49 / Node 24.22.1 [S1]. Official schedule places major45 in the supported stable set, with tentative EOL 2027-04-27 [S2]. This is a dated recommendation; later dependency activation must recheck support/security updates rather than silently follow a range. No binary/ABI/runtime qualification is implied.

The inspected versioned APIs provide main-owned window/frame/origin observations and lifecycle hooks. They do **not supply sufficient evidence here for the complete per-document delivery guarantee** required by the existing r3 sender-origin-frame-generation gate. Keep that gate UNKNOWN/deny. Do not remove pending or activate a standalone matcher.

Exactly one unresolved API proof condition, D1:

> For every initial registration and subsequent request, privileged transport must bind delivery to its originating document incarnation and prevent any old-document queued delivery from being attributed to a newly armed document after same-origin navigation, including teardown/re-registration races.

This review did not prove D1 for invoke/senderFrame, frame.ipc, or MessagePortMain. This is a bounded evidence limitation, not a claim that Electron is globally incapable, that a vulnerability has been demonstrated, or that an installed binary has failed. No user permission or platform question is needed to preserve UNKNOWN.

04 separately owns startup/build/package file selection. This document selects no competing startup files and grants no product implementation authority. PM has assigned existing04 the narrow main/preload source-owner responsibility, with creation still gated by exact scope and08 review.

## Named local inputs

Root: C:/Dev/qa-visual-automation.

| Input | bytes | SHA256 |
| --- | ---: | --- |
| AGENTS.md | 35926 | 01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4 |
| docs/prompts/02_architect.md | 2679 | d33b2969a4bc38830f5b7c064643476dc014822306c95372bace810f165de8d9 |
| .orchestration/handoffs/PM-desktop-sender-preparation-20261030-01.md | 2637 | b7340606badea3c1f6f7c39148ffd1cec0b832e79c6934f5c9a88a59e47aa574 |
| .orchestration/handoffs/ARCH-OCR-001-02-desktop-sender-boundary-20261030-01.md | 11202 | e1621df9a0b98c1576d0c60682bb276e9e389d423042e3f19b34b744b5176795 |

The prior mapping pins the existing preflight and r3 contract; their accepted scope is reused, not rewritten. No new acceptance IDs or phase promotion are asserted.

## Evidence ledger: guarantee, observation, inference

All API/source URLs below are official electron/electron **v45.1.0** tag content, except dated release/support pages. Tag URLs give version-specific evidence, not a locally verified commit or binary digest. No latest/main documentation was substituted for the selected API version. Source reading is static observation, not a public compatibility promise.

| Evidence | What it establishes | What it does not establish |
| --- | --- | --- |
| S3 invoke event + S4 send event docs | Native event exposes sender WebContents and nullable senderFrame; navigation/destruction can make the frame unavailable. reply targets the originating process/frame. | A document-incarnation credential or cross-navigation queued-delivery fence. Process/frame targeting alone is not D1. |
| S5 WebFrameMain docs, properties/methods | mainFrame access, parent/top, origin, destroyed/detached checks; frame.ipc scope; frameTreeNodeId survives the frame lifetime; routingId identifies a frame within a process. | frameTreeNodeId/routingId/frameToken/object equality being a document generation. origin is current serialized security origin, can be null or differ from URL. |
| S6 native IPC handler .cc L21–31,139–175; S7 .h L65–82 | Handler stores GlobalRenderFrameHostId, looks up RFH for event creation; connection error/WebContents destruction disposes the handler. | Inspected path alone does not prove document-scoped receiver reset/order on every same-origin document replacement. No local Chromium lifecycle qualification was performed. |
| S8 native IPC event .cc L79–95,162–178 | Event creation saves RFH global ID and frame-tree ID; senderFrame getter resolves RFH by saved ID on each read. | A saved document token in this path; reading the event after await is not an immutable document snapshot. |
| S9 native frame .cc L115–159,218–245 | Wrapper lookup/updates track frame-tree/RFH identities and can change underlying RFH; disposal tears down connection. | Holding a WebFrameMain JS reference freezes one document, or frame-token lifetime equals document lifetime. |
| S10 native dispatch .cc L488–508,617–645 | frame-scoped dispatch selects frame ipc via frame-tree-node lookup before invoke handler selection. | Re-registering frame.ipc makes old queued calls belong only to the old document. Scope to frame is not scope to document. |
| S11 MessagePortMain docs | Main port supports queue start, close, transferable messages; message event contains data and ports. | Automatic trusted senderFrame/document identity on each port message, atomic initial handoff to the intended document, or all old queued callbacks being purged by close. |
| S12 webContents navigation/lifecycle docs | did-start-navigation supplies isMainFrame/isSameDocument; destroyed and render-process-gone are available. will-navigate excludes programmatic navigation. | A total ordering fence between native document replacement, all IPC queues and JS callbacks. |
| S13 protocol docs | Scheme privileges registered once before ready; handlers belong to a session and can produce responses. | Integrity of the selected slot, path confinement, MIME/CSP correctness, or actual app-origin serialization in a running build. |
| S14 security guide §17–18,20 | Validate all IPC senders, check security origin, prefer custom protocol, avoid exposing raw Electron APIs. | A URL-only allowlist solving the document-generation requirement. |

Source details in the table are deliberately limited to the relevant paths. No statement asserts global absence of a document-related facility elsewhere in Electron/Chromium.

## Narrow producer/consumer contract

These are proposed application responsibilities for08 review. They are not already produced values or new B authority.

1. **Trusted window producer — main owner04.** Main creates/retains the designated app BrowserWindow and its WebContents object. Registry admission uses the exact main-owned instance and selected session, not renderer window IDs or whichever window is focused. New/foreign windows and service-worker IPC are excluded. Missing/destroyed producer means deny.
2. **Top-frame observation — native event + main registry.** At the synchronous start of a received call, read native sender/senderFrame before any await; require the registered live WebContents, non-null/non-destroyed/non-detached frame, equality with its current mainFrame and no parent. Catch native property failures as deny. These checks establish current frame membership only; they do not discharge D1.
3. **Verified-asset producer — B-authorized slot verification, consumed by main.** r3's selected verified slot/root remains a privileged prerequisite. Main/session protocol registration may consume that decision to serve app://bundle/ with exact host/path confinement/MIME/CSP. Electron protocol registration itself does not verify a slot. No producer implementation or B business activation is created here.
4. **Origin observation — native senderFrame.origin.** Compare exact expected serialized security origin derived from the registered app scheme/session configuration. Validate expected scheme/host and confined URL path as additional asset checks; do not use prefix match or JavaScript URL.origin as the sole authority for a custom scheme. Reject null/opaque/inherited blank/blob/unapproved URL forms. Standard/secure registration is a precondition, not proof that runtime origin is already observed as app://bundle. Missing/unqualified origin producer means deny.
5. **Document producer — D1 unresolved.** Main-local generation/lease may track revocation, but is not evidence of which document originated a queued invocation. Renderer generation/isTrusted/token/URL cannot fill D1; the closed {v,request_id,action,payload} envelope and public request-ID remain unchanged.
6. **Preload consumer.** Expose only the specific closed request method, keeping raw ipcRenderer/native events/ports/private identity out of renderer-controlled inputs. A port held privately in preload is a candidate capability, not a qualified document binding. Initial port delivery/registration and transfer/lifetime restrictions must also satisfy D1 before use.

This supplements only sender feasibility. It does not invent status/result schemas, admission, B root-lock/journal/epoch/update business logic or domain contracts.

## Revoke and late completion proposal

Revoke must synchronously mark a captured main-owned lease inactive before listener removal, port.close or asynchronous cleanup. Check that exact lease again immediately before each later preflight entry or result publication. Capturing a generation at callback arrival helps revoke already admitted work, but cannot identify the originating document of work arriving after rearm; D1 remains essential.

Observe did-start-navigation for the registered top frame; use isSameDocument to distinguish document replacement from hash/history routing, rather than treating same-origin as same-document. Do not rely on will-navigate alone because it omits programmatic loadURL/back. Revoke on document replacement, WebContents destroyed, renderer gone, explicit unregister and asset-slot replacement. Register listeners before admitting work. A cancelled/failed navigation stays denied until a trusted re-arm policy is satisfied; a mere did-finish-load/URL match does not satisfy D1. Unknown frame/lifecycle details fail closed. Precise source hooks belong in04's later reviewed implementation.

For port candidates, remove admission first, close old main port and ignore already queued callbacks carrying its inactive lease. A fresh port must never reuse the old lease. This makes application late-completion behavior testable, but is **not** evidence that native handoff/registration cannot race into another document.

For invoke candidates, do not retain senderFrame as an immutable document record or use sender.send on completion to whichever document is now in the main window. The documented reply destination is process/frame; preserve suppression after revoke and do not claim document-qualified reply delivery from S4. Actual response/domain execution remains unactivated.

## Exact limit and next internal decision

D1 is the single unresolved API trust-proof condition. The named producer contracts above are explicit application inputs, not additional claims of native API qualification. Current implementation readiness also depends on04's independent startup/asset-source plan and the existing review gates; this report does not collapse those into D1 or mark them complete.

PM can consolidate this supplement with04's plan for08 review. The disposition recommended now is **45.1.0 evidence candidate; sender proof UNKNOWN/deny; no source activation that claims the sender gate cleared**. To reopen D1, provide a bounded version-specific native proof of document-scoped transport binding and teardown/queue behavior for the chosen mechanism, covering initial registration and same-origin replacement. Do not treat a new fake documentId field, a counter, a different test name, an install, or a newer version number alone as that proof. A different window-per-generation policy would be a separate reviewed lifecycle proposal, not an assumption silently added here.

## What future fake tests can establish

After concrete API evidence and PM activation, installed-handler tests with fake privileged delivery can establish application behavior for unregistered/wrong/top/sub/destroyed frame inputs, null/opaque origins, explicit revoke, old-lease queued callbacks, delayed completion and unchanged preflight dispatchAllowed:false/pending behavior. They can prove that supplied identity/lifecycle facts are consumed and that renderer payload cannot self-authorize.

They cannot prove that Electron supplies those facts per document, that native queues obey the fake's ordering, that same-origin RFH replacement/IPC re-registration behaves as modeled, that a transferred port remains private/non-transferable, or that a binary's scheme/ABI/CSP/verified-slot handling works. A fake that assigns a unique per-document ID would assume D1; it cannot discharge D1.

All implementation, imports, Vitest/typecheck/build, Electron install/start, native/host/process/DB/HTTP runtime probes and binary qualification: **NOT_RUN**. Actual work: named local text reads/hashes, official website/versioned source reads, this own handoff. One guessed official documentation path returned404 (S15); it was not retried or used as evidence. No access denial or product-permission change was inferred from that404. No shared4/product/other-role/config edits, ACL/delete/commit/push, external file writes, or completed-suite reruns.

E7 / DBclosure UNKNOWN / actual02 NOT_AUTHORIZED / Phase3 BLOCKED and consumed/UNKNOWN historical records remain. Delivery to PM is distinct from08 review, adoption,04 implementation and native completion.

## Official sources read

- S1 [45.1.0 release](https://releases.electronjs.org/release/v45.1.0)
- S2 [Release support schedule](https://releases.electronjs.org/schedule)
- S3 [v45.1.0 IpcMainInvokeEvent](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/structures/ipc-main-invoke-event.md)
- S4 [v45.1.0 IpcMainEvent](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/structures/ipc-main-event.md)
- S5 [v45.1.0 WebFrameMain](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/web-frame-main.md)
- S6 [v45.1.0 native IPC handler](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_api_ipc_handler_impl.cc)
- S7 [v45.1.0 native IPC handler header](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_api_ipc_handler_impl.h)
- S8 [v45.1.0 native IPC event](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_event.cc)
- S9 [v45.1.0 native WebFrameMain](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_web_frame_main.cc)
- S10 [v45.1.0 native dispatch](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_dispatch.cc)
- S11 [v45.1.0 MessagePortMain](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/message-port-main.md)
- S12 [v45.1.0 WebContents](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/web-contents.md)
- S13 [v45.1.0 protocol](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/protocol.md)
- S14 [v45.1.0 security guide](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/tutorial/security.md)
- S15 [Attempted message-event structure path —404, not evidence](https://raw.githubusercontent.com/electron/electron/v45.1.0/docs/api/structures/message-event.md)

