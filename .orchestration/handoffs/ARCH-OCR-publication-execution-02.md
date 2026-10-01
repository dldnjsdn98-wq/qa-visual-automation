# Handoff: ARCH-OCR-HARNESS-001 / Architect02

- Date/root: 2026-09-28; C:/Dev/qa-visual-automation.
- Status: READY_FOR_INDEPENDENT_DESIGN_REVIEW; NOT_EXECUTABLE. PM owns promotion. Canonical ARCH-OCR-001 remains DONE.
- Activation: PHASE-3-publication-execution-architecture-01.md SHA256 c4f389941d5940b273c1d91b208fca72f45f1dfd71ce8760c53482014efb4654, matched by actual Get-FileHash.
- Changed files: only this handoff and `.orchestration/reports/ARCH-OCR-publication-execution-02.md`.
- Report SHA256: cdd69bdb05767ab95714fff70cab8c042a2cd9f3eca508dac5e8a2e6c5b80636 (raw bytes, actual Get-FileHash).
- Requested/actual model: highest Astra/medium / unverified. Parent bounded work; no available Architect agent identifier, no duplicate Backend assignments, no new app task.
- Branch/commit: null/null. No commit/push.

## Reviewable recommendation

One host Controller/broker, TLS1.3 mutual certificate authentication and closed typed RPC, AppContainer and Landlock/seccomp publication helpers, retained process/pipe enrollment, explicit runtime/pytest bootstrap. Critically, the host owns the administrative PostgreSQL connection/lease and actual dispatch. A Linux callback cannot receive a grant and execute later after host revocation. The report gives that failing trace and rejects a cached-permit implementation.

The selected amendment replaces Linux PostgresAdapter internals with typed host requests; fixed migration code remains inside the exact existing2GiB container and is admitted as a host-launched child invocation. OCR/application SQL stays Linux. This is a proposed harness ownership/wiring change requiring explicit PM and Reviewer08 acceptance. It is not a silent claim of compatibility with the unchanged18 facade. If host administrative connectivity or the ownership amendment is disallowed, retain technical HOLD; no distributed-lock or weaker revocation fallback is approved.

The report assigns exact prospective Backend files and dependencies, message/error/credential lifetimes, enrollment order, local admission/revocation linearization, no-resume/uncertain-cleanup behavior, confinement limits, and separate static/in-memory/loopback/helper/bridge/DB-model gates. Missing actual environment values remain unknown. No API name or declared import is treated as isolation evidence.

## Actual checks and limitations

- Read-only Get-Location confirmed the approved cwd. Get-Content/rg source and saved-review inspection completed. No candidate import or test execution.
- Official Microsoft AppContainer, Linux Landlock and CPython ssl pages were read through browser tools. Documentation is API basis, not actual environment qualification.
- Get-FileHash independently returned the report and activation hashes above. Scoped git status showed only the new report at that point (handoff had not yet been created); this is not a repository-wide cleanliness claim.
- Preservation checker attempted Get-Content/ConvertFrom-Json, Get-Item and Get-FileHash over each files array of realrunner-manifest17, publication-manifest18 and publication-fake-manifest19, then attempted `[pscustomobject]@{manifest=...;sha256=...;count=...;mismatches=...} | ConvertTo-Json -Compress`. PowerShell constrained language rejected all three result-object conversions: `Only core types are supported in this language mode`. No validated per-manifest summary was returned. Consequently full hash/length preservation verification is **UNCONFIRMED**, not PASS. The tool's aggregate exit0 does not erase those errors. No retry, escalation or alternate-runtime bypass was attempted.
- Report statement about final preservation checking refers to that attempted check and this explicit unresolved result. Existing17/18/19 were read only; neither apply_patch operation targets them. Independent reviewer should perform the bounded raw-byte inventory under separately allowed tooling before accepting the packet.
- Tests: NOT_RUN. Native/helper/process-loss/transport qualification: NOT_RUN. Docker/build/DB/model/source application/security changes: NOT_RUN. Historical39/42/capture14 not repeated. No runtime PASS claimed.

## Retained gates and next action

AC-P3-01..04 NOT_RUN; source/runtime/admission, Frontend04 and final08 HOLD/BLOCKED. Windows same-cause3 and historicalcleanup2 pause remain. Product PostgreSQL durability, worker lease, both-OS-before-AVAILABLE,300s/2GiB and original-data preservation unchanged. Revocation forbids ordinary cleanup; pending native/DB/container outcomes can remain UNCONFIRMED.

Next owner PM01: verify the hash-bound report, obtain Reviewer08 independent design disposition including the host-admin/migration amendment and preservation inventory, then separately assign bounded successor implementation to Backend03 if accepted. Backend03 must not begin source application, provision credentials/rights, probe the paused environment or execute any proposed test on the strength of this handoff. Specific outstanding environment inputs and validation falsifiers are listed in the report. Author does not self-approve the design or activate later work.
