# REVIEW-OCR-001 existing08 — schema observation source/command

2026-10-18 Asia/Seoul. C:/Dev/qa-visual-automation. **ACCEPTED_SOURCE_PURE_ONLY / APPROVED_FOR_ONE_SCHEMA_OBSERVATION_AFTER_PM_EXACT_ACTIVATION**; blocking findings []. HIGH/requested gpt-6.1-sol/high, actual unverified. This is source/command eligibility only: actual schema/revision/liveness UNKNOWN, SQL/Python runtime NOT_RUN, execution_activated=false, DDL NOT AUTHORIZED.

Scope is the approved ordinary single-owner development DB's application/user-object observation, NOT adversarial builtin-integrity or universal database-emptiness attestation. A complete negative scoped inventory may produce NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED with baseline_verified=false/system_integrity=UNVERIFIED/ddl_authorized=false. A missing trusted system baseline is NOT added as a blanket stop gate. The PM observation-boundary clarification is fully honored.

Only this NEW own review report and matching own handoff change. Branch/commit null/null, Git NOT_RUN. Existing adopted DBstart/auth/source/result/pure/failure histories, claims/resources/credential and migration0001–0004 remain closed/unchanged. No Owner/shared4/source edits or automatic runtime/migration activation.

## Authority and exact future command

53272d whole-read liveAGENTS/08prompt and BOTH PM-schema-admission-preparation-20261018-01.md and PM-schema-admission-observation-boundary-20261018-01.md.4e0995 whole Owner report/handoff/manifest;1e126a whole SQL/Python;0051a5 whole entry/policy/test;06bda0 whole README/saved pure result. Current role template remains a pinned input. bc76ac four exact shared schema_admission lanes show submitted/reviewpending/executionfalse/actualruns0/DDLfalse, prior DBstart+auth adopted. PM alone updates shared4.

Eligible ONLY after PM whole-read/pincheck/adoption and exact activation of existing03, in pinned existing PS7/cwd C:/Dev/qa-visual-automation, ONE invocation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/check.ps1'
```

Entry5580/SHA25617fbc77971e16c67aba3bb29f3b5afcc112ce0a50976a27f4e7a0aeaec7f585d. Manifest6135/14c1f78fd12c85cf6b0ccd8072f6624418bd982a1ebd452e0024c0c92bf19ea1. Fixed child vector, no secret/DSN/URL arguments:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/check_schema.py
```

New marker pair .orchestration/reports/BACKEND-OCR-001-03-schema-admission-20261018-01/schema-admission.claim and schema-admission-result.json must be absent. Runtime entry verifies manifest33 pins/fixed PS7/plain-file ancestors/evidence directory/credential metadata712 and adopted start/auth receipt nonces/statuses before exclusive CreateNew claim. Claim_created becomes true immediately after successful Open (entry43), before write/flush/close and BEFORE future credential use/child launch. Partial claim consumes the attempt; existing/missing/changed/uncertain evidence never grants reset, repin, rename, retry, fallback or overlapping invocation. Entry itself is externally pinned by this pair/PM preflight, avoiding circular self-hashing.

## Catalog SQL validity and expected PG17 profile

Static source review finds no concrete PG17 relation/column/type/function/signature defect in the selected query. This is NOT an executed SQL parser/plan/catalog-permission result. Unsupported/custom target profiles can still stop; no new database/import/probe is performed to eliminate that uncertainty.

catalog.sql has exactly ONE terminal semicolon/statement,83 lexical SELECT tokens,34 normal-OID union branches and37 distinct FROM/JOIN catalog relations/views. CTEs/scalar/EXISTS subqueries are part of ONE cursor.execute, not83 issued statements. Independent initial broad pg_* token tally counted38 because it also counted the pg_my_temp_schema function; relation-only tally37 matches Owner and is not a source discrepancy.

Public primary PG17 documentation/source was fetched read-only to assess concrete default-profile/type risks, not to inspect or change the target:

- PG17 normal allocation begins at16384 while initdb unpinned objects use12000–16383. Thus normal-OID/dependency gates are not inherently always-true merely because an ordinary pristine initdb/template copy contains system objects. This is a static expectation, not actual target/template/locale provenance. [PG17 OID ranges](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/include/access/transam.h); [template copying](https://www.postgresql.org/docs/17/manage-ag-templatedbs.html).
- Namespace seed names/OIDs11/99/2200 and public owner pg_database_owner agree with the nominal predicate; information_schema is the initdb-added fourth namespace. No own temp or extra namespace is accepted. These fixed-profile expectations are not universal requirements for all PG installations. [PG17 namespace seed](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/include/catalog/pg_namespace.dat).
- PL/pgSQL's nominal installation creates three handlers/validator functions and the language, version1.0/nonrelocatable/pg_catalog, matching the four expected extension-member identities. Missing/extra/different members or metadata stop; no blanket extension-member exclusion masks application objects. [PG17 PL/pgSQL installation](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/pl/plpgsql/src/plpgsql--1.0.sql); [control metadata](https://raw.githubusercontent.com/postgres/postgres/REL_17_STABLE/src/pl/plpgsql/src/plpgsql.control).
- pg_publication_namespace and pg_publication_rel expose oid in PG17, so those union branches are not invalid missing-column joins. pg_subscription exposes oid/subdbid and is cluster-shared; SQL does not select its secret subconninfo. The supplemental OID scan may conservatively stop on another DB's subscription. [namespace mapping](https://www.postgresql.org/docs/17/catalog-pg-publication-namespace.html); [relation mapping](https://www.postgresql.org/docs/17/catalog-pg-publication-rel.html); [subscription catalog](https://www.postgresql.org/docs/17/catalog-pg-subscription.html).
- pg_depend objid is the dependent object's OID; deptype e is extension membership. Its ordinary builtin relationships alone do not imply normal objid>=16384, while extra normal objects remain a conservative backstop. It is not an immutable builtin-integrity baseline. [PG17 dependencies](https://www.postgresql.org/docs/17/catalog-pg-depend.html).

Read-only static helper Dirac01a14dbc-6076-7e70-b06e-cc18d8ea2e8b, HIGH/requested gpt-6.1-sol/high actual unverified, performed ONLY disjoint PG17 catalog/default-profile checks, found no concrete compatibility/default-profile counterexample, completed and closed. No file writes/tests/runtime/new helper/messaging. Main reviewed/integrated its references and independently fetched the material cited above. Helper analysis is not formal acceptance or actual target qualification.

## Selected object scope and fail-closed decisions

catalog.sql:2–65 builds only catalog CTEs. System namespaces excluded by exact names are pg_catalog/pg_toast/information_schema, NOT public or a pg_% prefix. Relations, routines and types in ALL other namespaces are tested without relkind/prokind/owner/visibility/OID/member exemptions. All relation/routine/type kinds, empty objects and another owner's objects block. ANY alembic_version relation name anywhere blocks without reading its data.

Eleven extra namespace catalogs cover operators/opclass/opfamily/collation/conversion/four text-search classes/extended stats/constraints. Unexpected schemas block even when empty. Global FDW/server/mapping/event-trigger/default-ACL/large-object/publication/current-DB-subscription presence blocks without selecting option strings, object names, user rows or definitions. New normal-OID objects in system namespaces also block through the34-catalog union; pg_depend normal objid is supplemental, not a replacement for the namespace scans. No sampling/visibility filtering converts incomplete inventory into absence.

Nominal extension/language/default-schema/public-owner profile checks plus core-function lookup and CONNECT/CREATE/USAGE booleans are explicit supported-profile prerequisites, not broad migration/privilege sufficiency. Actual low-OID builtin definitions/ACLs/comments/security labels/shared roles/tablespaces/other-DB contents/server security/adversarial catalog manipulation are NOT integrity attested. Template/provisioning differences may cause conservative STOP; never learn a new allowlist/repin automatically from the candidate.

Exactly22 flags appear in the same order in SQL aliases, Python FLAGS and pure policy:
Requiredtrue: identity_ok/server_profile_ok/encoding_ok/search_path_ok/readonly_ok/timeouts_ok/default_namespaces_ok/public_owner_ok/plpgsql_ok/core_functions_ok/create_privileges_ok.
Presence-or-ambiguityfalse: version_present/relations_present/routines_present/types_present/namespace_extras_present/unexpected_schemas_present/extensions_ambiguous/languages_ambiguous/global_objects_present/normal_oid_objects_present/normal_dependencies_present.

All22 must be actual booleans, exactly one row, exact column names/order. Python130 executes once, first fetchone inspects row; second fetchone only rejects an extra row, not another statement. Tuple length22 and type(value) is bool are required. Missing/null/numeric/string/malformed/permission/query errors stop, never become empty. Parent requires all11 prerequisitestrue and all11 presenceflagsfalse for NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED; nonempty/ambiguous stops, not migration admission. baselinefalse/systemUNVERIFIED/ddlfalse are fixed separately on EVERY parent result.

Autocommit + startup read-only session settings and one constant SQL avoid multi-query snapshot merging and explicit BEGIN/SET/SHOW/COMMIT/ROLLBACK. This is one ordinary statement observation, NOT a DDL exclusion lock or hostile concurrent-catalog/syscache integrity guarantee. After-snapshot/concurrent changes and builtin resolver metadata are not locked against a future migration; a later apply path needs separately reviewed transactional/fresh-guard scope. No future migration can be admitted from this positive observation alone.

## Settings, secrets, target and finite lifecycle

Python derivative retains existing private exact config.py origin check, fixed runtime3.12.10/-I-S-B/fixed site-packages/binary psycopg and all six explicit Settings values/_env_fileNone/_secrets_dirNone; no app/db.py/engine/get_settings or default5433/root.env/storage/local path. Individual URL fields are validated without rendering it. Parent drops inherited PG*/Python/DSN/unrelated controls, keeps nine system keys, sets fresh schema/db nonces and uses unchanged reviewed local DPAPI-to-child setter only AFTER new claim. Password never enters argv/parentenv/log/output; child pops captured environment and parent removes secret PSI. No credential content/hash/decrypt or metadata access was needed by reviewer; runtime may later check metadata/use authorized helper only after PM activation.

One logical connection to127.0.0.1:5434/qa_visual_proto_isolated/qa_visual; explicit hostaddr/passfile=os.devnull/binary driver prevent inherited routing/password fallback. Client hostport/password-used must pass. SQL additionally requires current+session user, DB/server5432, PG17, UTF8 client/server, raw search_path pg_catalog,public/effective pg_catalog+public/no own-temp, session read-only/default-read-only and effective timeouts. Core privilege booleans never perform DDL. Historical start/auth nonce/receipt/container association is not current physical endpoint identity or continuous liveness/SCRAM/HBA/security proof.

Connect5s/statement5s/lock1s/idle5s + reused unchanged owned-child20s monitor/one owned-parent Kill/3s exit wait;512char readers/4096 retained chars per stream/count saturation4097. Final parent-exit/drains/native-exit/secret PSI cleanup/disposal precede classification. Timeout/overflow/stderr/cancel/failure/cleanup/drain/close/exit uncertainty cannot succeed. No tree/global process enumeration/kill or overlapping retry; synchronous OS/import/DPAPI/global descendants/server cancellation/hard-total are not universally bounded/attested.

Python output is14 exact allowlisted fields, evidence22boolmap or null; library Python output discarded. Parent strict case-sensitive JSON rejects unknown/duplicate/missing keys, noninteger0/1 counts, wrong booleans/nonces/driver/target/exit, prefix/extra docs/raw error/stderr. Evidence exact keys/kinds are checked before safe projection; completed child CATALOG_OBSERVED is not automatically a positive inventory. Parent also requires connect1/query1/password/identity/readonly/close true, close_failedfalse/native0, then applies22flag decision. Failure enums remain nonaccepted self-reported stages, not raw exception/root-cause diagnoses.

Parent ONE canonical sanitized JSON includes wrapper_exit plus baseline/integrity/DDL fields; no oldOUT-01 prefix/exitmarker. CreateNew result publication failure becomes STOP_RECEIPT_UNCERTAIN/exit4, not durable PASS. Same-user/Docker-admin/immutable-buffer exposure, preflight hashing/loading TOCTOU, transitive runtime/DLL/PATH closure and secure erasure limits remain. Existing host-auth success supports historical availability only, not actual execution of the NEW Python/SQL.

## Actual evidence checks / NOT_RUN

- Independent source audit d67c13:33 runtime-manifest bindings plus owned packet/authority/prior-result inputs, deduplicated45 exact noncredential pins MATCH; regular/full-ancestor nonreparse/two identical raw reads; selected text strictUTF8. New runtime claim/result and own resultpair absent before writing. Exact paths only, no denied-directory inventory/access/retry.
- Direct ONLY Ownerturn01a14daf-4a56-70e3-b581-3077b84e5a4e exec-fa4b817b-08bf-4b3d-8f1d-5100a9fa1a78 completed/tool0/untruncated;321passed/0failed pure/static summary exactly equals saved261byte pure-run-01.json+CRLF. Source shows PS pure functions/synthetic env/protocol/cases and PS/static SQL/Python text assertions, NOT runtime driver/SQL/Python verification. No suite rerun.
- Independent text/data comparisons:22 aliases/flag names/order agree, semicolon1/SELECTtokens83/catalogrelations37/normalunion34/connectsite1/executesite1/fetchsites2. An initial38 pg_* identifier count included a function; corrected relation-only37, no product fix. These are lexical/manual checks, NOT SQL parsing/planning or execution.
- bc76ac four bounded shared projections read; schema pending/executionfalse/actual0/DDLfalse, prior accepted start/auth adopted. Shared4 untouched.
- No concrete new safety counterexample requires an additional pure cycle. Reviewer/helper Python syntax/import/driver/DPAPI/crypto/owned child/process/TCP/DB/catalog query/close/new pure-suite executions0/NOT_RUN. Static primary-source compatibility assessment does not turn actual SQL catalog compatibility into PASS.
- No old migration env.py/backend fixtures/original denied evidence folders, app/API/OCR, install/download/pull/build, DDL/DML/migration0005/stamp/create_all/downgrade/cleanup/delete/securityACL/account/commit/push/deploy. Existing access incident is Owner-attributed history, not a reason to retry or widen permissions.
- Only NEW own report/handoff written. Final ownpair whole-read/seal/input stability and delivery are subsequent actual tool evidence, not prospective PASS.

## Mandatory PM/runtime conditions and next owner

Blocking findings []; no required source change or test rerun. PM must whole-read/pincheck/adopt this exact pair and exactactivate existing03 ONE bounded read-only observation only if unchanged input/marker/target guards hold. No repeated routine human approval question or reviewer runtime action. Missing/changed inputs/markers/runtime environment failure STOP/preserve; no install/fallback/repair/alternate DB or same consumed request.

03 must report actual canonical output/exit/nonsecret claim+receipt pins, 22flag/target/count/close/timeout result and precise query counts without raw errors/names/rows/credential content/hash. Every positive result remains NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED/baselinefalse/systemUNVERIFIED/ddlfalse.08 actual-result review precedes PM adoption. Any future apply/schema migration needs separate reviewed target/transaction/fresh-guard/execution contract; no automatic DDL/API/OCR progression or source/review history rewrite.

Acceptance IDs: REVIEW-OCR-001 scoped BACKEND-OCR-001.schema_admission source/command ONLY. Delivery != PM adoption/execution/resultacceptance. Prior Phase/fullQ0/product/source/result histories preserved.

## Exact input bindings

45 unique noncredential inputs; manifest33 subset. Paths relative to C:/Dev/qa-visual-automation except exact permitted existing PS7 binary. Binary pins do not load or qualify all dependencies. Public documentation URLs above are static external references, not target-build attestation or immutable local input pins.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/schema-admission-20261018-01/check.ps1 | 5580 | 17fbc77971e16c67aba3bb29f3b5afcc112ce0a50976a27f4e7a0aeaec7f585d |
| backend/dev/isolated-db/schema-admission-20261018-01/check_schema.py | 8438 | 04a59748494c81b51f8778b028c17b646dbb81f7b3dac7f92ee8075bd705b327 |
| backend/dev/isolated-db/schema-admission-20261018-01/policy.ps1 | 7929 | 9cee3145fbea15c1cc3b35f7a8056646e0d18b7eba9ca4052793fc0919516cdc |
| backend/dev/isolated-db/schema-admission-20261018-01/catalog.sql | 9292 | 1fd1dfe8c819f639c1ac9d65968662745b4caab8dfc6c9136266017e40114fb4 |
| backend/dev/isolated-db/schema-admission-20261018-01/input-pins.json | 6135 | 14c1f78fd12c85cf6b0ccd8072f6624418bd982a1ebd452e0024c0c92bf19ea1 |
| backend/dev/isolated-db/schema-admission-20261018-01/test-pure.ps1 | 11481 | 77802540ea4381bd9f2bde200bd72f0311c6859d4efc3de749a528371effdcf4 |
| backend/dev/isolated-db/schema-admission-20261018-01/README.md | 11851 | c118dd072b77ad8c356c7b61697b3ba9747fb5dea2f59ac7417d0ca5d4eb7319 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-admission-20261018-01.md | 11739 | e38801e285a7c5a4e864f1a255dfe79da78bd3be337dfb1cb061b384f58ff1cd |
| .orchestration/handoffs/BACKEND-OCR-001-03-schema-admission-20261018-01.md | 4134 | e5cd9ac33edc551abb421a436b721879c2246ab0775adefc801e76fd7d9e5fa9 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-admission-20261018-01/pure-run-01.json | 261 | 56e370d8ffe0b86f60d8d91d6e4df5d1d72bc18e9d792e30d89f0367bd0624b0 |
| .orchestration/handoffs/PM-schema-admission-preparation-20261018-01.md | 3397 | 7d0307d30fead0ff0cd8cc6deb898b54675ae8df2c04ae38762e228c79f08d31 |
| .orchestration/reports/REVIEW-OCR-001-08-isolated-db-host-auth-result-20261018-01.md | 11949 | 1b99327f9ed24a1e20c7197f18ebf228e015853ff5fb9c64ce0c00f37a1fbd99 |
| .orchestration/handoffs/REVIEW-OCR-001-08-isolated-db-host-auth-result-20261018-01.md | 4087 | ef6631cf458804bd31caa9232cb8126b7275edc75f0cd5ae07dffaff535ab0ef |
| backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1 | 3131 | 8275d94af40ddf9a63e5c7428e73ff149c6aaa950e44d600e3d9aafb99aca2de |
| backend/dev/isolated-db/start-20261018-01/policy.ps1 | 11027 | 62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175 |
| backend/dev/isolated-db/start-20261018-01/local-files.ps1 | 1818 | 35673d11c9032c732b403a617bce6da77517a198112c9b49da62c243631aad44 |
| backend/dev/isolated-db/start-20261018-01/credentials.ps1 | 2044 | 91f0591542f591be5fb9daf8d63db4cb16b4bbd870f78fcb6322bae3457e00d4 |
| backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| pyproject.toml | 1064 | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |
| .venv/Scripts/python.exe | 274424 | 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14 |
| .venv/pyvenv.cfg | 319 | 105b80924da90a9db4628d1ee6a6e7cf3518243aca2c39d2301db9aa6a93d1ca |
| .venv/Lib/site-packages/psycopg/__init__.py | 3423 | 5f1607a193cb63e60a0c5687209d2bd0e3029760b9559e9968f31d6b5d82c778 |
| .venv/Lib/site-packages/psycopg/pq/__init__.py | 3976 | 6d3f05b1b5a02896fb0a4fb690c8ae810928f459c355d70426ec1be7448f50e5 |
| .venv/Lib/site-packages/psycopg/pq/abc.py | 8095 | 55d9619e21dbc7d550f352290326633c38a6cd278f5c68c35022a2f2e979939b |
| .venv/Lib/site-packages/psycopg/_connection_info.py | 6680 | 40bfda115d97ffaff560c8a0ce5426447f8b525f9bd241459c93cc2797546b83 |
| .venv/Lib/site-packages/psycopg_binary/__init__.py | 747 | 712ff217ff67595f391b6dd2a0e148c78a6e74f3e8f4a66116f873c0e49395b4 |
| .venv/Lib/site-packages/psycopg_binary/pq.cp312-win_amd64.pyd | 238592 | 1141d1a9dbd40cbfa2be83f4d9a42c19a634c107b04faf63d54e8f9a51fda5f8 |
| .venv/Lib/site-packages/psycopg_binary.libs/libpq-97bb14fd52b34626d924eb73630ba725.dll | 334848 | 5f082128167a5c9985ee13e4473b1a732bb31b25db925570593377c87c069b7d |
| .venv/Lib/site-packages/pydantic_settings/__init__.py | 1781 | 176e01d2ed94fef3e872667082aa4df3726dc1f15201bb25dd578f58024205b1 |
| .venv/Lib/site-packages/pydantic_core/_pydantic_core.cp312-win_amd64.pyd | 5157888 | 28fd1266fb9946fe61775505a13c0bf803f6932b51b306a0032687393d9a558b |
| .venv/Lib/site-packages/sqlalchemy/__init__.py | 12942 | ccf43a91e23fbae3943aa84caecb8dbd44d7387b0c102cc5b3c3fa5703ff45d3 |
| .venv/Lib/site-packages/psycopg-3.3.5.dist-info/METADATA | 4316 | 58c30af96155d5b41c51131f1b5d5093a18db873ca4f33551528e86763983679 |
| .venv/Lib/site-packages/psycopg_binary-3.3.5.dist-info/METADATA | 2725 | 175b56eb16857f5bb2c43610954b2e6eae6183b96d2f2ef91befbc55bdd21a41 |
| .venv/Lib/site-packages/pydantic_settings-2.15.0.dist-info/METADATA | 3885 | 5ac12e408df62f1d4c7643146d9df04ace749f1fe5cf28b3b794be0b2834ca6d |
| .venv/Lib/site-packages/sqlalchemy-2.0.52.dist-info/METADATA | 9879 | 54d35e455f7df970b5ec22b50c04687f856e6c9ac87ac8dae38529519aee0fa3 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start-result.json | 9219 | 2f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start.claim | 58 | 638eed1cb55afafcae3a48804d80f2420cff6c4ce807be575988b58904865b66 |
| .gitignore | 330 | c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c |
| C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe | 301368 | 362a356ce7f0940ec74f73a8fc2c990a2cc24a38a11c90bbd8eca947110ad139 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/host-auth-result.json | 743 | a0c6e864a96953996da1611ae2a00aba6773c9411971cf3ad838ddefd7046211 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/host-auth.claim | 55 | df54628cba2b5642e0ba4ac459535fe0df7f3296421dd51ba0a55440ecc4df54 |
| AGENTS.md | 17925 | e06f3d00ec511ab8952fe11a8056b1aed89eebae594734feb84610eeab69e4d3 |
| .orchestration/handoffs/PM-schema-admission-observation-boundary-20261018-01.md | 1856 | d9cea3271567596e676edae8144286444baae37b8c7bc8697dc121d9b0174c40 |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |

