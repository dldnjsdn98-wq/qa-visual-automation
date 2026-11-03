# Separate development DB — PREPARATION ONLY / NOT_EXECUTED

This self-contained configuration preserves existing 127.0.0.1:5433, its DB/data,
root Compose and storage/local. No Docker, database, API, migration or storage
has been started/created by this preparation. Live execution authority is zero.

## Explicit file selection

compose.json is a standalone Compose document (JSON syntax), not an override
to merge into docker-compose.yml. For a future separately approved operation,
the exact selection fragment is:

```text
--project-directory C:/Dev/qa-visual-automation/backend/dev/isolated-db --env-file C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose-inputs.env.example --project-name qa-visual-proto-isolated-20261014 --file C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose.json
```

This fragment is NOT_EXECUTED and is not a runnable launch instruction. Select
this one file only. Do not add root Compose, another -f or override the project
name. The explicit empty env example avoids loading ambient/root .env. Supply
the nonempty QA_ISOLATED_DB_PASSWORD only in the future process environment;
Compose required interpolation rejects missing/empty values. No password is
provided or requested here. Do not print rendered Compose configuration: it
would contain the supplied secret. Do not send credentials in chat.

The separate project/service uses PostgreSQL17-alpine (existing convention),
a project-scoped nonexternal isolated_pgdata volume and isolated_db bridge.
There is no shared volume name, external data/network, host bind/import,
privileged mode, host networking, automatic migration or API build/service.
An eventual approved startup would initialize a new database/user and create
these resources; nothing here grants that action. The image tag is mutable,
not a new digest pin. Project prefixing does not prove names/volumes are absent.

## Connection and storage examples

| Target | Database endpoint | Meaning |
| --- | --- | --- |
| Host API | 127.0.0.1:5434 | Proposed loopback publication |
| Future API container | isolated-postgres:5432 | Service DNS on this project's isolated_db network |
| API origin proposal | http://127.0.0.1:8003 | No API service configured here |

Database qa_visual_proto_isolated and login qa_visual are fixed on the separate
instance. Driver postgresql+psycopg matches existing Settings. Port5434/8003,
Docker, available names/volumes/capacity and residual-process state are UNKNOWN.
Network metadata alone is not ownership or physical-volume provenance proof.

connection-settings.example.json has no password and is not a complete runnable
environment. The pure example settings_for(target, secret) in connection_settings.py
requires target host/container and a nonblank secret, returning all six Settings
environment keys. Missing/blank secret raises ISOLATED_PASSWORD_REQUIRED.
It reads only this saved JSON and does not import the app/driver, read ambient
environment/root .env, apply settings or make any connection. A future caller
must supply all returned keys without logging/persisting/sending the mapping.
No startup wrapper or automatic Settings integration is provided.

Host storage proposal:
C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014.
Container storage proposal: /app/storage/prototype-isolated-20261014.
Neither path nor storage mount has been created. A future API container needs
explicitly approved isolated_db network membership and separate storage mount;
127.0.0.1 inside that container would refer to itself. API8003 is a proposal,
not a Settings environment key.

## Verification and remaining gates

Only minimum saved-config JSON/metadata checks are authorized for this resume.
The separately denied tests/backend/test_isolated_db_config.py route remains
blocked; no substitute test file is created here. Adapter execution/synthetic
unit tests and actual Compose interpolation/engine validation are NOT_RUN.
No application/conftest, Docker CLI/socket, DB or service is invoked.
PM intake then existing08 independent review precedes any later exact execution
decision. Source acceptance does not establish runtime isolation or readiness.
No cleanup/down-volume/delete, installation, admin or security-change commands
are instructed. Historical failed attempts and consumed permissions stay closed.
