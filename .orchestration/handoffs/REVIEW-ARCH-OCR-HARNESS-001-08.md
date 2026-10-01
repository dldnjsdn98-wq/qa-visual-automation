# Handoff: REVIEW-ARCH-OCR-HARNESS-001 / Reviewer08

- Date/root: 2026-09-28; C:/Dev/qa-visual-automation.
- Result: **CHANGES_REQUESTED, design only**. Not final REVIEW-OCR-001 and not implementation/runtime acceptance.
- Activation: .orchestration/handoffs/REVIEW-ARCH-OCR-HARNESS-001-01.md, SHA256 `995586eb9898da10bb227e6267507edfac02a2aa9b9bd4e27d7aa648010ae925`.
- Exact Architect report: .orchestration/reports/ARCH-OCR-publication-execution-02.md, SHA256 `cdd69bdb05767ab95714fff70cab8c042a2cd9f3eca508dac5e8a2e6c5b80636`.
- Exact Architect handoff: .orchestration/handoffs/ARCH-OCR-publication-execution-02.md, SHA256 `9981407b2bc2f18f1321fbab95e85ab51c53a23902a94bb0a8eb972d42d2af34`.
- Changed files: only this new handoff and .orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08.md.
- Reviewer report SHA256 (saved readback): `e8694ee24f65e6cfed725b262ccdaed882ee14cc1766f509bd7a43753d01db2a`.
- Contract changes: none. Host-admin/migration topology remains PROPOSED_NOT_ADOPTED; canonical ARCH-OCR-001 remains DONE.
- Requested model: highest gpt-6-astra/medium; actual unverified. Parent static review, no new agents/app tasks or Backend duplication. Branch/commit null/null.

## Required findings

1. **R08-HARNESS-001 / P1:** define migration-child private input/enrollment/result transport and positive termination/writer proof. Host Docker CLI identity and the pytest parent's pass_fds socketpair do not supply that path for a separately Docker-exec-created child. Supply exact one-use identities, credential channel, deadline/relay sequencing and cleanup predicates; missing/late evidence means quarantine, never retry/DROP. Retain same-container2GiB/no-extra-swap and unchanged budgets.
2. **R08-HARNESS-002 / P2:** supply closed message/operation body and role/state tables, HELLO bootstrap rules and pending TLS/HELLO/frame global/per-peer bounds and deadlines. Enrolled-client limits alone do not bound pre-authentication resources. Define slow-peer/saturation behavior, control priority and default denial.

Full counterexamples, source locations and closure evidence are in the paired report. These are concrete specification gaps, not observed runtime failures. Host-local admission is a sound direction for the remote cached-grant problem; native lock-held Popen/pq-send responsiveness remains an additional execution blocker requiring explicit treatment and later qualification, not an assumed100ms guarantee.

## Checks and limits

Get-Location/named Get-Item/Get-Content/focused rg reads and exact Get-FileHash completed. Activation/report/handoff hashes MATCH, including resumption recheck. Both own output paths were absent before creation. Saved document readback/hash is artifact verification only. Earlier file-name discovery encountered AccessDenied in historical temp directories; no retry or bypass. Full17/18/19 preservation remains **UNCONFIRMED**; targeted reads/hashes do not replace it. Earlier PM matches remain historical.

All tests, imports, native/helper/process-loss/transport/DB/model/Docker/build/security/ACL/provisioning operations: **NOT_RUN**. API documentation consultation remains Architect-attributed; exact native implementation feasibility is not independently certified. No source/contract/PM-state modification, commit/push or outbound chat message.

## Gates and next owner

PM01 routes the two findings to Architect02 for a separately authorized revised design and new exact identities, then independent reconsideration. No implementation activation until required design/preservation gates are legitimately resolved and PM explicitly adopts topology and file claims. Environment/security owner must identify approved connectivity, keys/identities/grants and platform/store/bridge inputs; absent inputs retain HOLD. New provisioning/security changes need explicit authorization, not an implementation assumption.

AC-P3-01..04 NOT_RUN; source/runtime/build/admission/Frontend04/final08 holds unchanged. Windows same-cause3/historicalcleanup2 pauses, Korean qualification, bothOS, originals/history, product DB durability/worker leases and no automatic resume/replay/deletion remain intact. Host/storage/transport failure remains outside the temporary guarantee.
