# IMPACT-DESKTOP-UPLOAD-001 / Owner 06

Date: 2026-09-29 KST  
Change request: `CR-DESKTOP-001`  
Status: impact note complete; architecture adoption and desktop implementation remain unapproved  
Scope: upload queue/original/config/metadata/API/idempotency/update and rollback impact only

## Executive recommendation

Reuse the accepted uploader protocol without changing its on-disk or wire versions for the minimum viable desktop release. Put the executable and update staging in replaceable locations, while keeping settings and the complete spool on a stable local data volume outside the installation tree. A startup update check must be bounded and must fall back to the installed known-good version without touching queue data when offline or unsuccessful.

Before replacement, stop new capture production, wait for all producer/uploader processes to reach a bounded quiescent boundary, and ensure no old/new application versions run concurrently. Replace only verified release files; preserve the spool byte-for-byte. After restart, the compatible uploader resumes the persisted state and reuses the same `client_upload_id`, intent, attempt counters and immutable Backend binding. Rollback may switch executable versions only while the persisted queue/settings formats remain readable by the old version; it must never silently roll back, rewrite, reset or delete queue data.

The desktop MVP should therefore freeze `binding_version=1`, `manifest_version=1`, `upload_protocol_version=1`, `metadata_version=1`, and `queue_state_version=1`. Any future queue migration requires a separate contract, implementation approval, compatibility/backup policy and independent review; it is not authorized by this impact task.

## Inputs and current evidence

| Evidence | SHA-256 / disposition | Reuse decision |
| --- | --- | --- |
| `.orchestration/handoffs/CR-DESKTOP-001-01.md` | `30c7524fd0fe1db3ea6a4ab68d7e111371fb0090b4ef064b51de08bb017e8be3` | Authoritative planning boundary for this note |
| `docs/architecture/phase-2-upload-contract.md` | `e47d3dca18fef169600bf6bebe78a31432105e5a1ae5b80a9934e1bf4ee8f843` | Reusable queue/wire invariants; not desktop lifecycle acceptance |
| `.orchestration/reports/UPLOAD-001-review-rework-source-manifest-06.txt` | `eefafa7ce16a82b8f30613612968b6acb74b3ba09f3f2f2788547a7937b9c934`, 35 files | Current accepted uploader source identity |
| `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08.md` | `3802b8b0c510f400dcc88ddd79c70c0e15be3fa3568faae2fd05eb253c19d290`, `ACCEPTED` | Reusable evidence for restart, response loss, filesystem and origin behavior; updater-specific scenarios remain NOT_RUN |
| `.orchestration/handoffs/PHASE-2-acceptance-01.md` | `17c524e2bfcad078080e15f04d53dd9713e0c281a396e13f048b1b64b6f1358c` | Phase 2 remains historical ACCEPTED; does not auto-accept desktop delivery |

Current implementation facts confirmed by read-only source inspection:

- `python -m agent.screenshot_upload` requires explicit `--spool` and `--backend-origin`; there is no approved desktop data path or settings store.
- `RuntimeConfig.create` makes the supplied spool path absolute. It does not move, discover or migrate a prior spool.
- `binding.json` is canonical, immutable and permanently binds one spool to one canonical Backend origin. A different origin fails even when no pending item remains. V1 has no rebind, force, adoption or ACK transfer.
- The spool root has a closed inventory. Update manifests, partial downloads, logs, lockfiles other than the uploader lock, settings or installer files placed inside it cause fail-closed validation.
- Every item retains its original PNG/JPEG, immutable manifest, ready marker, queue state and initialization marker. Originals and receipts have indefinite retention under the accepted contract.
- Manifest/state readers use closed schemas and reject unsupported versions. They do not contain a forward-compatible migration path.
- The process lock serializes uploader runs and init/requeue operations, but producers do not use it. Desktop update quiescence must separately stop all capture producers before using the spool lock as an uploader-idle boundary.
- Before sending, state records `IN_FLIGHT` with the attempt count and fallback retry deadline. Lost-response restart replays the same intent/ID. `ACKED` is persisted before move; `UPLOADED` is persisted after move. These orderings are reusable across a compatible binary replacement.
- Metadata is part of immutable intent and identity. Nested Unicode, null, empty strings, list order and binary64/JCS meaning cannot be normalized or reserialized by an updater.

## Required persistent path separation

Architecture should define distinct roots rather than deriving data paths from the current working directory or executable path:

| Root | Required behavior |
| --- | --- |
| Install root | Replaceable application binaries/resources only; must not contain spool originals, settings or user DB/storage |
| Update cache/staging | Partial downloads, verified artifacts and replacement journal; separate from spool and settings; safe to discard after validation/rollback |
| Settings root | Stable per-user or per-machine configuration selected by the unresolved account/topology decision; preserve across update and uninstall by default |
| Spool root | Stable absolute path on one explicitly supported local filesystem; never inside installer staging/temp; entire `pending/uploaded/failed` history and binding retained |
| Backend DB/object root | Owner03/architecture scope; separate from uploader spool and governed by its own schema/backup compatibility |
| Logs/diagnostics | Separate from the closed spool root; may reference safe IDs but must not copy secrets or raw invalid payloads |

Putting the spool under the installation directory would make safe replacement, uninstall and rollback capable of deleting originals and queue authority. Putting update files inside the spool would make the current inventory validator halt. Both layouts must be rejected by the desktop proposal.

The selected data root must remain stable across application versions and packaging technology. Portable-to-installed, per-user-to-machine, drive-letter, user-profile, sandbox/container or topology path changes are migrations, not ordinary updates. No such migration is approved here.

## Immutable origin and topology impact

The updater's release service and the uploader's Backend origin are different trust/configuration domains. Signed update metadata must not silently replace `backend_origin`, and a release being authentic does not authorize rebinding queued user intent.

Topology consequences:

| Proposed topology | Uploader impact |
| --- | --- |
| Existing remote Backend | Most reusable. New and old desktop versions must remain compatible with the deployed API v1 during rollout. Endpoint origin must remain exactly canonical-equivalent to the existing binding. |
| Bundled local Backend | The local HTTP origin must be stable across restarts and releases. A random port, port fallback, or switching `localhost` and `127.0.0.1` creates a binding mismatch. Architecture must reserve or broker one stable loopback origin before adoption. |
| Hybrid/local fallback | Highest queue risk. An existing spool cannot be switched between remote and local origins. Old-origin items require continued access to that origin; a different target requires a separate pristine spool and new capture intents. |
| In-process IPC replacing HTTP | Current uploader is not directly reusable and would require a separately approved transport/protocol change. It cannot be treated as packaging-only work. |

If topology changes after release, safe choices are to drain the old spool against its original origin or preserve the old service endpoint until it drains. Copying items/ACKs to a newly bound spool, changing `binding.json`, inventing new UUIDs, or rewriting manifests is prohibited.

Authentication and credentials are unresolved. Current manifests contain no credentials and should remain credential-free. Future tokens/keys belong in an approved OS credential/settings mechanism, never in the spool or update metadata. Account/security work is outside this task.

## Update quiescence and response-loss boundary

The desktop coordinator needs a lifecycle boundary broader than the current uploader lock:

1. Finish the bounded startup update check without opening or mutating the spool. Offline, timeout, bad metadata or unavailable hosting starts the known-good installed version.
2. If an update is eligible, block new capture/OCR/upload job creation in the application coordinator.
3. Let any active producer finish marker-last publication, or stop it before it begins. A forced termination may leave partial files that the accepted queue ignores, but clean updates should not rely on crash recovery as normal control flow.
4. Wait for every uploader process using the spool to exit. Acquiring the same spool process lock proves uploader/init/requeue inactivity, but does not prove producers or other app components are stopped.
5. Persist and close settings, logs and any local Backend/OCR state under their respective owners' contracts.
6. Stage and verify the immutable release artifact outside all persistent data roots.
7. Exit all application processes, replace binaries at a safe same-install-volume boundary, and start exactly one new version.
8. New code validates the unchanged binding/inventory/manifest/state before mutation. On validation failure it halts and preserves evidence; it never initializes or repairs by guessing.

If the process is terminated after HTTP send but before ACK persistence, durable state remains `IN_FLIGHT`/`RETRY_WAIT`; a compatible restart resends the exact request and server idempotency returns the same Screenshot. If termination occurs after ACKED, move, or final UPLOADED persistence, current recovery completes the corresponding ordered transition. The updater must preserve all files and must not zero attempt counts, deadlines, retry epochs or error evidence.

The existing lost-201/restart/exact-200 evidence establishes this semantic recovery for process restart. It does not prove updater coordination, executable replacement, multiple desktop instances, signed artifact handling or rollback; those remain NOT_RUN.

## Rollback compatibility rule

Executable rollback is safe only if the new release has not written a queue/settings format the old release cannot read. The updater must keep known-good binaries separately from persistent data and must not restore an old copy of the spool over newer state.

For the MVP:

- both forward update and rollback read/write the exact current v1 spool formats;
- update code never rewrites all manifests/state merely because a version changed;
- no release changes `client_upload_id`, original bytes/hash, metadata, binding, attempt counters or ACK content;
- rollback reopens the same absolute spool and same canonical Backend origin;
- data validation failure blocks rollback/startup and retains both binaries and data for operator recovery;
- uninstallation or failed update preserves settings and spool unless a later explicit, separately authorized user-data removal flow is approved.

If a future release needs v2, architecture must define minimum reader/writer versions, old/new release compatibility, copy/backup checkpoint, interruption behavior, forward completion and whether executable rollback is prohibited after first v2 write. Silent downgrade against an incompatible spool and automatic data reset are unacceptable.

## API and release ordering

The current queue pins upload protocol v1 and persists complete request intent. Desktop release qualification must test both deployment directions that can actually occur:

- new desktop uploader against the oldest still-supported remote Backend;
- old installed uploader against the newly deployed Backend while rollout is incomplete;
- bundled topology: one qualified application/Backend pair with a stable origin and explicit local DB migration owner;
- rollback desktop uploader against the Backend version that remains after rollback.

Server response compatibility must retain 201/false and 200/true ACK matching, Location, request ID, complete Screenshot fields and retry classes. A release must not use an updater event to allocate a new `client_upload_id` or reinterpret an existing 409/5xx outcome.

## Reuse classification

| Item | Classification | Reason |
| --- | --- | --- |
| Marker-last producer, state ordering, no-overwrite moves, immutable originals | Reusable | Independent Windows/Linux and crash/recovery evidence exists; paths must remain persistent |
| Same-ID response-loss replay and Backend receipts | Reusable semantic core | Independently accepted for process restart; desktop replacement barriers still need execution |
| Local filesystem/network fail-closed check | Reusable | Applies to selected spool root; installer must not choose an unsupported/sandbox/network location |
| Immutable canonical origin binding | Reusable with topology constraint | Strongly prevents accidental destination switching; requires stable local endpoint or unchanged remote origin |
| Current CLI path/origin arguments | Topology-bound adapter needed | No desktop settings/path discovery or lifecycle integration exists |
| Process lock | Reusable but insufficient alone | Serializes uploader operations, not producer/UI/OCR/updater processes |
| Closed v1 manifest/state formats | Reusable for MVP | No migration/forward reader; freeze formats through rollback window |
| Current Phase 2 tests/review | Historical reusable evidence | Validates protocol invariants, not installer/updater/signing/rollback behavior |
| Queue migration/rebind | Not authorized | Requires new contract and independent review |

## Decisions still required

1. Supported desktop OS/platforms and account scope: per-user or per-machine.
2. Electron, Tauri or native shell and whether Backend remains remote, bundled local or hybrid.
3. Stable settings/spool/DB/object/update-cache paths and uninstall retention policy.
4. Stable Backend origin for bundled/hybrid operation, including port ownership and multi-instance conflict handling.
5. Release branch/channel, CI qualification, hosting, signing, metadata authentication, key rotation and rollout policy.
6. Updater/bootstrap owner and global per-install update mutex/service lifecycle.
7. Compatibility declaration for desktop release, API, queue reader/writer and DB schema versions.
8. User-visible behavior when an update is available but jobs do not quiesce before the bounded deadline.
9. Backup/restore and rollback policy after any future local DB or queue format write.

Local commits alone cannot update another PC. The current recommended delivery chain remains: selected remote release change -> CI qualification -> immutable version/commit/artifact mapping -> signed artifact and authenticated metadata -> bounded startup check -> verified staged replacement. This note does not choose the remote, branch, host, signer or authentication mechanism and does not authorize Git pull/execute behavior.

## Recommended implementation tasks after architecture approval

| Task | Owner/dependency | Deliverable |
| --- | --- | --- |
| Desktop data-root and origin contract | Architect02 with 03/04/05/06 input; Reviewer08 acceptance | Exact install/settings/spool/update/DB paths, account scope, stable local origin and compatibility matrix |
| Desktop lifecycle coordinator | Future desktop owner; depends on chosen shell/topology | Stop-admission, producer/OCR/upload drain, per-install update mutex, process exit and one-version restart protocol |
| Uploader desktop adapter | Owner06 after explicit activation | Resolve approved settings to one absolute spool/origin without migration; expose bounded drain/status contract without weakening binding |
| Queue-format release gate | Owner06 + updater owner | Build-time/runtime declaration that MVP writes v1 only; reject incompatible downgrade/update before data mutation |
| Backend/API rollout compatibility | Owner03 | Remote/bundled old-new API matrix, local service lifecycle and DB schema compatibility |
| OCR job quiescence | Owner05 | Safe job checkpoint and model/runtime compatibility across replacement |
| Update UX | Owner04 | Offline fallback, pending-job/update prompt, progress/failure/rollback state without requiring external browser |
| Updater trust and rollback review | Architect/security owner + Reviewer08 | Signed immutable release verification, partial/tamper/downgrade rejection, known-good health and rollback behavior |

No implementation task above is activated by this report.

## Falsifiable validation proposal

All cases use synthetic images, disposable services/data copies and exact pre/post manifests. Do not run crash/update tests on user captures.

1. Seed each queue state separately: ready-only, PENDING, IN_FLIGHT, RETRY_WAIT, ACKED-before-move, moved-ACKED, UPLOADED and FAILED, plus partial producer temp files.
2. At update barriers (check, partial download, verified staging, drain request, process exit, replace, first new launch), inject termination and restart old/new versions. Assert exact original/binding/manifest/metadata bytes, ID, attempt counts, retry epoch/deadline, ACK and directory location.
3. Commit a server response and terminate the app before ACK. Update or roll back the executable, replay, and require one receipt/Screenshot/object with the same ID/time/Location and no new UUID.
4. Run simultaneous UI/capture/uploader instances during update. Require one updater owner, no mixed-version processes after replacement, producer admission stopped, and uploader lock respected without deleting partial evidence.
5. Feed offline/timeout/404 metadata, partial/corrupt/unsigned/tampered/wrong-platform/downgrade artifacts. Require known-good startup and zero persistent-data mutation.
6. Validate update and rollback with nonempty nested multilingual metadata, empty strings, nulls, emoji/combining sequences and original content hashes.
7. Verify install/update/uninstall never place unknown entries in the spool and preserve it outside the install tree.
8. Exercise approved Windows and Linux local spool paths plus network/unknown paths; supported locals continue and all unsupported paths fail before mutation.
9. Run API compatibility combinations for old/new desktop and old/new remote Backend; for bundled mode, verify stable loopback origin before and after replacement.
10. If a future format migration is proposed, terminate at every copy/backup/version-switch barrier and prove either complete old-format rollback or complete new-format forward recovery. Until then, migration tests remain inapplicable because migration is not approved.

Required comparison output: sorted file inventory and SHA-256 for every spool/settings file before and after; parsed state and binding identity; server receipt/Screenshot/object counts; update version/commit/artifact identity; process/lock owners; and explicit cleanup. A passing ordinary process-restart test cannot substitute for these updater barriers.

## Execution, model attribution and limits

This task performed read-only source/orchestration analysis and wrote this report only. No product code, agent migration, runtime configuration, host path, installer, updater, service, database, security setting, certificate/key, branch, commit, push, deployment or user data was changed. No test or runtime probe was executed; all desktop criteria `AC-DESKTOP-01` through `AC-DESKTOP-08` remain `NOT_RUN`.

PM requested `gpt-5.6-sol` with high reasoning for this impact task. The task runtime does not expose a separately auditable served-model identifier, so actual model is recorded as `unverified`; it is not inferred from the request.

Completion of this note means impact analysis is saved for Architect02. It is not adoption of Electron/Tauri/native, OS, topology, distribution, signing or update design, and it does not reactivate implementation.
