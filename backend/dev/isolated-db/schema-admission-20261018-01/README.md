# Schema admission packet: SOURCE/PURE preparation

Owner: existing03 / BACKEND-OCR-001. Requested difficulty high,
gpt-6.1-sol/high; actual model unverified. This is new source, not a rerun or
modification of the sealed start/host-auth sources, claims or credentials.

## Scope and interpretation

PM-schema-admission-preparation-20261018-01.md authorizes this preparation only.
PM's subsequent same-task coordination narrows the observation to the approved,
single-owner new development DB. It is not adversarial builtin-integrity
attestation. A valid, negative scoped inventory may produce
`NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED`. It never produces a claim that the
whole DB is pristine/empty, and never authorizes DDL. Every parent result carries
`baseline_verified=false`, `system_integrity=UNVERIFIED`, `ddl_authorized=false`.
There is no newly invented baseline prerequisite that makes every observation
stop. A missing/invalid catalog result still stops conservatively.

This revision has not queried PostgreSQL. Current schema/revision/liveness remain
UNKNOWN. Source preparation and passing synthetic policy cases are not a runtime
observation. The existing successful host-auth receipt proves its historical
SELECT1 observation only.

## Future reviewed command, NOT RUN during preparation

After exact changed-source/command review by08 and PM activation, in the existing
pinned PS7 and project cwd, one invocation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/check.ps1'
```

Only the following owned child is prepared:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/check_schema.py
```

No actual Python launch/import/syntax probe, DPAPI operation, DB connection,
Docker command, migration, app/API/OCR server or old pytest fixture is part of
SOURCE/PURE validation. Do not run either runtime entry during preparation.

## Query contract

At most one connection, one `cursor.execute(catalog.sql)`, one read-only SELECT
statement (CTEs/subqueries are within it), one row of22 strictly typed booleans.
There are two fetchone calls to reject extra rows, not two statements. There is
no separately issued BEGIN/SET/SHOW/COMMIT/ROLLBACK/catalog fallback query.
libpq connection/session startup protocol and driver internals are not counted
as application SQL; actual driver wire behavior is NOT_RUN. Autocommit and the
fixed default_transaction_read_only setting make the observation a single
read-only statement snapshot. No multi-snapshot merge or enumeration limit can
turn an incomplete list into absence. EXISTS has no sample/LIMIT/filter by
visibility, owner, relkind, prokind or extension membership.

The22 columns in exact order, independently matched by Python and parent:

| Required true | Presence/ambiguity must be false |
| --- | --- |
| identity_ok | version_present |
| server_profile_ok | relations_present |
| encoding_ok | routines_present |
| search_path_ok | types_present |
| readonly_ok | namespace_extras_present |
| timeouts_ok | unexpected_schemas_present |
| default_namespaces_ok | extensions_ambiguous |
| public_owner_ok | languages_ambiguous |
| plpgsql_ok | global_objects_present |
| core_functions_ok | normal_oid_objects_present |
| create_privileges_ok | normal_dependencies_present |

Identity binds the reviewed historical start/auth nonces and nonsecret receipts,
client127.0.0.1:5434, DBqa_visual_proto_isolated, loginqa_visual, expected server
port5432 behind the published endpoint, current/session users and password-used
indicator. A server port/name cannot independently prove physical container
identity; this packet never makes that claim or queries Docker again.

The supported profile is PG17, UTF8 server/client, raw search_path exactly
pg_catalog,public, effective schemas exactly pg_catalog/public and no own temp
schema. Session-only options pin read-only, statement5s, lock1s, idle5s, UTC and
search path. Fixed public OID2200 / pg_database_owner ownership and four default
namespace names are a supported-profile expectation, not a universal PostgreSQL
rule. Any different/extra/missing namespace, including pg_temp/pg_toast_temp,
safely stops. Default namespace OIDs11/99 and a low information_schema OID are
checked; no pg_% prefix exception is used.

## Explicit object coverage

The three system namespaces are pg_catalog, pg_toast, information_schema. Every
other namespace, including public, is included in unconditional pg_class,
pg_proc and pg_type existence checks. All relation/routine/type kinds block,
including empty tables, partitions/indexes/sequences/views/foreign relations,
procedures/aggregates, domains/enums/arrays/ranges/shell/composite types. Any
alembic_version relation name anywhere blocks without reading its contents.

Additional namespace catalogs: pg_operator, pg_opclass, pg_opfamily,
pg_collation, pg_conversion, pg_ts_config/dict/parser/template, pg_statistic_ext,
pg_constraint. No object owned by another role is exempt. Unexpected namespaces
block even when they contain nothing.

Global blocking catalogs: pg_foreign_data_wrapper/server, pg_user_mapping,
pg_event_trigger, pg_default_acl, pg_largeobject_metadata, pg_publication and
current-database pg_subscription. No secret-bearing options/connection-string
columns or user/large-object rows are selected. The supplemental normal-OID
inventory intentionally also sees cluster-wide subscription OIDs; this may
safely stop on an unrelated subscription, never misreport absence.

pg_extension must nominally be exactly plpgsql1.0, pg_catalog, nonrelocatable,
with no extconfig/extcondition and exactly four expected extension members:
the plpgsql language and its call/inline/validator routines. Membership is
checked by pg_depend class/object identity; extra/unknown membership blocks.
Missing routine lookup cannot match an allowed member. Extensions and their
members are never subtracted from ordinary object checks. Languages must be
exactly internal/c/sql/plpgsql; trusted plpgsql/USAGE and selected core builtin
function existence plus DB CONNECT/CREATE and public USAGE/CREATE are boolean
prerequisites, not an exhaustive migration/permission proof.

A supplemental34-catalog OID fence covers normal user-object OIDs>=16384 in
all14 namespace catalogs above plus dependent definitions (defaults,
constraints/rules/triggers/policies), casts/transforms/access methods,
language/extension, FDW/server/mapping, default ACL/event triggers/large objects,
publication/membership/subscription. pg_depend objid>=16384 is a second
conservative backstop, without a deptype/extension exemption. It can produce
false-positive STOP on provisioning/default objects; no automatic allowlist is
learned from the candidate DB. This fence is **supplemental**, not proof of
provenance. New normal-OID objects in system namespaces are blocking too.

## Limits of observation

Builtin definitions, existing low-OID catalog objects, comments, security labels,
ACL changes, shared roles/tablespaces/other databases, general server/security
configuration and adversarial superuser/catalog tampering are not integrity
attested. In-place replacement of an existing builtin or engineered catalog
corruption may escape an ordinary new-object inventory. No trusted immutable
system-object baseline is claimed. Unknown catalog layout/permission failure,
null field, wrong type/shape, query failure or unexpected profile is a STOP.

A completed observation is historical and does not reserve an empty schema.
Concurrent DDL after the statement snapshot may invalidate future assumptions.
Any future migration needs its own approved source/transactional fresh guard,
independent review and PM gate. No new0005, stamp, create_all, downgrade, blind
upgrade, cleanup, seeding or destructive roundtrip is supplied here.

## Secrets, pins and finite lifecycle

input-pins.json binds explicit runtime source, accepted nonsecret receipts and
existing runtime/package entry files. The wrapper pins its manifest hash; the
submission pair pins the wrapper and full source/test/docs. This is not a full
transitive dependency/ABI qualification. Changed/missing/reparse inputs stop;
no repin/install/fallback is attempted. Live AGENTS is a current authority input;
historical accepted receipts retain their old source meaning.

The existing .env.credentials.dpapi is metadata-only during preparation. Its
contents/hash are never inspected here. At future runtime the unchanged pinned
CurrentUser credential setter supplies only the owned child PSI. New persistent
schema-admission.claim is CreateNew/flush consumed BEFORE decryption/launch.
Existing claim/result stops without deletion/reset. Fresh32hex nonce binds
child output and existing DB nonce. This is one future attempt, no automatic
retry or overlap after uncertainty; it does not reuse old consumed grants.

The parent drops inherited libpq/Python/DSN/unrelated secrets, keeps nine Windows
system keys and sets explicit inputs; no password argv/parent-environment output.
The child removes six captured input env keys, fixes binary driver, uses explicit
Settings with _env_file=None/_secrets_dir=None, validates URL fields without
rendering it and never imports app/db.py/engine/get_settings. Only the fixed
site-packages directory is added after -I -S -B. No default5433/storage/local/.env
fallback. Local endpoint SSL/GSS/channel-binding choices match the already
reviewed host-auth pattern; they do not change server/account/security settings.
Same-user administrators and immutable-memory limitations remain.

The exact unchanged host-auth owned-child.ps1 is reused by pin, not copied or
rerun as an old entry. It has20s parent observation and3s owned-parent exit wait,
one kill request to that parent only,512-char readers,4096 retained chars per
stream and saturation4097. These are finite deadlines, not guaranteed total
OS/server/descendant termination. Connect bound5s; query5s; lock1s; idle5s.
Timeout, stderr, excess output, cancellation, drain/close/exit uncertainty stops.
Never overlap or retry an unconfirmed prior process. Driver close is required
before any accepted observation; no server/backend termination guarantee.

Child output is exactly one14-key protocol object, including a22-boolean
evidence map or null on failure. Parent rejects duplicate/unknown/missing keys,
wrong types/counts/nonces/exits, extra docs/prefixes and raw errors. It rebuilds
allowlisted fields only, retaining no raw child output. Libraries' Python-level
output is discarded; native stderr is captured/discarded by parent and causes
STOP. Parent emits one sanitized JSON and a CreateNew result receipt. Receipt
publication failure is STOP_RECEIPT_UNCERTAIN, never durable success.

## Pure validation and next owner

Run only test-pure.ps1 in the existing tool's PS7 process. It loads the new pure
policy and pinned old pure start policy, builds synthetic maps/protocol/process
records/env dictionaries, and parses/reads source text. It never executes the
wrapper/owned runner/Python/Settings/driver. Numeric0/1, null, string booleans,
missing/extra/duplicate keys, each object flag, wrong target5433, secret canary,
timeout/close/drain failure and unknown output are exercised. SQL token/catalog
coverage and source/PS parse checks are static checks, not SQL/Python execution.

The exact pure result and source hashes are recorded in the owner report after
the bounded run. Real PG syntax/catalog compatibility, Python syntax/import,
Settings/driver ABI, credential/child control and actual connection/query/close
behavior remain NOT_RUN. Submission is READY_FOR_08_SOURCE_REVIEW;08 and PM
control runtime activation and later result acceptance. No fullPhase/Q0/product
acceptance follows from source/pure completion.
