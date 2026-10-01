# ARCH-DESKTOP-CONTRACT-001 / Architect02 handoff

- Date: 2026-09-29 KST.
- Task / owner: ARCH-DESKTOP-CONTRACT-001 / Architect02.
- Status: **READY_FOR_REVIEW — author submission; PM routing and independent08 activation required.** Not self-accepted, not source/runtime authorization.
- Activation: `.orchestration/handoffs/CR-DESKTOP-001-local-adoption-05.md`, SHA256 `41f4479dfadf132e7cd97d4488b36ba436623b14b315a6d1d9cd51fc9493bb76`.
- Requested model: highest Astra/medium; actual served model/reasoning unverified.
- Branch / commit: null / null; no Git mutation.
- Changed files: `docs/architecture/desktop-local-contract.md` and this handoff only.
- Contract SHA256: `d5118ef730d98663db8d72e804dcee5f4e62cc9577410ea6e25536c55cbf853b`.

## Exact final inputs

All four saved final owner reports were read, including final03 coordination/readiness/participant-registry corrections, and hashes matched using named read-only Get-FileHash.04 additive evidence is explicitly included rather than retroactively added to the earlier planning review.

| Input | SHA256 |
|---|---|
| `.orchestration/reports/CONTRACT-DESKTOP-LOCAL-001-03.md` | `9a81fe32cc6592eabd16618620f9ac9f0a73c5aabc6712f7f176bdedcaa91972` |
| `.orchestration/reports/FEAS-DESKTOP-SHELL-001-04.md` | `8489f1f5ef182bb160e735c135448397f9482a16854064a1e1f9edad4018b312` |
| `.orchestration/reports/FEAS-DESKTOP-OCR-PACKAGE-001-05.md` | `15efba036c120858df66ab0b402126e6ce8c835ca7a46d74bc369c9137a30d80` |
| `.orchestration/reports/CONTRACT-DESKTOP-QUEUE-001-06.md` | `166a5c9c4e3c152136c910da8652e07f98f628f5415a14f988616192eb927025` |
| `.orchestration/reports/IMPACT-DESKTOP-UI-001-04-github-oss-addendum.md` | `d5a45731b9980bd89b23a794f2949e1755e514af6f0ba5d5a6539f466cdd96a7` |

Prior accepted proposal `426d540c0c4cb460fe45acad7a1df38ed94f4a36e06540cb056e9412f91cdbc6` and08 planning review `65c8cae883be436354d70ba6a42fd32dc7ec6d7a632024da1c3d70409b9a5050` are preserved. User version-file+matching-tag choice and independent Windows-PC local data scope are adopted inputs; release literals/CPU/minOS/signing are not silently selected. PM owns state files;02 did not edit them.

## Concrete contract and reconciled deltas

1. Stable bootstrap B owns the data-root OS lock, journal, private process registry/epoch and update authority continuously. First cut excludes bootstrap self-update. Frozen participant set includes every writer/descendant; no unknown writer/lease expiry/window closure counts as exit proof.
2. Immutable slots are separate from persistent DB/originals/spool/settings/UI intents/trust/control/model roots. No user QA data/credentials go to GitHub. First upgrade cut freezes exact PG component/schema, settings/pending schema, queue/wire-v1 and exact OCR graph.
3. New roots use stable first-bound HTTPS127.0.0.1 origin, private inherited token/cert-pin delivery, native per-connection server verification and scoped Authorization Bearer.03's `GET /_desktop/v1/readiness` and closed response are integrated. Existing HTTP roots stay HOLD without rebind/import. Relative ACK Location/content_url remains unchanged.
4. Finite typed renderer action registry replaces raw fetch/URL/path/SQL/updater access. Proposed app://bundle immutable protocol, sandbox/context isolation/Node-off, fixed route/body schemas, file handles and durable same-client-run identity. Generic64KiB requests have a justified mapping.set256KiB exception for existing1000×128-character ID limit; response/stream/concurrency bounds are distinct. Manual upload ambiguity cannot use nonexistent replay identity.
5. TUF is sole release trust authority; installer is transport/mechanics only. Explicit updater defaults prevent auto download/quit install/feed/downgrade bypass. Pre-drain eligibility AND fresh metadata refresh after stop immediately before switch are required. In-memory single-use capability is distinct from durable recovery record; a journal is not replayable install authority.
6. P30s/U135s/spool-lock5s are subdeadlines under360s aggregate drain; U probation30s under60s global. PG60s/API30s startup caps are separate. These are unmeasured engineering proposals. No forced successful replacement when deadlines/ownership fail.
7. Write-free domain probation excludes uploader recovery, claims/heartbeats/finalize, pending cleanup and inference. PG internal WAL is explicitly different from business writes.03 WRITE_ENABLE_INTENT precedes any grant and means POSSIBLY_WRITTEN; **no automatic rollback after that point**, narrowing06/05 generic compatible-v1 rollback language. Deferred/exit/restart paths explicitly preserve lock ownership and pass startup/probation again.
8. Before-attempt auth failure allows no queue/body mutation. Post-IN_FLIGHT auth loss globally fences uploader, preserves counters/deadline/state/originals and same-ID reconciliation, never terminalizes the whole queue or undoes a recorded attempt. This resolves06 blanket error-table shorthand.
9.05 OCR static preflight precedes switch and executes nothing; global passive probation follows switch. Existing profile ID/lease is not retained-runtime routing/update epoch. Nonterminal references must resolve to the exact identical graph for first cut; any unknown/delta blocks. Multi-version dispatcher and automatic retirement are not introduced. Parent300s, different OS memory accounting and configured one-thread remain qualification limits, not hard desktop proof.
10.04 post-pin addendum delta is explicit: project license gap, exact updater defaults/API fit, Tauri historical evidence, tuf-js source-tag resolution versus published artifact/Node uncertainty.05 native `run_check` is execution that may compute, not a zero-computation health check. Isolated export dependency-junction mutation risk is a future proof precondition, not silently accepted.

No broad options-only redesign was repeated. Section11 proposes minimum file claims and staged falsifiable commands; prospective harness/spec paths may not exist and commands are NOT_RUN. Design is reviewable while exact Windows PG payload, selected CPU/minOS, native pin APIs, filesystem durability/containment, static export/installed Node, OSS closure and installer retained-slot capabilities remain unresolved implementation gates.

## Actual commands and results

| Executed read/document action | Result / limit |
|---|---|
| Get-Content AGENTS.md,02 prompt, adoption/release-choice handoffs; rg desktop task/state/AC/decisions | Completed read-only; standing coordination and exact claims retained |
| Named Get-Content of old08 review,04 addendum, four new owner notes, bounded reads of source API/types/config and schema limits | Completed; truncated sections reread in bounded slices. PowerShell encoding issues do not constitute product evidence |
| Get-ChildItem -LiteralPath .orchestration/reports -File with exact desktop filters | Saved report discovery only; no protected temp/cache traversal |
| Get-FileHash on activation,04 addendum, four final notes and two own files | Input identities matched; output identity supplied with submission. No repeated historical preservation inventory |
| rg/get-content on frontend/lib/api.ts and types.ts | Source identity pins in section4; no client execution |
| rg on backend/app/schemas/common.py and strings.py | Observed Text10000, StringId128 and mapping1000 bounds; motivated mapping256KiB exception |
| Initial rg of guessed agent/screenshot_upload/http_client.py | Ordinary path-not-found; corrected inventory identified client.py. Not a permission block or test failure |
| apply_patch of two owned documents; final named readback and git status limited to those paths | Document-only authorship; other-role edits untouched |
| Standing-authorized messages to existing03/04/05/06 and PM | In-scope coordination of existing assignments, not duplicate tasks or activation |

**Tests, candidate imports, build/typecheck/static export, Electron launch, PG/API/OCR/uploader/native/TLS/DB/model/Docker execution, install/download payloads, signing/CI/security/account/ACL/config changes, reset/restore/deletion, commit/push/deploy: NOT_RUN.** No historical39/42/14 reruns. Source/hash reads are not behavioral PASS; no desktop criterion is passed.

No suitable reusable02-owned subagent IDs were available in this context. Parent performed integration while existing03/05 disjoint support work was attributed through their saved notes. No new app chat or another role's agent was created/taken, and no duplicate owner/reviewer work was dispatched. Bounded owner adversarial feedback is not independent08 disposition.

## Acceptance, blockers and next owner

AC-DESKTOP-01..08 and AC-P3-01..04 remain **NOT_RUN**. Old core20 topology policy remains frozen and UNAPPLIED; previous historical evidence/holds remain. No task/phase promotion by02.

Review request: PM01 verify this exact contract+handoff+four reports+04 addendum and activate existing08 for REVIEW-DESKTOP-CONTRACT-001. Focus on closed owner/IPC/token/registry/journal authority, auth-phase preservation, fresh install-time trust, frozen component/profile graph, WRITE_ENABLE_INTENT recovery boundary, all-process quiescence, state/error mapping and feasibility limitations. Reviewer outcome pending.

Remaining product decisions: CPU/minimum Windows, supported account/rights/install policy, exact version-file/tag/ref/channel, public/private hosting/auth, key/custodian/recovery, distribution license/retention. Engineering implementation gates: exact PG17 binary and native/model redistribution closure, private pin APIs, frozen sidecar entrypoint, both-OS resource proof, static export/Electron Node/installer compatibility, durable Windows flush/lock/containment, assigned desktop bootstrap owner. None is permission to provision or bypass a HOLD.

Next owner: PM01 → existing08 independent review →02 corrections if needed → explicit scoped implementation activation by PM. This author submission itself activates none of those steps.
