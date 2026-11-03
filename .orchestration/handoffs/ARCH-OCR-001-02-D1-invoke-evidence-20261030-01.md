# ARCH-OCR-001/02 — D1 invoke native receiver evidence

2026-10-30 Asia/Seoul. Root C:/Dev/qa-visual-automation.
02 single D1 evidence producer / original thread 01a06f38-6916-7d00-998d-649ed5482d43.
PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null.

## Disposition and stopping condition

**D1 UNKNOWN / sender connection implementation NOT_READY.**
This bounded follow-up ends with **exact missing link + unavailable version-pinned source**, not chain satisfaction or a demonstrated counterexample. The new positive evidence is the native renderer context-release reset and the RFH-associated receiver bind path. It does not prove what happens to already-sent invokes across same-origin document replacement and trusted rearm.

Single missing link M1: for Electron45.1.0's associated invoke transport, prove that resetting the old context's remote and replacing its document makes every old queued invoke either remain attributable to that old document or be rejected before a newly armed document's handler can accept it. Required ordering includes context release, receiver disconnect, already-enqueued dispatch, and the RFH identity used at delivery. These are parts of M1, not a new API inventory.

Electron's pinned Chromium dependency was established before attempting its source: v45.1.0 DEPS selects **156.0.8078.49**. The official pinned render_frame_host_impl.cc URL could not be read by the web tool (exact result below). No latest/main, alternate mirror/runtime, repeated blocked fetch, install or native probe was used to fill that gap. No inference about an actual user's permissions or Electron's global capability follows.

## Inputs and prior preparation

- Whole-read Reviewer08 handoff .orchestration/handoffs/REVIEW-DESKTOP-sender-integrated-preparation-20261030-01.md; SHA256 **bab350ef2185ee9df2b9acfb558b7506f8ad56a465ce8eca63e631b94e902223** matched PM's pin. ACCEPTED_PREPARATION_ONLY, required corrections0, implementation NOT_READY.
- Reuse own completed .orchestration/handoffs/ARCH-OCR-001-02-electron-sender-feasibility-20261030-01.md, 16126 bytes / SHA256 **6270dc474c53d2524592801884201ffc1f8c3c508c9afe8d04586f1da87a8fdb**. Its event creation/getter and dispatch observations are starting facts, not re-investigated API inventory.
- Read02 prompt and live AGENTS; pins: docs/prompts/02_architect.md **d33b2969a4bc38830f5b7c064643476dc014822306c95372bace810f165de8d9**; AGENTS.md **01209977bbbaa5bf2ad4e9b0f1890695b9d1e384e593be996aa46fe5794ae0a4**.
- Previous preparation ended with all own tool/write calls completed and no own test running. This new assignment did not duplicate a pending execution; no host/process query was used as an idle check.
-04 startup/build/package plans and B/asset producers are unchanged and outside this evidence ownership. PM accepted preparation only. No source activation is inferred.

All source line numbers below are the web reader's zero-based L numbers for the exact linked tag, for reproducible lookup. They are not local file/diff coordinates. Code observations describe the selected source; no runtime/API compatibility guarantee is inferred.

## Invoke-only evidence chain

| Step | Exact source/call site | Observation and logical limit |
| --- | --- | --- |
| C0: dependency binding | [E1 DEPS](https://raw.githubusercontent.com/electron/electron/v45.1.0/DEPS), L2–6,72–75,122–130 | Electron tag pins Chromium156.0.8078.49 and has a Chromium patch hook. This establishes the requested dependency version; it does not verify a built artifact or allow use of an unpatched latest source. |
| C1: renderer endpoint construction | [E2 renderer IPC](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/renderer/api/electron_api_ipc_renderer.cc), L47–53,198–218 | IPCRenderFrame observes GetCurrentRenderFrame, takes its current execution context, obtains ElectronApiIPC through GetRemoteAssociatedInterfaces()->GetInterface, and retains a weak reference to that context. Native association is to a frame/context. This is not B startup authentication or an application admission grant. |
| C2: browser receiver bind | [E3 browser client](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_browser_client.cc), L1712–1734 | RegisterAssociatedInterfaceBindersForRenderFrameHost registers ElectronApiIPC against the supplied RFH when its frame-tree ID is the primary main-frame ID or preferences allow Node integration in subframes. Binder calls ElectronApiIPCHandlerImpl::Create with that RFH. Main's trusted-window/top-frame/origin checks remain required; the conditional itself does not authenticate a document generation. |
| C3: handler identity and teardown | Existing [E4 handler](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/electron_api_ipc_handler_impl.cc), L21–41,139–175 | Reused prior finding: handler saves RFH GlobalId, binds associated receiver, deletes itself on disconnect or WebContentsDestroyed, and looks up RFH from the saved ID for event creation. A missing/invalid session/frame path can stop delivery. The prior finding contains no document-token/queued-message fence proof. |
| C4: actual invoke path | E2 L86–108 and E4 L61–78; [E5 mojom](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/api/api.mojom), L91–103 | Renderer serializes arguments then invokes the associated remote. Browser Invoke makes an event and calls ipc_dispatch::Invoke with arguments converted back to V8. The mojom invoke signature transports internal/channel/SerializedValue and callback result; no document-incarnation field appears in that signature. This does not prove absence of native document scoping elsewhere. |
| C5: release-side reset — NEW | E2 L221–231 | OnDestruct resets electron_ipc_remote_. WillReleaseScriptContext invokes it when the stored context is empty or matches the released context. Subsequent calls on that cleared remote take the released-context error branch (L91–94). This proves the local reset code exists; it does not prove that already-sent messages were cancelled or the browser's disconnect was processed before rearm. |
| C6: document-replacement callback/order — OPEN | [C1 pinned Chromium RFH source](https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.49/content/browser/renderer_host/render_frame_host_impl.cc) — unavailable | Need version-specific native connection from document replacement/context release through associated endpoint lifetime and queued invokes. No readable pinned source from this attempted URL, so no claim that RFH IDs necessarily change per document or that reset drains/purges old browser queues. |
| C7: JS event/handler delivery and rearm | Reused E6/E7 below | Existing native event stores RFH/frame-tree IDs; senderFrame is looked up on read. Invoke target collection uses frame-tree lookup. Trusted rearm is application policy still unimplemented. Connecting this to C5/C6 requires M1; reading current URL/frame or assigning a lease at callback arrival is insufficient. |

Reused exact starting sources from6270dc:
- [E6 native IPC event](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_event.cc), L79–95 and162–178.
- [E7 native dispatch](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/browser/api/electron_api_ipc_dispatch.cc), L488–508 and617–645.
These previously read facts are not a newly completed proof of their Chromium dependencies.

An additional named Electron observer read [E8](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/renderer/electron_render_frame_observer.cc), L169–175, forwards WillReleaseScriptContext to renderer_client_. It does not establish the upstream callback's order against all browser invoke messages. The IPC reset in C5 is IPCRenderFrame's separate RenderFrameObserver override; this report does not falsely connect E8 as the caller of that override.

The tag's [.patches manifest](https://raw.githubusercontent.com/electron/electron/v45.1.0/patches/chromium/.patches), L28, lists [frame_host_manager.patch](https://raw.githubusercontent.com/electron/electron/v45.1.0/patches/chromium/frame_host_manager.patch). That named patch L10–30 adds a pending-site-instance hook. It is not an endpoint queue fence. No audit of all Chromium patches or built flags was performed; upstream tag alone would not establish the complete patched release behavior.

## Exact unavailable material and why work stops

Requested once through search_service_web_run.open:

https://chromium.googlesource.com/chromium/src/+/refs/tags/156.0.8078.49/content/browser/renderer_host/render_frame_host_impl.cc

Returned diagnostic:

> URL https://chromium.googlesource.com/chromium/src/%2B/refs/tags/156.0.8078.49/content/browser/renderer_host/render_frame_host_impl.cc is not accessible via this tool.

The tool presented this as Internal Error; no HTTP status, denial reason, approval request, justification or permission metadata was exposed. This is recorded as pinned-source acquisition unavailable through the tool, not an account/ACL/product permission diagnosis. No repeat, URL workaround, external download or alternative runtime was attempted.

This prevents completing M1 with evidence about RFH/document replacement and associated-message lifetime/order. Generic Mojo statements, a comment on another interface, or current-main source would not bridge this version-specific gap. E5 L42–46 discusses ordering of **ElectronFrame** (browser-to-renderer execution/startup interface), not an explicit guarantee for the separate **ElectronApiIPC.Invoke** document-teardown case; it is not transferred to M1.

Counterexample reasoning remains conditional: IF an old invoke can still dispatch after a new document's rearm while its observable RFH/frame-tree identity resolves as current, an arrival-time generation could misattribute it. This report has neither demonstrated that interleaving nor proved it impossible. Therefore no vulnerability/FAIL verdict or D1 PASS is justified.

## Original encoded byte requirement on this invoke path

New narrowly relevant transport observations:

- E2 L95–102 serializes the V8 argument value; argument rest values are assembled as an array at L318–326. The original API request must therefore be a bounded encoded Uint8Array value carried as an argument, not an already-parsed request object that the main process later stringifies.
- [E9 v8_util.cc](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/v8_util.cc), L63–76,146–164,183–206, delegates serialization/deserialization to V8 ValueSerializer/ValueDeserializer and tracks encoded transport length. This is a structured-clone wire envelope, not the app's raw JSON byte envelope.
- [E10 SerializedValue](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/serialized_value.h), L13–27, exposes only the first recorded size bytes of its transport buffer. Spare capacity is not application request data.
- [E11 converter](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/gin_converters/serialized_value_converter.cc), L9–19, converts through DeserializeV8Value/SerializeV8Value. Its [header](https://raw.githubusercontent.com/electron/electron/v45.1.0/shell/common/gin_converters/serialized_value_converter.h), L11–17, declares these operations. Thus E4's V8 conversion is actual deserialization, not direct access to the sender's Uint8Array object.

These observations do not qualify V8's exact typed-array subview/byteOffset/shared-backing behavior at the pinned Chromium revision; that implementation was not obtained/read. Do not claim JavaScript object identity, same backing-store ownership, zero-copy behavior or byte-for-byte verified view boundaries from these Electron wrappers alone. No runtime test of those properties ran.

A future bridge must validate the received byte view, honor its exact bounds, use only the intended request bytes and retain an immutable owned snapshot through validation; it must not parse/re-encode before existing raw preflight. This is a requirement from the accepted review, not a demonstrated implementation. Duplicate-key/text-encoding/byte-limit preservation cannot be reconstructed by JSON.stringify after parsing. The raw-bytes subcondition remains unqualified; it is separate from D1 and does not authorize another mechanism or source implementation.

## Consequence, review request and delta

PM/08 can review this new evidence delta: **C1/C2 native association + C5 release-side reset exist; C6/M1 remains unresolved because pinned Chromium material was unavailable.** No fresh API inventory, MessagePort mechanism, window-per-generation policy or lifecycle redesign is selected. No repeat of the completed feasibility report is requested.

Do not rearm/clear sender pending on the strength of C5 alone. Retain sender/admission/domain pending and dispatchAllowed:false. Captured lease inactive-first revoke and late-completion suppression remain application requirements from the accepted preparation; fake identity/URL/counter tests cannot prove M1. A completed D1 proof would still not finish B startup/asset/build producers.

Changed file: this own NEW handoff only. Actual actions: named local review/prompt/AGENTS reads and metadata; named official versioned source reads; one source URL acquisition error; own handoff creation/readback/hash. All product implementation/import/test/typecheck/build/install/native/host/process/DB/HTTP runtime probes: **NOT_RUN**. No shared4/product/config/other-role edits, ACL/delete/commit/push, external writes or permission bypass. E7/DBclosureUNKNOWN/actual02NOT_AUTHORIZED/Phase3BLOCKED and past consumed/UNKNOWN records preserved.

Next owner: PM consolidates this terminal evidence result for08 review; no automatic repeat of the same investigation without a new verifiable version-pinned link. Delivery, review, adoption, implementation and native qualification remain distinct.

