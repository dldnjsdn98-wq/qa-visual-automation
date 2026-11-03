# Host authenticated check — SOURCE/PURE PREPARATION ONLY

Do not run check.ps1/check_host_auth.py until independent08 review and PM exact
activation. Successful existing DB start/claims/credential/source are sealed.
This packet neither recreates nor restarts the DB and does not repair OUT-01
in that old runner. No DPAPI decryption, Python import/launch or DB query has
occurred during preparation.

Proposed one entry point in the existing pinned PS7, cwd project root:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check.ps1'
```

Runtime inputs are bound by input-pins.json plus the parent entry's manifest
hash. Full entry hash is bound by the owner/reviewer pair. Local file metadata
shows .venv Python3.12.10, psycopg/binary3.3.5, pydantic-settings2.15.0 and
SQLAlchemy2.0.52. Required interpreter/package entries/native files exist; no
version command, import or dependency probe was run. This is availability
evidence from files, not runtime/ABI/dependency-closure qualification. Missing
or changed input stops, with no installation/fallback/repin.

The existing successful start receipt checksum, nonce
c85d2ff4075a401a99823b6cd657459e and full container ID are fixed. Only the existing
ignored .env.credentials.dpapi may supply the password, through the unchanged
reviewed CurrentUser helper. Its contents/hash are never read during prep.
Future wrapper checks exact artifact metadata/receipt and marks a NEW
host-auth.claim consumed before decryption/launch. One fresh check nonce binds
the child protocol to the new invocation; existing claim/result stops. Never
reset/retry after interruption or uncertain termination.

The future child command is fixed:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check_host_auth.py
```

The parent keeps only nine Windows/system environment keys, adds fixed check
controls and uses the accepted setter to place the six Backend values directly
on that child PSI. All inherited libpq, Python, alternate driver/DSN and unrelated
secret variables are dropped. Password never enters argv, parent environment,
chat, raw log or rendered config. The child removes its six input variables
from os.environ after capture. No decrypted credential/map is returned by the
setter. Same-user/Docker-administrator and immutable-memory limitations remain.

-I -S -B avoids user paths, site/.pth startup and bytecode writes. The child adds
only the explicit installed site-packages directory. It loads the exact existing
backend/app/config.py via a private import spec; origin is checked. It NEVER
imports db.py/app/engine/get_settings. Settings receives all six values explicitly
and _env_file=None/_secrets_dir=None. Default5433/root .env/storage/local are
never a fallback. The SQLAlchemy URL is validated by fields and never stringified.

Only127.0.0.1:5434/qa_visual_proto_isolated/qa_visual is accepted. Existing psycopg
binary implementation performs at most one connection using explicit hostaddr,
port/user/database/password, connect_timeout5, no service/passfile fallback,
sslmode/gssencmode/channel_binding disabled for this local development endpoint,
autocommit and fixed read-only/statement5000/lock1000/idle5000/timezone options.
These are client/session choices, not global server/account/security changes.

Successful connection must report client hostaddr127.0.0.1/port5434 and
libpq used_password=true. One constant SELECT combines1, current_database,
current_user, server port5432, transaction_read_only and effective statement/lock
timeouts. No writes/schema/migrations, Docker queries or application startup.
The connection must close successfully before success output. Password-use
indicator does not identify a particular password authentication mechanism,
physical container or full transport security. Server5432 is expected behind
the published host5434; no attempt is made to infer an unrecorded container IP.

Python stdout/stderr from libraries is discarded; exceptions become fixed
status/count/boolean protocol values. Native extension stderr cannot be
universally suppressed by Python redirection, so parent captures/drains both
streams without relaying/persisting raw content. Child must return exactly the
13-field, no-duplicate-key allowlisted JSON and consistent exit/flags. Any stderr,
prefix (including OUT-01), extra document/key, unknown value, count/truncation,
timeout or cleanup uncertainty rejects success without printing input.

Parent monitors one owned child for20s,512-character readers,4096 retained text
per stream/saturating4097 count. It may kill only that owned parent once and wait
3000ms; no tree/global kill. Driver/statement deadlines are finite targets, not
hard OS-total or descendant/server termination guarantees. Unconfirmed progress
stops; no overlapping process/retry. New parent emits ONE canonical sanitized
JSON (wrapper_exit included), with no task-return prefix/exit marker. The receipt
uses CreateNew. Publication failure cannot be a durably accepted PASS.

Evidence lives in .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/.
Only69 in-process PS parent-policy/env/schema/static-source cases ran. Python
syntax/import, actual Settings/driver, DPAPI, process control and DB behavior are
NOT_RUN. Host authentication remains NOT_TESTED until the future exact execution
and independent result review. No fullQ0/product/Phase3 promotion follows.
