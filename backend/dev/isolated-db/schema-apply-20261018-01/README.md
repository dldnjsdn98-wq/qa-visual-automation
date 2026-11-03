# Isolated schema apply — SOURCE/PURE preparation only

Owner existing03 BACKEND-OCR-001; high/requested gpt-6.1-sol/high, actual
unverified. PM-schema-observation-adoption-apply-preparation-20261018-01.md
authorizes only these new sources, tests/docs and own pair. No DDL activation.
Required sequence: exact source/command08 review→PM separate exact activation→
one owned execution→08 actual result review. No routine human question is needed.
Accepted schema observation remains historical/baselinefalse/systemUNVERIFIED/
DDLfalse; it is not write permission or a fresh-guard substitute.

Future entry in pinned existing PS7, cwd C:/Dev/qa-visual-automation (NOT_RUN):

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'
```

Future fixed owned child (NOT_RUN):

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply_schema.py
```

## Sources, graph and explicit connection

Original0001_bootstrap→0002_phase1_domain→0003_phase2_upload_receipts→
0004_phase3_ocr_verification are immutable exact runtime pins. Both parent and
child require that the original versions directory contains exactly the four
expected regular source names, no unexpected revision file/directory/head. The
existing nonreparse __pycache__ directory is preserved without content access;
it is the only ignored directory. A fixed absent owned UNUSED-BYTECODE-CACHE
path is required and sys.pycache_prefix is set there BEFORE package/migration
imports; -B forbids creating/writing caches. Thus existing revision bytecode is
not loaded. The prefix path is never created by this packet. Future child
loads the pinned Alembic ScriptDirectory graph before connecting and validates
exact ordered IDs, parent edges, paths, base/head and no branches/dependencies.
This imports the migration *definitions* only after runtime activation; it
does not call their downgrade functions. No new revision, moving head, stamp,
create_all, downgrade, autogenerate or original alembic.ini/env is used.

alembic-isolated.ini points script_location to THIS directory and
version_locations to the exact old versions directory. Dedicated env.py requires
the supplied validated SQLAlchemy connection and same live owned root transaction,
an opaque guard token, PostgreSQL/psycopg/public-default-schema profile and online
mode. target_metadata=None, public.alembic_version, transactional_ddl=True,
transaction_per_migration=False. It never imports app/models/db/engine, creates
a connection or performs rollback/commit/close. Installed Alembic source shows
begin_transaction uses nullcontext for a supplied external transaction; this
static API reading is not runtime qualification.

The child uses the reviewed explicit private Settings origin/all six inputs,
_env_file=None/_secrets_dir=None and URL field validation. It never stringifies
the secret URL. A new SQLAlchemy engine has an empty nonsecret dialect URL and
one guarded creator, NullPool, no pre-ping/reset/reconnect; no app engine imports.
That creator permits one fixed127.0.0.1:5434/qa_visual_proto_isolated/qa_visual
logical psycopg binary connection, explicit hostaddr/password/passfile null,
connect5s/session options. No5433/root.env/storage/local fallback.

## Concrete transaction sequence

1. Parent pins nonsecret inputs/plain ancestors, adopted historical observation,
   revision-file membership and exact credential metadata. New CreateNew/flushed
   schema-apply.claim consumes the attempt BEFORE credential transfer/launch.
2. Future child validates explicit env/runtime/Settings/graph and opens one
   connection. SQLAlchemy's dialect startup may issue bounded read-only metadata
   queries and rollback its startup transaction BEFORE the owned root begins.
   These are distinct from the new guard/DDL transaction and are NOT claimed to
   be zero queries. Driver cursor execution attempts are counted, not logged.
3. Owner calls connection.begin() once, with autocommit=False. It acquires one
   cooperative pg_try_advisory_xact_lock(1610185434001), returning a boolean;
   failure stops before migration. This lock releases with that transaction.
4. fresh-guard.sql rechecks the adopted22 application-object/profile gates on
   this SAME connection/root transaction BEFORE any Alembic version-table DDL.
   Required11true/presence11false, strict names/order/types/cardinality. Password
   use/client target are validated on the same connection. It additionally
   requires core gen_random_uuid existence. Nonempty/version/unknown stops.
5. Supply that connection/transaction/token to dedicated env and call exactly
   alembic.command.upgrade(cfg, '0004_phase3_ocr_verification') ONCE. All4 upgrades,
   public version-table creation/version-row writes and DDL stay inside the
   owned root transaction. Original0003 replaces/drops its own freshly created
   screenshot check only after validating the replacement; no unknown preexisting
   application table/data is admitted. No application rows are seeded.
6. On the same active transaction, verify.sql returns9 strict booleans before
   commit: literal revision0004/one version row; exact19 app+version table names;
   ordinary relation kinds; exact8 function signatures/return types/per-identity
   language (round_half_even_6(numeric)=sql, other seven=plpgsql);
   exact18 trigger identities/table/function/event masks/enabled/deferred flags;
   six selected FK identities/reference targets/key counts/delete/deferred flags;
   screenshot replacement/old-check absence/all public constraints validated;
   expected namespace set and target/write-profile. Counts alone cannot match
   different names. This is minimum catalog verification, not full column/body/
   index/constraint semantic parity or trigger behavior testing.
7. Mark commit_attempts=1 BEFORE owned root transaction.commit(). Only its
   successful return sets commit_confirmed=True. No Session/savepoint release is
   used as commit proof. Guard/verify/DDL errors before that mark may roll back
   only this still-owned active root. A rollback is confirmed only with pre-call
   active/owned/INTRANS-or-INERROR state and post-call connected/nonbroken/IDLE
   and no SQLAlchemy transaction. Never infer rollback from an inactive handle.
8. Close/dispose the same owned resources and emit only typed sanitized state.
   After an unconfirmed commit, invalidate/close instead of explicit rollback or
   another query. Unknown remains unknown even if closing succeeds. No postcommit
   verification query/second connection is supplied by this packet.

The write phase deliberately sets search_path=public,pg_catalog instead of the
read-only observation's pg_catalog,public. Unqualified migration CREATE TABLE/
FUNCTION must land in public; pg_catalog first could create in the wrong schema
for this superuser. Raw/effective path, default schema and no-temp/profile are
explicitly revalidated. Fresh guard includes public objects without exemptions;
no user-defined builtin-name shadow is admitted. Catalog references/functions
are qualified. This is a new reviewed write-session choice, not an edit to the
accepted read-only checker.

An ordinary guard/snapshot and advisory lock do NOT exclude all concurrent DDL.
Assumption: this approved new development DB has one owner and no other writers;
any cooperating apply uses the same advisory key. Noncooperating concurrent
sessions or adversarial builtin/ACL/catalog tampering are outside this guarantee.
Transactional name conflicts/failed predicates roll back owned uncommitted work;
precommit set verification catches selected unexpected objects. There is no
global DB lock, external writer freeze or pristine-system assertion.

## Outcome vs acceptance

| Boundary | Database outcome | Acceptance |
| --- | --- | --- |
| No upgrade entered | NO_APPLY_DDL_ISSUED, or owned tx ROLLED_BACK | STOP |
| Precommit failure, owned rollback confirmed | ROLLED_BACK | STOP_PRECOMMIT_ROLLED_BACK |
| Precommit DDL, rollback uncertain | UNKNOWN | STOP_TRANSACTION_UNKNOWN |
| COMMIT attempted, return not confirmed | UNKNOWN | STOP_COMMIT_UNKNOWN |
| Root commit returned, close uncertain | COMMITTED | STOP_CLOSE_UNCERTAIN |
| Commit+close+verification confirmed | COMMITTED | candidate COMMIT_CONFIRMED_PRECOMMIT_SCHEMA_VERIFIED |
| Confirmed commit, receipt publication fails | COMMITTED preserved | STOP_RECEIPT_UNCERTAIN/exit4 |
| Process/nonce/protocol/exit/drain/stream failure | UNKNOWN unless valid trusted terminal facts retained | STOP, no replay |

The parent recomputes decisions from strict typed flags/counters/maps; child
stage is a fixed enum, not an exception or root-cause string. Confirmed commit
survives subsequent contract/exit/close/publication failure. Malformed/untrusted
output cannot certify a database outcome. No automatic retry, downgrade, delete,
schema reset or compensating migration. Existing or partial claim is consumed.
Even a candidate success awaits independent actual-result review and PM adoption.

## Bounds, counters, pins and privacy

Connect5s, each statement5s/lock1s/idle-in-transaction5s, counted cursor execution
budget512. The owned runner is a clearly owned derivative of the accepted
host-auth runner with only function name and20s→90s monitor changed;3s parent
wait,512-character readers/4096 retained chars per stream/saturating4097,
one kill request for only its owned parent, no process-tree/global actions.
These are finite targets, not hard-total OS/import/DPAPI/server/descendant
termination guarantees. Timeout/cancel/unknown prohibits overlapping execution.

Prepared SQL has one advisory SELECT, one fresh-guard statement and one
precommit verification statement, plus Alembic DDL/version/internal introspection
and SQLAlchemy/driver startup. It is not a three-query-total claim. execute_attempts
counts CountedCursor.execute attempts (including dialect/cursor calls), not all
libpq protocol/implicit BEGIN/COMMIT/ROLLBACK messages. Bulk executemany is blocked.
Explicit upgrade/commit/rollback attempt counters are separate, each at most1.
Driver commit is fenced to the owned COMMIT phase/one call, rollback to startup
or owned precommit cleanup; raw source never invokes another transaction path.

input-pins.json binds selected explicit sources/runtime entries/native packages,
new config/env/SQL/policy/runner, unchanged original4 revisions, live authority,
and accepted nonsecret receipt/claim/review artifacts. Wrapper pins that manifest;
the owner/reviewer pair pins the wrapper, tests/docs. Missing/changed/reparse
inputs/extra revision files stop; no repin/install/fallback. These selected pins
are not a complete transitive DLL/import closure or TOCTOU proof.

Unchanged CurrentUser credential helper is used only AFTER future claim. No
credential content/hash/decrypt occurs in preparation. Parent system-only env
retention strips inherited PG/Python/DSN controls; password is child PSI only,
never argv/parentenv/output. -I-S-B avoids user/site startup/bytecode; only the
fixed site-packages directory is added. Native/Python output is discarded;
parent rejects stderr/overflow/prefix/extras/duplicates and prints one canonical
safe JSON with rebuilt fields. No raw errors, names/user rows/definitions,
URL/DSN/credential/ciphertext/hash are logged. Same-user/immutable-buffer
exposure, native/transitive dependency and secure erasure limits remain.

## Preparation validation

APL-01/source revision03 correction: revision02's shared plpgsql expectation
incorrectly rejected the immutable SQL rounding function. verify.sql now adds
language_name to each expected function and compares l.lanname=e.language_name.
The eight identities, return types, namespace, kind and count checks remain.
Original0001-0004 are unchanged. Revision02 source/owner pair is preserved in
own evidence/source-revision-02/; historical282/290 results retain their meaning.
No execution/DDL activation follows from this correction.

Current focused command in existing PS7/root (no runtime entry):

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/test-function-language-pure.ps1'
```

This source-only regression independently extracts exactly8 declarations from
the pinned original DDL literal, normalizes uppercase SQL, derives argument-type
identities without parameter names, and compares each expected language/return.
It accepts the original sql1/plpgsql7 map and rejects each wrong-language row,
global-plpgsql, swapped identities preserving totals, changed signature/return,
duplicates/missing/extra rows and removal of active identity/namespace/kind/
return/count/language predicates. Comment/string tokens cannot supply a removed
predicate. The extractor supports the exact pinned RETURNS-before-LANGUAGE,
$$-body declaration grammar; it is not a general SQL parser or runtime catalog
proof. No Python/driver/DB/credential access occurs. test-pure.ps1 includes the
same regression for future approved suites; the unchanged historical suite is
not rerun merely for this correction. Current result/pins are in the owner pair.

The broader test-pure.ps1 (historical; NOT_RUN for this APL-01 correction) runs
only in the existing PS7 process when its scope is authorized. It dot-sources two
pure policies, uses synthetic guard/verification/graph/transaction/transport/
environment records and reads/parses source text. It never launches runtime
entries/Python, imports Settings/driver, decrypts, connects or migrates.
Cases cover guard/version/target/graph mismatches; each verification failure;
rollback vs unknown commit; close/publication/transport/nonce/privacy semantics;
fixed SQL projection names/counts/order and PS/source static controls. Static
Python/SQL text tests are not Python/SQL parser/runtime proof. Necessary1/max2
same fixed-revision/purpose; results/pins recorded in the owner pair.

Actual Python syntax/import/driver ABI, SQL/catalog/migration/transaction/
rollback/commit behavior and process/decryption/connection remain NOT_RUN for
this NEW packet. Prior accepted observation and321pure history are not rerun or
relabelled. No original destructive backend fixture, app/API/OCR/old5433/storage/
rootCompose, install/build/download/security/account/delete/push/deploy scope.
