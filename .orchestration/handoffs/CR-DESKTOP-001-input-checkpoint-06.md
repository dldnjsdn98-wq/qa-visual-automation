# PM01 concrete desktop input checkpoint

2026-09-29. Root: C:/Dev/qa-visual-automation. Continuation of local-adoption-05; no expanded execution authority.

## Current work and ownership

| Task | Owner | Status | Dependency / requested model |
| --- | --- | --- | --- |
| CONTRACT-DESKTOP-LOCAL-001 |03|READY_FOR_REVIEW, Architect input only| Adopted scope; highest Astra/medium |
| FEAS-DESKTOP-SHELL-001 |04|READY_FOR_REVIEW, Architect input only| Adopted scope; high Sol/high |
| FEAS-DESKTOP-OCR-PACKAGE-001 |05|READY_FOR_REVIEW, Architect input only| Adopted scope; high Sol/high |
| CONTRACT-DESKTOP-QUEUE-001 |06|READY_FOR_REVIEW, Architect input only| Adopted scope; high Sol/high |
| ARCH-DESKTOP-CONTRACT-001 |02|IN_PROGRESS observed| All four final owner inputs for final submission; highest Astra/medium |
| REVIEW-DESKTOP-CONTRACT-001 |08, existing chat 리뷰|BLOCKED| Exact integrated package plus PM activation; highest Astra/medium |

Goals, file claims, completion criteria, difficulty rationale and proposed verification remain those in local-adoption-05. Existing role-owned subagents continue disjoint work; no duplicate parent or child assignments. Actual served model identities remain unverified.

## Pinned inputs

- Queue report `.orchestration/reports/CONTRACT-DESKTOP-QUEUE-001-06.md`: `166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025`.
- Shell report `.orchestration/reports/FEAS-DESKTOP-SHELL-001-04.md`: `8489f1f5ef182bb160e735c135448397f9482a16854064a1e1f9edad4018b312`.
- Shell later addendum `.orchestration/reports/IMPACT-DESKTOP-UI-001-04-github-oss-addendum.md`: `d5a45731b9980bd89b23a794f2949e1755e514af6f0ba5d5a6539f466cdd96a7`; explicitly outside prior planning review, requires integration.
- OCR report `.orchestration/reports/FEAS-DESKTOP-OCR-PACKAGE-001-05.md`: `15efba036c120858df66ab0b402126e6ce8c835ca7a46d74bc369c9137a30d80`.
- OCR handoff `.orchestration/handoffs/FEAS-DESKTOP-OCR-PACKAGE-001-05.md`: `be366131f738905c1b2dd95a476f4967a5494fba42bf050fb1bc9eb43c4c5829`.

- Backend final `.orchestration/reports/CONTRACT-DESKTOP-LOCAL-001-03.md`: `9a81fe32cc6592eabd16618620f9ac9f0a73c5aabc6712f7f176bdedcaa91972`, received and matched after the initial three-input checkpoint.

PM independently matched these saved hashes using Get-FileHash. Owner static findings are inputs, not PM product verification. All four owner finals are now available; integrated02 paired handoff was still absent at this checkpoint.

## Integration requirements

1. Preserve fixed existing origin and wire/disk v1. Existing HTTP bindings remain HOLD, no automatic HTTPS rebind. Authenticate actual pinned TLS connections before sending credentials/body; fence all uploads on auth loss instead of terminal-failing individual items.
2. Retained supervisor/data-root lock, producer drain, cooperative uploader exit, real spool lock retention, service stop, activation-time revalidation and write-free probation must form one consistent lifecycle. Queue deadlines30/135/5/30 seconds are proposals requiring integrated disposition.
3. Shell renderer receives only bounded typed domain operations. Updater defaults/feed/quit paths cannot bypass coordinator and authorized TUF asset handoff. Stable bootstrap, retained slots and rollback are separate required responsibilities.
4. OCR profile admission is not retained executable/model routing; job fencing is not update-generation fencing. Exact payload references must resolve or activation blocks. PyInstaller one-folder remains a candidate, not adopted or qualified packaging.

## Actions and validation

Existing02 and03 received the exact queue input and auth/origin/deadline issues successfully;02 also received shell/addendum pins. Delivery is not completion. Current02/03/04/05 activity was checked via wait_threads;04/05 later submitted exact saved outputs. No new app chat was created.

Actual PM checks: Get-Content/rg scoped documents, Get-FileHash five named artifacts, git status read-only, list_threads and wait_threads. Product tests/build/export/TLS/DB/native/installer/update execution: NOT_RUN because only static contract work is activated. Historical tests remain historical. Phase1/2 accepted evidence and other-owner artifacts are preserved; Phase3 IN_PROGRESS, all desktop/P3 AC NOT_RUN. No commit/push/ACL/security changes.

Latest delivery:02 received final03/05 identities successfully. Backend WRITE_ENABLE_INTENT marks POSSIBLY_WRITTEN before gate-open; this narrows06's rollback shorthand.02 must resolve this boundary explicitly, with forward recovery/hold after possible writes unless independently proved compatible. No automatic stale data restoration.

Next:02 integrated package with all four inputs and addendum delta ->PM exact package check ->existing08 independent review ->separate bounded implementation activation. CPU/minimum Windows, exact release literals and signing/distribution custody remain unresolved rollout inputs.
