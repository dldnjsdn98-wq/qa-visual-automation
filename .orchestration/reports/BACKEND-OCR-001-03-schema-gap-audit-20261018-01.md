# BACKEND-OCR-001 existing03 — schema gap audit

2026-10-18 Asia/Seoul. REPO_ONLY_AUDIT_COMPLETE / proposed preparation, NOT execution. Medium/requested gpt-6.1-sol/medium, actual unverified. Only this report and matching handoff written; no code or shared4 changes.

**Next minimum: prepare a separate5434 read-only schema-admission check, not a blind migration.** Host password/identity/read-only SELECT is independently accepted per PM handoff. It checked no application tables/Alembic version: current schema and current liveness remain UNKNOWN. Historical pre-auth UNKNOWN records remain time-specific history, not contrary evidence.

## Source findings

| Exact revision chain | Upgrade effects | Destructive boundary |
| --- | --- | --- |
| base→0001_bootstrap | Empty baseline/pass | downgrade also pass |
| →0002_phase1_domain |9 catalog/string/screenshot/expected-string tables and indexes | downgrade drops9 tables/indexes |
| →0003_phase2_upload_receipts | upload_receipts; unique/index/FK/check additions; validate replacement screenshot constraint | upgrade drops ck_screenshot_phase1 ONLY after new constraint validates; downgrade drops receipts/indexes/constraints and reinstates manual-only constraint |
| →0004_phase3_ocr_verification |9 OCR/verification tables,8 functions,18 triggers, indexes/deferred FKs | downgrade drops9 tables/8 functions and two FK constraints |

Actual version files are listed/pinned below; branch_labels/depends_on are None. 72b4c1 text inventory found19 created table names equal19 model __tablename__ names. This is NOT column/constraint parity, SQL compilation, DB inspection or runtime migration PASS. Model registration is backend/app/models/__init__.py plus catalog/screenshots/strings/upload_receipts/verification.py; imports register SQLAlchemy declarations, not OCR model resources. No blocked OCR path was accessed.

0004 upgrade executes a raw DDL block (line507); UPDATE/DELETE/INSERT text there defines guard/immutable/deferred triggers, not a bulk data rewrite. No standalone upgrade DELETE/TRUNCATE/CREATE EXTENSION/COMMIT/autocommit block identified. Do not generalize that to a populated DB safety approval. PostgreSQL17 core gen_random_uuid()/PLpgSQL are expected prerequisites, not currently queried. metadata.create_all/stamp cannot substitute: models reference phase3_valid_polygon and do not install the migration's functions/triggers/version history. No new revision0005 or model rewrite is justified by this audit.

## Concrete target/verification gaps

1. backend/app/config.py defaults5433/root .env/storage/local; backend/app/db.py constructs its engine at import. Existing migrations/env.py imports that engine AND models before checking supplied connection. It also runs SHOW server_encoding followed by connection.rollback(), which would break a proposed outer admission/DDL transaction. Bare `python -m alembic -c alembic.ini upgrade head` is therefore NOT the approved next command, including when a caller merely hopes attributes[connection] overrides everything.
2. tests/backend/conftest.py imports the app, creates a temporary DB through database=postgres and finally DROP DATABASE WITH(FORCE). test_migrations_storage.py/test_ocr_migrations.py also create/drop temporary DBs and exercise downgrades/data writes. Do NOT run the existing full pytest/migration roundtrip against this one retained instance as a minimal smoke check. Test existence is not current execution evidence.
3. Reuse reviewed DPAPI child setter, explicit all-six Settings/no .env fallback/system-only child env/strict output/owned-process controls in NEW source/claims. Do not rerun consumed host-auth/start scripts or print/hash/decrypt the credential during preparation. Source admission must bind127.0.0.1:5434/qa_visual_proto_isolated/qa_visual, adopted DB nonce/receipts, no Docker/restart/storage writes.

## Reviewable next scope and proposed commands

**First prepare only** backend/dev/isolated-db/schema-admission-20261018-01/{check.ps1, check_schema.py, pure policy/test/docs}. PROPOSED files do not exist from this audit. After its own08 review/PM activation, proposed entry:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-admission-20261018-01/check.ps1'
```

One bounded password-used read-only connection/catalog SELECT: assert target/user/db/UTF8/public search path; report to_regclass('public.alembic_version'), presence of non-system relations/functions/types/unexpected schemas and required core function/language/CREATE privilege as booleans, not user rows/names. Missing version plus truly empty user-object scope may yield EMPTY_SCHEMA_OBSERVED; any object/version/ambiguity stops and reports a separate disposition. Never infer empty from connection success or stamp/reset existing state. New packet should test wrong5433, nonempty/version-present/unknown rows, secret/output/timeout guards with pure fixtures. Current audit does not authorize that query.

**Only after admission evidence**, prepare a high-risk isolated apply wrapper with NEW Alembic environment under backend/dev/isolated-db/schema-apply-20261018-01/, leaving original env/model/source unchanged. Dedicated env requires an explicit validated supplied connection, target_metadata=None (no autogenerate), original backend/migrations/versions as version_locations, public version-table schema, no engine/app/model imports or connection.rollback() before migrations. Pin the exact four-file chain; reject extra heads/files. No root .env/Config URL interpolation/secret logging.

Proposed later entry (NOT implemented/activated):

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'
```

Inner operation: `alembic.command.upgrade(explicit_isolated_config, '0004_phase3_ocr_verification')`, never moving head/autogenerate/stamp/downgrade. Fresh target/empty admission must be rechecked inside the same validated outer PostgreSQL transaction before DDL; earlier read snapshot is not a lock. Explicitly transition from read-only inspection to this separately reviewed schema-write phase; do not reuse the host-auth read-only child. All4 revisions/version update share transactional-DDL/commit boundary, with finite statement/lock/owned-child bounds and one mutation attempt. On error preserve artifacts/resources; known precommit failure may roll back transaction, but lost/unknown commit is UNKNOWN and never auto-retried or “rolled back” by downgrade/delete. Constraint replacement in0003 is acceptable only as part of creating this chain's own fresh objects, not modifying unknown user data.

Minimum later verification: version exactly0004,19 expected app tables+alembic_version,8 named functions/18 triggers and key FKs/constraints; no application rows seeded. Verify transaction outcome via separately scoped bounded catalog read, not a destructive roundtrip. This does not accept OCR runtime/API or full schema parity. Preparation risk: catalog/secret adapter medium-to-high; DDL/transaction wrapper high (request sol/high, actual unverified). Current PM can scope implementation under existing autonomy without a routine user question; unexpected populated/user-owned data requires separate exact impact disposition.

## Actual audit and bindings

b85ba1/ff8405 authority, role/liveAGENTS, Alembic/config and file inventory;4ce994/7daf2b initial broad model/migration displays truncated, so818724/a4d320/0e0c9f read focused DDL/upgrade/downgrade/import/fixture blocks. No exhaustive model-equivalence/whole-test-review claim. 72b4c1 source-only regex inventory/hash measurement; no imported Alembic graph or executed test. Prior own host-auth execution report read a4d320; PM authority adopts its result, without rerun.

| Input | Bytes | SHA256 |
| --- | ---: | --- |
| alembic.ini | 97 | 14ea2e462241366748b491afe0f46a0a16452e4e95a3509e5633d54765b4149c |
| backend/migrations/env.py | 923 | 0b0dbdefb916c726adf4ac3998dba66cb7ad1271576b58cc765f8a1baeea349a |
| versions/0001_bootstrap.py | 221 | 02007c6570b0706dfe38f94c251861eb61d925c0b9d6c974e44ba3945f55d65a |
| versions/0002_phase1_domain_phase1_domain.py | 13463 | 21ae007c2a1c7896bca9db70503476feb375e672ed3566689602c78f8b885e2c |
| versions/0003_phase2_upload_receipts.py | 5975 | b882b7eb714ba4b79995b73bfef9e3940108fcda23eb9dbaa05243da121cd228 |
| versions/0004_phase3_ocr_verification.py | 46589 | 8132cd7b43aba5a543d3acbdc3be218ceab7f3e303729a4ac9e7f7d0ccb0d024 |
| backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| backend/app/db.py | 459 | 0939d944182a656d6274b44439976471a877f61cae8bd9bfdd5cf20a9251bcf4 |
| tests/backend/conftest.py | 3095 | 5561e5cd0d490b9385075b9d8a34b725752223ffda695c8bf51c6c610e2da79b |

versions/ above means backend/migrations/versions/. PM authority2917/SHA2564f4a4be141c33492f70ba34f39aeb77e0b227fbf8d211e03c034afbc721498ef; accepted host receipt743/a0c6e864a96953996da1611ae2a00aba6773c9411971cf3ad838ddefd7046211. Earlier schema UNKNOWN is preserved; only new observed connection readiness is accepted per PM.

Tests, child/runtime/import/app/driver/DPAPI/DB/catalog/SQL/migration/Docker/server operations: NOT_RUN0, as required by repo-only scope. No test PASS invented. No code/shared4/install/ACL/security/delete/commit/push, environment inventory or denied OCR-path retry. Small read-only audit kept local; no duplicate helper needed. Next PM scopes the NEW admission preparation, then affected-source08 review/exact gate; audit itself is not activation or product acceptance. Final ownpair seal/delivery recorded subsequently.
