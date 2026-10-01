# Handoff: REVIEW-ARCH-OCR-HARNESS-001 / Reviewer08 / r2

- Date/root:2026-09-28; C:/Dev/qa-visual-automation.
- Overall result: **CHANGES_REQUESTED, exact design scope only**.
- Per finding: **R08-HARNESS-001 ACCEPTED (migration design correction); R08-HARNESS-002 CHANGES_REQUESTED (normal R retirement/host terminal authority)**.
- Activation SHA256: `2ad1e8c7f7aa0cd834fe620646b0775a46465d3cb95a421d37304e14a86b27cc`.
- Architect r2 report SHA256: `2ec99d009bbf43dba04a086aaaa960d232eaf615a8574ef81bccb906c34b0d12`,58108 bytes; handoff `cc1c8595fabb4f5148b967c96fe0f5da0f6b6852008c492bd6d6535dc93be301`. Named hashes matched; complete327-line report read in untruncated slices.
- Changed files: only .orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08-r2.md and this paired handoff. No product/contract/PM-state changes.
- Saved Reviewer r2 report SHA256: `d332c2e4224147936eeb1e2e814e961668fdd68ff1ddc27fa877840d364aed16`.
- Requested highest gpt-6-astra/medium; actual unverified. Parent bounded review, no new/support/Backend agent duplication or app task. Branch/commit null/null.

## Disposition and required correction

001 now specifies host CLI -> private gateway -> retained relay child, one-use binding/token, qualified no-spawn bootstrap, result/direct reap/gateway/CLI/server-quiescence conjunction and nonblocking completion relay. ACCEPTED for specification only; implementation/platform qualification remains held.

002 now supplies closed schemas, bootstrap identities, roles, digest/sequence rules, preauth caps/nonrenewable timers and bounded control/event processing. However r2 lines141/254 quarantine every R TLS loss, line185 grants EVIDENCE phase only to R, and201-202 allow host stop only in TEARDOWN and remove only in EVIDENCE. Natural successful R/container exit therefore revokes the host before removal; stopping R in TEARDOWN also removes the only actor able to request EVIDENCE. Entering EVIDENCE first forbids stop and does not exempt subsequent normal EOF. No explicit terminal handoff/CLOSED transition resolves this.

Minimum correction: exact authenticated normal-retirement and bounded host-local terminal authority, including evidence/DB/writer/helper/child predicates, phase/stop/remove/CLOSED ordering, precompleted versus post-Linux publication requirements, and unexpected/lost/late EOF behavior. No clean-EOF-only authorization, ordinary cleanup after uncertainty, reconnect, replay or independent controller. Report contains exact lines and required static success/failure traces.

## Verification and remaining gates

Actual commands: Get-Location; named Get-Content/focused numbered slices and rg; Get-FileHash/Get-Item; Test-Path (both own outputs absent). Saved readback/hash is document verification only. Tests/imports/native/TLS/process-loss/DB/model/Docker/build/security/ACL/provisioning/blocked-check retries/commit/push NOT_RUN. No39/42/14 repetition.

Full17/18/19 preservation UNCONFIRMED, historical matches not upgraded. Native lock-held Popen/pq-send responsiveness unqualified; requested/effective revoke distinction is not a100ms completion SLA. All actual environment/credential/confinement/bridge inputs remain unqualified. Topology PROPOSED_NOT_ADOPTED; canonical ARCH-OCR-001 DONE. Source/runtime/admission/04/final08 and other existing holds retained; AC-P3-01..04 NOT_RUN, Windows3/cleanup2/Korean/bothOS/original-history/product-lease guarantees unchanged.

Next owner PM01: record exact per-finding disposition and route only the remaining shutdown correction to Architect02 under separate authorization, then exact independent reconsideration. No implementation or runtime activation. User standing authorization permits delivery of this result to existing PM; send confirmation is separate from this saved artifact.
