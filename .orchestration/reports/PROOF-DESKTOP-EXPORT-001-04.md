# PROOF-DESKTOP-EXPORT-001 / Owner04 Stage B preflight submission

Date: 2026-09-30 KST

Status: `READY_FOR_REVIEW_OF_BLOCKED_PREFLIGHT`; compiler/export proof remains incomplete.

Requested model: `gpt-6.1-sol/medium`. Actual executing model: `unverified`.

## Outcome

Static export remains **UNKNOWN / NOT_RUN**. The physical-copy and pinned-tool entry gates were not satisfied, so no copy, TypeScript compiler or Next build was executed. This is an evidence submission for PM disposition, not a successful export proof or task-completion claim.

Two independent entry issues were observed:

1. The six inspected dependency entry points are junctions into `.pnpm`; 37 immediate sibling dependency links were observed without recursively materializing the graph. Inspected installed package metadata and SWC payload have hardlink count 2. No fully accounted, link-free physical dependency closure was established. Following these links during a recursive copy, reproducing junctions, or using shared dependencies was not attempted. Hardlinks in the source are evidence of shared storage; a later separately validated byte-copy approach could eliminate destination sharing, so this is not a claim that physical copying is impossible.
2. Installed packages do not match the existing `frontend/package-lock.json`. The task requires already installed pinned tools; adopting a different installed resolution or regenerating/installing dependencies requires PM disposition. No such substitution was made.

| Package | Existing package-lock version | Installed package version |
| --- | --- | --- |
| Next | 16.3.4 | 16.3.6 |
| TypeScript | 5.9.3 | 5.9.3 |
| React | 19.2.8 | 19.3.0 |
| React DOM | 19.2.8 | 19.3.0 |
| jsdom | 30.0.1 | 30.1.1 |
| Vitest | 5.0.0 | 5.0.1 |

No test/build failed: neither was started. The preflight inspection itself returned exit 0 and reported `NOT_ESTABLISHED`. No sandbox rejection or permission retry occurred.

## Authority and preserved inputs

Activation: `.orchestration/handoffs/CR-DESKTOP-001-contract-disposition-09.md`. Its later compiler/SWC clarification was received during this task; the clarified file hash is `96b6d115ae4b13391c635aff0ad9840782d2e7f74485624d61d630a53a6c4801`. The earlier hash observed by the initial scanner remains in `source-before.json`. This is a PM-authored clarification, not an Owner04 change or an original-Frontend mismatch.

Accepted r3 `docs/architecture/desktop-local-contract-r3.md` hash: `2b4ee1f81fc877d074903ccbfea05afef164ea6e2e007031ef2023a78be2e0e3`.

Preserved FEAS report hash: `8489f1f5ef182bb160e735c135448397f9482a16854064a1e1f9edad4018b312`. Preserved OSS addendum hash: `d5a45731b9980bd89b23a794f2949e1755e514af6f0ba5d5a6539f466cdd96a7`.

Existing Phase1/2 results and R08-DESKTOP-CONTRACT-001/002 design closure remain as recorded. Phase3 remains IN_PROGRESS; all AC-DESKTOP-01..08 and AC-P3-01..04 remain NOT_RUN.

## Environment and dependency identities

Verified cwd/root: `C:\Dev\qa-visual-automation`.

Unique disposable root created once: `.pytest_cache/desktop-export-04/dfecb1c4-5b87-478e-a1c9-a73961079292/`. It contains only `PREFLIGHT-NOT-RUN.txt`; no UI/dependency/config/cache/output copy was created. The destination ancestors were checked for symbolic links and resolved-path changes before creation. No existing proof root was overwritten or removed.

Host: Windows NT `10.0.26200.0`, x64, PowerShell `7.6.5`. This host identity does not select minimum supported Windows/CPU.

Node: `C:\Program Files\nodejs\node.exe`, `v24.19.0`, modules ABI `137`, N-API `10`; executable SHA-256 `3602f2bb1a10f2cbab4c36886218a33c1ab3db87290e73b033c46c77147d0237`. npm: `C:\Program Files\nodejs\npm.cmd`, `11.17.0`.

Installed Next `16.3.6` declares Node `>=20.9.0`; TypeScript `5.9.3` declares Node `>=14.17`. Host Node satisfies both engines, but this does not cure the lock mismatch or copy-isolation gate.

Installed SWC `@next/swc-win32-x64-msvc` `16.3.6` payload exists inside the intended dependency root: 106,190,336 bytes, SHA-256 `7a9c553cb7efe1fd2529aa8c18e17d02cd80dfdb49a6b99ddfc75ef1e888d8dc`, hardlink count 2. Payload execution is NOT_RUN. The PM clarification permits an existing compiler/SWC during a gated isolated Next build; there is no missing-payload claim and no automatic download authorization.

No build process was started, so no task process telemetry setting was applied. Future allowed build commands must set `NEXT_TELEMETRY_DISABLED=1` and prevent payload auto-download. No environment secrets were printed or copied.

## Isolation and preservation evidence

Evidence directory: `.orchestration/reports/PROOF-DESKTOP-EXPORT-001-04/`.

- `preflight.mjs`: exact bounded filesystem inspection authored and executed once; no compiler/copy/install execution.
- `preflight.json`: paths, installed package metadata/engines, observed link edges, lock comparison, Node identity, exclusion list, entry result.
- `source-before.json` and `source-after.json`: 33 scoped source/tool/control-file records. Before/after content hashes, byte lengths, mtime, ctime, creation time, mode, file IDs and link counts matched during the scanner run. Source app/components/lib/tests enumeration did not follow symbolic links; no link was found in that scoped UI enumeration.
- `supplemental-preflight.json`: SWC identity and PM handoff clarification hash; separate lock-versus-installed evidence.
- `environment.json`: allowlisted host/shell/tool facts.
- `verify.mjs`, `validation.json`, `git-check.txt` and `empty.txt`: document verification and final preservation of 27 original Frontend/dependency metadata records; owned empty comparison input retained.
- `commands.md`: actual operations, preflight console result, and proposed compiler commands distinguished from NOT_RUN.
- `evidence-manifest.json`: exact evidence file sizes/hashes, generated at submission.

This is bounded original metadata preservation evidence, not a complete dependency-tree or generated-output manifest. No dependency or product source was written. No full cache/store/credential/userdata traversal was performed. The root proof marker and owned reports/evidence/handoff are the only new artifacts. Shared PM state and other-owner files were not edited.

UI/config/dependency copy manifests: **NOT_CREATED**. Copied config delta: **NOT_APPLIED**. `out/index.html`, `_next` assets, output route classification, local-reference inspection and generated output digests: **NOT_RUN / NOT_CREATED**. There is no exported artifact to inspect.

## Scope findings and proposed disposition

Existing static UI source still appears compatible with a config-only export seam; bounded source checks found no build-time remote font or plugin fetch. Current API origin/fetch is client-side and remains a later packaged-bridge concern. Original `next-env.d.ts` references `.next/types/routes.d.ts` and `.next/types/root-params.d.ts`; generated `.next` is excluded by the activation. This was observed, not a compiler error. Typecheck behavior with absent generated references has not been tested; no extra source fix was applied.

| Question | Result |
| --- | --- |
| Root/tool-path identity and host Node engine compatibility | GO for bounded inspection |
| Existing installed SWC presence | Present; execution NOT_RUN |
| Installed dependency identities equal current package-lock | NO-GO for claiming locked execution |
| Fully accounted physical UI/dependency copy isolation | NOT_ESTABLISHED |
| TypeScript typecheck | NOT_RUN, entry blocked |
| Config-only static export | UNKNOWN / NOT_RUN, entry blocked |
| Installed Electron/custom-protocol operation | NOT_RUN, later stage |

Smallest next PM disposition: designate the authoritative already-existing dependency pin/resolution, then separately authorize a deterministic physical-copy materialization plan that accounts for every dependency link while leaving no link/hardlink/shared write path in the destination. If the existing locked payload is not already present, it remains NOT_RUN under this no-install activation. A new install, store traversal beyond the intended root, implicit hoisting, lock update, compiler fallback or shared-dependency build is not proposed as an automatic continuation.

The only product config seam proposed remains copied `output: "standalone"` to `output: "export"`. No product patch is necessary to explain the present environmental blockers, and no broad fix was attempted.

## Actual checks and review gate

Actual filesystem preflight: exit 0; six dependency-entry links, 37 bounded immediate dependency edges, six hardlinked package metadata files, original 33-file metadata preservation matched. Existing SWC presence/hash and host Node/npm versions were read successfully.

Document/evidence validation is recorded in the handoff and submission manifest. Typecheck, Next export, tests, SWC execution, server/browser/Electron/API/PostgreSQL/OCR/uploader/native qualification, installer/updater/TUF/signing/CI/install/download, permissions/security change, Git commit/push/deployment, and data deletion/reset/restore: **NOT_RUN**.

Submit to PM for disposition and any limited independent evidence review PM chooses to activate. Owner04 does not activate Reviewer08. Successful documentation or a later build would not establish installed-app qualification.
