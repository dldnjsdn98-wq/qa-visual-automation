# FRONTEND-OCR-001 spawn trace preparation: independent08 review

2026-10-30 / root C:/Dev/qa-visual-automation / existing Reviewer08.
**CHANGES_REQUESTED — two required source corrections before diagnostic activation.** The recorded six VM checks are valid limited evidence for the branches they assert; they do not establish safe argv disclosure or asynchronous logger noninterference. Proposed npm diagnostic remains NOT_RUN/NOT_ACTIVATED.

Requested gpt-6.1-sol/high, actual unverified; high due observing a blocked call without changing its error/security behavior. Branch/commit null/null. Live AGENTS, PM block-resolution handoff, owner ready handoff, both scripts and linked pins/mock evidence were read. No npm/mock/Vite/Node program or child spawn was rerun by reviewer.

## Required corrections

**F1 [P1] frontend/scripts/trace-vitest-net-use.cjs:15–19 — do not serialize arbitrary file/argv.** Matching one element equal to net use does not establish that all other argv elements or options.file are safe. The code logs the entire options.args array and arbitrary file value. A call with one exact net use element and another credential-bearing element passes the matcher and discloses that other element; this is a static counterexample, not an executed probe or a real secret. The preload can run throughout npm/Vitest Node descendants, so the narrow known Vite command alone does not bound every matched caller.

Minimum delta: emit a bounded safe projection for the exact approved shell/net-use shape, such as recognized executable class, constant command signature, safe argument count and fixed error classification. Do not serialize arbitrary full argv/file values or objects. Redact/reject unexpected shapes for logging while always passing the original call through unchanged. If a full executable path is necessary, define a concrete nonsecret allowlist rather than assuming every path/argument is safe. Bound record length/call logging and restrict error-code output to safe primitive classifications. Add a small pure adversarial-argv check (synthetic credential adjacent to net use and unexpected file/error values) showing it cannot appear in logs. Existing mock's no-env/stream getters do not test this leak.

**F2 [P2] frontend/scripts/trace-vitest-net-use.cjs:6–8 — the logger's own asynchronous failure is not covered.** try/catch handles a thrown stderr.write, not a later error event from that writable stream. A closed/failed stderr pipe can fail asynchronously and affect the diagnostic process, despite the source's claim that logging never changes the original outcome. The async mock checks MockChild.error, not errors from process.stderr; the writer-failure mock throws synchronously only. No such failure was reproduced here, and no actual current stderr state is inferred.

Minimum delta: use a bounded output mechanism whose failures are synchronous and caught (for example a caught node:fs writeSync to the existing stderr fd), or an equivalent demonstrated nonthrowing sink without adding asynchronous error listeners or changing spawn semantics. Retain no-child-stream-read and no-error-listener behavior. Extend the tiny pure writer check to reflect the chosen sink's failure contract. Do not install process-wide exception/error swallowing or alter the real child error path.

These corrections are confined to04's diagnostic scripts/mock and new evidence. Reviewer changes none of them. Historical six PASS, mkdir AccessDenied, apply_patch failure and consumed actual attempts must remain historical.

## What the submitted source does preserve

For ordinary Node-normalized options, the wrapper stores the original ChildProcess.prototype.spawn, uses originalSpawn.apply(this, arguments), preserves receiver/all option and extra argument identities, returns the identical original result and rethrows the identical synchronous error object. Unmatched calls pass through without logs. The hook does not change shell/command/options/env, return a fake child, swallow EPERM, patch emit, add child error listeners, consume child stdout/stderr or read envPairs. VM assertions exercise these properties.

The log builder and matching exceptions are caught synchronously. That useful preservation does not cure F1's deliberate raw-value serialization or F2's asynchronous sink limit. No real trace establishes which executable was denied or which enforcement layer denied it.

Pinned installed Vite source node.js:2438 invokes exec("net use",{windowsHide:true},callback); the callback's stdout is used internally for path mapping. The saved fresh attempt fails in ChildProcess.spawn/exec/optimizeSafeRealPathSync before assertions. It records exit1, behavior NOT_RUN, no continuing session and enforcing layer UNKNOWN. The trace concept therefore observes a concrete existing failure site; it is not evidence that current broader access resolved the earlier EPERM.

## NODE_OPTIONS and exact future diagnostic scope

Appending a require preload to process-only NODE_OPTIONS propagates to npm's Node process, Vitest/config loaders and further Node descendants which inherit that environment. It is not confined to one test function or one ChildProcess instance. Other inherited preloads/settings remain in effect; no original NODE_OPTIONS plaintext should be collected or echoed. The preload patches each participating Node process's prototype; children that override/omit NODE_OPTIONS may not be observed. An absent trace is not proof of no spawn or of a particular blocking layer.

After F1/F2 are corrected and the new scripts/evidence pinned, the following is an acceptable **diagnostic-purpose boundary for a separate PM activation**, not a grant issued by this review:

- Cwd exactly C:/Dev/qa-visual-automation/frontend; unchanged existing CLI **npm.cmd test -- tests/image-recovery.test.tsx**, one new observation-purpose invocation. QA_API_BASE_URL empty as in the saved prior command prevents integration selection. Package script remains vitest run; Vitest config/test/pool/runtime/loader/shell/installed dependencies/lock stay unchanged.
- Preserve inherited NODE_OPTIONS and append only the reviewed require path in that command process/descendants. Do not print its previous/raw value, dump env, add permission overrides, substitute runtime/loader/config/pool or patch Vite to avoid the failed call.
- Observe only the existing intended spawn using the corrected bounded sanitized metadata and original synchronous error behavior. No standalone net use, connection inventory, new network probe, child stdout/stderr tap, credentials capture or additional spawned diagnostic command. Safe process/call identifiers may correlate records if multiple inherited preloads emit; otherwise do not pair interleaved attempts/errors speculatively.
- Freeze the two corrected scripts plus the existing13 source/runtime/evidence pins. Record exact command, nonsecret env delta, UTC/start/end, original call/session lineage, final exit and pre/post pins. Bound sanitized records and capture; do not label a tool output truncation limit a hard redirect cap. If the command yields, retain and poll its actual session rather than duplicate launch.
- Stop after that terminal outcome or actual tool refusal. Preserve raw failure evidence safely and distinguish startup denial from executed assertion results. No unchanged repeat, higher permissions, ACL/security change, install/lock refresh, alternate runtime or denial bypass. A generic renewed cause-resolution approval does not prove enforcement origin or authorize those changes.

Because the same intended command/shell/spawn/error are retained, a corrected observation-only preload can be cause-directed diagnosis rather than a bypass. The submitted unsafe logging is the reason to withhold this exact activation; the mere existence of prior runtime EPERM is not a blanket prohibition on new authorized diagnosis. This review neither runs nor activates the proposed command.

## Evidence verification

Current scripts directory is a real directory, attributes16, nonreparse; all examined file ancestry nonreparse/strict UTF-8. This confirms current location, not how historical AccessDenied was enforced or resolved. No mkdir/ACL attempt by reviewer.

All7 ready pins and all13 previous diagnosis pins match current bytes/hash (20 pin rows with overlapping paths). Existing screenshots/image-recovery/upload-preview/config/package and pinned installed dependency source remain unchanged. No complete dependency audit or old product review was reopened.

Recorded mock-tool-result.json: chunk7a4e36, exit0, wall0.3530651s, UTC2026-10-30T09:13:18.8959367Z to09:13:19.0952006Z, exactly6 PASS lines and MOCK_CHECKS_PASSED=6. Names match the six source checks: receiver/options/extra args/return; synchronous error identity/code; synchronous writer failure; unrelated calls; env/connection-stream nonaccess; default child async error/no listener. VM substitutes node:child_process with a fake; no real child/shell/Vite/net-use/native/network is exercised. This is recorded mock evidence only, not a new independent execution or permission/enforcer test. First PASS ended its submitted pure cycle.

Paths below relative to C:/Dev/qa-visual-automation/. Pins independently read/checked:

| Input/evidence | Bytes | SHA256 |
| --- | ---: | --- |
| frontend/scripts/trace-vitest-net-use.cjs | 1135 | `620bd438c977a63e3cfee003f23b77c5068d23e92061059ebcbda9023b54b08b` |
| frontend/scripts/trace-vitest-net-use.mock.cjs | 4146 | `82117d42728e861db74290f9793ec1e0f51186a9fc5b50f3fa9fd605d9de5140` |
| AGENTS.md | 31192 | `15ddc765757fd28b7a0436747cb31b6b47cd706a3b635d5649881161597ad057` |
| .orchestration/handoffs/PM-frontend-block-resolution-20261030-01.md | 3791 | `1c00dfb30dff124f7c6adb107367cab43829ba0295c53fd30ed8aae931d9bdbc` |
| .orchestration/handoffs/FRONTEND-OCR-001-04-spawn-trace-ready-20261030-01.md | 2981 | `8aeb41b0b2cdec6df04a919a0142b19c890bd7a00a511ee31714522be2cfec3f` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-ready-20261030-01/pins.json | 1121 | `b7e240147f1605fff64ea58a903fd39b1a7ff6827be0309926e7eee62e3ad13d` |
| .orchestration/reports/FRONTEND-OCR-001-04-spawn-trace-ready-20261030-01/mock-tool-result.json | 633 | `73fd88f28220f77c39ea14b3b99c1681d643f3309c92e7221aecd179bf753797` |
| .orchestration/reports/FRONTEND-OCR-001-04-vitest-spawn-diagnosis-20261030-01/pins.json | 2429 | `6aa0c17da08d3b136b0e9db282a547f2fa88406ded48c6e9c08960d25dd15f8e` |

## Disposition

Reviewer operations: read/hash/static source and recorded-result comparison only. Tests/mock/npm/Vite/child spawn reruns0; source/config/shared4/master edits0; no native/DB/host/network/connection listing/install/security/ACL/delete/push/new chat/helper. Only this own new report and matching handoff are written. Completed OCR reviews are not resumed. Product behavior remains NOT_RUN and previous source/type acceptance remains historical.

Next owner PM01a06f36-8c18-7e01-8783-34f726415b9b: route F1/F2 minimum source deltas to04, preserve recorded six PASS and previous failures, then decide a separately fixed exact diagnostic invocation. Required fixes2; proposed current npm observation not activated. No additional user permission question is needed for this internal coordination.

