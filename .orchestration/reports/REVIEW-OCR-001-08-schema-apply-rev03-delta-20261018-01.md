# REVIEW-OCR-001 existing08 — schema apply revision03 delta review

2026-10-18 Asia/Seoul. Root C:/Dev/qa-visual-automation.
Verdict: **ACCEPTED — SOURCE/COMMAND REV03 DELTA ONLY**.
**APL-01[P1] CLOSED for this exact revision. Residual blocking findings: none.**
Runtime/DDL activation remains false; actual schema-apply execution is NOT_RUN.
This verdict satisfies the corrected-source independent-review gate only. PM adoption and a separate exact runtime activation remain necessary; no execution grant is created here.
Difficulty high (DDL admission verification and false-pass risk); requested gpt-6.1-sol/high; actual unverified. Branch/commit null/null, not queried.

## Authority, scope and immutable prior verdict

PM direct delta dispatch, plus PM-schema-apply-APL01-correction-20261018-01.md3249/SHA256 e2c220b6e374a7481d86e787e2f4a7a5411bfc8d55da529a48a15d1407c7a6c0.
5e69c1 confirms cwd and whole-reads live AGENTS,08 role and PM handoff.
85da10 independently whole-reads corrected Owner03 report10547/247428d6e34b3f145198761a883069e10c4a27a79944794772c8423a4afd985f and handoff3722/503c6cbb0316579336e78d195ad3046186b6365e0d9ecd8927b4314159fd1686.
cbbbb3 reads only schema_apply projections from the four shared orchestration files: source03 submitted/delta review pending, execution_activated=false/actual_runs0. Historical submission02 retained. Initial combined text search exceeded output limits; bounded projection and whole Owner-pair read above replace that truncated view.

Prior08 report20061/759b766892ef053c782ea35436e060e2a0b6d2dd01d469651161808c43aa8d7e and handoff5859/3e0df07ce2f5dcd9f26b8c115742f5878206a7925eccf9f870d300eb92b7d6e6 stay byte-identical, now authority inputs in the current manifest. Their CHANGES_REQUESTED verdict remains valid for rev02; this NEW pair records closure for rev03 without rewriting history.
Scope is the material verification/regression/documentation/pin delta. Previously reviewed unchanged transaction/cache/secret/target logic is carried forward by exact byte comparisons, not requalified through execution or a repeated full review.

## APL-01 closure — independent source reasoning

6ffb14 whole current verify.sql and exact rev02→03 diff; c5fe66 original declaration headers and whole new regression source.
verify.sql:27–32 adds language_name per expected function; :47–51 retains count and correlated exact catalog checks, changing only the global language predicate to l.lanname=e.language_name.
Original0004 headers independently show:

| Exact public signature | Return | Original/expected language |
| --- | --- | --- |
| phase3_valid_polygon(jsonb,integer,integer) | boolean | plpgsql |
| phase3_reject_mutation() | trigger | plpgsql |
| phase3_guard_run() | trigger | plpgsql |
| phase3_guard_job() | trigger | plpgsql |
| phase3_guard_attempt() | trigger | plpgsql |
| phase3_round_half_even_6(numeric) | numeric | sql |
| phase3_guard_item_insert() | trigger | plpgsql |
| phase3_check_lifecycle() | trigger | plpgsql |

Original0004:411–412 remains LANGUAGE SQL IMMUTABLE STRICT for rounding; original lines17–19/349/355/373/400/422/441 declare the other seven plpgsql functions. The original file remains46589/8132cd7b43aba5a543d3acbdc3be218ceab7f3e303729a4ac9e7f7d0ccb0d024.

The active expression joins pg_language via l.oid=p.prolang; p.oid=pg_catalog.to_regprocedure(e.signature) binds exact type-only identity, p.pronamespace=2200 binds the previously assumed public namespace, p.prokind='f' and p.prorettype=pg_catalog.to_regtype(e.return_type) retain kind/return, and public pg_proc count=8 plus eight unique expected identities enforces the set. Each language is correlated with that same exact function. No OR-true/dead branch/unrelated alias substitutes for these checks. Other verification clauses and all nine result flags are unchanged.
Consequently the original SQL rounding declaration no longer contradicts the verifier, while a wrong language for any expected identity fails that metadata predicate. This closes the concrete static mismatch, not proof that a real migration or rollback succeeds.

## Regression independence and false-pass assessment

New test-function-language-pure.ps1 derives its oracle from the pinned original raw DDL literal, not from a copied expected-language list. Its bounded extractor consumes complete $$ bodies, derives type-only arguments, return types and language headers, and normalizes uppercase SQL. Current original headers fit the restricted grammar. Unsupported/missing declarations or argument types fail extraction/count checks.

Its ordinal dictionary/hash-set mapping checks eight unique identities with return/language equality and rejects duplicates/missing/extra rows. Tests cover corrected mapping and reverse order; all eight independently wrong-language rows; old global-plpgsql; count-preserving SQL/plpgsql swap; wrong signature and return; duplicate/missing/extra; removal of language/identity/namespace/kind/return/count predicates plus comment/string fake restorations. Comments are skipped; quoted strings remain indivisible tokens. Source tally is56 assertions (6 initial +16 per-row +7 mapping mutations +24 predicate checks +2 PS parses +1 statement-text check). This tally is static inspection, not a reviewer test run.

Important nonblocking limitation: token occurrence is NOT SQL Boolean/alias/AST semantics. E.g. deleting l.oid=p.prolang or inserting OR true while retaining required tokens can evade this regression. Neither occurs in the current pinned source, independently inspected above. The oracle is restricted to the pinned source grammar and is not a general SQL/Python parser or catalog executor. The returned coverage sql1/plpgsql7 fields are fixed labels backed by preceding fail-fast assertions, not a general measured catalog distribution.

The only broad-suite diff is two lines dot-sourcing the focused helper with -AsPartOfSuite and invoking its callback into Assert-Pure; definitions do not auto-run standalone output in that mode. Current broad-suite integration execution is NOT_RUN; source/Owner PS-parse evidence only. README discloses the new mapping, focused command, historical-suite boundary and no DDL activation.

Read-only disjoint helper Galileo01a14df6-3872-71e0-a1aa-5716a2588165, high/requested gpt-6.1-sol/high actualunverified, reviewed extractor/mutations/false-pass possibilities only; no current-source blocker, with the above lexical limitation. Completed and closed, writes/tests/runtime0. Main independently reads source and owns formal verdict; helper is advisory.

## Actual evidence versus NOT_RUN

Owner03 turn01a14dec-8531-7d71-99d2-4a37b8ef4934 directly read through existing thread interface.
Exact focused execution exec-10a0441f-c000-4422-b812-70e5c2dd4894: completed/errornull/tool exit0,461ms, untruncated emitted JSON56PASS0FAIL/original8/expected8/sql1/plpgsql7. Existing pinned PS7, cwd current root; exact test body invocation:

    & 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/test-function-language-pure.ps1'

The outer command captures that output and CreateNew/writes/flushes the new receipt, not a second run. 8cc9ab independently confirms saved pure-run-03-APL01.json266/f963e3679eb10ed555b16c92ee82701cfeeaf8b6548528025074bc788b9bb8fe exactly equals direct emitted266-byte JSON (tool stdout additionally has CRLF).
Owner executed ONE focused source-only run. No reviewer/PM result substitution. Historical rev01 282PASS and rev02 290PASS receipts remain unchanged and are NOT current language-regression/runtime coverage.

Reviewer actual checks: exact text reads, read-only no-index diffs, cryptographic pin/history comparisons and direct-output/receipt comparison PASS. No test suite was executed by reviewer; no second focused run or third broad run.
NOT_RUN: new broad suite, actual SQL parse/plan/catalog/DDL/migration/transaction/rollback/commit/close, Python syntax/import/cache-loader/driver ABI, owned child/DPAPI/DB/Docker, API/OCR/fullQ0/product.
Credential content/hash/decrypt/metadata access0. No old bytecode-cache contents enumerated/read/hashed/removed. No install/deletion/security/account/ACL/commit/push/deploy or existing DB/storage operations.

## Delta and preservation audit

Independent manifest audit (rev03AuditTool) PASS_REV03_MANIFEST_SNAPSHOT_RUNTIME_DELTA:
71 manifest pins MATCH (was68). Exactly one inherited pin changes: owned verify.sql. Exactly three authority inputs added: PM correction and prior08 review pair. No removed input/unrelated repin.
13 rev02 artifacts (11 packet files + owner report/handoff) match snapshot-pins.json AND historical independently reviewed pins. The six other runtime files apply_schema.py/env.py/alembic-isolated.ini/fresh-guard.sql/owned-child.ps1/policy.ps1 are byte-identical.
apply.ps1 is exactly rev02 with only the old manifest hash literal replaced by current manifest hash.
Original0001–0004 pins and six earlier rev01 snapshots are unchanged. No original migration rewrite is present in the reviewed delta.

8cc9ab PASS_REV03_EXACT_INPUT_HISTORY_EVIDENCE:105 unique noncredential inputs MATCH, regular/full-ancestor nonreparse/two identical reads. Binding =71 manifest +34 supplementals below. The snapshot index is not trusted on its own: its13 file pins are cross-checked against previous08 bound values. Prior two receipts and unchanged loader reference pins also remain intact.
New schema-apply.claim/result and UNUSED-BYTECODE-CACHE absent; own new review destinations absent before writing. These absence checks touch exact noncredential paths only.
Only this NEW08 report and matching own handoff may be written; no Owner/source/shared4 edit.

Current key pins:
- entry5695/a5984c018f9067bed415f9cbfd7968b645367f65f5986b0cd5fd0e2a314c8e40
- manifest13310/4563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b
- verify7168/d2fc699cd351a501515bc277d96ba75f394c23c61239a362e87a13c3f5242303
- focused test9215/04180cb8ccf1ac0ffcffc90317f1494179b5fdfce3d03024e2dc5a64cffbd7dd

## Remaining gate and retained limits

PM whole-read/pincheck/adopt this scoped ACCEPTED verdict, record APL-01 closure for rev03 only, then determine the separate exact activation under existing authority. Do not run anything merely because delivery or source review succeeded. No new user permission question is needed for routine in-scope coordination; no automatic replay/duplicate task/ACK loop is requested.

Unchanged contract/limits from prior full source review remain: one5434 logical connection/owned root, fresh same-root guard/cooperative advisory lock before DDL, literal original0004, minimal9flag PRECOMMIT_ONLY verification, attempt-before-commit/UNKNOWN handling and truthful postcommit/close/publication outcomes. public-first routing, absent cache prefix, process/stream/query budgets persist, but are not hostile-writer/builtin-integrity/transitive-closure/TOCTOU/server-cancel/hard-total/descendant guarantees. baseline_verified=false/system_integrity=UNVERIFIED and previous scoped accepted observations are not broadened. No Phase3/fullQ0/product acceptance follows.

Acceptance IDs: REVIEW-OCR-001 / BACKEND-OCR-001.schema_apply revision03 source/command delta; APL-01 closed; blocking[]; runtime actual NOT_RUN; PM exact activation pending.
Final own-pair readback/seal and PM delivery are subsequent evidence, not claimed in advance. Delivery != adoption/activation/execution.

## Exact supplemental binding set

All paths relative to C:/Dev/qa-visual-automation. The71 current runtime-manifest entries are bound by input-pins.json13310/SHA2564563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b and independently rechecked, not an exhaustive import/DLL closure. These34 supplementals complete the105-input review set.

| Supplemental path | Bytes | SHA256 |
| --- | ---: | --- |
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
| backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1 | 5695 | a5984c018f9067bed415f9cbfd7968b645367f65f5986b0cd5fd0e2a314c8e40 |
| backend/dev/isolated-db/schema-apply-20261018-01/input-pins.json | 13310 | 4563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b |
| backend/dev/isolated-db/schema-apply-20261018-01/test-pure.ps1 | 15252 | ac62ddd09ccffdacfefc11468980b3d940fe9c68e3d4c8d2219fc22d8ec78ea0 |
| backend/dev/isolated-db/schema-apply-20261018-01/test-function-language-pure.ps1 | 9215 | 04180cb8ccf1ac0ffcffc90317f1494179b5fdfce3d03024e2dc5a64cffbd7dd |
| backend/dev/isolated-db/schema-apply-20261018-01/README.md | 14360 | 02d9e23adece36fc969ea73e8244c7928fbdb4aab6b16dc99b0549cc425ff9f0 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-preparation-20261018-01.md | 10547 | 247428d6e34b3f145198761a883069e10c4a27a79944794772c8423a4afd985f |
| .orchestration/handoffs/BACKEND-OCR-001-03-schema-apply-preparation-20261018-01.md | 3722 | 503c6cbb0316579336e78d195ad3046186b6365e0d9ecd8927b4314159fd1686 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/apply.ps1 | 5695 | 5dc251749419fb2279b2d986b157d32e109e57502c30f96dc9e2d0ceafb2e6ba |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/apply_schema.py | 15000 | ec45c34545a137f78224356c8459d194467add2decb772cf8ad956c503497492 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/env.py | 1528 | 48a6627b4359d64774db981f08438ff6b7df762bf32f7af032105a057d2f49af |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/alembic-isolated.ini | 256 | 86416a694fcacc23c379437f4f48c7d44d2e2ed2bed57bf84b0aae88ac454f91 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/fresh-guard.sql | 9379 | 2a6584e4d98e3dbc39c537068b30d3a2365efa03ae19505d9bbe90eee87e98c4 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/verify.sql | 7072 | 8434956115584218acf9f818a34a59d65259f5270dffeadc590ed784758ed98d |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/owned-child.ps1 | 3134 | 6642fd0edb60dcf9f708717078ad0408e7575e8938c1bcb0e3f22137c9be2504 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/policy.ps1 | 11745 | e6dd915b48da14417bfe1b69e8cb47d949e72377c7ebd41d98506f7e9476d1ee |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/input-pins.json | 12698 | a74f4c03b8cf10a976814da6c8fb802045a08b69221bcacd45718ccecda34c98 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/test-pure.ps1 | 15082 | 4e0a612232d1e15a9930996c868ee71e28e79baec18dbe76ee3753d8b893f2f6 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/README.md | 12528 | b3ad9b18aa770ee9f72539ba6c9051552290e4e787d34c3e18c89b8269b3921b |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/owner-report.md | 15507 | 55003c352ead31a8bb35331fe1da0fa6a77beaf9dd1d8ca602902215e26d584c |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/owner-handoff.md | 4673 | b85569c73119d1ee97c00ee6320fa6c97f7025b784c89e94fedb146558886bb7 |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/source-revision-02/snapshot-pins.json | 1487 | f3e56835da35ce0573908f44d2de9a19f54b3c7e75787b54e14d51a79ec69d1e |
| .orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/pure-run-03-APL01.json | 266 | f963e3679eb10ed555b16c92ee82701cfeeaf8b6548528025074bc788b9bb8fe |

