# BACKEND-OCR-001 existing03 — separate schema-apply SOURCE/PURE

2026-10-18 Asia/Seoul. READY_FOR_08_SOURCE_COMMAND_REVIEW, source revision02.
High/requested gpt-6.1-sol/high; actual unverified. Branch/commit null/not queried.
Root C:/Dev/qa-visual-automation. Runtime/DDL activation is NOT granted or used.

## Authority and implementation scope

Whole-read PM-schema-observation-adoption-apply-preparation-20261018-01.md
10a327/exit0,4009 bytes/SHA256
13987e073b667339b94d5a02f327e628e2afec2948448fac33692b164081f165.
Live AGENTS and role03 read; prior repo-only gap audit reused/read230c37.
Initial combined source output truncated in migration grep; focused source/API
reads c420c2/aa4461/b03529 cover the transaction/API/upgrade/constraint/trigger
blocks used here. No exhaustive Python/model/DDL behavior review is claimed.

PM adopted08 ACCEPTED_ACTUAL_SCHEMA_OBSERVATION_ONLY;08 handoff whole-read
b03529. Accepted result review13435/SHA256
78af49b5874be488bee2a5c949a4c57929f7e8019a6c85224a0d662501c5ab73;
handoff4790/de5cbeb043cc8882035019c7c9d5ee0da979f4ac1d4a1a87fb8f4839932ec85a
matched by pin before preparation binding. Prior observation remains one snapshot,
baselinefalse/systemUNVERIFIED/DDLfalse, with consumed claim preserved. No
historical source/result/NOT_RUN is rewritten into migration permission.

Only new backend/dev/isolated-db/schema-apply-20261018-01/ eleven source/test/doc
files and own report/handoff/evidence change. No original migration/config/env/
app/model/old helpers/shared4/credentials/accepted history edits. Existing
0001→0004 exact hashes checked against prior pins; no0005/model rewrite.

Future exact entry, NOT_RUN, only after08 review and separate PM exact activation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'
```

Pinned PS7/root as prior accepted packets. Fixed future child:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply_schema.py
```

## Transaction and verification contract

New wrapper pins68 explicit noncredential inputs; manifest hash pinned in entry,
entry/full packet bound below. It checks accepted observation/nonce, exact
revision-source membership and optional ignored nonreparse cache directory;
metadata-only credential712/path guards; no existing own claim/result. A fresh
CreateNew/flushed schema-apply.claim is consumed before reviewed DPAPI-to-child
transfer or launch. Missing/changed/partial/uncertain inputs stop without repin,
fallback/reset/rename/retry. No previous consumed claim is reused.

Future child fixes explicit six-field Settings/private config origin/noenvfile/
nosecretsdir, URL fields without rendering, binary psycopg, target5434/DB/user.
It opens at most one logical connection through a one-use creator on a new
nonsecret empty-URL SQLAlchemy engine/NullPool/no ping/reset/reconnect. No app
engine/model/original env imports. Graph definitions are loaded/validated before
connect: literal four IDs/paths/parent edges/base/head/no branches/dependencies.
Original four file bytes remain unchanged, never stamp/create_all/downgrade/
autogenerate/movinghead. Config points this dedicated env to original versions.

Dialect startup may issue metadata SELECT/SHOW and rollback its startup state
BEFORE the owned root transaction; this packet does not claim zero startup
queries. Then one connection.begin() owns the root. A cooperative transaction
advisory-lock boolean is checked; accepted application-object predicates are
freshly rechecked inside that SAME root transaction before any Alembic DDL.
22 strictly typed flags,11requiredtrue/11presencefalse; an additional core
gen_random_uuid lookup is included. Any objects/version/profile/query ambiguity
stops without entering upgrade. Historical accepted snapshot is not admission.

Write search_path is explicitly public,pg_catalog, write mode off for
transaction_read_only/default_transaction_read_only, instead of observation's
pg_catalog,public/read-only mode. This is necessary for existing unqualified
CREATE operations to land in public and SQLAlchemy default_schema_name=public;
pg_catalog first could create objects in the wrong schema for this superuser.
Raw/effective path, no-temp, profile and fresh public absence are checked.
All catalog reads/builtin lookups are qualified. No original checker is altered.

Dedicated env.py requires exact supplied connection/live owned root/token and
validated dialect/public default schema, online only, target_metadata=None,
public.alembic_version, transactional_ddl=True/transaction_per_migration=False.
It does not connect, rollback, commit or close. Installed Alembic implementation
read c420c2 shows nullcontext for external transaction, so env exit is NOT commit
proof. Exactly command.upgrade(cfg,'0004_phase3_ocr_verification') is called
once. Original0003 drops only its own new screenshot check after replacement
validation inside the same fresh-chain transaction, not unknown user data.

Precommit verify.sql runs on the same connection/root and returns9 booleans:
revision exactly0004 with one version row; exact19 app tables+version table
identities/kinds; exact8 function signatures/return types/plpgsql; exact18
noninternal triggers matched by name/table/function/event mask/enabled/deferred
state; six selected FK identities/targets/key cardinalities/RESTRICT/deferred
flags; replacement screenshot check/old-check absence/all public constraints
validated; namespace set and selected target/write-profile. Counts alone do
not admit different object names. No application rows seeded/read; only the
version metadata row participates in boolean verification. This is minimum
verification, not all column/index/function-body/constraint/trigger semantics.

Root transaction.commit() is the only commit proof. commit_attempts is marked
BEFORE invocation; only successful return confirms commit. An exception remains
UNKNOWN, even if later close/rollback could appear successful. Precommit owned
rollback requires the same live active root and raw INTRANS/INERROR before call,
then connected/nonbroken/IDLE/no SQLAlchemy transaction after call; an inactive
handle cannot certify rollback. After unknown commit use invalidate/close, no
explicit rollback/query/retry. Verification is PRECOMMIT_ONLY, no second owned
connection/postcommit verification is supplied.

Parent recomputes outcome/acceptance from strict26-field protocol,13 bools/five
bounded counters and22/9 bool maps or null on early failure; stage is a fixed
enum. Accepted candidate only COMMIT_CONFIRMED_PRECOMMIT_SCHEMA_VERIFIED and
COMMITTED with typed valid guard/verification/root commit/close/process evidence.
Known commit is retained across close/contract/native-exit/publication failure.
Publication failure sets STOP_RECEIPT_UNCERTAIN/exit4 without erasing database
outcome. Lost/untrusted process output is UNKNOWN, never inferred rollback.
No automatic downgrade/delete/reset/replay; persistent claim is consumed.

Bounds: connect5s/statement5s/lock1s/idle5s, CountedCursor.execute cap512 attempts,
bulk executemany blocked; driver commit fenced to owned COMMIT/one call and
rollback to startup or owned precommit cleanup. New owned runner is a derivative
of unchanged accepted host-auth runner with function rename and20s→90s monitor
only;3s owned-parent exit wait,512-char readers/4096 retained/saturation4097,
one parent kill/no tree/global kill. These are finite targets, not universal
OS/import/DPAPI/server/descendant/hard-total termination guarantees.

Prepared application checks are one advisory SELECT+one fresh-guard statement+
one verification statement, PLUS dialect/Alembic startup/introspection/DDL/version
operations. fresh-guard has83 lexical SELECT tokens and1semicolon; verify19
tokens/1semicolon. These are not83/19 issued queries or a three-query-total claim.
execute_attempts is counted cursor API calls, not all protocol/implicit transaction
messages; explicit upgrade/commit/rollback attempts are separate bounded counters.
Actual runtime/query/upgrade/commit attempts during preparation are all0.

## Concrete discovered cache issue and source revision02

3ec354/exit0 exact nonrecursive directory metadata found five entries: original
four .py files plus existing __pycache__ directory. Revision01's overstrict
four-total-entry guard would have stopped on normal historical cache. No runtime
was attempted; no cache contents were read/deleted/changed. This justified a real
source delta, not a renamed attempt or a reused grant.

a231db preserved exact six changing files in own evidence/source-revision-01/:
apply.ps1/apply_schema.py/policy.ps1/test-pure.ps1/README.md/input-pins.json.
Unchanged other packet sources are the same final pins below. Revision02 allows
only those four regular source files plus optional nonreparse __pycache__;
unexpected .py/.pyc/file/subdirectory/reparse entries still STOP. Parent requires
owned UNUSED-BYTECODE-CACHE path absent/nonreparse; Python sets sys.pycache_prefix
there BEFORE package/settings/graph imports and -B forbids writing it. Existing
revision cache is therefore not a revision source; no cache path is created or
old cache enumerated. Actual Python cache-loader behavior is NOT_RUN and an08
static review topic, not a fabricated runtime qualification.

474bc0/exit0 updated ONLY owned source pins/entry binding after preserving
revision01; all nonowned pins still matched. No baseline/old accepted hash was
changed. Final prefix/claim/result remain absent. No destructive data/security/
installation scope was found necessary or requested.

## Exact final pins (bytes / SHA256)

All11 files below under C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| apply.ps1 | 5695 | 5dc251749419fb2279b2d986b157d32e109e57502c30f96dc9e2d0ceafb2e6ba |
| apply_schema.py | 15000 | ec45c34545a137f78224356c8459d194467add2decb772cf8ad956c503497492 |
| env.py | 1528 | 48a6627b4359d64774db981f08438ff6b7df762bf32f7af032105a057d2f49af |
| alembic-isolated.ini | 256 | 86416a694fcacc23c379437f4f48c7d44d2e2ed2bed57bf84b0aae88ac454f91 |
| fresh-guard.sql | 9379 | 2a6584e4d98e3dbc39c537068b30d3a2365efa03ae19505d9bbe90eee87e98c4 |
| verify.sql | 7072 | 8434956115584218acf9f818a34a59d65259f5270dffeadc590ed784758ed98d |
| owned-child.ps1 | 3134 | 6642fd0edb60dcf9f708717078ad0408e7575e8938c1bcb0e3f22137c9be2504 |
| policy.ps1 | 11745 | e6dd915b48da14417bfe1b69e8cb47d949e72377c7ebd41d98506f7e9476d1ee |
| input-pins.json | 12698 | a74f4c03b8cf10a976814da6c8fb802045a08b69221bcacd45718ccecda34c98 |
| test-pure.ps1 | 15082 | 4e0a612232d1e15a9930996c868ee71e28e79baec18dbe76ee3753d8b893f2f6 |
| README.md | 12528 | b3ad9b18aa770ee9f72539ba6c9051552290e4e787d34c3e18c89b8269b3921b |

68-input manifest includes original4 revisions, unchanged helpers/runtime entry/
native dependencies, selected Alembic/SQLAlchemy/psycopg API sources, accepted
nonsecret receipts/claims/reviews, live authority and owned runtime sources.
No credential content/hash pin. This is selected availability/source binding,
not complete dependency/DLL closure, a TOCTOU guarantee or actual ABI proof.
980f1a/exit0 reconfirmed all68 pins unchanged, final11 hashes, two pure artifacts,
six revision01 snapshots, and absent apply claim/result/bytecode-prefix.

## Actual tests, helper and limitations

In existing PS7/root only, each run's actual relevant command:

```powershell
$source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01'
$text=& ($source+'/test-pure.ps1')
```

The same outer command saved each returned safe JSON with CreateNew/flush under
own schema-apply-20261018-01 evidence directory. No owned child is launched by
the test script; two PS dot-sources load pure functions only.

| Source / actual run | Result | Evidence bytes / SHA256 |
| --- | --- | --- |
| Revision01,0bac7f/exit0,0.517578s | 282 assertions PASS/0FAIL | pure-run-01.json208 / 3103aa71f2ab03ad1ce18457ca6022acf7875d6b472f0d2467f6baff58297a7d |
| Final revision02,672390/exit0,0.5546927s | 290 assertions PASS/0FAIL | pure-run-02.json208 / 294519fd1d48c9cbc6cc9fd49bd466ef1a586773faeb764a5e8b33a1d1a7f9fe |

Two runs total, each one on its actual fixed source revision/purpose; no third
run or runtime retry. Revision01's PASS did not cover actual directory metadata,
which is why the concrete later cache finding prompted a source/test delta.
Revision02 adds cache/reparse/extra .pyc/directory/actual metadata/redirect checks.
No failure is hidden or prior result relabelled as final-revision coverage.

Executed synthetic cases: each guard/verification flag/type/missing field,
target5433/host/user/DB/storage/nonce/driver/env stripping, graph/missing/extra
revision/edge/branch/dependency, precommit rollback vs failed rollback/unknown
commit, impossible guard→DDL, uncommitted verification, commit fact preserved
after close/contract/exit/publication errors; process timeout/drain/exit/cap/
stderr/nonce/duplicate/malformed/raw-secret output. Static PS parsing/SQL projection
order/statement count/trigger-function specs/claim-before-decrypt/commit-marking/
dedicated env/finite runner controls are text checks, not SQL/Python execution.

Disjoint pure transaction counterexample helper01a14dcb-100a-76f2-888a-7b87df5c876d
(Einstein), requested sol/high actualunverified, completed/closed. Read only
authorized exact AGENTS/PM/oldREADME, wrote nothing/runs0. It stressed database
outcome vs acceptance/close/publication, unknown COMMIT, root-vs-savepoint proof
and cooperative-writer limits; integrated in policy/scenarios. Not Reviewer08
acceptance and no duplicate implementation/runtime.

Two early orchestration snippets had JavaScript quoting syntax errors before
any shell/tool body executed. They consumed no test/runtime invocation and were
replaced by concrete source patches/correctly quoted source generation9868c0.
No permission failure/denied-path search/retry/bypass occurred in this task.

NOT_RUN: new packet Python syntax/import/Settings/Alembic/driver ABI/cache-loader,
SQL/catalog compatibility/plans, actual owned child/DPAPI/DB/transaction/rollback/
commit/close/migration; original destructive backend fixtures and all API/OCR/
Phase/fullQ0/product acceptance. Source/PURE readiness is not execution acceptance.

Single-owner/no-other-writers remains the explicit operational assumption.
Advisory lock coordinates only cooperating clients; ordinary reads do not
freeze DDL. No adversarial builtin/low-OID/ACL/comment/security-label/system or
current physical-container/continuous-liveness guarantee. Precommit verification
does not attest later concurrent changes; unknown commit needs separately
scoped disposition, never automatic retry. Minimal checks are not full schema
semantic parity. Same-user/secret erasure/transitive imports/global descendants/
hard-total timeout limitations remain. No seed/app data is touched.

Next: PM exactpair intake→existing08 source/command review→separate PM exact
activation only if approved→03 one bounded apply→08 actual-result review. No
shared4 write/new chat/automatic DDL activation/install/download/build/Docker/
restart/old5433/storage/local/rootCompose/DB reset/delete/securityACL/account/
push/deploy/API/OCR action was performed. Consumed claims/resources/history and
original0001–0004 remain preserved. No routine user approval question.
