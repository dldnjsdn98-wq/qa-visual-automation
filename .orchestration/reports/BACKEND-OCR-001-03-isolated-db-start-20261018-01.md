# BACKEND-OCR-001 existing03 — isolated DB creation/start preparation

2026-10-18 Asia/Seoul. SOURCE + PURE PREPARATION / READY_FOR_INDEPENDENT08_REVIEW. High, persistent resource/secret/race/partial-state impact; requested gpt-6.1-sol/high, actual unverified. No self-acceptance or actual Docker mutation/DB initialization.

## Authority, ownership and actual work

cc596f whole-read live AGENTS and PM-isolated-db-start-preparation-20261018-01.md; dc1f86 role03 prompt and PM scope choice plus original standalone config/adapter/docs read. User01a14d59-fa9f-7d32-b924-e6f9f3e7329e approves NEW5434 DB create/start/connection scope;01a14d5a-4b8d-7e10-b7ce-f9694ca444c3 permits ordinary development/test autonomy. PM directly verified both. Earlier general no-existing-DB-init prohibition remains; this specific approval permits only fresh isolated DB initialization after source review/PM exact activation. No same-approval question needed.

Shared four-file search dc1f86 was far too broad and truncated; it is not a whole-state inspection claim. e8b069 read bounded current policy projections from each shared file, confirming the autonomous policy and historical/current distinctions. PM exact handoff/live AGENTS define this assignment; no shared mutation. b752f7 checked all new own targets absent, created new source/evidence directories and copied the accepted exact port helper. Existing backend/dev/isolated-db files, rootCompose,5433,storage/local and sealed packets were not edited.

New owned source: backend/dev/isolated-db/start-20261018-01/. New own evidence/test packet: .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/. This report and matching handoff are new. No pyproject/API/schema/migration changes. No cleanup/deletion or permission workaround.

## Fixed target and configuration delta

Project qa-visual-proto-isolated-20261014; service isolated-postgres; exact container qa-visual-proto-isolated-20261014-isolated-postgres-1; database qa_visual_proto_isolated; user qa_visual; only127.0.0.1:5434→5432. Image fixed by local ID sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73, not a mutable tag at create. Preflight tag inspection must still return that ID. No pull/build/download or dependency services.

NEW compose.json is standalone, not an override. Explicit project-directory/env-file/project-name/file arguments select this derivative alone. Static JSON has one service/no dependencies/build and only password/run/network-ID interpolation. Child environment removes ambient Compose selectors and disables default .env loading. Explicit empty compose-inputs.env.example is pinned. Config --quiet checks syntax without rendering credentials; pure tests separately check semantics. No actual Compose interpolation/plugin compatibility is claimed by pure PASS.

NEW volume qa-visual-proto-isolated-20261014_isolated_pgdata uses local driver/no options; NEW bridge network qa-visual-proto-isolated-20261014_isolated_db. Runner explicitly creates/labels/verifies both, THEN Compose uses external=true references. Network external name is the owned full network ID, supplied child-locally; config_quiet before network creation receives only an inert64zero interpolation placeholder. No create/start command uses that placeholder. Original nonexternal preparation config remains historical and unchanged.

Container restart=no, unprivileged, one writable named PGDATA volume, sole selected network, explicit host SCRAM initialization and disabled Docker automatic healthcheck. The latter avoids unbounded implicit pg_isready invocations; at most two explicit quiet readiness probes are planned instead.

## Conflict, race, partial-state and attempt boundaries

Exclusive start.claim with fresh32hex nonce is consumed immediately after Open/CreateNew, before fallible write/flush/dispose. Every native/managed slot also gets a CreateNew reservation before action and sanitized result after completion. A reservation is intent, not proof a child launched. Existing credential/global claim/receipt/any known step artifact stops without resetting or repeating. Missing final receipt after interruption means progress UNKNOWN; inspect existing evidence rather than redispatch. All files remain preserved.

Five fresh mutation guards check exact local tag/image ID, exact container absence, volume absence, network absence and5434Listen absence. Nonzero/generic/permission/transport errors never become absence. Guards+credential persistence+config_quiet must finish within15s before first mutation, else stop. No old completed read cycle is rerun or reset; these are separately prepared current mutation prerequisites. No stale read proves atomic absence.

Mutation clients max4, each max1: volume create, network create, compose create and container start. Volume create is idempotent and Compose --no-recreate may retain a raced resource, so native0 alone is NOT ownership. Fresh nonce, exact volume driver/scope/options, full network ID/name/driver/scope/nonce and full container identity/configuration are verified. Container must be never-started/created, nonce/project/service labels match, image and Config.Image pinned, one expected volume, sole network, network mode fullID, planned loopback port, no privilege/restart/automatic healthcheck. Volume/network are rechecked before start. Container start uses only the verified full container ID. Post-start inspection requires same ID/running state/exact actual published port/network ID/mounts.

Any mismatch/uncertain mutation/client timeout/cleanup failure stops and preserves ALL partial resources. No down/rm/delete/rollback/retry/fallback/resource reuse route. Owner-nonce guards reduce accidental collisions; they do not lock the Docker daemon or protect against a malicious/destructive concurrent Docker operator. Named-volume attachment has no ordinary immutable volume ID; name-based replacement remains a residual race, not physical-volume provenance proof. Start port races fail without alternate port or retry.

Per native process:512-character async read buffers, retained<=4096 per stream, saturated4097 counts;30s monitor, at most one owned-parent Kill and3000ms wait; final classification only after exit/drain/disposal/clock handling. Raw stdout/stderr never enter step receipts. Failed/timeout/overflow/count mismatch/unconfirmed parent/drain/cleanup/cancel stops even if message resembles success. No global process enumeration/tree kill; daemon work may complete after client timeout. Descendant termination/pending reads/blocking OS hard-total deadline remain UNKNOWN.

At most19 native step slots each max1 (18 if first health probe ready), plus ONE managed host TCP slot. No unlimited health polling: wait5s, one pg_isready; only recognized not-ready/quiet native1or2 permits15s wait and second probe. Unknown error stops, second not-ready stops. One TCP-in-container psql SELECT1 uses password/SCRAM on this new DB; one host TCP connect has3000ms wait and disposal. Host failure records attempted/completed/failed/disposed rather than false NOT_RUN. Managed pending-task termination is not proven when incomplete. Neither host TCP nor container-loopback SQL establishes host PostgreSQL authentication/backend/API readiness: backend_host_authenticated remains NOT_TESTED.

## Proposed exact execution surface — NOT_ACTIVATED

Sole entry point after08 review and PM exact activation, existing approved PS7/cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/start.ps1'
```

Commands use ProcessStartInfo.ArgumentList, no shell. Full exact selected inspect formats/argv are bound by policy.ps1 pin. Runtime nonce/full network/container IDs are generated/validated bound values, not user-supplied arbitrary arguments. Main independently pins helper/config/ignore/executables before loading helpers. Changed pins stop without repin/install/alternate runtime.

| Step(s), each max1 | Exact action/selection |
| --- | --- |
| image_guard | image inspect postgres:17-alpine --format '{{.Id}}'; require fixed ID |
| container_guard | container inspect fixed-name --format '{{.Id}}'; exact scoped not-found only |
| volume_guard/network_guard | inspect exact fixed names, Name only; exact scoped not-found only |
| port_guard | same pinned PS7 -NoLogo -NoProfile -NonInteractive -File NEW read-port5434.ps1; exact5434Listen, accepted unchanged helper |
| config_quiet | compose explicit NEW project-directory/env-file/project-name/file config --quiet; no output required |
| volume_create | volume create --driver local --label qa.visual.run=nonce fixed-volume |
| volume_owned/volume_recheck | volume inspect fixed-volume selected Name/Driver/Scope/nonce/Options |
| network_create | network create --driver bridge --label qa.visual.run=nonce fixed-network; retain fullID |
| network_owned/network_recheck | network inspect full-owned-ID selected ID/Name/Driver/Scope/nonce/Internal |
| container_create | compose same explicit prefix create --no-build --pull never --no-recreate isolated-postgres |
| container_owned | container inspect fixed-name selected16identity/config fields, NEVER Config.Env/full inspect |
| container_start | container start full-owned-ID |
| container_running | container inspect full-owned-ID same selected fields/actual binding |
| health_first/health_second | exec full-owned-ID pg_isready -h127.0.0.1 -p5432 -Uqa_visual -dqa_visual_proto_isolated -q |
| sql_select1 | exec --env PGPASSWORD full-owned-ID psql -h127.0.0.1 -p5432 -Uqa_visual -dqa_visual_proto_isolated --no-password --tuples-only --no-align --command 'SELECT 1' |
| host_tcp | one managed TcpClient.ConnectAsync127.0.0.1:5434/3000ms wait; no native fake exit code |

Child-only local Docker pipe selection/TLS-override stop remain. Existing Docker/currentPS7 metadata pins matched6ce225: Docker43247024/SHA25660028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599; PS7 301368/362a356ce7f0940ec74f73a8fc2c990a2cc24a38a11c90bbd8eca947110ad139, paths literal in main. No CLI invoked to obtain these metadata.

## Credential lifetime and backend transfer

NO real secret generated in preparation. Activated runner would generate32 random bytes→43character base64url password, then persist CURRENT_USER_DPAPI ciphertext with run nonce via exclusive CreateNew+Flush BEFORE mutation. Path backend/dev/isolated-db/start-20261018-01/.env.credentials.dpapi matches unchanged .gitignore .env.*; no plaintext .env. It is outside backend data/public storage. Existing artifact stops; no overwrite/delete/ACL/security setting or cross-user fallback. File survives failure/success until a separately authorized disposal decision.

CurrentUser DPAPI does not isolate against same-user code or Docker administrators. Docker stores the resolved password in container configuration. Review surfaces therefore exclude Config.Env/full inspect, rendered config, logs, raw errors and exception formatting. Compose password and SQL PGPASSWORD enter ONLY child environment; no password argument, parent environment mutation, chat or receipt. Child PSI password fields/references are cleared; immutable strings/captured process output are not secure memory erasure.

Future backend launcher may load reviewed policy/local-files/credentials functions and call Set-IsolatedBackendEnvironment on its own child ProcessStartInfo. The helper checks successful matching-run receipt, decrypts as current user and directly sets six explicit DB/storage keys on that child, returning no map/credential and starting nothing. Internal Read-IsolatedLocalPassword is NOT a console/public-output entry point. No actual backend transfer/decryption/API launch/DB connection/migration occurred here. Do not serialize/debug the future PSI; follow-up backend host authentication remains separate.

## Actual pure tests and support

f8791f/exit0, existing PS7.6.5: FIRST revised-source cycle1 PASS98/98; main8618/e17fe5e751fc3997aed8b9999199659c44a3cac035b440e614c2dcebac64a49a and test13136/e4de0504f53eabd68ea3f8431d4b2c9133125e44f45ff7e7dcbecd01eb9d954a measured in actual tool. Saved pure-results.json preserved. Subsequent source inspection found concrete managed TCP exception-recording concern: exception could leave NOT_RUN despite attempted connect. Substantive correction records ATTEMPTED before connection and catches/persists completion/failure/disposal flags. No mutation/transport policy change or invented runtime probe.

2810f1/exit0: FINAL host-probe-evidence-r1 source, one pure invocation, PASS99/99. Exact same test purpose plus one relevant static regression; total two invocations across two materially different revisions, not an unchanged retry/reset. Both parse six source scripts zero-error; only five policy function AST definitions execute. Runtime process/local-file/credential/start/port helpers are parser/static-text inputs only. Test/config JSON and .gitignore reads are local inputs, no child/provider/crypto/DPAPI/TCP/DB/Docker execution. Original98PASS receipt preserved, final99PASS saved separately.

Actual test invocation inside each metadata/result driver:

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/test-start-policy.ps1'
```

Coverage includes exact absence vs conflicts/generic errors, wrong image, nonce collisions/idempotent-create return vs ownership, driver/options, replaced network/container ID, project/service/mount/network/binding/privilege/restart/health mismatches, transport/cancel/cleanup/count/null/type gates, command allowlists/unbound IDs/no destructive args, standalone config scope/password placeholders, synthetic backend child dictionary/no output, privacy/non-echo/input unchanged and partial-failure preservation models. Managed-probe failure regression is STATIC source evidence, not dynamic TCP verification. Finite cases are not exhaustive race/runtime/secret-store/Compose qualification.

Support Carver01a14d5e-bcf8-7bd2-a0fa-55758aeeb2c0, requested gpt-6.1-sol/high actual unverified, completed read-only pure counterexample analysis and closed; no code/test/runtime work assigned. Incorporated nonce/driver/options guards, full IDs/config labels, external ID binding, actual port verification, DPAPI/container-env limits, TCP SQL vs host auth distinction, disabled auto healthcheck and partial-state/daemon uncertainty. This support is not formal08 acceptance. No duplicate role task/new chat.

## Exact submitted pins

6ce225 metadata below; no implementation/test source edits after final99PASS. Source paths relative to backend/dev/isolated-db/start-20261018-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| start.ps1 | 8920 | db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 |
| policy.ps1 | 11027 | 62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175 |
| owned-process.ps1 | 5136 | 036a090479397cb54081f49b756e04524caf973f6881c7b4a1804088cc4df64b |
| local-files.ps1 | 1818 | 35673d11c9032c732b403a617bce6da77517a198112c9b49da62c243631aad44 |
| credentials.ps1 | 2044 | 91f0591542f591be5fb9daf8d63db4cb16b4bbd870f78fcb6322bae3457e00d4 |
| compose.json | 1103 | ba2ed6adfdf71a07b1793d280fc3eaac238da3208e69d346c2cbc23dbfc7e4dd |
| compose-inputs.env.example | 71 | 5e36bfde39a9afe536435aff788872e314c86d9d8144bef1b82599366304b262 |
| read-port5434.ps1 | 1388 | b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a |
| README.md | 6879 | c615ad97d63bf12c4a80a27dfcb9a0c1c7f9acc71063057a1b549be6bf54adf4 |

Evidence packet paths relative to .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| test-start-policy.ps1 | 13526 | 503e64a74190b08eae0ab2eb99befba9205e4071c2cff8c945b5fc0cf69ab3f8 |
| pure-results.json (initial98PASS) | 8950 | 0600a00716e36ae6c597eac226877a39f73c713ab535ea383f08ab6cf761c428 |
| pure-results-r1.json (final99PASS) | 9092 | 74e07151c4a5486de02d5ed93be59c88e8862b6fca437c920008882f1a540925 |

Live AGENTS17925/e06f3d00ec511ab8952fe11a8056b1aed89eebae594734feb84610eeab69e4d3; PM preparation handoff2679/6ff0ebb222e107629344d66c0068464fbc5ca3791315ca425deb6bcff05deba5; PM scope choice3195/f093ed6284b1bc0fa0b024ca4ac6e362ba86e5d6bcb152950fee51983c272152. Unchanged .gitignore330/c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c pinned before future secret write. Historical snapshots remain historical, not live policy.

## NOT_RUN, integrity and next owner

6ce225 confirms credential/global claim/final receipt and all40 named step artifact paths absent. Existing connection claim38/fdad912500b5ca1c81ed28814bda42367ef90924673e12be7569e5c1a6f41009 and result3003/058d70fa1811d252148d0809be6fcdc26954d921d98abf7a32a5d244ca3286e4 still match; no cycle reset/repeat. Old failurecauseUNKNOWN and all historical results remain unchanged.

Main/process/provider/module/port helper, Docker read/mutation/Compose interpolation, real secret generation/encryption/decryption/transfer, TCP/SQL/DB init, install/download/pull/build, API/migration/OCR, existing DB/resource modification, ACL/account/security change, deletion, commit/push/deploy: NOT_RUN0. RootCompose/old standalone config/storage/local never edited. No actual permission denial occurred in this task. Final source-only acceptance/activation and actual result acceptance remain separate.

Next existing PM whole-read/pin intake→existing08 high independent affected-source/exact-command/secret/conflict/partial-state review→PM exact activation if accepted→03 fixed execution→08 actual-result review. No automatic runtime from this submission. Phase1/2 acceptance preserved; Phase3/fullQ0/product acceptance unchanged. Final ownpair readback/seal and delivery recorded by subsequent tools, not prospectively asserted.
