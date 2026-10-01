# IMPACT-DESKTOP-UI-001 / Owner04 Frontend impact note

Date: 2026-09-29 KST  
Status: `COMPLETE_FOR_ARCHITECT_INPUT`  
Authority: `.orchestration/handoffs/CR-DESKTOP-001-01.md`  
Scope: read-only impact assessment. No desktop technology, topology, platform, distribution, updater, signing, authentication, or release policy is selected here.

## Executive recommendation

Preserve the current Next.js 16 / React 19 interface as a shell-neutral embedded renderer and move only the browser-bound edges behind explicit adapters. The minimum reusable cut is:

1. build the single-page UI as local immutable assets if a static-export spike proves it;
2. retain the existing components, CSS, types, hash navigation, request cancellation, and most tests;
3. replace build-time API-origin selection with runtime bootstrap configuration and an abstract transport/content boundary;
4. make file selection, external navigation, durable recovery state, lifecycle, and updater status explicit capabilities exposed by a narrowly allowlisted desktop bridge;
5. keep credentials, signing material, update verification, process control, unrestricted filesystem access, and database/OCR lifecycle outside the renderer.

An embedded WebView satisfies the user's requirement that the installed product need no external browser. It is distinct from continuing browser-delivered product scope. New Web-only feature expansion remains on HOLD.

Electron currently offers the shortest UI reuse path because it supplies a consistent Chromium runtime and can host the existing browser APIs. Tauri can retain nearly the same UI with a smaller shell if static export, WebView behavior, sidecar topology, and both target platforms are proven. A native UI rewrite provides little direct reuse and is not the minimum viable transition. This comparison is a proposal for Architect02; it is not a technology decision.

## Current evidence and source identity

The assessment read the current files rather than relying only on previous reports:

| Area | Current file / SHA-256 | Observed fact |
|---|---|---|
| package/runtime | `frontend/package.json` / `d0fc3711f372c21581a66757133f2171f34c05d5f6331f1b39db0a17956198bd` | Next `^16.1.0`, React/React DOM `^19.2.0`; no Electron, Tauri, desktop updater, or bridge dependency |
| Next build | `frontend/next.config.ts` / `0ea67e34956658f5876fe97a6b92bafb2896a2a92105c87a019936545ba9e66d` | `output: "standalone"`; current packaging assumes a Next server artifact |
| entry/layout | `frontend/app/page.tsx` / `15f0c0cc...c9cfb`; `frontend/app/layout.tsx` / `ca9d6259...6d9e3` | One root page renders a client Workspace; no product route tree or server action was found |
| API | `frontend/lib/api.ts` / `d6ef85996af23b93736d4fbfd09117ef24a6e3f2011edfbe17a80d65b0d356e5` | Browser `fetch`, `File`, `FormData`, `Blob`; API origin comes from `NEXT_PUBLIC_API_BASE_URL` at build time, default loopback `127.0.0.1:8001` |
| navigation | `frontend/lib/navigation.ts` / `0d61220c5919007f218ac9d2200c6009aaa1f119370e9e14e2ef591b9e2c345c` | Hash-only navigation and query state, suitable for one local `index.html` if shell URL handling is correct |
| workspace | `frontend/components/workspace.tsx` / `19f48b3aeb0c3197548060242f1e408370428044445f2845fdc88b4aa9be3413` | Direct `window.location.hash` and `hashchange`; otherwise ordinary React state/components |
| common UI | `frontend/components/common.tsx` / `c92d73a68150297da8e74b10358f6887eb00bc839a44178d911d3aa1c4de4d16` | Abortable requests, semantic alerts/status, labelled fields, pagination, null/empty distinction |
| screenshot/OCR UI | `frontend/components/screenshots.tsx` / `2f0dcddbf0be66eb8394219bee0a666d7727dacbf0b388f54f413dea41f203d4` | Browser file picker, `sessionStorage`, visibility-based polling, blob image rendering, API link opened with `target=_blank` |
| styling | `frontend/app/globals.css` / `4a9f5dc22b65a12f8a8465cce9818032c2b98ee63f6099f9359a76a21211fad8` | Focus-visible treatment, skip link, responsive breakpoints, scrollable tables, semantic status styling |
| tests | API `13950786...1979`, components `6ff19229...727db`, integration `72d9cf25...dd46b` | Unit/component coverage is reusable; real integration explicitly assumes HTTP API and CORS origin `http://127.0.0.1:3001` |

Historical browser and integration evidence remains useful regression evidence, including `.orchestration/reports/FRONTEND-OCR-VERIFY-001-04.md` and its preserved pre-fix evidence. It is not desktop acceptance and does not prove packaging, embedded-shell behavior, startup update, IPC security, or installed upgrade preservation.

## Static bundle feasibility

Static export appears feasible but is `NOT_RUN` and must not be treated as proven:

- The product UI has one Next root page, and the page renders a client component.
- Product navigation is entirely in the URL hash, so local asset hosting does not need server-side route fallback for each screen.
- API work happens in the browser through the typed client. No server actions, route handlers, dynamic product paths, cookies, or server-side data loaders were found in the assessed Frontend.
- Screenshot display already converts API bytes to a blob URL; it does not depend on Next image optimization.
- Prior optimized builds classified `/` as static, but current configuration still emits `standalone`, not an independently validated `export` bundle.

A future approved spike must switch only a disposable copy to `output: "export"`, prove asset paths under the selected application protocol or local origin, launch the exported root in the candidate shell, traverse every hash route, upload a file, display an image blob, and run a selected OCR polling lifecycle. A successful normal `next build` alone does not prove desktop loading from `file://`, a custom scheme, or a shell-owned local origin.

## Browser assumptions and required seams

| Current assumption | Desktop impact | Recommended boundary |
|---|---|---|
| `NEXT_PUBLIC_API_BASE_URL` is embedded during build | One immutable release cannot safely discover a per-install local port or switch approved topology at runtime; public build variables cannot hold credentials | Shell supplies validated, non-secret runtime bootstrap data before application requests start. Construct `ApiClient` after bootstrap. Keep authentication material in a privileged process or backend session boundary. |
| Renderer performs cross-origin HTTP `fetch` | Requires loopback listener, CORS, fixed origin assumptions, listener ownership/authentication, and port collision handling | Architect chooses HTTP or IPC. Preserve one typed transport interface. If HTTP is retained, bind narrowly, authenticate the app session, use runtime port discovery, and allow only the embedded origin. If IPC is selected, proxy the same request/response contract without exposing arbitrary commands. |
| `<input type="file">` yields browser `File`; upload uses `FormData` | Works in Electron and likely Tauri WebView, but does not define capture-folder access, path privacy, large-file streaming, or sandbox permissions | Keep the Web picker for manual upload when possible. Add a bridge only for approved native selection/stream handles; never expose arbitrary filesystem paths or a generic read API to the renderer. |
| Screenshot link uses `target="_blank"` to an API URL | Can open an external browser/window and leaks an internal loopback endpoint outside the app | Intercept all new-window/navigation requests. Provide an internal full-size viewer or an explicit safe export/open action. Deny unknown origins and schemes. |
| Hash URL is application navigation and shareable browser state | Good fit for a local single page, but desktop restart/deep-link semantics and multiple windows are unspecified | Keep hash parsing as renderer-local state for the minimum cut. Let the shell own initial route, single-instance forwarding, and any future OS deep-link allowlist. |
| Pending OCR create request is in `sessionStorage` | WebView session/partition changes, app closure, or updater replacement can lose ambiguous-request recovery state | Define a versioned, non-secret, atomic application-state record for pending request identity if recovery across restart is required. Preserve same-client idempotency. Do not silently migrate or discard it during update. |
| Active polling checks `document.visibilityState` | Embedded window minimize/hide/suspend may differ by WebView and OS; updater/restart introduces another stop condition | Add a lifecycle adapter that combines renderer visibility with shell suspend, shutdown, update-quiescence, and selected-run state. Retain AbortController and stale-response suppression. |
| Browser DOM/ARIA/CSS is the accessibility platform | Electron Chromium is consistent; platform WebViews vary; custom update/bootstrap windows may bypass current semantics | Preserve semantic HTML and CSS, but separately validate the shell chrome, startup/update UI, keyboard routing, zoom, focus restore, screen reader names/status, contrast, and reduced motion on every supported OS. |

## IPC and privilege boundary

The renderer should be treated as untrusted presentation code even when every asset is local. The desktop boundary should expose narrow, typed operations rather than Node, Rust, shell, or filesystem primitives.

Candidate renderer capabilities, subject to topology decisions:

- read non-secret application/version/update state;
- request manual file selection and receive an opaque handle or bounded bytes/stream;
- invoke the typed API transport or obtain a short-lived authenticated local session;
- request an internal image viewer or explicit safe export;
- report renderer readiness and user response to an update/restart prompt;
- receive lifecycle events such as suspend, resume, quiescing, and shutdown.

The renderer must not receive signing keys, updater write paths, arbitrary command execution, unrestricted filesystem APIs, database credentials, remote release credentials, or a generic URL opener. Electron would require `nodeIntegration=false`, context isolation, sandboxing where compatible, a minimal preload bridge, navigation/new-window denial, and a restrictive CSP. Tauri would require equivalently narrow command and capability allowlists. Exact controls remain architecture/security decisions and were not configured here.

## Technology comparison

| Option | Existing UI reuse | Main delta | Benefits | Costs and unproven points | Owner04 view |
|---|---:|---|---|---|---|
| Electron | Very high | Desktop main/preload, local asset or Next-server launch, runtime config, navigation/file/update bridge | Consistent Chromium behavior; current `File`, `FormData`, blob URLs, hash routing, visibility, and accessibility semantics need the least adaptation; Node can host current standalone Next if that temporary topology is selected | Largest package and runtime footprint; Chromium/Node patch cadence; wider privileged surface; native Python/OCR/DB still need separate packaging and lifecycle; updater trust/signing/rollback not solved by choosing Electron | Lowest-risk UI migration baseline, pending total-package and security architecture review |
| Tauri | High if static export passes | Static bundle, Rust commands/capabilities, platform WebView qualification, sidecar/update integration | Smaller shell; strong explicit command/capability model; local assets fit the current single-page/hash design | Current standalone Next server is not directly the natural fit; Windows WebView2 and Linux WebKit/runtime dependencies vary; `File`/blob/visibility/accessibility and sidecar shutdown/update behavior need platform evidence; adds Rust toolchain | Strong size-focused candidate after static-export and both-platform WebView spikes |
| OS-native UI | Low | Rewrite all screens, state, forms, tables, polling, navigation, accessibility, and test harnesses | Native widgets and lifecycle/update integration can align closely with one OS | Discards most React/CSS/component investment; duplicates subtle null/empty/idempotency/polling behavior; largest schedule and regression surface; weak fit while OS is undecided | Do not choose as minimum cut without a user requirement that embedded Web UI cannot satisfy |

No option is selected. Electron's reuse advantage is an Owner04 recommendation only. Tauri may become preferable after artifact-size, WebView, and sidecar evidence. Native remains a valid future choice if OS-native behavior outweighs migration cost.

## Topology interaction

The UI shell choice does not settle where the Backend, PostgreSQL, OCR worker, and upload agent run.

| Proposed topology | UI consequence | Unresolved risk |
|---|---|---|
| Remote/server | Bundle current UI and point the runtime transport at authenticated HTTPS; no external browser is needed | Requires network/account/auth decisions and remote deployment; startup update and service compatibility remain coordinated release concerns |
| Fully local | Shell starts and health-checks local API/DB/OCR processes before mounting the workspace; renderer can use authenticated loopback or IPC | Installer size, process ownership, ports, credentials, migrations, model assets, resource limits, update quiescence, backup/rollback, and multi-instance behavior are substantial |
| Hybrid | Renderer uses local capture/OCR/queue services and remote catalog/storage services through a brokered transport | Highest identity, offline/sync, version-skew, error-recovery, and support complexity; should not be the default without a concrete user workflow |

Owner04 recommends keeping the UI transport interface topology-neutral. Do not encode “local means port 8001” or “remote means rebuild the bundle.”

## Startup-update UX and lifecycle requirements

The installed app should show a minimal trusted startup surface before it starts mutable services or performs database migrations. That surface should expose a bounded state machine:

`checking` -> `up-to-date` | `update-available` | `offline/current-version` | `download-progress` | `verifying` | `ready-to-restart` | `failed/current-version-safe`.

UI requirements for Architect02's design:

- show current and offered version/channel, publisher identity, download size when known, and whether restart is required;
- place an explicit deadline on the startup metadata check and allow the known-good current version when policy permits offline fallback;
- distinguish update transport failure, signature/digest/platform rejection, insufficient disk, install/restart failure, and application health rollback without exposing sensitive paths or raw secrets;
- never restart while upload/capture/OCR work is active. The shell needs a quiescence result from the owning services and an accessible explanation of what is waiting;
- preserve settings, pending-idempotency state, screenshots, queues, and selected UI context across a successful upgrade; version each persisted UI record;
- make optional versus mandatory update, deferral duration, channels, rollout, and downgrade policy explicit user/PM decisions;
- use semantic headings, live status with non-spammy announcements, keyboard-operable controls, visible focus, deterministic focus restoration after dialogs, scalable text, and high-contrast-compatible states;
- keep the current application usable after a non-mandatory check/download failure. Do not present a failed update as loss of user data or product quality failure.

The renderer may display update state and collect the user's decision. Metadata authentication, artifact download, signature/digest verification, staged replacement, health evaluation, rollback, and process termination belong to the trusted updater/bootstrap layer.

## Reuse decision by artifact

| Artifact | Decision | Condition |
|---|---|---|
| React components, types, forms, tables, null/empty/error displays | `REUSABLE` | Preserve API behavior and semantic markup; add shell-neutral adapters only where browser globals are used |
| CSS responsive/accessibility baseline | `REUSABLE_WITH_VALIDATION` | Embedded viewport, OS scaling, high contrast, zoom, screen reader, and update-shell UX require new evidence |
| Hash navigation | `REUSABLE_FOR_MINIMUM_CUT` | Shell must block external navigation and define restart/single-instance/deep-link behavior |
| `ApiClient` domain methods and error parsing | `REUSABLE_WITH_REFACTOR` | Inject runtime endpoint/transport/content handling; remove build-time topology assumption |
| Browser `File`/`FormData` manual upload | `TOPOLOGY_BOUND` | Reuse under local HTTP/remote HTTPS if WebView qualification passes; otherwise adapt to an opaque native file capability |
| `sessionStorage` pending run recovery | `INSUFFICIENT_FOR_DESKTOP_RESTART` | Define durable versioned state only if cross-restart recovery is required |
| visibility polling | `REUSABLE_WITH_LIFECYCLE_ADAPTER` | Shell suspend/update/shutdown signals must stop work and preserve stale-response protection |
| Next standalone output / Frontend Dockerfile | `TOPOLOGY_BOUND` | May remain for server deployment or Electron-hosted Next; likely unnecessary for an approved static embedded renderer |
| Unit/component tests | `REUSABLE` | Add bridge/lifecycle/update states without weakening existing contracts |
| CORS/loopback integration test | `REUSABLE_AS_ONE_TOPOLOGY_TEST` | Does not validate IPC, authenticated ephemeral loopback, static asset loading, installer, or updater |
| Historical Web/browser evidence | `HISTORICAL_REGRESSION_EVIDENCE` | Never promote to desktop acceptance |

No assessed UI artifact is obsolete solely because delivery changes to desktop. Browser-only assumptions are refactor targets, not grounds to discard the existing user interface.

## Decisions required before implementation

1. Supported OS set and first release target; Windows-first remains a proposal, and current Windows/Linux OCR obligations are preserved.
2. Electron, Tauri, or native shell after static-export, package, accessibility, and security evidence.
3. Remote, fully local, or hybrid Backend/DB/OCR/upload topology, including offline and multi-user expectations.
4. Renderer-to-service transport: authenticated loopback HTTP, typed IPC proxy, or a reviewed split.
5. Whether “no browser access” prohibits only requiring an external browser or also prohibits any explicit safe external-link action.
6. Manual file picker only versus watched capture folders/native device integration, and what filesystem scope users grant.
7. Single-instance behavior, multiple windows, OS deep links, startup route restoration, and durable UI-state retention.
8. Optional/mandatory update UX, startup deadline, deferral, channel, rollout, and restart policy.
9. Release branch, CI, hosting, signing/authentication, trust roots, and rollback policy owned by the architecture/security plan.

## Proposed staged tasks after explicit architecture adoption

These are future assignments, not activated work:

1. `SPIKE-DESKTOP-STATIC-UI` / Owner04 with Architect02: prove a disposable static export in each candidate shell, all current hash routes, file upload, blob image display, OCR polling, viewport scaling, and zero unexpected external navigation.
2. `DESKTOP-UI-TRANSPORT` / Owner04 + Owner03 contract review: introduce runtime bootstrap plus a typed transport/content interface; preserve current API/error/idempotency behavior and test HTTP and selected IPC modes.
3. `DESKTOP-UI-LIFECYCLE` / Owner04 with Owners05/06: adapt polling and pending request recovery to suspend, shutdown, updater quiescence, and restart while preserving cancellation and stale-response guarantees.
4. `DESKTOP-UPDATE-UX` / Owner04 after trusted-updater contract acceptance: implement the accessible startup/update state machine without placing trust decisions in the renderer.
5. `REVIEW-DESKTOP-UI` / Reviewer08 after exact submission: independent packaged-shell navigation, CSP/IPC boundary, keyboard/screen-reader/high-contrast/zoom, offline startup, update failure, and state-preservation review.

## Falsifiable validation proposal

Future implementation evidence should fail unless all selected claims are demonstrated:

- the installed app opens from its packaged launcher on every supported OS with no external browser and no development server;
- the immutable UI assets match the release manifest, and the renderer cannot navigate to an unapproved origin/scheme or open an uncontrolled window;
- one release artifact discovers the approved runtime service without rebuilding for a machine-specific origin; secrets are absent from public assets and renderer storage;
- all existing catalog, strings, upload, screenshot, and OCR component tests remain green, plus packaged-shell tests cover file choice, blob display, hash navigation, back/forward, selected-run polling, sleep/resume, close/reopen, and update quiescence;
- an ambiguous create/upload across application restart preserves or safely reconciles the same client identity without duplicate submission;
- optional update metadata timeout/offline/download/signature/disk/install failures leave the current version usable and data unchanged;
- tampered, unsigned, wrong-platform, and downgrade artifacts never reach replacement/restart;
- update waits for active upload/OCR/capture work, performs one controlled restart, restores compatible UI state, and reports rollback without silently resetting data;
- keyboard-only use, focus order/restoration, accessible names/status, 200% zoom, Windows high contrast, and the supported screen reader matrix pass in the packaged shell;
- package size, idle/active memory, startup time, WebView/runtime prerequisites, and updater download delta are measured for Electron and Tauri before technology selection is finalized.

## Work performed and NOT_RUN

Read-only commands inspected `AGENTS.md`, `docs/prompts/04_frontend.md`, `.orchestration/handoffs/CR-DESKTOP-001-01.md`, PM state/decision files, the current Frontend source inventory, browser-global/API usages, package/build configuration, CSS accessibility/responsive rules, and exact file hashes.

No test, build, static export, shell launch, installer, updater, IPC, runtime service, database, OCR model, browser, network, package install, signing operation, commit, push, or deployment was run. All desktop behavior and acceptance checks are `NOT_RUN` because this task is planning-only and technology/topology/release decisions remain unresolved.

Requested assignment model: `gpt-5.6-sol`, reasoning `medium`. Actual executing model identity and reasoning setting: `unverified`.

## Handoff to Architect02

Architect02 may use this note as UI impact input for `docs/architecture/desktop-transition-proposal.md`. The strongest current recommendation is an embedded Web UI with a static renderer if proven, a runtime transport/bootstrap abstraction, and a narrowly privileged desktop bridge. Electron is the lowest-change UI baseline; Tauri remains a strong smaller-shell candidate after evidence; native UI is not the minimum reusable cut. All choices remain proposals pending user decisions, independent review, and PM adoption.
