# BACKEND-OCR-001 existing03 — actual isolated DB start

2026-10-18 Asia/Seoul. **STARTED_SELECT1_AND_HOST_TCP_CONFIRMED / independent08 actual-result review pending.** Fixed execution difficulty medium; requested gpt-6.1-sol/medium, actual unverified. No self-acceptance, backend host authentication, migration/API/OCR or product acceptance.

## Authority and exact launch

d51180 whole-read PM-isolated-db-start-exact-activation-20261018-01.md. Independent08 command/source pair whole-read64b94d: ACCEPTED_SOURCE_PURE_ONLY / APPROVED_FOR_ONE_NEW_ISOLATED_DB_START_CYCLE, no blockers; PM adopted and exactactivated. Initial guessed review filename was absent (dd90c4), then bounded handoff-name inventory94b1bb identified the actual -command- pair; no permission denial or runtime action in those reads.

102720/exit0 verified independent report15180/SHA2568f77956bc62f4711268c91a708e2036b61a10ddbd71a2adb68b026de19cfaffd, handoff3986/2e68e7b668cbaa364679dbb09645501d6412e22b2b9654a24855918941b56c6f, all22 input pins, fixed Docker/currentPS7 pins and current existing PS7.6.5 path. All matched; credential/global/final plus40 step paths (43 total) absent. No runner-external Docker/provider/port query or pure test executed.

Sole actual entry, cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/start.ps1'
```

efdb5c started the one invocation and returned running session56026 after10.0085577 tool seconds/no output. b97636 polled THAT SAME session once and returned **exit_code0**, final sanitized JSON and printed exit_code=0. No relaunch, alternate runtime, source fix, retry/reset or cleanup. Receipt has no wrapper_exit field; printed wrapper exit0 and final tool exit0 are observed separately, not invented as persisted fields. No independent total start/end wall-clock measurement exists; individual native times below are actual receipt values.

Nonsecret output anomaly: stdout included literal System.Threading.Tasks.VoidTaskResult before the JSON, consistent with a leaked managed task return value. It is preserved as an observation, not silently stripped into an all-JSON claim. Stored receipt is independently parseable; no secret/raw Docker log appeared in this output. No source repair or repeat was attempted; independent08 should assess the output-contract limitation.

## Observed creation and connection boundaries

Run nonce c85d2ff4075a401a99823b6cd657459e. claim_created=true, mutation_attempted=true; volume_verified/network_verified/container_verified all true. All four mutation clients each attempted1/started/native0, followed by the planned ownership/config checks. This supports newly created selected resources under the approved single-owner/nonce checks, not atomic physical-volume provenance.

- Project qa-visual-proto-isolated-20261014, service isolated-postgres; new volume qa-visual-proto-isolated-20261014_isolated_pgdata, new bridge network qa-visual-proto-isolated-20261014_isolated_db.
- Container qa-visual-proto-isolated-20261014-isolated-postgres-1, full ID3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506; network full IDf8feb88c00b01fa298a6a4cb0646ccd5827a94be486919107a3c676dc7ea410f.
- Existing pinned local image IDsha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73 confirmed by fresh guard; exact image/mount/network/nonce/project/service/created-state checks passed before start. Volume/network rechecks and running-state/actual127.0.0.1:5434→5432 binding checks passed after start.
- First quiet TCP pg_isready passed. Second health probe SKIPPED_ALREADY_READY, reserved=false/process=null and both artifacts absent. Automatic healthcheck remains disabled by checked configuration; no hidden repeated polling was requested.
- Container-loopback TCP psql for qa_visual/qa_visual_proto_isolated returned exact SELECT1 success under configured password/SCRAM initialization. The initialized new DB is usable by that approved check. No existing DB was selected/reset.
- One managed host TCP attempt completed=true/failed=false/connected=true/disposed=true. This establishes endpoint acceptance only. backend_host_authenticated and managed authenticated both remain NOT_TESTED; backend environment transfer/decryption, host SQL authentication/API/migration/OCR were NOT_RUN.

## Actual step counts, exits and timing

18 native attempted/started/final-parent-confirmed/drained;15 native exit0 and3 exact-absence exit1. Native failed/timed_out/output_limit/cleanup_failed all false; cancel_requests0 for every native record. All native descendant_termination values remain UNKNOWN. Managed TCP attempt1 is separate; do not count it as native or invent an exit code.19 reached slots (18 native+1 managed), health_second skipped, no remaining unknown/unreached action triggered.

| Step | Outcome | Native exit | elapsed ms | stdout/stderr capped chars |
| --- | --- | ---: | ---: | --- |
| image_guard | CONFIRMED pinned ID | 0 | 97 | 72/0 |
| container_guard | CONFIRMED exact absent | 1 | 73 | 1/101 |
| volume_guard | CONFIRMED exact absent | 1 | 81 | 1/98 |
| network_guard | CONFIRMED exact absent | 1 | 68 | 1/92 |
| port_guard | CONFIRMED exact empty filter | 0 | 1640 | 32/0 |
| config_quiet | CONFIRMED | 0 | 189 | 0/0 |
| volume_create | CONFIRMED | 0 | 5056 | 50/0 |
| volume_owned | CONFIRMED | 0 | 118 | 100/0 |
| network_create | CONFIRMED | 0 | 111 | 65/0 |
| network_owned | CONFIRMED | 0 | 79 | 163/0 |
| container_create | returned, then identity confirmed | 0 | 391 | 0/149 |
| container_owned | CONFIRMED | 0 | 127 | 602/0 |
| volume_recheck | CONFIRMED | 0 | 93 | 100/0 |
| network_recheck | CONFIRMED | 0 | 100 | 163/0 |
| container_start | CONFIRMED | 0 | 425 | 65/0 |
| container_running | CONFIRMED actual binding/identity | 0 | 101 | 690/0 |
| health_first | CONFIRMED ready | 0 | 119 | 0/0 |
| health_second | SKIPPED_ALREADY_READY / attempt0 | not applicable | not measured | none |
| sql_select1 | CONFIRMED | 0 | 180 | 2/0 |
| host_tcp | CONFIRMED_TCP_ONLY / attempt1 | not applicable | not measured | none |

Three guard exit1 values are approved scoped absence, not mutation failures. Compose-create149 stderr characters were normal/opaque bounded progress eligible for later identity verification; raw content was not persisted/read back. All classifications were made after owned cleanup. Parent/drain confirmation is not daemon cancellation, global descendant termination or a hard-total deadline guarantee. The PostgreSQL container is intentionally left running; no automatic teardown/resource removal.

## Persisted artifacts, credential privacy and pins

a0e854/exit0 parsed the sanitized final receipt, read nonsecret claim, cross-checked native step receipts and generated NEW execution artifact-manifest.json. Credential access was Get-Item metadata ONLY: .env.credentials.dpapi exists712bytes; content NOT_READ, NOT_HASHED, NOT_DECRYPTED. No cipher/plaintext or password has been exposed. Pinned runner control flow and successful later steps support that local CurrentUser DPAPI persistence completed before mutation. Backend receiver was not invoked; no credential transfer/decryption qualification is implied.

40 nonsecret runtime artifacts exist: global claim/final receipt plus19 reached-slot reservation/result pairs. Skipped health_second pair absent. Encrypted credential is a separate41st existing runtime artifact, metadata-only. Manifest contains all40 nonsecret exact paths/bytes/SHA256 and credential metadata with no hash/content. 829366/exit0 whole-parsed manifest, rechecked all40 artifact hashes and all22 original input pins unchanged, and read managed step sanitized receipt. New own report/handoff targets absent before writing. No runtime/source/synthetic history overwritten.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/start-20261018-01/start.ps1 unchanged | 8920 | db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 |
| reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start.claim | 58 | 638eed1cb55afafcae3a48804d80f2420cff6c4ce807be575988b58904865b66 |
| same packet/start-result.json | 9219 | 2f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784 |
| reports/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01/artifact-manifest.json | 9392 | fab5c2fe93415532cf656ad2c21905c8bf405aa7f33cfa96aff717b54bb9e439 |

Report artifact prefixes reports/ above are under C:/Dev/qa-visual-automation/.orchestration/. Credential path is C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/.env.credentials.dpapi; keep encrypted file and all consumed claims in place. CurrentUser/same-user/Docker-admin exposure and immutable-string erasure limitations remain. No rendered config/full inspect/Config.Env/raw logs/parent environment output or caller password request. No forced Git add or secret deletion.

## Scope limits and next owner

Actual approved new DB initialization/start/one health/SELECT1/hostTCP observed as above. New pure tests, runner-external Docker/host/provider/port queries, prior consumed read-cycle repeat/reset, extra readiness probes, backend transfer/host-auth/API/migration/OCR/fullQ0, install/pull/build/download, cleanup/delete/securityACL/account changes, existing5433/storage/local/rootCompose edits, commit/push/deploy: NOT_RUN0. No approval/permission denial or retry/fallback. No subagent duplicate execution.

This is actual observation submission, not independent result acceptance. Existing milestones/Phase3/fullQ0/product acceptance remain unchanged. Existing PM intake sealed pair and manifest→existing08 actual-result/secret/count/creation-boundary review→PM adoption. Unexpected stdout type line is explicitly reported for that review; no source fix/new runtime is activated by success. New DB/resources/credential remain preserved and running as authorized. Final ownpair readback/seal/delivery evidenced by subsequent tools, not prospectively claimed.
