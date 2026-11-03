# REVIEW-OCR-001-08 — exact fresh isolated DB start

**ACCEPTED_SOURCE_PURE_ONLY / APPROVED_FOR_ONE_NEW_ISOLATED_DB_START_CYCLE; blocking findings []. Runtime NOT_RUN, PM exact activation still required.**

2026-10-18 Asia/Seoul, root C:/Dev/qa-visual-automation. HIGH/requested gpt-6.1-sol/high; actual unverified: persistent resource/credential/race/partial-state risks. Branch/commit null/null; Git NOT_RUN. New submitted source/command review only; old completed reviews/tests are not reopened. LiveAGENTS and PM preparation record the specific fresh5434 DB initialization/start approval plus ordinary development/test autonomy. No repeated user approval is required. Only NEW own report/handoff written; no Owner/source/shared4/user/history edits.

## Exact execution eligibility

Sole future entry after PM whole-read/pin-check/adoption and exact activation, in the existing pinned PS7/cwd:

& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/start.ps1'

Bind main8920/SHA256db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 and all source/evidence inputs below. No actual invocation is performed or activated by this verdict. Changed executable/helper/config/ignore pins or existing runtime artifacts stop without repin/fallback/reset.

Fixed project qa-visual-proto-isolated-20261014, service isolated-postgres, container qa-visual-proto-isolated-20261014-isolated-postgres-1, database qa_visual_proto_isolated/user qa_visual; publish only127.0.0.1:5434->5432. Existing5433/rootCompose/storage/local are not selected or modified. Existing image sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73 must match the fresh local tag guard and is the immutable create input. No pull/build/download.

| Surface | Maximum / fixed restriction |
| --- | --- |
| Mutation clients | Four, each max1: volume_create, network_create, container_create, container_start. |
| Native slots |19 total, each max1;18 if health_first is ready. Includes fresh guards, config_quiet, ownership/rechecks, readiness and SELECT1. |
| Managed slot | One TcpClient host5434 attempt/3000ms wait/disposal, distinct from native slots. |
| Health | Wait5s, one quiet pg_isready; only quiet native1/2 permits15s wait and second probe. Second not-ready stops. Automatic Docker healthcheck disabled. |
| Native transport |512-char readers/4096 retained text per stream/4097 counters/30s monitor, one owned-parent Kill and3000ms wait; no global scan/tree kill. |

Full19 vectors are fixed by policy.ps1:15–47 and selected inspect formats18–22. ArgumentList, not shell interpolation; only validated32hex nonce/full64hex resource IDs vary. Compose prefix explicitly selects NEW standalone project-directory/env-file/project-name/file; create has --no-build --pull never --no-recreate. Container start/health/SQL use verified full container ID. SQL is one container-loopback TCP psql SELECT1 with child PGPASSWORD, not Unix-socket or host-authentication proof.

## Independent safety assessment

1. **Freshness/ownership:** main67–80 obtains five exact guards (local image, selected container/volume/network absence and5434Listen), persists credentials/config_quiet, then checks15s guard age before first mutation. Nonzero/empty/permission/transport errors are not absence; literal request-scoped not-found tuples required. A native0 create result is not ownership. Volume local driver/scope/no options/nonce, full network ID/name/bridge/local/nonce, then exact16-field container identity/configuration are checked. Container must be created/not-running, correct fresh nonce/project/service/image, sole expected writable volume/network, fullID network mode, planned loopback port, restart=no/unprivileged/healthNONE. Volume/network rechecked before fullID start; same ID/running/actual port binding rechecked after start. No intentional existing resource reuse or broad inventory.

2. **Persistent attempts/partial state:** main64–66 marks global claim consumed immediately after successful exclusive Open, before write/flush/dispose.19 native plus1 managed slots have exclusive reservation before action and sanitized result writes. Any existing credential/global/final/step artifact stops. No retry/rollback/down/rm/delete route. Partial reservations or missing receipts imply uncertain evidence, never a fresh grant: per-step reserved becomes true only after its durable helper returns, so a partial file may exist while that flag is false. Global consumed claim still prevents redispatch; no child action occurs before the reservation write returns. Mutating attempts are conservatively recorded even if Start cannot be confirmed. Unconfirmed steps stop the cycle and preserve earlier/current partial resources.

3. **Final transport and classification:** owned-process55–69 finalizes wait/exit metadata, secret PSI cleanup, disposal and clock before returning internal raw reply. policy50–64 requires attempted1/started/final parent+drains, no failed/timeout/overflow/cleanup/cancel, typed exit/counts, bounded strings with count/length equality. Errors cannot become success after cleanup. Compose-create native0 allows only a provisional returned status and mandatory subsequent identity inspection; ordinary progress text is discarded, not logged. Managed host exception paths89–99 preserve attempted/completed/failed/connected/disposed and pending uncertainty, not false NOT_RUN. Success requires connected+disposed; no invented native exit for TCP.

4. **Secrets:** no real secret exists/generated in preparation/review. Future32 random bytes produce43 base64url characters; CURRENT_USER_DPAPI ciphertext+nonce is CreateNew/Flush persisted BEFORE mutation, at ignored .env.credentials.dpapi outside storage/public data. Existing file stops; no overwrite/ACL/cross-user fallback/deletion. Compose/SQL password is child-only environment, never argv/parent/output. Raw reply/exception, rendered config/logs/Config.Env/full inspect are excluded from receipts. Selected inspect fields contain only allowed identity/config metadata. Immutable strings/capture references are not secure memory erasure.

5. **Configuration/transfer:** pinned standalone JSON has one image-ID service, one external named volume and one external fullID network, no dependencies/build. Only password/run/network interpolation; explicit empty env input and cleared ambient Compose selectors/default-env suppression. The64zero network placeholder is only config_quiet; create requires bound fullID. Child-local Docker pipe/removal of DOCKER_CONTEXT/TLS-override stop remains. Future credential reader requires matching successful run receipt, decrypts same-user locally; backend setter changes only six keys on the caller's child PSI and starts/prints nothing. Internal raw password reader is not a console output interface; later backend/API launch/authentication is separate.

These controls are adequate for the explicitly approved single-owner fresh development instance and preserve/no-retry failure model, not stronger host containment. Runtime interpolation/plugin/module/DPAPI compatibility remains untested; a pre-mutation failure consumes the claim without resources, later failures may leave resources and ongoing daemon work.

## Explicit nonblocking runtime limits

- Named volume attachment is name-based, not an immutable physical-data identity. Nonce/driver/options and rechecks reduce accidental race reuse, but do not lock the daemon or defeat a malicious/destructive concurrent operator. No physical-volume provenance guarantee.
- A killed/timed-out Docker client does not cancel daemon work. Pending readers/descendants/OS calls and managed pending task termination have no hard-total/global completion guarantee. Stop/preserve/no redispatch, even if mutations may finish later.
- CurrentUser DPAPI does not protect against same-user code; Docker administrators can inspect resolved container environment. The pinned ignore rule is accidental-versioning protection, not an access-control sandbox. No actual generation/encryption/decryption, host logging/privacy or credential-transfer qualification occurred.
- Host TCP confirms only endpoint acceptance. Container-loopback password SELECT1 does not establish host PostgreSQL/backend auth. backend_host_authenticated remains NOT_TESTED, regardless of final STARTED_SELECT1_AND_HOST_TCP_CONFIRMED. No schema/migration/API/OCR/product acceptance is implied.
- Post-inspection checks prove only their sampled metadata, not an atomic race-free state. Selected installed Docker/PS7 executable metadata is Owner-attributed; transitive Compose/provider behavior is not independently qualified here.

A candidate inherited COMPOSE_REMOVE_ORPHANS concern was checked against public official documentation/source without reading the host environment or executing Docker. The fetched upstream create.go initializes removeOrphans=false and does not resolve that environment variable in this create path; absence of an explicit false flag is therefore NOT charged as a demonstrated deletion defect. Installed plugin version was not probed, and fetched main is not its fingerprint. References (2026-10-18): https://raw.githubusercontent.com/docker/compose/main/cmd/compose/create.go (createCommand/default and CreateOptions), https://docs.docker.com/reference/cli/docker/compose/create/ and https://docs.docker.com/compose/how-tos/environment-variables/envvars/. No new cleanup or mutation right follows from those references.

## Actual review evidence

- 35840f initial authority/Owner reads had truncated display; f63795 then whole-read08/PM preparation/Owner report. LiveAGENTS including new20261018 autonomy section read; current17925-byte pin bound below.
- 2d22f4 full numbered main/policy; bb0742 whole process/local-files/credentials/config/env/README/PM scope choice/ignore; d60a35 whole test and copied port helper. No runtime helper was loaded/invoked.
- 20ee28 independently matches22 named pins, regular/full-ancestor nonreparse/strictUTF8/two identical reads. Credential/global/final plus40 exact step paths (43 total) and both own outputs absent. Existing consumed connection claim/result unchanged.
- Initial saved98 records exactly equal final99 after removal of the one new static managed-probe exception-recording case. Data-only manual source expansion matches all99 expected records; step inventory20=19native+1managed, mutation clients4 and healthmax2 independently confirmed. No policy/classifier/test execution.
- Owner f8791f initial98PASS and2810f1 final99PASS/parser6zero/PS7.6.5 across materially different revisions remain attributed evidence. Managed-probe regression is static source coverage, not dynamic TCP/DPAPI/Docker verification. Initial revision source hashes are Owner-attributed, not reconstructed; initial result receipt preserved.
- 928199 shared search was overbroad/truncated and is not a whole-state claim; bb5039 then four exact creation_start projections agree source submitted/review pending/user-approved/execution_activatedfalse/actual_creation_runs0/livefalse.
- Reviewer pure/runtime/process/module/provider/Docker/DPAPI/secret/TCP/SQL/DB tests0/NOT_RUN; no new material counterexample required test repetition. No helper agent or duplicate task was spawned. No old review/test repeated. Only own NEW pair written; final seals/input stability and delivery recorded subsequently, not prospectively PASS.

Existing historical statuses/rootUNKNOWN/consumed read claims and Phase1/2/Phase3/fullQ0/product acceptance are not promoted. Next existing PM whole-read/pin-check/adopt this scoped command/source verdict, then exactactivate unchanged packet if appropriate; existing03 executes and08 independently reviews actual results. No same approval question, auto-start, installation/pull/security/ACL/delete/commit/push or automatic scope expansion.

## Exact input bindings

Paths relative to C:/Dev/qa-visual-automation;22 unique files. Runtime artifact absence and shared projections observed separately, not immutable pins.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/start-20261018-01/start.ps1 | 8920 | db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 |
| backend/dev/isolated-db/start-20261018-01/policy.ps1 | 11027 | 62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175 |
| backend/dev/isolated-db/start-20261018-01/owned-process.ps1 | 5136 | 036a090479397cb54081f49b756e04524caf973f6881c7b4a1804088cc4df64b |
| backend/dev/isolated-db/start-20261018-01/local-files.ps1 | 1818 | 35673d11c9032c732b403a617bce6da77517a198112c9b49da62c243631aad44 |
| backend/dev/isolated-db/start-20261018-01/credentials.ps1 | 2044 | 91f0591542f591be5fb9daf8d63db4cb16b4bbd870f78fcb6322bae3457e00d4 |
| backend/dev/isolated-db/start-20261018-01/compose.json | 1103 | ba2ed6adfdf71a07b1793d280fc3eaac238da3208e69d346c2cbc23dbfc7e4dd |
| backend/dev/isolated-db/start-20261018-01/compose-inputs.env.example | 71 | 5e36bfde39a9afe536435aff788872e314c86d9d8144bef1b82599366304b262 |
| backend/dev/isolated-db/start-20261018-01/read-port5434.ps1 | 1388 | b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a |
| backend/dev/isolated-db/start-20261018-01/README.md | 6879 | c615ad97d63bf12c4a80a27dfcb9a0c1c7f9acc71063057a1b549be6bf54adf4 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/test-start-policy.ps1 | 13526 | 503e64a74190b08eae0ab2eb99befba9205e4071c2cff8c945b5fc0cf69ab3f8 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/pure-results.json | 8950 | 0600a00716e36ae6c597eac226877a39f73c713ab535ea383f08ab6cf761c428 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/pure-results-r1.json | 9092 | 74e07151c4a5486de02d5ed93be59c88e8862b6fca437c920008882f1a540925 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01.md | 17866 | 9955dd75bf7506d465e4f98f6e84ee3ffa9ec5ac93536f5b9a7f4d30ac352738 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-start-20261018-01.md | 3788 | cf95edf9f9917e916bd61ec0359129cfece2c816695b10b888b6bedcfa272d0e |
| .orchestration/handoffs/PM-isolated-db-start-preparation-20261018-01.md | 2679 | 6ff0ebb222e107629344d66c0068464fbc5ca3791315ca425deb6bcff05deba5 |
| .orchestration/handoffs/PM-isolated-db-create-scope-choice-20261018-01.md | 3195 | f093ed6284b1bc0fa0b024ca4ac6e362ba86e5d6bcb152950fee51983c272152 |
| AGENTS.md | 17925 | e06f3d00ec511ab8952fe11a8056b1aed89eebae594734feb84610eeab69e4d3 |
| .gitignore | 330 | c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-connection-20261018-01/connection.claim | 38 | fdad912500b5ca1c81ed28814bda42367ef90924673e12be7569e5c1a6f41009 |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-connection-20261018-01/connection-result.json | 3003 | 058d70fa1811d252148d0809be6fcdc26954d921d98abf7a32a5d244ca3286e4 |
