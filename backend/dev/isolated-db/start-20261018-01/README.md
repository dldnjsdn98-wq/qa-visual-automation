# Isolated DB start — source preparation, NOT_EXECUTED

This derivative is a standalone input, not an override of ../compose.json or
root Compose. Original inputs and existing5433/storage/local stay unchanged.
Independent08 review and PM exact activation are required before start.ps1.
No password, encrypted credential, DB or Docker resource was created in preparation.

The exact future entry point, in the existing approved PS7, is:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/start.ps1'
```

This command is NOT activated by this README. Execution evidence goes to
.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/.
Never rerun/reset/remove its claim after failure or interruption.

Project qa-visual-proto-isolated-20261014, service isolated-postgres, container
qa-visual-proto-isolated-20261014-isolated-postgres-1, database
qa_visual_proto_isolated and user qa_visual are fixed. Only127.0.0.1:5434
publishes5432. The local immutable image ID is pinned; no pull/build/download.

## Creation and verification boundaries

Five new guards check the image/tag ID, exact container/volume/network absence
and exact5434 Listen absence. These are new mutation prerequisites, not a rerun
of a consumed read cycle. Config --quiet uses explicit standalone file, project
directory/name and empty env example; ambient Compose selectors/default .env
are suppressed. No rendered config/log/full-inspect command is provided.
Guards plus credential persistence/config check must finish within15s before
first mutation; otherwise stop without mutation or automatic recheck.

At most four mutation client invocations, once each: volume create, network
create, compose create --no-build --pull never --no-recreate, and start by
verified full container ID. Newly created volume/network are external inputs
to this Compose derivative, so Compose is not asked to create or adopt them.
Volume uses local driver/no options and a fresh per-run nonce; network uses
bridge/local and matching nonce, with full ID retained. Compose receives that
network ID in memory, not a mutable external network name.

Create success is not ownership: volume/network labels are checked; container
must be never-started, with correct nonce/project/service labels, exact image,
single expected writable volume, sole selected network/ID, loopback binding,
restart=no, unprivileged and disabled automatic healthcheck. Volume/network
are rechecked before start. After start, running state, same full container ID
and actual127.0.0.1:5434 binding/network ID are rechecked. No existing resource
is intentionally reused. Idempotent volume-create and --no-recreate are safe
only with these checks, not by themselves.

Names/observations are not atomic daemon locks. A malicious or destructive
concurrent actor remains outside the single-owner development boundary.
Named volumes have no ordinary immutable attach ID; nonce/driver/options
checks reduce accidental reuse but cannot prove atomic physical-volume
provenance. Any mismatch, unknown capture or partial mutation stops and
preserves all resources; no cleanup/rollback/down/delete/retry is provided.

Automatic image healthcheck is disabled. There are at most TWO explicit quiet
TCP pg_isready probes inside the container, after5s then (only if not-ready)
another15s. Then ONE TCP psql SELECT1 using the password, and ONE managed
host TCP connection to127.0.0.1:5434 (3000ms wait). No Unix socket auth claim.
Fresh-image initialization explicitly requests host SCRAM authentication.
SELECT1 proves container-loopback authentication only; host TCP confirms an
accepting published endpoint, not host PostgreSQL authentication/backend/API
or schema/migration readiness. backend_host_authenticated remains NOT_TESTED.

There are19 possible native step slots, each max1, plus one managed TCP slot;
health_second may be skipped. Every native process retains512-char read
buffers, max4096 text per stream, saturated4097 counts,30s monitor and one
owned-parent Kill/3000ms wait. Classification follows final cleanup. No global
scan/tree kill. Client exit/cancellation does not cancel daemon work or prove
descendant termination; blocking OS calls have no hard-total guarantee.
Exclusive global claim and per-step reservation/results preserve attempts.
An interrupted reservation is not proof of a launched/completed child. A
missing final receipt means uncertain progress, never permission to repeat.

## Secret lifetime and backend handoff

After absent guards, the activated runner generates32 random bytes and a
43-character base64url password. Before mutation, CurrentUser DPAPI ciphertext
is durably written with CreateNew to this folder's .env.credentials.dpapi.
The file includes the run nonce and no plaintext password. Existing file/claim
always stops; no overwrite/deletion/ACL change or cross-user fallback. Existing
.gitignore .env.* excludes this path; do not force-add it. It is separate from
the backend storage/public data directory and is kept after failures/success
until a separately authorized disposal decision. No secret is sent in chat.

CurrentUser DPAPI protects the local file, not other same-user processes or
Docker administrators. Docker stores resolved POSTGRES_PASSWORD in container
configuration; anyone with Docker access can inspect it. The runner therefore
never captures Config.Env/full inspect, logs, rendered config or exception
details. Passwords enter only child-local environment variables, not argument
vectors or parent environment. Capture buffers/strings exist transiently;
clearing references is not secure memory erasure.

A later scoped backend launcher may load policy.ps1, local-files.ps1 and
credentials.ps1 from this reviewed directory, construct its own child
ProcessStartInfo, then call Set-IsolatedBackendEnvironment on that object.
The helper requires a successful matching-run start receipt, decrypts locally
for the same Windows user, and sets the six explicit DB/storage environment
keys directly on that child PSI. It returns no credential/map and NEVER starts
the process, connects, migrates or applies API settings by itself. Never call
the internal password reader at a console or serialize/debug the PSI. API
launch and host-authenticated backend connection remain separately scoped.

## Evidence and remaining gate

Only in-process pure policy/config tests ran: initial98PASS, then a substantive
managed-probe exception-recording correction and final99PASS. Two source
revisions, one invocation each; no unchanged rerun. Process/DPAPI/module/TCP/
Compose interpolation/Docker creation/DB initialization remain NOT_RUN.
The owned report binds all source/test/result hashes and proposed commands.
Source review then PM activation precedes execution; actual results require
independent08 review. Product/fullQ0/Phase3 acceptance is not implied.
