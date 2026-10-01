# Handoff: ARCH-OCR-HARNESS-001 / Architect02 / r2

- Date/root: 2026-09-28; C:/Dev/qa-visual-automation, confirmed by Get-Location.
- Submission: bounded design correction for R08-HARNESS-001 P1 and R08-HARNESS-002 P2 only, with directly related clarifications.
- Status: SUBMITTED_FOR_INDEPENDENT_REREVIEW; NOT_EXECUTABLE. Existing independent review_result remains CHANGES_REQUESTED. Host-admin/migration topology PROPOSED_NOT_ADOPTED; canonical ARCH-OCR-001 remains DONE.
- Activation: `.orchestration/handoffs/PHASE-3-publication-execution-rework-01.md`, SHA256 `2298aa1ddcf06203cc2c72095d216e9dd27dea2e81f0cd2638b1a9df0506632d`, independently matched this turn.
- Reviewer findings: `.orchestration/reports/REVIEW-ARCH-OCR-HARNESS-001-08.md`, SHA256 `e8694ee24f65e6cfed725b262ccdaed882ee14cc1766f509bd7a43753d01db2a`; paired reviewer handoff `1bb1b5d35d9b6423ff98d82ed1fc3b9c6549724ef0b14446added7989a70595c`, both independently matched.
- Changed files: only this handoff and `.orchestration/reports/ARCH-OCR-publication-execution-02-r2.md`. Existing r1/17/18/19/reviewer/canonical/product/PM state not written.
- **Final r2 report raw SHA256: `2ec99d009bbf43dba04a086aaaa960d232eaf615a8574ef81bccb906c34b0d12`; bytes:58108.** Get-FileHash/Get-Item over the final saved report returned these values. Earlier intermediate r2 hashes are superseded by this final one.
- Requested model: highest Astra/medium; actual served model unverified. No suitable existing Architect agent ID available in supplied state/tool inventory; bounded parent work only. No new agent/app task or duplicate Backend assignment.
- Branch/commit: null/null. No commit/push.

## Corrections submitted for independent closure

R08-HARNESS-001: report sections3-5/7/9 now specify a single concrete route. Host admits attached non-TTY `docker exec -i` of a fixed gateway, sends a one-use binding/token through stdin; gateway presents it to the already enrolled runtime relay's private AF_UNIX socket. That relay directly creates/retains/reaps the actual migration child and supplies its existing approved DB credential through an inherited socketpair after mandatory bootstrap/no-spawn readiness. Gateway/CLI/actual child are separate identities. Docker daemon ExecID is explicitly unavailable/null under this CLI interface and never fabricated.

Successful migration requires exact child result **and direct reap**, no descendants under the qualified mandatory profile, gateway exit observation, host CLI reap, live controller/ownership/lease and fresh server-wide owned-database session/prepared-transaction absence. Normal teardown still independently fences connections and repeats exact ownership/zero-writer checks. CLI death, missing input, duplicate registration, missing reap, server query surviving child exit, lost final reply or child surviving relay loss quarantine without retry/DROP/lease-release inference. Separate event/control handling while pytest's request is outstanding, and sending gateway finish before waiting for final host reply, eliminate the specified relay deadlock. All stages share the fixed15s control/phase/absolute deadline; same-container2GiB/no-extra-swap,300s productive/600s outer remain unchanged. No Windows migration or per-statement permit expansion.

R08-HARNESS-002: sections6-8/10 supply closed pre-enrollment CHALLENGE/HELLO/WELCOME forms, exact tagged request/body/reply/operation schemas, parent-child private binding, hash coverage excluding only the digest field, per-direction/lane/child sequence rules, state transitions and default-deny role authorization. Migration intent uses B0 before adding its resulting record hash to B, avoiding a circular digest. Network and logical-principal counts are separate: max8 role-reserved logical slots including proxies/helpers, max4 pending TCP peers/1 per source and1 established runtime TLS; pending local gateway has its own cap1. Absolute handshake/HELLO/partial-frame deadlines do not renew with trickled bytes. Bounded buffers, accept/parse/pump quotas, pre-reserved event/control slots and timer priority are explicit. Unauthenticated saturation drops pending peers without evicting/revoking enrolled authority. OpenSSL/kernel allocations are explicitly outside the stated application/BIO byte accounting and remain native qualification inputs.

Compact finding-to-section/falsifier matrix is in report1; adversarial paper traces are in9/10. These are **authored static closure definitions**, not executed cases or independent acceptance.

## Actual checks / results

- `Get-Location`: approved root confirmed.
- Named `Get-Content`, focused `rg -n -C`, `Select-Object` slices: AGENTS/02 role, activation, Reviewer report/handoff, r1 design, current relevant state/task/acceptance/decision entries, runtime18/core17 lifecycle inspected. Combined long output had truncation; focused reads supplied the relevant lifecycle/state/saved-r2 sections. No full historical audit claimed.
- `Get-FileHash -Algorithm SHA256 -LiteralPath <named activation/review files>`: MATCH against all three current pinned identities above. These ordinary hashes are not a recreated preservation checker.
- `Test-Path -LiteralPath <each of the two r2 output paths>`: False before creation.
- `apply_patch`: only two new Architect r2 Markdown artifacts authored. Report corrections were reviewed with named Get-Content/focused rg readback; final report hash/length above observed. Final handoff hash is supplied with delivery after it is saved, avoiding a self-hash cycle.
- Official Docker exec documentation read through browser: supports attached stdin, non-TTY choice, container environment inheritance and exec lifetime caveats. No Docker operation executed. Additional Python/Linux API references in report are explicitly not freshly fetched/tested this turn; they require exact implementation review.
- Tests/imports, AST or candidate execution, native/helper/process-loss/TLS/DB/model/Docker/build/security/provisioning/permission probes: **NOT_RUN**. No fake39/42/capture14 rerun.
- Full17/18/19 preservation: **UNCONFIRMED**. No rerun/reconstruction of the blocked checker, alternate runtime/mode or bypass. Prior PM checks remain historical.

## Remaining blockers and next owner

Native Popen/pq-send lock-held responsiveness remains unqualified. Report2 distinguishes revoke_requested from effectively_revoked;100ms pump target does not imply completed revocation. Existing credential locality/exposure, actual helper shim/filter bootstrap, migration/gateway no-spawn compatibility, all actual endpoints/keys/rights/bridge/store/native dependencies and positive writer proof remain runtime qualification requirements, not discovered facts. Topology adoption and full preservation are unresolved prerequisites. No new certificates, roles, grants, ACL/firewall or security changes authorized.

Next owner PM01: verify the two exact new artifacts, then separately activate existing Reviewer08 for exact r2 reconsideration. Parent ARCH-OCR-HARNESS-001 remains CHANGES_REQUESTED until independent closure; author does not change task state or self-approve. No Backend implementation/source/test/provisioning activation follows from this handoff. No new outbound chat authorization is inferred from the relayed correction request; saved artifacts/final delivery are available to PM.

All AC-P3-01..04 NOT_RUN; final REVIEW-OCR-001, Frontend04/live/admission/source/runtime remain HOLD/BLOCKED. Windows same-cause3/historicalcleanup2 pause, Korean bridge/smoke, both-OS-before-AVAILABLE, originals/history, product PostgreSQL durability/worker lease and300s/2GiB requirements preserved. Host/storage/transport/sole-controller loss never authorizes automatic resume/replay/deletion; cleanup can remain UNCONFIRMED.
