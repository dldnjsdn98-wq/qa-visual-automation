# REVIEW-OCR-001 existing08 — schema apply finalrev02 source/command

2026-10-18 Asia/Seoul. C:/Dev/qa-visual-automation. **CHANGES_REQUESTED / NOT_ELIGIBLE_FOR_RUNTIME**. Blocking findings: **APL-01 [P1]**. HIGH/requested gpt-6.1-sol/high; actual unverified. Finalrev02 cannot be activated as-is. This is an independent source/command review, not an executed SQL/Python/migration/rollback/commit result.

Only this NEW own report and matching own handoff change. Branch/commit null/null; Git NOT_RUN. No Owner/shared4/original migration/source/credential/claims/resources edits. Prior accepted DBstart/auth/schema observation and historical NOT_RUN/source/pure outcomes remain closed/unchanged. The accepted schema observation was one snapshot/baselinefalse/systemUNVERIFIED/DDLfalse, not write permission.

## Blocking APL-01 [P1] — function-language verification rejects the immutable target revision

Location: backend/dev/isolated-db/schema-apply-20261018-01/verify.sql:27–32,47–51.

The expected_functions set explicitly includes public.phase3_round_half_even_6(numeric), but the shared predicate at line51 requires l.lanname='plpgsql' for EVERY expected function. The immutable original backend/migrations/versions/0004_phase3_ocr_verification.py:411–420 defines that exact numeric function with LANGUAGE SQL at line412. Its correct catalog language is sql, not plpgsql. The other seven expected functions use plpgsql.

Static evidence independently read/confirmed by main in eed217:

- verify.sql:31 expects the numeric function identity/return; line51 imposes the incorrect global language.
- original0004:411 declares the numeric signature;412 LANGUAGE SQL IMMUTABLE STRICT, then its SQL body.
- apply_schema.py:220–222 rejects any false verification flag BEFORE commit_attempts=1/root commit at229–231;233–243 attempts owned precommit rollback.

Consequence: even an otherwise correct application of exact0001→0004 produces functions_ok=false under this verification predicate, so finalrev02 cannot reach the intended success/commit path. It requests the precommit rollback path rather than committing the correct schema. This is a concrete source conformance counterexample, NOT an observed real migration/rollback failure; actual rollback/DB behavior remains NOT_RUN/UNKNOWN.

Required Owner correction:

1. In the NEW verify.sql expected function specification, bind language PER exact function alongside signature/return type: sql for phase3_round_half_even_6(numeric), plpgsql for the other seven. Compare p.prolang via pg_language against that per-row expectation. Retain exact8 count/signatures/return types/namespace/kind; do not simply remove language checking.
2. Add a focused source/pure regression that compares this expected-language mapping to the pinned original declarations, covering the SQL function and a wrongly assigned language. Existing tests only count signatures/check source strings and synthetic flags; they do not detect this mismatch.
3. Update owned docs/pins/test evidence and resubmit the material delta for08 review. Keep all original0001–0004 bytes unchanged; do not rewrite the SQL function into plpgsql, create0005, weaken source pins, execute to demonstrate failure, or retry currentrev02. Preserve282/290 historical evidence and revision01 snapshots.

No third routine test was run by reviewer. A targeted necessary test after a genuine Owner source correction belongs to that corrected fixed revision/purpose under existing1/max2 rules, not another unchangedrev02 run or a new/reused execution grant. PM must not exactactivate this packet until the finding is resolved and the corrected packet independently reviewed.

## Reviewed authority, scope and proposed command — INELIGIBLE AS-IS

223a35 read liveAGENTS/08role;91fc56 whole PM-schema-observation-adoption-apply-preparation-20261018-01.md4009/SHA25613987e073b667339b94d5a02f327e628e2afec2948448fac33692b164081f165.09007a whole Owner report15507/55003c352ead31a8bb35331fe1da0fa6a77beaf9dd1d8ca602902215e26d584c and handoff4673/b85569c73119d1ee97c00ee6320fa6c97f7025b784c89e94fedb146558886bb7, repairing initial combined-output truncation. This authority allows SOURCE/PURE preparation only, not present DDL/import/query/child/decrypt.

Proposed exact entry (NOT_RUN; NOT APPROVED in this verdict), pinned existing PS7/cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'
```

Entry5695/SHA2565dc251749419fb2279b2d986b157d32e109e57502c30f96dc9e2d0ceafb2e6ba. Manifest12698/a74f4c03b8cf10a976814da6c8fb802045a08b69221bcacd45718ccecda34c98. Fixed future child is .venv/Scripts/python.exe -I -S -B fixed schema-apply-20261018-01/apply_schema.py, no password/URL/DSN argv. Current exact entry, sources and86 review bindings match, but pin integrity does not cure APL-01.

b949e6 four exact shared schema_apply lanes show SOURCE_PURE_REV02_SUBMITTED_INDEPENDENT_REVIEW_DISPATCHED/executionfalse/actualruns0/source02/282+290pure history; prior schema observation adopted. Shared4 untouched; PM alone adopts review and coordinates Owner correction. Runtime remains ineligible; no repeated generic user approval question/new chat/duplicate task needed.

## Transaction, graph, target and result boundaries reviewed

No additional concrete false-commit/false-rollback/false-accept finding identified in the inspected source/API paths within stated single-owner/cooperating-writer assumptions. This does NOT qualify unexecuted driver/SQLAlchemy/Alembic/DB behavior or the uncorrected verification.

- Original4 source filenames/bytes and linear IDs/parents/base/head/no branch/dependencies are fixed. ScriptDirectory loads graph definitions before connection; literal target0004_phase3_ocr_verification is passed once to command.upgrade, never head/stamp/create_all/downgrade/autogenerate. Focused11553c original revision imports/metadata show no app engine/model startup; no original env.py or destructive fixtures used. Original0003 replacement/drop pertains to its newly built screenshot constraint inside this fresh-chain transaction, not arbitrary existing data.
- Explicit Settings six fields/private config/no envfile/secretsdir, URL field validation, fixed5434/db/user/password-use/hostaddr and binary driver mirror the scoped successful host route. Only new child PSI receives local DPAPI credential after a consumed CreateNew claim; no password argv/parentenv/raw URL/error/log/map output. Reviewer never reads/hashes/decrypts or even probes credential metadata.
- One-use creator plus empty nonsecret dialect URL/NullPool/no ping/reset bounds logical connection count to1. Startup dialect metadata SELECT/SHOW/rollback before root ownership is allowed in phaseCONNECT, not falsely counted as zero SQL or proof of the later transaction.
- New connection.begin() owns root; cooperative pg_try_advisory_xact_lock key1610185434001 and strict fresh22flag guard run on that SAME connection/root before any Alembic/version DDL. The historical observation is not reused as current admission. Advisory lock excludes only cooperating writers; no universal DDL lock/freeze is claimed.
- Fresh guard is the previously reviewed catalog inventory with intentional public,pg_catalog effective/raw write-searchpath, transaction/default-read-onlyoff/write_mode_ok and added gen_random_uuid existence.492080 exact comparison shows these selected deltas, not a broad catalog weakening. Public first is coherent with unqualified CREATE and SQLAlchemy default_schema_name=public; own temp/profile/public objects still block. No namespace/OID/builtin-integrity baseline is silently invented.
- Dedicated env requires supplied connection/same active root/opaque token/online PostgreSQL-psycopg-public profile; target_metadata=None/public.alembic_version/transactionalDDL/no per-migration transaction. It creates/closes/commits/rolls back nothing. Installed Alembic runtime/migration.py:154–156/411–412 recognizes the external transaction and returns nullcontext; env exit is NOT commit proof (492080).
- Precommit verification9flags covers literal revision/one version row/exact19app+version tables/kinds/8functions/18trigger identities/events/deferred flags/6selected FK identities+targets+key cardinalities/delete/deferred flags/screenshot replacement+validation/namespaces+write-target. These are minimum metadata checks, not complete column/index/body/FK-column/trigger semantics. APL-01 invalidates its current function-language expectation.
- Root transaction.commit is the intended sole proof; commit_attempts1 is marked BEFORE the call, successful return alone sets commit_confirmed. Exceptions after attempt remain UNKNOWN. Before that mark, rollback confirmation requires same active owned root/rawINTRANSorINERROR then nonbroken IDLE/no SQLAlchemy transaction; an inactive/no-op handle is not proof. After unknown commit, invalidate/close, not explicit rollback/query/retry.
- Parent distinguishes database outcome from acceptance: trusted commit fact remains COMMITTED through later close/contract/0-vs2exit/publication rejection; unknown/untrusted output staysUNKNOWN, never inferred rollback. Receipt failure marks STOP_RECEIPT_UNCERTAIN/exit4 without erasing known outcome. No automatic replay/downgrade/reset/delete/compensation.
- Commit/rollback driver methods are phase-fenced; cursor.execute counts at most512 API attempts and executemany is rejected. This is not a general SQL text sandbox/wire-message counter. Work includes advisory+guard+verify PLUS dialect/Alembic introspection/DDL/version operations, not a three-query-total claim. Guard83/verify19 lexical SELECT tokens are not issued-query counts.
- Child strict26 fields/13bools/5bounded counters and22/9boolmaps; parent rebuilds only allowed fields/stages/nonces/target/revision, rejects extra/duplicate/malformed/prefix/stderr/unsafe transport. Accepted candidate requires valid guard/verify/commit/close/native0; currentrev02 cannot meet that candidate because of APL-01.

## Revision02 cache-loader route — statically consistent, NOT runtime qualified

The concrete source01 cache finding is legitimate material change, not relabelled execution: exact nonrecursive versions metadata contains the four regular expected .py files plus one normal __pycache__ directory. No old cache contents were enumerated/read/hashed/deleted. Revision02 permits only that directory in addition to four sources, rejects extra .py/.pyc/other directory/reparse, and requires owned UNUSED-BYTECODE-CACHE absent before child use.

Actual installed loader route inspected without imports:

1. apply_schema.py sets sys.pycache_prefix to that fixed absent path before Settings, third-party packages, graph or env imports; -I/-S/-B and fixed package path remain. -B alone suppresses writes, not reads; the prefix is the read-routing control.
2. alembic-isolated.ini has sourceless=false/recursive_version_locations=false. Installed alembic/script/base.py:964–995 lists only root source names and breaks before recursion; cache enumeration occurs only when sourceless true. Existing __pycache__ is not a revision source.
3. Installed alembic/util/pyfiles.py loads an existing .py via load_module_py→spec_from_file_location→loader.exec_module. Its legacy .pyc fallback is only in the missing-source branch; source/parent exact-file guards require the four .py inputs, no explicit sourceless loading. Package util/compat.py uses Path.walk in this3.12 route. Both extra reference files are separately pinned below, not misrepresented as members of the68-input runtime manifest.
4. CPython3.12.10 SourceLoader.get_code calls cache_from_source; with sys.pycache_prefix that resolves under the absent owned parallel tree, not the source's old __pycache__. Missing cache falls through to source compilation; sys.dont_write_bytecode suppresses cache writes. Thus the static present-source route does not fall back to old revision bytecode. [Python cache-prefix documentation](https://docs.python.org/3.12/library/sys.html#sys.pycache_prefix); [CPython3.12.10 loader source](https://raw.githubusercontent.com/python/cpython/v3.12.10/Lib/importlib/_bootstrap_external.py).

This proof is conditional on unchanged expected source/prefix, normal installed loader behavior and declared same-owner/no hostile concurrent replacement. It is not execution of this interpreter's frozen loader, a complete transitive-module/DLL/ABI attestation, secure same-user sandbox or atomic hash/import lock. Base stdlib imports preceding prefix remain trusted runtime surfaces, not claimed absent cache use globally. Actual new Python parser/import/cache-loader/Alembic/DB behavior stays NOT_RUN. No prefix directory is created or old cache removed.

## Actual evidence, tests and ownership

- Whole changed sources/config/policy/SQL/test/docs read91fc56/91a4ad/12f169/c0174f; full Ownerpair reread09007a; loader refs38917b/12f169/26d5bf and original R1 declarationeed217/commit path e70aeb. Main independently confirms APL-01, not merely forwarding helper judgement.
- Independent final audit da13fa:68 runtime-manifest pins +10 supplemental owned/role/evidence inputs +2 loader references +6 source01 snapshots =86 unique noncredential pins MATCH/regular/full-ancestor nonreparse/two identical reads. New apply.claim/result and UNUSED-BYTECODE-CACHE absent; own result targets absent prewrite. Initial37e095 audit exited0 but oversized JSON output was truncated, making orchestration JSON parsing fail; repaired by bounded metadata-only output, not a runtime retry/permission workaround/test. Source/cache contents never executed.
- Exact ONLY Ownerturn01a14dca-c34e-7441-919b-ea91815f485e: exec-0176e392-35c0-401c-9087-7cc0229c4869 rev01 completed/tool0/untruncated282PASS0FAIL; exec-a70b5aa9-7e2a-4cfd-bee4-bc7417ddd9b9 rev02 completed/tool0/untruncated290PASS0FAIL. Both emitted208byte pure summaries equal saved text+CRLF. These PS synthetic/static cases are preserved, not SQL/Python/migration tests or coverage of APL-01's language mapping. Six old source snapshots are measured/preserved as historical Owner evidence, not executed or substituted for finalrev02.
- James01a14de0-90fa-7801-a8cc-27ae6f9ff83a HIGH/requested gpt-6.1-sol/high actualunverified performed only disjoint static transaction/verification analysis, discovered APL-01, found no further concrete issue in that scope, completed/closed/no writes/tests/runtime. Main integrated and independently checked the finding; helper is not formal08 acceptance.
- Static source-conformance check APL-01: FAIL. Reviewer/new pure tests, Python syntax/import, SQL parser/plans/catalog/migration/transaction/rollback/commit/close, DPAPI/decrypt/child/driver/DB/Docker/provider queries:0/NOT_RUN. No third routine pure run or runtime demonstration was needed to establish the literal mismatch. Observed282/290 passes are not changed into failures.
- Only exact allowed files and four bounded shared projections read; no denied legacy evidence search/retry, original env.py/fixtures, old5433/storage/local/rootCompose query, install/download/build/securityACL/account/delete/cleanup/commit/push/deploy/API/OCR.
- Only NEW own report/handoff written. Final ownpair whole-read/seal/input stability and PM delivery are subsequent actual evidence, not prospectively claimed.

## Required next gate / nonblocking limits

PM whole-read/pincheck/adopt CHANGES_REQUESTED, keep runtime/DDL disabled, coordinate existing03 correction of APL-01 in owned verification/test/docs/pins ONLY and resubmit the material delta to08. No original revision rewrite, new0005, moving head, new chat/duplicate assignment, routine approval question, automatic activation or test replay. After a corrected independent approval, separate PM exact activation is still mandatory; this report grants NONE.

Even after correction, runtime must preserve one5434connection/one owned root/fresh guard/advisory cooperation/literal0004, PRECOMMIT_ONLY minimal verification and truthful commitunknown/close/publication outcomes. Connect5s/statement5s/lock1s/idle5s/512cursorattempts/new owned90s monitor+3s wait/4096stream retention/one parentkill are finite targets, not total OS/import/DPAPI/server/descendant guarantees. Noncooperating writers, builtin/low-OID/ACL/security integrity, physical container identity, continuous liveness, secure erasure/same-user exposure, transitive closure/TOCTOU remain unqualified. No fullPhase/Q0/product or API/OCR claim follows.

Acceptance IDs: REVIEW-OCR-001 source/command review of BACKEND-OCR-001.schema_apply finalrev02. Blocking findings[APL-01]; execution eligibilityNONE. Delivery != PM adoption/correction/approval/runtime.

## Exact input binding set

86 unique inputs. The68 entries in backend/dev/isolated-db/schema-apply-20261018-01/input-pins.json are individually rechecked and unchanged; its exact manifest/entry pins are in the supplemental table below. The remaining18 supplementals (10 owned packet/authority-role/evidence bindings outside the manifest,2 installed loader refs,6 revision01 snapshots) are listed here. This is not exhaustive import/DLL closure. Credential content/hash is NEVER included.

| Supplemental path relative to C:/Dev/qa-visual-automation | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1 | 5695 | 5dc251749419fb2279b2d986b157d32e109e57502c30f96dc9e2d0ceafb2e6ba |
| backend/dev/isolated-db/schema-apply-20261018-01/input-pins.json | 12698 | a74f4c03b8cf10a976814da6c8fb802045a08b69221bcacd45718ccecda34c98 |
| backend/dev/isolated-db/schema-apply-20261018-01/test-pure.ps1 | 15082 | 4e0a612232d1e15a9930996c868ee71e28e79baec18dbe76ee3753d8b893f2f6 |
| backend/dev/isolated-db/schema-apply-20261018-01/README.md | 12528 | b3ad9b18aa770ee9f72539ba6c9051552290e4e787d34c3e18c89b8269b3921b |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-preparation-20261018-01.md | 15507 | 55003c352ead31a8bb35331fe1da0fa6a77beaf9dd1d8ca602902215e26d584c |
| .orchestration/handoffs/BACKEND-OCR-001-03-schema-apply-preparation-20261018-01.md | 4673 | b85569c73119d1ee97c00ee6320fa6c97f7025b784c89e94fedb146558886bb7 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/pure-run-01.json | 208 | 3103aa71f2ab03ad1ce18457ca6022acf7875d6b472f0d2467f6baff58297a7d |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/pure-run-02.json | 208 | 294519fd1d48c9cbc6cc9fd49bd466ef1a586773faeb764a5e8b33a1d1a7f9fe |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| .venv/Lib/site-packages/alembic/util/pyfiles.py | 4603 | 3c6d0fdde6a9b92b01cb19e8302a60131373d1f386ecdceba6a722a3f94011c5 |
| .venv/Lib/site-packages/alembic/util/compat.py | 3828 | bb769ab0cc9339c72366136df7b23ec0c52b677ffc0a220ba08f6c94f8c8cead |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/apply.ps1 | 5605 | e29ac7e70f014a0a5f04bbacefeb86fb4bf0c54c2d0957e1757e1c04204c816a |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/apply_schema.py | 14348 | 06079a11f893d7dba11f98237513e492f95e56222d8926f33abbfbba30d7dbe9 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/policy.ps1 | 11028 | 7cb35e6f76ee55bdc23679ce11ad3b27ceb3640deb9610820289419830d6070d |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/test-pure.ps1 | 13604 | 6050bff8d8b8f36effa2576d3c457ee52dedd9934665ab2e3f49e98eb32ccb79 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/README.md | 12140 | a70fb59506c81e91e9e19e514da0d464542d1686d72951de73203371fd3de4b2 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-01/input-pins.json | 12698 | 1aea38659fec1e28645303bafc47866763f519f0615b295a3458589de8c13009 |

