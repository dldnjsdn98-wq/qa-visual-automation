# 03 startup P2 finite-wait delta — independent review

2026-10-31 Asia/Seoul. Reviewer08 → PM 01a06f36-8c18-7e01-8783-34f726415b9b.
Root C:/Dev/qa-visual-automation. Requested gpt-6.1-sol/high; actual unverified.

**ACCEPTED_BOUNDED_WAIT_SOURCE_PLAN_ONLY / mandatory finding 0.** The finite-wait finding in the previous review is addressed at source/plan level. PM may separately decide one invocation of the exact new caller below, including its narrowly specified owned-process termination policy. Runtime/timeout behavior is NOT_RUN; historical startup P2 uncertainty is not resolved by this review.

## Identity and reused evidence

Previous review C:/Dev/qa-visual-automation/.orchestration/handoffs/REVIEW-03-isolated-observation-preparation-20261031-01.md remains 9146 bytes / SHA256 02039d9ef9dacfe4cfdab8f977ebdbf6448200c1ca5dd9be95dad99c1265c38b. Its full fixed-builder import/top-level and ZIP/path review is reused, not reopened. Current AGENTS hash remains a628402ec1550d7526e38929342842b93f160e4fa28da77d60d5eaf5e7a17696.

Supply folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/.

| File in supply folder | bytes | SHA256 |
| --- | ---: | --- |
| observe-package-isolated-bounded.py | 8710 | 161ef93ae7bd7239a88681792363b610e58b0902b426831e1a339308760ea47e |
| run-static-observation-isolated-bounded.ps1 | 10190 | c3f93023a6123c196eaf736a5ae4e46659dc0178bd118212dc16d761d5cf74a2 |
| isolated-bounded-observation-plan.json | 11369 | 62c5f540bbbb42869a8f4704936701f637c22accaef29a3bdd19dad3ffb003a6 |
| isolated-bounded-preparation.md | 5354 | e279997c01159a7bb931175744d6d8a826a61d69e44caae3386b8d9588091e13 |

Independently checked all 23 plan pins and four submitted artifact pins (25 unique files): lengths/SHA256 match and checked files/ancestors have no reparse points. All 32 historical artifact pins in byte-acquisition-submission.json also match. Observer inverse replacement of only the plan/output names equals the old isolated observer byte-for-byte. Thus the previously reviewed -I/-S/-B, five startup flags, guarded full local builder import, payload/ZIP/actual-read bounds and exact OPC exception are unchanged; the observer is not stdlib-only.

New bounded capture/receipt and unused-pycache are absent. Old isolated capture/receipt also remain absent. These are current observations, not path reservations. Board DESKTOP-ENTRY remains REVIEW / awaiting this delta verdict. No shared state was edited. The owner's sidecar/AST claims were read as owner evidence; this verdict rests on independent source/plan inspection and hashes, with no duplicate worker or runtime test.

## Finite-wait and cleanup assessment

References below are to run-static-observation-isolated-bounded.ps1.

- Lines 42–55 start one monotonic child clock immediately after successful Start, include identity/capture setup in its 60000ms allowance and use only WaitForExit(remaining int). A late confirmation is timeout/non-success. This fixes the former parameterless child wait.
- Lines 60–70 permit at most one parameterless Kill request on the same retained Process created by this Start, after SafeHandle validity/reference, PID and startUTC checks. No process-name lookup, PID reacquisition, new Process object or tree kill is used. Identity failure makes no request and records an error. The single 5000ms termination clock includes identity checking/request and finite exit confirmation; late or missing confirmation remains uncertain. A handle, Dispose or GC alone is never recorded as exit proof. This is a proposed execution policy for PM to include explicitly in an activation, not a reviewer-executed termination.
- Lines 75–93 share one monotonic 10000ms allowance across both COPY tasks, both FLUSH tasks and both async DISPOSE tasks. They do not reset a budget per stream/phase. Wait uses the remaining integer budget; GetResult occurs only after IsCompleted is established. Faulted/cancelled tasks or cleanup errors enter the non-success path. There is no finally that synchronously disposes Process/pipe/pending capture streams; line 105 roots retained references through wrapper exit. The synchronous finally inside New-Json closes only its evidence file and is outside this managed capture-wait claim.
- Lines 94–119 obtain an exit code only after observed exit. Child timeout, late termination, unconfirmed drain/dispose or cleanup error prevent a successful result. UNKNOWN_STOP_NO_OVERLAP preserves identity/error and partial paths; incomplete or timeout capture is not given final hashes or io_drained=true. Copy IsCompleted fields alone are not treated as successful drain. Setup errors remain failed even if the child later exits normally. Child nonzero may have an honest EXITED terminal with complete capture, but produces FAILED_CHILD_EXIT/no successful post-check. Hash/evidence/postpin errors cannot produce wrapper success. The final success requires normal confirmed child exit0, all capture phases completed within budget, and unchanged postpins.
- Plan constants agree with code: child60000ms, common drain10000ms, termination confirmation5000ms, maximum invocation1. Fresh run/receipt/cache preflight, CreateNew raw/evidence files and xb receipt prevent overwrite; exact executable/argv/cwd and pre/post input pins remain connected. The additional code is confined to this wait/identity/evidence correction. No further capture framework is needed for this scope.

## Exact prospective activation and limits

PM may decide one exact invocation, cwd C:/Dev/qa-visual-automation:

```
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe -NoLogo -NoProfile -NonInteractive -File C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/run-static-observation-isolated-bounded.ps1 -PlanSha256 62c5f540bbbb42869a8f4704936701f637c22accaef29a3bdd19dad3ffb003a6
```

It starts only the pinned C:/Dev/qa-visual-automation/.venv/Scripts/python.exe with -I -S -B and the fixed bounded observer. Before activation, recheck exact pins, absent static-observation-isolated-bounded-execution-1 / static-member-observations-isolated-bounded.json / unused-pycache and no unresolved overlapping owned execution. Include the same-object maximum-one termination request and UNKNOWN/no-overlap/escalation policy in the exact PM decision. Any denial/drift/nonzero/UNKNOWN stops without retry, alternate runtime, deletion, overwrite or reset. Old e6f898... caller remains unactivated; acceptance applies only to this new identity.

The declared 75000ms sum bounds explicit managed waits. Process Start/Kill/property access, evidence file writes/Flush(true), hashes/postpins, filesystem/kernel calls, scheduling and runtime shutdown are not an OS hard wall-clock guarantee. Pending capture references do not prove cleanup or child exit. If the wrapper/evidence itself does not finish, retain UNKNOWN/no-overlap until ownership/termination is independently established; do not infer success from the allowance expiring. The plan discloses this limit, so no broader OS isolation framework is required for this source review. -I/-S likewise do not establish supplier signatures, COFF/ABI, native closure or qualification.

The actual follow-up must separately verify wrapper and owned-child exits, deadline/error fields, raw drain/hashes, postpins and the fresh receipt's five flags before adopting any new observation. Source acceptance is not that result. Historical GET1 remains consumed, previous artifacts/recorded exits and old startup UNVERIFIED/noReset stay intact. Operational HOLD and other product/native gates are unchanged.

Reviewer work: source/JSON/text reads, inverse byte comparison, hashes and path checks only. Python/import/observer/wrapper/raw-unit/pytest/GET/extraction/install/native/build/DB/HTTP/ACL/delete/push execution and product/shared writes: **0 / NOT_RUN**. No runtime PASS or historical P2 resolution is claimed. Only new output is this review file.
