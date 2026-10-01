# ARCH-DESKTOP-001 / Architect02 handoff

- Date: 2026-09-29 KST.
- Task / owner: ARCH-DESKTOP-001 / Architect02.
- Status: AUTHOR_SUBMISSION_COMPLETE; submitted to PM for READY_FOR_REVIEW disposition. Independent review NOT_STARTED here; adoption and implementation NOT_AUTHORIZED by this handoff.
- Requested model: highest Astra / medium. Actual served model and reasoning: unverified. No new app chats or agents created.
- Branch / commit: null / null; no branch/commit/push/deploy action.
- Changed files: `docs/architecture/desktop-transition-proposal.md` and this handoff only.
- Proposal SHA-256: `426d540c0c4cb460fe45acad7a1df38ed94f4a36e06540cb056e9412f91cdbc6`.

## Activation identity

| Saved instruction | SHA-256 |
|---|---|
| `.orchestration/handoffs/CR-DESKTOP-001-01.md` | `30c7524fd0fe1db3ea6a4ab68d7e111371fb0090b4ef064b51de08bb017e8be3` |
| `.orchestration/handoffs/CR-DESKTOP-001-github-02.md` | `5e65895490e5dfa482a509f7cef479ea44d6960905356f6b06cb5b8d9ed36612` |
| `.orchestration/handoffs/CR-DESKTOP-001-oss-03.md` | `2caa3f15b6344ce19cd5cc7cfee1fd8b28d4e2bd24cfcca15d76ada36edfbb74` |

Read AGENTS,02 role prompt, PM state/tasks/AC/decisions and the additive instructions. Keep existing role/file ownership, independent review, severity/model rules and runtime/security restrictions.

## Exact saved integration inputs

All following notes were read from disk and their named SHA-256 values matched by ordinary read-only Get-FileHash. Coordination summaries alone were not treated as final evidence.

| Owner / path | SHA-256 |
|---|---|
|03 `.orchestration/reports/IMPACT-DESKTOP-BACKEND-001-03.md` | `64bed9e0ad8c0fc7f2c5bcae844f92219e97ca2939c81bfbe244649f6928b105` |
|04 `.orchestration/reports/IMPACT-DESKTOP-UI-001-04.md` | `a6e3921134254e6533ad8815a5ee51aec4d5dd926e9210399e998f5ba72ec439` |
|05 `.orchestration/reports/IMPACT-DESKTOP-OCR-001-05.md` | `b6446b5e61cb1c273fb1c9428ab9f60177fd56b5b38600f5103252478feb7977` |
|06 `.orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06.md` | `9ced35465e9fb5f7d345879b15132c1c1fdc25fd8b71ebc8dfdc5e0c90c0f60b` |
|06 `.orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06-github-oss-addendum.md` | `e2f932fc95fc67bc62faa476a073fab61d33dd33a3d677f55ce7594ac702ba5c` |

Later owner addenda, if any, need their own exact read/hash and PM disposition; this packet does not implicitly accept future bytes at these paths.

03 and05 updated notes during authoring. The table pins the latest additive inputs, superseding prior03 `9e8c3341...` and05 `e28c7d64...` snapshots. Read03 Alembic LICENSE supplement and05 section12 candidate source/license table. Also read/hash-matched `.orchestration/reports/BACKEND-OCR-001-publication-core-final-20.md` at `6a62e0f2846e8d7d078c115e1c8630d6e8639ac3660c3fca97ca3ac05e1746c6`; owner scoped static results are attributed, not rerun by02. Final checkpoint is partial wire-only,32 tests NOT_RUN, policy HOLD.

## Recommendation and contract effects

Recommend, without selecting on the user's behalf, Electron with existing React static embedded UI and a local single-operator API/PostgreSQL/OCR/uploader bundle. Compare Tauri/native and remote/hybrid alternatives, including static export NOT_RUN, package weight, offline conditions, multi-user authentication and target-OS decisions. Windows-first is proposed sequencing only; existing Windows/Linux OCR obligations remain. No SQLite packaging substitution.

Update design: bounded startup metadata check → current-version fallback → resumable download outside data roots → authenticated metadata and exact artifact verification → all-owner quiescence → staged replacement → compatibility/health probation → commit or compatible binary rollback. Preserve stable Backend origin, all v1 spool formats/originals/ACKs/attempts, immutable profiles, multilingual history and durable same-client request identity. DB backup/restore belongs to one DB owner; no automatic reset, stale spool restore, incompatible binary downgrade or desktop-owned remote DB restore.

Existing GitHub repository remains the source. Recommend a future single `desktop/release.json` version authority plus matching protected `desktop-vX.Y.Z` tag on a separately selected release branch. Code-only pushes are not releases under that proposal. Idempotent version/commit/artifact mapping and metadata-last publication are specified. Local main/absent workflows do not prove remote CI/Releases configuration. No repo/workflow/tag/version file was created.

Prefer conditional reuse of Electron, electron-builder/electron-updater and tuf-js; Tauri updater is compared. Proposal section14 records exact upstream version/tag/commit, observed LICENSE and dated release/security evidence, dependencies/OS limitations, redistribution obligations, selection reasons and remaining unknowns. Full transitive license/advisory audit, Electron/Node compatibility and installer slot/health-rollback capability remain OPEN. No copying, installing or new dependency integration occurred.

Section14 additionally consolidates05's exact-source PyInstaller/Nuitka/Briefcase/PyOxidizer comparison and python-tuf/sigstore-python/Velopack candidates with explicit owner attribution. Recommend PyInstaller only as first Python/OCR packaging proof candidate; no install or selection is activated. PyOxidizer is excluded from the current shortlist on the reported maintenance evidence. Existing native/model redistribution and all candidate transitive/security gaps remain release blockers.

core20 policy `bbfd1058...` is incomplete (`_step`/transitions missing), topology HOLD. Preserve existing pure wire/test authorship checkpoint only within03 authorization; tests NOT_RUN. Existing harness can remain a qualification development input but is not a desktop production supervisor/updater dependency by renaming. Prior r2+r3 independent acceptance/design adoption and preservation17/18/19 PASS remain historical; native/security/runtime qualification holds remain.

## Actual verification ledger

| Action / exact command or tool family | Result and limits |
|---|---|
| `Get-Content -Encoding utf8 AGENTS.md`, role/activation docs; `rg -n 'DESKTOP\|core20\|preservation\|17/18/19'` against PM YAML/decisions | READ COMPLETE. Console encoding produced mojibake on some PowerShell output; structured rg and source facts used without claiming product behavior |
| Focused `Get-Content` and `rg` reads of frontend config/API/sessionStorage, backend config/lifecycle, uploader config/runtime/lock, OCR contract and saved owner reports | READ COMPLETE; no imports or execution. Initial absent `frontend/src` was a path assumption corrected to frontend/app/components/lib, not a permission denial |
| `Get-ChildItem -LiteralPath .orchestration/reports -File -Filter '*DESKTOP*'` and named report reads | Four base inputs and06 addendum present; later reads recovered truncated sections |
| `Get-FileHash .orchestration/reports/IMPACT-DESKTOP-*-0*.md -Algorithm SHA256`, named activation hashes | MATCH values above; not a repeated17/18/19 inventory or product test |
| GitHub read-only fetch of four candidate releases/tags/commit endpoints, LICENSE/package/Cargo/README/security files | Source comparison recorded in section14. Two guessed file URLs returned404 (Tauri LICENSE_APACHE, builder pages/auto-update.md); no denied-action retry or workaround. Relevant successful LICENSE/README facts separately cited |
| apply_patch for the two owned documents; named readback/heading checks/hash; `git status --short -- docs/architecture/desktop-transition-proposal.md .orchestration/handoffs/ARCH-DESKTOP-001-02.md` | Document authoring and identity verification only; no tracked product edits by02 |
| Tests, build/static export, app/installer/updater launch, imports, model/native/DB/Docker/TLS probes | **NOT_RUN**, planning-only activation |
| Signing, keys, permissions/security, install/download payloads, workflows, commit/push/deploy, data deletion/reset | **NOT_RUN**, not authorized |

No unexecuted check is PASS. Read/hash matches establish document identity, not architecture acceptance. Existing historical tests were not rerun. No blocked permission action was bypassed.

## Acceptance, review request and next owner

AC-DESKTOP-01..08 all **NOT_RUN**. Proposal section8 maps each to falsifiable future checks and role ownership; Phase1/2 ACCEPTED stay historical, Phase3 AC01..04 NOT_RUN unchanged. Windows3/cleanup2/native/runtime/security HOLD and no-repeat39/42/14 unchanged.07/09 WAITING,10 not activated.

Request PM01 to pin this exact package and, when dependencies are satisfied, activate the existing08 independent review. Review focus: whether proposed OSS adapters can satisfy authenticated metadata/anti-rollback/retained slots; stable authenticated loopback and spool binding; all-process quiescence/response-loss identity; schema/data compatibility and interrupted journal recovery; both-OS/model resource evidence boundaries; release eligibility and file ownership. Review outcome pending, no self-acceptance.

Open decisions: target OS/CPU, local versus shared usage, shell/installer engine, static export feasibility, local auth and service ownership, desktop/updater owner, selected release branch/channel, hosting/private-auth, signer/key custody, model redistribution, package size, retention/backup policy, exact upstream dependency/security audit, remote CI/Release compatibility. These block implementation/adoption as applicable but not review of the concrete proposal.

Next owner: PM01 → existing Reviewer08 after explicit activation → Architect02 corrections if required → PM explicit adoption before future implementation. No follow-on stage is activated here.
