# CONTRACT-DESKTOP-QUEUE-001 / Owner 06

Date: 2026-09-29 KST  
Status: `READY_FOR_ARCHITECT_INTEGRATION`; Reviewer08 gate and implementation remain unactivated  
Scope: desktop producer/uploader/update coordination, local authenticated upload transport constraints, and persistent queue compatibility only

## Goal and adopted boundary

This note turns the adopted local desktop direction into one queue contract. Each Windows PC has an independent persistent spool and local PostgreSQL/API/OCR/upload stack under one retained desktop supervisor. There is no shared server, cross-PC queue, synchronization, replication, queue rebind or data upload to GitHub in the MVP. GitHub may contain source and authorized release artifacts only.

The MVP freezes exact disk and upload semantics at `binding_version=1`, `manifest_version=1`, `upload_protocol_version=1`, `metadata_version=1` and `queue_state_version=1`. Application slots are replaceable; settings and the complete spool are outside them. Update or rollback changes executable slots only and never restores a spool snapshot.

The selected release interaction is a user-pushed authoritative version-file change with a matching tag. Architect02 still owns the exact version-file path, tag prefix, release branch/channel, eligibility literals and integrated release manifest. An ordinary commit or unmatched version/tag is not a release.

## Exact inputs and current evidence

| Input | SHA-256 | Use in this note |
| --- | --- | --- |
| `.orchestration/handoffs/CR-DESKTOP-001-local-adoption-05.md` | `41f4479dfadf132e7cd97d4488b36ba436623b14b315a6d1d9cd51fc9493bb76` | PM-adopted local topology, role scope and non-activation boundary |
| `docs/architecture/desktop-transition-proposal.md` | `426d540c0c4cb460fe45acad7a1df38ed94f4a36e06540cb056e9412f91cdbc6` | Accepted planning input; not runtime acceptance |
| `docs/architecture/phase-2-upload-contract.md` | `e47d3dca18fef169600bf6bebe78a31432105e5a1ae5b80a9934e1bf4ee8f843` | Frozen disk/wire v1 authority |
| `.orchestration/reports/UPLOAD-001-review-rework-source-manifest-06.txt` | `eefafa7ce16a82b8f30613612968b6acb74b3ba09f3f2f2788547a7937b9c934` | 35-file uploader source identity |
| `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08.md` | `3802b8b0c510f400dcc88ddd79c70c0e15be3fa3568faae2fd05eb253c19d290` | Accepted process-restart, response-loss, filesystem and origin evidence |
| `.orchestration/handoffs/PHASE-2-acceptance-01.md` | `17c524e2bfcad078080e15f04d53dd9713e0c281a396e13f048b1b64b6f1358c` | Historical Phase 2 acceptance; does not accept desktop lifecycle |
| `.orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06.md` | `9ced35465e9fb5f7d345879b15132c1c1fdc25fd8b71ebc8dfdc5e0c90c0f60b` | Persistent-path, quiescence and rollback constraints |
| `.orchestration/reports/IMPACT-DESKTOP-UPLOAD-001-06-github-oss-addendum.md` | `e2f932fc95fc67bc62faa476a073fab61d33dd33a3d677f55ce7594ac702ba5c` | Release identity and updater-library constraints |

Key current-source facts were rechecked read-only against that manifest:

- `runtime.py` holds `.upload-agent.lock` for a complete `run`, `requeue` or binding initialization, but producers do not use this lock.
- `producer.py` publishes original, manifest and `ready.json` marker last. A producer has no admission lease or coordinator stop hook.
- `worker.py` writes `IN_FLIGHT` plus the next fallback deadline before HTTP. It has no cooperative stop hook and may wait indefinitely for a large valid `Retry-After` deadline.
- `client.py` fixes one attempt deadline at 120 seconds and currently sends neither a local-auth header nor a pinned server-identity verifier.
- `origin.py` accepts canonical `https://127.0.0.1:<port>`, permanently binds one spool to that exact origin and rejects rebind.
- `state_store.py` permits only the reviewed v1 transitions and never decreases attempt/retry counters.
- Current 401/403 responses are terminal outcomes. Allowing an unverified per-launch credential to reach `UploadWorker` could therefore mutate an item to `FAILED`; the desktop contract must authenticate before queue write admission.

These facts make the contract feasible through bounded coordinator/client adapters. They do not show that those adapters exist.

## Persistent roots and authorities

The integrated desktop contract must assign these disjoint roots under the Owner03-selected protected local data root:

| Authority | Required location and rule |
| --- | --- |
| Application slots | Replaceable slot A/B binaries and resources only; no spool, settings, database, screenshot object, token or credential |
| Settings | Stable absolute path outside slots; records the selected canonical local origin and queue compatibility identity, but no per-launch token |
| Upload spool | Stable absolute local-filesystem path outside slots and update staging; contains only the closed v1 root/item inventories |
| Supervisor lifecycle journal | Outside the closed spool; records the durable update phase and release identity under Owner03's journal contract |
| Update staging/journal | Outside spool/settings; partial downloads, release metadata and replacement journal never enter the spool |
| Runtime secrets | Memory plus private inherited OS channel only; never a file in the spool, settings, environment, command line, renderer storage or logs |

The retained supervisor owns one OS data-root lock from bootstrap until all local services and the UI exit. That lock is the single-PC lifecycle authority. The existing `.upload-agent.lock` remains the queue-operation lock; it is never deleted, overwritten or treated as stale to steal ownership.

## Closed producer/uploader/update handshake

The following phases are ordered. Skipping or reordering a phase rejects replacement.

| Phase | Owner and required evidence | Permitted queue action | Timeout / failure result |
| --- | --- | --- | --- |
| `ACTIVE` | Supervisor holds data-root lock; producer admission epoch is open; one current slot owns local services | Producers may obtain leases; uploader may mutate under `.upload-agent.lock` | Duplicate supervisor or listener owner -> `LOCAL_OWNER_CONFLICT`, fail closed |
| `RELEASE_PRECHECKED` | Supervisor validates matching version file/tag, exact commit/ref, artifact digest/signature, platform, API/DB/job and queue reader/writer compatibility before opening spool for mutation | Existing running application continues; candidate performs no queue operation | Any mismatch -> `RELEASE_INCOMPATIBLE`, discard staging and keep current slot |
| `ADMISSION_CLOSED` | Supervisor atomically closes the current producer epoch and refuses new capture/OCR-to-spool leases | Existing leases may finish marker-last publication; no new item directory may be created | Proposed producer-drain deadline: 30 s. Timeout -> `PRODUCER_DRAIN_TIMEOUT`, abort replacement |
| `PRODUCERS_DRAINED` | Active producer lease count is zero; every released lease ended after final directory sync or reported a crash | Existing partial files/directories remain untouched; updater never cleans them | Inconsistent lease accounting -> `PRODUCER_LEASE_INVALID`, keep admission closed and hold |
| `UPLOADER_STOP_REQUESTED` | Supervisor sends a private typed stop request; uploader stops taking another item/attempt and exits at a durable checkpoint | A current HTTP attempt may finish; state transitions remain v1 and durable | Proposed checkpoint deadline: 135 s, covering the fixed 120 s attempt plus 15 s persistence/exit margin. Timeout -> `UPLOADER_CHECKPOINT_TIMEOUT`, abort replacement without force-killing for a normal update |
| `UPLOADER_EXITED` | Process exit observed; no live upload request remains | No queue mutation | Unexpected exit is recoverable evidence, not permission to replace yet |
| `SPOOL_FENCED` | Supervisor acquires and retains `.upload-agent.lock` within 5 s after uploader exit | Supervisor may perform read-only inspection only | Busy/error -> `SPOOL_LOCK_BUSY`; no deletion/steal, no replacement |
| `SERVICES_STOPPED` | Owner03 supervisor stops API/OCR/PostgreSQL and all remaining slot processes while retaining data-root and spool locks | No queue mutation | Any surviving writer -> `SERVICE_STOP_TIMEOUT`, no slot replacement |
| `ACTIVATION_REVALIDATED` | Immediately before slot switch, supervisor repeats release identity, expiry/freshness and queue/API/DB/job compatibility checks | Read-only only | Changed/expired metadata or identity mismatch -> `RELEASE_REVALIDATION_FAILED` |
| `CANDIDATE_PROBATION` | Candidate slot starts behind retained locks. It verifies server identity/auth readiness and reads queue compatibility without recovery, initialization, quarantine, moves or state writes | Read-only spool inventory/binding/schema/hash inspection only | Proposed probation deadline: 30 s. Any check failure -> write-free slot rollback and `PROBATION_FAILED` |
| `COMMITTED_ADMISSION` | Supervisor durably records the candidate as current only after probation passes | Release spool lock; start exactly one v1 uploader; reopen producer epoch only after local services are committed ready | Crash before this point selects old known-good slot because candidate made no persistent queue write |
| `ACTIVE` | New slot owns local services and current admission epoch | Normal v1 recovery and upload resume | First queue write must still revalidate binding and v1 compatibility |

The proposed 30/135/5/30 second values are Owner06 engineering inputs for Architect02 integration, not measured runtime claims. Any integrated change to them must preserve the fixed 120-second upload-attempt ceiling and must not authorize forced replacement while a writer remains live.

### Producer lease contract

1. A producer obtains a supervisor-issued lease before creating the UUID item directory. The lease contains a current in-memory admission epoch and is not written into the v1 manifest.
2. Closing admission is linearized by the supervisor. A request after closure is rejected before any queue filesystem action.
3. A lease already active at closure may finish the existing marker-last sequence. It remains active through the final `ready.json` directory sync and then releases exactly once.
4. A crashed producer releases through process supervision. Its partial item is retained. A pending directory without `ready.json` and without state/initialized ownership evidence remains ignored by normal discovery; the updater never removes it.
5. No slot swap occurs until the active lease count reaches zero. Admission cannot be reopened on the candidate until committed admission.

Current `Producer` does not implement this lease and therefore is not desktop-update ready.

### Uploader checkpoint contract

The future uploader adapter checks the stop request between discovered items, before starting an attempt, while waiting in `RETRY_WAIT`, and after a complete response has been durably classified. It never interrupts a state-file replacement or item-directory move.

A clean checkpoint may leave an item durably in `PENDING`, `RETRY_WAIT`, `FAILED`, `ACKED` or `UPLOADED`. If the process crashes at the unknown-response boundary, durable `IN_FLIGHT` is also valid recovery evidence. Normal update coordination waits for the current bounded HTTP attempt and does not force-kill merely to meet an updater deadline. On failure to exit, replacement is abandoned.

After process exit, acquiring `.upload-agent.lock` is the final queue-writer fence. A PID observation or presence of the lock file alone is insufficient. The supervisor retains the actual OS lock through service shutdown, activation revalidation, slot switch and write-free probation.

Current `UploadRuntime.run()` lacks the stop request and interruptible retry wait, so this contract needs later source work and tests under a separate activation.

## Response-loss and restart reconciliation

An attempt persists `IN_FLIGHT`, total and epoch attempt counters, `last_attempt_at` and a fallback `next_attempt_at` before HTTP. Therefore a process/OS crash after the Backend commits but before a valid ACK is persisted must resume with:

- the same `client_upload_id` and exact manifest/metadata bytes;
- the same original file/hash and project intent;
- the same exact canonical local Backend origin;
- the same persistent Backend database and completed receipt;
- a newly issued per-launch transport token that does not alter the request body or persisted queue identity.

On restart, current recovery converts durable `IN_FLIGHT` to `RETRY_WAIT` and resends the same intent. Backend idempotency must return the matching `200` replay for the one existing Screenshot/receipt/object. Only strict matching ACK validation permits `ACKED`, move to `uploaded`, and `UPLOADED`.

Neither executable rollback nor update may restore an older spool or database snapshot. A separately authorized database restore must keep uploader admission closed until Owner03 proves receipt/Screenshot/object reconciliation against every nonterminal queue item. Missing or conflicting receipt authority is a `RECONCILIATION_HOLD`, never permission to allocate a new ID or retarget the item.

## Stable canonical origin and local authentication

For a new desktop data root, Owner03's bootstrap must select and persist one fixed loopback origin before creating `binding.json`. The coordinated proposal is canonical `https://127.0.0.1:<selected-fixed-port>`. The port literal remains an Architect02/Owner03 integration value. It must not be chosen randomly per launch.

An existing spool preserves its exact bound origin. A listener conflict, unavailable selected port, certificate mismatch or service identity mismatch fails closed; the supervisor must not fall back to another port, `localhost`, HTTP, another address or a rewritten `binding.json`. Origin migration/rebind remains `HOLD` and requires a separate contract.

Owner03/06 coordination proposes a role-scoped opaque token for each local stack launch, sent with the upload as a transport header. The v1 multipart body, canonical metadata, manifest and state remain byte-semantically unchanged. The token and certificate pin are delivered to the uploader only over a private inherited OS channel after process creation. They are excluded from argv, environment, renderer, files, spool, logs, crash text and release metadata.

Before the uploader may acquire write admission, it must use the same HTTPS origin, certificate pin and token to complete an authenticated local service-readiness exchange. This exchange must prove the expected local service instance and compatible API/receipt contract. Owner03/Architect02 own the exact endpoint, header scheme and response schema; Owner06 does not unilaterally add an upload-body or persisted protocol field.

The uploader must verify the pinned server identity for every connection. `verify=False`, accepting an arbitrary loopback certificate, or sending the token before identity verification is prohibited. Token rotation across launches is expected and does not change the bound origin.

For an existing spool whose `binding.json` contains `http://...`, changing only the scheme to HTTPS is still a binding mismatch. Desktop bootstrap must preserve the exact HTTP origin bytes and must not rewrite or opportunistically reinitialize the binding. Such a root remains `EXISTING_HTTP_ORIGIN_HOLD` for the new authenticated desktop stack until either (a) it is drained against its exact legacy origin under a separately approved legacy operation, or (b) a separate reviewed origin/data migration contract is accepted. Creating a new HTTPS-bound spool does not transfer or retarget old items.

### Exact transport-only implementation delta

`RuntimeConfig` already canonicalizes and accepts both `http` and `https` origins, so the disk schema and origin parser need no HTTPS-format change. The later desktop adapter should keep persisted `RuntimeConfig` limited to spool root, exact bound origin and fixed v1 timeouts, and pass a separate memory-only transport context into `UploadClient`. That context needs the role-scoped token, expected local service instance and bootstrap-provided certificate trust material from the inherited private handle.

For the proposed self-managed loopback certificate, the client must create a private TLS context that trusts only the bootstrap-provided certificate/anchor, keeps hostname verification enabled, and requires an IP subjectAltName for `127.0.0.1`. It must retain `trust_env=False`. It must not add the certificate to machine trust, accept system-trusted substitutes, disable verification or expose a general caller-supplied transport to the renderer. The authenticated request header is injected from memory after TLS verification; its exact name/scheme remains the joint Owner03/Architect02 API decision.

The upload URL becomes `https://127.0.0.1:<fixed-port>/api/v1/projects/<project>/screenshots`, but current ACK identity can stay unchanged because it requires relative `Location` and `content_url` paths. The Backend must continue returning exactly `/api/v1/projects/<project>/screenshots/<id>` and its `/content` suffix, along with the existing status/replay/request-ID/body fields. Returning absolute HTTP or HTTPS URLs would fail current strict ACK validation and is not adopted. Token, certificate and service-instance data are transport/bootstrap facts and must not be copied into the manifest, canonical multipart metadata, state ACK or response body.

### Material compatibility finding

The coordinated authentication design is compatible with frozen disk/wire-body v1, but it is not implemented by the current uploader:

- `UploadClient` has no credential input or auth header.
- It has no private inherited-channel bootstrap or certificate-pin verifier.
- The current CLI exposes only spool and origin; adding a token to CLI/environment would violate this contract.
- 401/403 currently become terminal item failures. The authenticated readiness gate must prevent an invalid token from reaching queue mutation; an unexpected 401/403 after admission must close global uploader admission and raise `LOCAL_AUTH_LOST` rather than consume all queued items as independent permanent failures.
- `BindingGuard` can validate an existing exact origin read-only, but `UploadRuntime.run()` performs recovery and writes. Probation therefore needs a dedicated read-only verifier path and must not call normal runtime discovery/recovery.

A later Owner06 implementation should add a memory-only transport context supplied by a private inherited handle, pinned TLS verification, the authenticated readiness gate, a global auth-loss halt, a producer lease adapter and cooperative uploader stop. None requires changing v1 manifest/state/body schemas or rebinding a spool.

## Release compatibility before spool mutation

Both initial eligibility and activation-time revalidation must match all fields below before candidate queue code can write:

- authoritative version-file value and corresponding immutable tag;
- exact eligible Git commit/ref and artifact digest/signature identity;
- target Windows OS/CPU/package identity once those literals are selected;
- desktop slot version plus API, database schema, OCR job/profile and updater metadata compatibility;
- queue reader minimum/maximum and writer version, each exactly v1 for this MVP;
- `binding`, `manifest`, `upload_protocol`, `metadata` and `queue_state` versions, each exactly 1;
- rollback target's ability to read every format the candidate can write;
- stable canonical origin identity, expected local service identity and authenticated metadata freshness.

Tag/file/commit/artifact/platform or compatibility disagreement is rejected before spool mutation. A candidate may inspect existing bytes during probation but cannot initialize a missing binding, create queue directories, repair temp files, write diagnostics, recover `ACKED`, convert `IN_FLIGHT`, quarantine, move an item or open producer admission.

Because both slots are exact v1 readers/writers, executable rollback remains permitted after committed v1 writes, using the same spool and Backend data. Any future writer above v1 makes automatic rollback after its first write ineligible until a separately accepted migration/rollback contract exists.

## Error disposition

| Error | Required disposition |
| --- | --- |
| `LOCAL_OWNER_CONFLICT`, `LOOPBACK_ORIGIN_CONFLICT` | Do not start a second stack, do not pick another origin and do not touch the spool |
| `PRODUCER_DRAIN_TIMEOUT`, `UPLOADER_CHECKPOINT_TIMEOUT`, `SPOOL_LOCK_BUSY`, `SERVICE_STOP_TIMEOUT` | Abort update; retain current slot/data. No forced normal-update replacement |
| `RELEASE_INCOMPATIBLE`, `RELEASE_REVALIDATION_FAILED` | Reject/discard candidate staging outside spool and continue known-good slot |
| `SERVER_IDENTITY_MISMATCH`, `AUTH_BOOTSTRAP_FAILED`, `LOCAL_AUTH_LOST` | Send no upload body; close global uploader admission; retain queue states and evidence |
| `SPOOL_INVALID`, `QUEUE_VERSION_UNSUPPORTED`, `BINDING_MISMATCH` | Fail closed and preserve all bytes; no init, repair, quarantine or rebind during probation |
| `PROBATION_FAILED` before committed admission | Select old slot; safe because candidate made no queue write |
| Crash after committed admission | Restart selected compatible slot and use ordinary v1 queue/receipt recovery; never restore stale spool |
| `RECONCILIATION_HOLD` | Keep uploader closed pending an independently reviewed DB/receipt recovery decision |

## Read-only feasibility verdict

**Conditional GO for Architect02 integration.** The current durable identity, marker-last publication, strict ACK, response-loss replay and canonical binding are reusable unchanged. The adopted fixed local origin and per-launch transport authentication can coexist with v1 because origin remains stable while the secret stays out of persisted request intent.

**NO-GO for implementation or slot replacement with current source.** Producer admission leases, cooperative uploader checkpoint/exit, read-only candidate probation, private token bootstrap, pinned TLS and global auth-loss fencing do not exist. Current process-restart evidence cannot substitute for those update barriers.

## Smallest later executable proof

After separate implementation activation, use only synthetic data and disposable local services. Minimum proof should add focused tests for:

1. admission closure rejects a producer before item-directory creation while a preexisting lease completes marker-last;
2. producer crash leaves retained partial evidence and update never deletes it;
3. stop interrupts a long `RETRY_WAIT`, waits for a bounded live attempt, exits, and permits supervisor acquisition of the real spool lock;
4. timeout/busy paths abort replacement with byte-identical spool inventory and hashes;
5. candidate probation reads every durable state but performs zero writes, quarantine, recovery or directory creation;
6. invalid token, missing private channel, wrong certificate pin and listener conflict send no upload body and mutate no queue state;
7. valid rotated token plus the same origin replays a lost response with the same ID and one receipt/Screenshot/object;
8. crash at every phase selects either the old write-free slot or the committed compatible slot without mixed-version writers;
9. mismatched version-file/tag/commit/artifact or queue/API declaration is rejected before spool access;
10. v1 slot rollback retains current state/ACK/counters and never restores a spool/DB snapshot.

Proposed later commands, not run now:

```powershell
python -m pytest tests/upload -q
python -m pytest tests/desktop/test_queue_update_handshake.py -q
python -m pytest tests/desktop/test_local_auth_transport.py -q
python -m pytest tests/upload/integration/test_desktop_response_loss.py -q --run-live-upload
```

The proof environment must use temporary data roots, a disposable local PostgreSQL/API, fixed test loopback origin, generated test-only key material, explicit before/after SHA-256 inventories and complete cleanup. Packaging, installed-app and signed-release qualification remain separate gates.

## Execution, ownership and unresolved inputs

This task performed read-only source/orchestration inspection and wrote this report only. No source, runtime, test, build, export, dependency, installer, payload, database, credential, TLS, CI, workflow, Git ref, push, release or security configuration was changed. No test, build, service, runtime probe, install or download was run. All desktop and current Phase 3 acceptance criteria remain `NOT_RUN`.

Architect02 must integrate this note with Owner03/04/05 and select the exact persistent layout, fixed loopback port, authenticated readiness schema, transport header scheme, token/pin channel, version-file/tag literals and updater authority. Owner04 must prove the shell/preload boundary never exposes token/origin control to the renderer. Owner03 owns API authentication, local service identity, database/receipt authority and the durable lifecycle journal. Owner06 owns later queue/client adapters only after activation. Reviewer08 independently gates the complete pinned contract.

The old core20 topology policy remains frozen and no prior harness work was reactivated. Requested model was `gpt-5.6-sol` with high reasoning; the actual served model identifier is not independently exposed and remains `unverified`.
