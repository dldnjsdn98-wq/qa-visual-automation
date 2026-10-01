# PM01 exact desktop contract design disposition and Stage B activation

2026-09-30 KST. Root C:/Dev/qa-visual-automation. Current AGENTS applies. PM independently read and matched final r3 review/handoff and exact author contract/handoff; existing08 turn01a0f28b-7288-7571-be9c-55d680e0c903 observed COMPLETED/no error.

## Design disposition

ACCEPTED exact complete r3 DESIGN ONLY:
- Contract docs/architecture/desktop-local-contract-r3.md SHA2562b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3.
- Author handoff488afb25261e56bb128cb8d923eab38f8967a0d7c4ad10c827bc0d6b5da30503.
- Independent .orchestration/reports/REVIEW-DESKTOP-CONTRACT-001-08-r3.md SHA256ebd4b96fe9c6b2a1d2791042a6e94493779dfeafc1685f26f2d3efd9265b6649.
- Independent handoffcbccf033efea2fe6ecd0c891fa70af3630800f877bc2fcafe8ff8f64aa14266e.

Both R08-DESKTOP-CONTRACT-001 and002 design-closed. Architect, four incorporated owner input notes and independent contract review are DONE for exact design deliverables only. Preserve all history and failed initial usage turn; current r2/r3 completed reviews are separate. PM adopts reviewed normative authority/IPC/lifecycle/compatibility/resource boundaries as requirements for separately claimed stages. This does not select rollout platform/release/security literals or prove runtime enforcement.

Nonblocking erratum recorded WITHOUT rewriting accepted bytes: longest NORMALIZED_EMPTY_EXPECTED is25 characters; explanatory escaped enum312 rather than306 and metadata3120 rather than3114. All remain below the unchanged normative4096-byte per-row reservation, so body/U/Q limits and002 closure are unchanged. Later authors use corrected explanation; no r4 or duplicate review required for this note.

Phase1/2 retained,Phase3 IN_PROGRESS,AC-DESKTOP-01..08 andAC-P3-01..04 NOT_RUN. Full desktop operation,PG/TLS/auth/bootstrap/queue/OCR/native/installer/update/release proof remains gated. Exact numeric/parser/serializer/copy/ICU/cleanup/60s,CPU/minWindows,rights/native payload/license/signing/hosting/version-tag-file decisions remain OPEN.

## Ready next task: PROOF-DESKTOP-EXPORT-001 /04

Goal: execute reviewed StageB's smallest isolated static UI proof with ALREADY INSTALLED pinned tools, establish whether config-only output export emits local immutable assets without a Next/dev server. This is a newly scoped feasibility task, not reopening completed Phase1/2 or accepted FEAS-DESKTOP-SHELL-001. Existing04 chat only.

Owner/write claims:
- Unique new disposable root under `.pytest_cache/desktop-export-04/<unique-id>/`, with physical UI/dependency copies,build cache and outputs only.
- Own `.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04.md`, `.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/` for source/environment/command/result/output manifests and bounded logs.
- Own `.orchestration/handoffs/PROOF-DESKTOP-EXPORT-001-04.md`.
- Original frontend,shared dependency tree,other-role reports,PM state,DB/spool/user data unchanged. Do not overwrite or recursively delete an existing root; keep proof evidence instead of automatic cleanup.

Dependencies/entry:
1. Exact accepted r3 design and04 feasibility8489f1f5 plus addendumd5a45731 are confirmed. Original04 command's shared node_modules junction is NOT authorized because it permits original-tree mutation.
2. First check actual cwd/root,installed Node/Next/TypeScript/npm path/version/engine and existing lock;no fresh install/network/download/security change. Missing/incompatible tools -> NOT_RUN with reason,not install/fallback.
3. Prove copy isolation before execution. Physically copy only named UI app/components/lib/public if present,package+lock/typecheck configs/tests needed;exclude .env*,credentials,.git,user data,generated/cache/output/node_modules from UI copy. Use a separate physical dependency copy;no junction/symlink/hardlink/shared-write path. Verify resolved source/destination stay intended roots;refuse unaccounted reparse/link/unsafe copy rather than modify permissions or share writable deps. Needed dependency closure must be present;do not fetch it. Record actual paths/identities and separation. Do not follow links into secret/cache/profile roots.
4. Use only config seam changing output standalone -> export in the COPY. No renderer/API adapter/product source fixes in this task. Ensure no build-time remote font/API/plugin fetch or server launch;disable Next telemetry in task process;do not print environment secrets or copy .env. If a source blocker is found,record exact smallest delta for later disposition.

Authorized executions once entry succeeds:
- Existing installed TypeScript typecheck in copied cwd (`npm.cmd run typecheck`,or equivalent exact copied compiler command after resolving runtime).
- Existing installed Next static export build in copied cwd (`npm.cmd run build` with copied export config,or exact copied CLI `node .../next/dist/bin/next build <ui> --webpack`). No npm install/ci/exec auto-download,Electron launch,browser/server,API/PG/OCR/uploader/native probes.
- This compiler authorization includes ALREADY INSTALLED pinned Next compiler dependencies such as SWC within the isolated copy. It does not authorize payload acquisition or OCR/PG/installed-app native probes. Confirm required compiler payload exists before build;missing payload is NOT_RUN,never an automatic download.
- Inspect generated out/index.html,_next assets and local references;record output inventory/digests,server-required diagnostics/routes and complete command exit status. A successful build alone is not embedded-app workflow/security qualification.

Completion: saved exact source/copy/config/tool manifest,actual command/environment/results/log/output pins,copy-isolation evidence and original-source/dependency metadata preservation,GO/NO-GO/UNKNOWN static-export finding,remaining blockers and future packaged custom-protocol proof NOT_RUN. Report READY_FOR_REVIEW to PM. Meaningful failed typecheck/build is not success;blocked action is not repeatedly invoked or bypassed. One bounded config-only fix is already selected;unexpected further source/dependency change needs PM disposition. Independent REVIEW-DESKTOP-EXPORT-001 waits exact submission and PM activation;no AC-DESKTOP PASS from proof alone.

Difficulty medium,gpt-6.1-sol/medium,actual unverified: existing source/runtime build seam and strict filesystem-copy isolation;no installer/native lifecycle scope. Reuse own suitable agents only for disjoint read-only generated-asset review or bounded source blockers while parent owns copying/build. No duplicate build/test runs,new app chats or claiming new model routing via override-less resumes. If copy/permission/environment blocks,reassess condition without treating it as model inadequacy.

Other roles:03/05/06 and07/09 WAITING for later explicit native/runtime/file claims;02 design complete,08 next independent proof review waits. No bootstrap/main/preload or production API claims in this activation. No source install/package/TUF/signing/CI/security/ACL/DB/reset/delete/commit/push/deploy. Remaining implementation stages require their own concrete owner/env/fixture gates. Next:04 preflight -> isolated typecheck/export -> exact proof report ->08 independent limited evidence review ->PM next StageC/D claims and prerequisites.
