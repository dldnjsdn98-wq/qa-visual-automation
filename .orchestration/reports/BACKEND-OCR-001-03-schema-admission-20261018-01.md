# BACKEND-OCR-001 / existing03 schema-admission SOURCE/PURE

Status: READY_FOR_08_SOURCE_REVIEW. Preparation complete, not runtime activated
or accepted. Difficulty high/requested gpt-6.1-sol/high; actual unverified.
Branch/commit: null/not queried. Root C:/Dev/qa-visual-automation.

## Authority and scope

Whole-read live AGENTS, docs/prompts/03_backend.md and exact PM preparation
handoff3397 bytes/SHA256
7d0307d30fead0ff0cd8cc6deb898b54675ae8df2c04ae38762e228c79f08d31.
Only new schema-admission-20261018-01 source/pure tests/docs, own evidence and
this pair are changed. No existing source/helper/claims/credential/shared4 edits.

PM's direct same-task coordination from01a06f36-8c18-7e01-8783-34f726415b9b
explicitly clarifies: the purpose is the approved single-owner new development
DB's read-only user-schema inventory, not adversarial builtin integrity
attestation. It permits the narrower NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED
enum, with baseline_verified=false/system_integrity=UNVERIFIED separate from
the inventory decision. It rejects making a missing trusted system baseline an
invented universal STOP prerequisite. This clarification was incorporated
before the first and only pure run. No earlier intermediate source was executed.

## Implementation

New check.ps1 pins33 explicit inputs and accepted start/auth receipts, validates
fixed PS7/path/plain-file boundaries and credential metadata without reading its
contents/hash in preparation. It consumes a NEW CreateNew/flushed nonce claim
before future credential use or launch. Existing claim/result stops, no reset.
Old credential/pure-policy/local-file helpers and owned-child runner are reused
unchanged by pin. No old entry is invoked or old grant reused.

New Python checker is a clearly owned derivative of the reviewed host-auth
checker, retaining explicit Settings/driver/env/target controls. It fixes
127.0.0.1:5434/qa_visual_proto_isolated/qa_visual, existing binary psycopg and
project Python-I-S-B, removes inherited fallbacks/captured credential env,
and never renders URL/password or imports app/db.py/engine/get_settings. Settings
uses all six explicit values and _env_file=None/_secrets_dir=None. No5433/root.env
or storage/local fallback. Existing receipt nonces remain historical bindings,
not live physical-container/liveness proof.

catalog.sql is one read-only statement with CTEs, one statement snapshot, at
most one connect and one cursor.execute. One row of22 booleans is required with
exact column order/type; second fetchone rejects extra rows without another
statement. Text inventory:1 terminal semicolon,83 lexical SELECT tokens
(subqueries/CTEs, NOT83 issued statements),37 distinct catalog relation/view
names. The supplemental normal-OID CTE contains34 catalog branches. No user row,
name list, schema definition, FDW option or subscription connection string is
returned. Catalog errors/permission failures do not become zero/absence.

Coverage includes all relation/routine/type kinds in non-system namespaces,
including public;11 additional namespace catalogs (operator/opclass/opfamily,
collation/conversion, four text-search catalogs, extended stats/constraints);
unexpected/empty/temp namespaces; any alembic_version relation without data read;
nominal PG17 default namespaces/public owner/languages/plpgsql; exact nominal
plpgsql extension metadata and four member identities; global FDW/server/mapping,
event-trigger/default-ACL/large-object/publication/current-DB-subscription presence;
normal-OID>=16384 objects across34 catalogs and normal pg_depend backstop.
No relkind/prokind/owner/visibility/extension-member exclusion hides objects.
New normal-OID objects in system namespaces stop too. The supplemental
cluster-wide subscription-OID scan may conservatively stop on another DB's
subscription; it cannot admit an incomplete result.

Required booleans cover current/session identity, supported PG17, UTF8 client
and server, raw/effective search path and own-temp absence, read-only/bounds,
default namespace/public-owner profile, plpgsql/core-function existence and
CREATE/USAGE privileges. Exact11 presence/ambiguity flags must all be false.
Null, count/type/schema/nonce/protocol failures stop, never inferred-empty.

Positive scoped result is NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED only. Parent
always separately reports baseline_verified=false, system_integrity=UNVERIFIED,
ddl_authorized=false. There is no EMPTY_SCHEMA_OBSERVED/pristine-DB claim and
no baseline-always-STOP gate. Positive observation means only that all covered
application object gates were negative at that snapshot in the supported
single-owner development profile. No migration readiness/DDL auto-approval.

Safety: connect5s, statement5s, lock1s, idle5s session options; unchanged owned
runner20s monitoring/3s parent-exit wait, one owned-parent kill request only,
512-char readers/4096-char retained streams/saturating4097 counts. No process
tree/global kill. Timeouts/cancel/excess output/stderr/drain/close/exit uncertainty
reject acceptance and prohibit overlapping retry. These bounds are not a hard
OS-total/descendant/server termination guarantee. Close is confirmed before a
possible positive result. Claim consumption and CreateNew result publication
preserve uncertainty; result publication failure cannot be durable PASS.

Parent parses exactly14 protocol keys with no duplicates/extras and rebuilds
only allowlisted enums/counts/booleans/22-field evidence. Raw exceptions/library
stdout/stderr/objects never enter the report/receipt. New wrapper emits one
canonical sanitized JSON; no old OUT01 marker/task-prefix path is reused.

## Source pins (bytes / SHA256)

All seven paths below are within
C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/.

| File | Bytes | SHA256 |
| --- | ---: | --- |
| check.ps1 | 5580 | 17fbc77971e16c67aba3bb29f3b5afcc112ce0a50976a27f4e7a0aeaec7f585d |
| check_schema.py | 8438 | 04a59748494c81b51f8778b028c17b646dbb81f7b3dac7f92ee8075bd705b327 |
| policy.ps1 | 7929 | 9cee3145fbea15c1cc3b35f7a8056646e0d18b7eba9ca4052793fc0919516cdc |
| catalog.sql | 9292 | 1fd1dfe8c819f639c1ac9d65968662745b4caab8dfc6c9136266017e40114fb4 |
| input-pins.json | 6135 | 14c1f78fd12c85cf6b0ccd8072f6624418bd982a1ebd452e0024c0c92bf19ea1 |
| test-pure.ps1 | 11481 | 77802540ea4381bd9f2bde200bd72f0311c6859d4efc3de749a528371effdcf4 |
| README.md | 11851 | c118dd072b77ad8c356c7b61697b3ba9747fb5dea2f59ac7417d0ca5d4eb7319 |

Manifest excludes credential contents/hash. It reuses matching adopted input
pins, adds owned runtime source/SQL and accepted nonsecret auth receipt/claim,
live authority and preparation handoff; wrapper hash is bound by this table,
avoiding a circular self-pin. Package entry/native-file pins are explicit
availability bindings, not a full dependency-closure/ABI qualification.
All33 runtime-input pins were reconfirmed after pure validation (cac2ec/exit0).

Existing accepted host-auth receipt743 bytes/SHA256
a0c6e864a96953996da1611ae2a00aba6773c9411971cf3ad838ddefd7046211;
start receipt9219/SHA256
2f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784.
No credential content/decryption/hash was read, emitted or changed.

## Actual validation and evidence

Exactly one fixed-revision/fixed-purpose pure run, tool2d26c4 exit0,
wall0.6509733s:321 passed,0 failed assertions. No retry needed/used.
In the existing PS7 tool process, cwd C:/Dev/qa-visual-automation:

```powershell
$source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01'
$text = & ($source+'/test-pure.ps1')
```

The same command then saved the returned sanitized summary with CreateNew/flush
to own evidence pure-run-01.json (261 bytes/SHA256
56e370d8ffe0b86f60d8d91d6e4df5d1d72bc18e9d792e30d89f0367bd0624b0).
No child process is started by the test script. Its two PowerShell dot-sources
load only pure functions; this is not a Backend/Python import or runtime probe.

Executed pure cases: each required/presence flag; null/numeric0/1/string/array
types and missing/extra fields; complete synthetic observation; wrong5433/host/
DB/user/storage/driver/nonces; inherited service/DSN/Python-path stripping;
duplicate/malformed/unknown/prefixed/extra-doc/oversized output; secret canaries;
transport timeout/cancel/failure/exit/drain and connection-close uncertainty;
typed query-failure propagation. Source/PS parse checks inspect statement/token/
catalog coverage, exact SQL flag order, typed-row and one driver-query/connect
sites, explicit target/Settings inputs, claim-before-decrypt and finite owned
runner bounds. These text assertions do not execute the SQL or Python.

Reads/seals: source pin creation c8d646/exit0; on-disk critical-source readback,
eight artifact pins and absent runtime claim/result518d76/exit0;33-input final
seal and SQL text counts cac2ec/exit0. No source changed after the pure run.

Disjoint helper01a14daf-866a-7b82-8605-178935debe02 (Bacon), requested
gpt-6.1-sol/high, actual unverified, completed and closed. It read only exact
AGENTS/PM handoff, wrote nothing and ran no tests/runtime. Counterexamples
covered overlooked namespace/global objects, kind/owner filters, default-vs-user
extension membership and limitations of namespace/OID provenance. Main source
incorporates the expanded coverage; PM's scope clarification resolves its
adversarial-baseline recommendation using the narrower observation enum and
explicit UNVERIFIED fields. This support is not Reviewer08 acceptance.

NOT_RUN: Python syntax/import/Settings/driver ABI; actual child/DPAPI/DB connect/
catalog query/close; PostgreSQL syntax/plans/catalog compatibility; migrations,
original env.py/backend pytest fixtures, Docker, API/app/OCR, fullPhase/Q0 or
product acceptance. Prepared runtime SQL counts: max1 application query, no
DDL/DML/BEGIN/SET/SHOW/COMMIT/ROLLBACK statements; actual DB/query count0.

## Limitations, access incident and next gate

The packet does not attest existing builtin/low-OID definitions, comments,
security labels/ACL metadata, general security/configuration, shared roles/
tablespaces, other DB contents or adversarial superuser/catalog manipulation.
It does not learn a trusted baseline from the candidate. OID/dependency gates
are conservative supplemental evidence, not builtin provenance. Supported
default-profile differences may produce false-positive STOP, never auto-repin.
The result is a historical snapshot, not an exclusion lock against later DDL.

Initial over-broad rg inventory a0513f reached old denied evidence directories:
BACKEND-OCR-001-native-diagnostic-evidence-03/windows-identity-03-mokoyye2,
backend-review-rework-03-full-tmp, -full-final-tmp, -targeted-tmp,
-regression-tmp, -risk-tmp and
BACKEND-OCR-001-observer-validation-evidence-12/primary/basetemp.
Original reason: 액세스가 거부되었습니다. (os error 5). No retry/alternate access
or permission bypass; the helper was warned and exact allowed sources sufficed.
Two guessed .orchestration/prompts locations were absent, then the existing
docs/prompts/03_backend.md was read; these were missing paths, not access gates.

No installation/deletion/cleanup/security/ACL/account change/push/deploy,
old5433/storage/local/rootCompose access or mutation, no0005/stamp/create_all/
blindupgrade. Existing0001-0004 and accepted historical execution records are
preserved. Runtime schema/revision/liveness remain UNKNOWN.

Next: PM intake this exact pair→existing08 changed-source/command review→PM
exact activation→03 one bounded read-only inventory→08 result review. Neither
source readiness nor message delivery activates runtime or future migration.
No repeated user approval question is required. Only PM writes shared4.
