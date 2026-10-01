# Prep16 lifecycle and minimal fixture change proposal

PREPARATION ONLY / UNAPPLIED. No product fixture change or execution authorized.

## Decision required

The unchanged full conftest on image932 cannot meet the required prepublished database identity and ownership-guarded teardown solely through an outer command wrapper. `tests/backend/conftest.py` creates its own random UUID inside database(), dispatches CREATE before entering try/finally, and drops its name WITH (FORCE) without an external ownership attestation. The integration node only records the database name after runner completion. Environment variables cannot select that UUID. The current test fixture does not read any proposed qualification input.

Do not claim a predeclared `qa_backend_test_<nonce>` controls the existing fixture: it does not. Do not replace/monkeypatch uuid4, create_engine, the fixture, or application admission beyond the existing explicit test-only bypass and call that unchanged full-conftest validation. Inspecting names after execution or scanning database prefixes cannot repair prior uncertainty.

PM/02 options:

1. Keep exact immutable932/full-current-conftest: retain HOLD. Preparation can finish, but this packet cannot become executable by filling credentials or signing its JSON.
2. Authorize a separately reviewed minimal fixture ownership enhancement and its supporting journal code, then update source identities and either build a new image or explicitly approve a read-only fixture overlay on932. A new image is the clearer provenance option; an overlay would no longer be the exact baked-source932 test. Neither option is activated here. Updated harness is qualification evidence with changed instrumentation, not identical historical fullconftest.

The second option is a technical scope decision for PM/02, not permission requested from the user by this report. No broad suite rerun is proposed; reviewer determines focused checks needed for the new instrumentation before runtime. Existing historical tests remain evidence at their original scope.

## Smallest proposed fixture change, not implemented

Keep client/catalog fixtures, migrations and existing test node intact. Change only the optional qualification branch of database() plus a small reviewed ownership-journal helper; retain documented ordinary-test behavior separately. This is a proposal, not source code submitted for application.

1. Qualification opt-in requires an immutable input record containing nonce, exact fresh DB name, intended role, approved dedicated server identity and exclusive ownership lease. Reject any absent field or unknown version. Validate exact identifier; never accept arbitrary SQL, a database prefix or a previously used name. Before ANY CREATE, fsync an exclusive-created journal containing input hash, server identity, name/nonce, and phase=CREATE_INTENT. Container/storage/evidence identities must already be published by the outer supervisor before even container creation.
2. Establish approved explicit configuration before conftest/app imports. Require all six DB/storage environment settings; no host .env mount, no secret interpolation into commands or logs. The future runtime preflight must attest image/config behavior and source closure before pytest imports, with no unapproved plugin autoload. Creating settings/global engine is not a readiness check or access authorization.
3. Open the dedicated administrative connection with connect_timeout=5 and finite statement/lock deadlines. Verify the pinned server, run role and exclusive server lease. An exact-name absence query is allowed only in the separately authorized future packet, never during prep16. If name exists, stop without CREATE or DROP. A UUID alone is not ownership proof.
4. Place CREATE and all later setup inside an outer recovery-aware try/finally. Record dispatch before issuing one CREATE. On confirmed CREATE acknowledgement, capture exact DB OID and owner, set a nonce marker, read it back, then fsync CREATE_CONFIRMED with the confirmed identity. If CREATE, context exit, identity readback, marker write or journal persistence is uncertain, record CREATE_UNCERTAIN and QUARANTINED; never infer absence, reissue CREATE or drop on a guessed identity. If journal cannot be written, propagate unresolved state in retained outer evidence; do not continue to migrations or OCR.
5. Only confirmed ownership permits creating the test engine and running normal migration/yield behavior. Instrument fixture setup/body/teardown boundaries so the external supervisor can apply the separate deadlines below. Preserve application result semantics; instrumentation must not bypass OCR containment/deadline/fencing logic.
6. Before the existing DROP WITH (FORCE), establish same server identity, same exclusive lease, exact name+OID+owner+nonce and that no unrelated workload can use the database. Check all owned test writers are stopped/disposed. Record DROP_INTENT durably; only then issue one exact-name drop. A failed/missing attestation becomes QUARANTINED, never a prefix cleanup. Keep the dedicated server lease through the check/drop interval to prevent identity substitution between validation and DROP. This requirement cannot be guaranteed by UUID or a client-side OID check alone.
7. Capture DROP acknowledgement and exact-name absence under the same approved server. Reply loss becomes DROP_UNCERTAIN; a future recovery run may perform one authorized exact-identity read to resolve absence, but may not blindly reissue DROP. Preserve original test/setup error separately from cleanup error. Disposal errors never replace the only evidence of the original failure.

No server lease, identity sentinel, role, journal helper or modified fixture exists by virtue of this proposal. Those are concrete missing lifecycle inputs/implementation; no protected path was queried to find them.

## Proposed timing policy

Absolute total limit:600s from first mutating dispatch. Proposed phase caps: setup120s, productive OCR300s, fixture teardown60s, terminal evidence30s, exceptional recovery90s. Phases draw from one monotonic absolute deadline; no reset on retry or process recreation. Each control command is capped at min(15s, remaining phase/absolute budget). No retries are scheduled. Container stop grace10s is inside recovery, not added afterward.

Rationale:300s is the actual runner contract.120s is an explicitly chosen bounded setup allowance for create/start, source/runtime verification, imports and migrations; it is not a measured startup guarantee.60s reserves finite fixture disposal and owned DB teardown.30s reserves retained terminal/log/JUnit capture;90s bounds exceptional identity verification/stop/recovery. Startup exceeding120s fails closed; it does not receive a larger hidden budget. Existing5s connect_timeout cannot bound migration or DROP by itself. An implementation must enforce phase transitions externally and through fixture instrumentation;16's renderer does not enforce these timers.

At productive deadline, record timeout and request only owned process termination through the reviewed lifecycle executor; subsequent teardown/recovery never grants more productive OCR time. A terminal Docker client does not establish container/PID1 death. Confirm terminal state before external cleanup. Supervisor loss requires an independently owned watchdog/lease-holder plan; an in-process finally block cannot guarantee cleanup after parent termination. Watchdog implementation and its authority remain missing and block execution.

## State and uncertainty rules

| State/trigger | Required retained facts | Allowed next step after separate authorization |
|---|---|---|
| PREPARED | All input hashes, explicit nonce/names, approval identities | Publish journal exclusively, then one create dispatch |
| Container CREATE reply missing | Intent, command start/deadline and exact name/nonce/image | One bounded exact-name inspection; attest name+nonce labels+image before claiming returned ID; absent/inconclusive stays unresolved, never retry create |
| Container confirmed | ID, name, nonce labels, immutable image, resource/network/mount facts | Publish confirmed ID, then start once |
| START reply missing / wait timeout | Start intent and current owned ID | Bounded exact-ID terminal query; if still running, owned stop within remaining recovery budget; no start retry |
| DB CREATE uncertain | Durable intent plus whatever exact server/DB facts are confirmed | Quarantine; no auto DROP, no list/search or prefix inference |
| Test complete | One-case result, native result/child/receiver facts, durable data identities, teardown state | Capture terminal fields/log/JUnit before container removal |
| Deadline/interruption | Last durable phase, monotonic deadlines, known-owned resources | Preserve evidence; owned watchdog resolves only exact identities within its budget; unresolved resources stay quarantined |
| Evidence retention fails | Error and any saved hashes; no fabricated PASS | Retain stopped owned container, do not remove the only evidence |
| DB DROP uncertain | DROP intent and confirmed prior ownership | No repeated mutation; exact-state recovery only after authorization |
| Removal | Terminal proof and retained evidence manifest, exact owned container ID | Non-force rm once; no broad stop/prune, no volume/evidence/model deletion |

Terminal capture must use restricted inspect fields (ID/name/labels/image/state/timestamps/exit/OOM/resource settings), never entire Config.Env. Raw Docker/test output may contain credentials despite safe argv: store only in an explicitly approved restricted evidence sink, do not emit to chat; publication requires redaction review. `--tb=no` reduces accidental traceback disclosure but is not a redaction guarantee. The renderer never reads credentials or launches/logs any subprocess.

Keep model source read-only and untouched. Isolated storage is inside the owned container; no host user-storage mount. Evidence directory must be fresh, nonsymlink, not model/storage/config paths; container mount is writable only for evidence. Mount separation validation and sink access policy are future preflight responsibilities, not verified by this preparation. No cleanup of unknown/preexisting/shared DB, network, server, storage or container is authorized.

The proposed --network value is an approved preexisting isolated network, not permission to create/configure one. Docker network attachment alone does not enforce DB-only egress. A separately supplied, attested DB-only network policy is required; no security setting change is authorized here. Profile network_allowed=false is an application declaration, not kernel isolation. Child dpkg-query package checks are expected runtime behavior, not permission for model downloads. Any needed inherited image PATH/locale must be pinned in future environment inventory; no host environment is copied wholesale.

## Acceptance of a future bounded packet

Require exact one node executed,1 PASS/0 SKIP, profile89d587 bound to observed evidence, source closure matched,300s/2GiB configuration and native cleanup observed, durable OCR/verification assertions, plus independently successful ownership/terminal/cleanup accounting. A pytest PASS with teardown uncertainty is NOT a packet PASS. Result UNVERIFIED/NO_EXPECTATIONS and test-only admission do not establish Korean/Windows/Web/production/allAC acceptance. Historical parentOOM/late-commit tests are not silently rerun or replaced by this success-path case.
