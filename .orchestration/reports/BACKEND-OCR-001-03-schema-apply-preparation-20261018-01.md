# BACKEND-OCR-001 existing03 — APL-01 source correction, revision03

2026-10-18 Asia/Seoul. OWNER_CORRECTION_COMPLETE_PENDING_08_DELTA_REVIEW.
Runtime/DDL activation=false, actual schema-apply runs=0. High/requested
gpt-6.1-sol/high; actual unverified. Branch/commit null/not queried.
Root C:/Dev/qa-visual-automation, confirmed current working directory544b19.

## Authority and review intake

4db79b/exit0 whole-read live AGENTS/role03 and PM-schema-apply-APL01-correction-20261018-01.md,
3249 bytes/SHA256 e2c220b6e374a7481d86e787e2f4a7a5411bfc8d55da529a48a15d1407c7a6c0.
b6eafd/exit0 whole-read and matched08 review pair:
report20061/759b766892ef053c782ea35436e060e2a0b6d2dd01d469651161808c43aa8d7e;
handoff5859/3e0df07ce2f5dcd9f26b8c115742f5878206a7925eccf9f870d300eb92b7d6e6.
Verdict CHANGES_REQUESTED/APL-01[P1], NOT_ELIGIBLE_FOR_RUNTIME was respected;
no attempt was made to reproduce the fault against a DB.

APL-01 was a static source mismatch: prior verify.sql required plpgsql for all8
functions, but immutable0004 declares numeric rounding LANGUAGE SQL. It was
not an observed migration/rollback failure. The corrected own source/pure result
below is pending08 delta review, not formal closure/acceptance or DDL permission.

## Exact correction

verify.sql expected_functions now binds signature, return_type, language_name
per row. The active predicate is l.lanname=e.language_name. This preserves
count8, exact public function identity lookup, namespace2200, prokind f and
return-type checks, rather than dropping the language test.

| Exact public identity | Return | Expected language |
| --- | --- | --- |
| phase3_valid_polygon(jsonb,integer,integer) | boolean | plpgsql |
| phase3_reject_mutation() | trigger | plpgsql |
| phase3_guard_run() | trigger | plpgsql |
| phase3_guard_job() | trigger | plpgsql |
| phase3_guard_attempt() | trigger | plpgsql |
| phase3_round_half_even_6(numeric) | numeric | sql |
| phase3_guard_item_insert() | trigger | plpgsql |
| phase3_check_lifecycle() | trigger | plpgsql |

New test-function-language-pure.ps1 independently extracts exactly8 declarations
from original0004's pinned raw DDL literal, converts argument names to type-only
identities, reads return/language headers with RETURNS-before-LANGUAGE and
normalizes original uppercase SQL to sql. Entire $$ bodies are consumed; internal
semicolons/downgrade signatures/trigger calls do not become declarations.
Unsupported declaration shape fails the bounded extractor. It is not a general
SQL/Python parser or a database execution test.

The corrected expected CTE is compared to that original-source mapping, then
active SQL token sequences retain language/identity/namespace/kind/return/count
predicates. SQL comments are skipped and quoted strings are single tokens,
so an appended comment/string cannot replace a removed active check.
The broader test-pure.ps1 has a source hook for this regression; it was parsed,
not executed in this correction. README documents the1sql/7plpgsql requirement,
scope, command and remaining limits.

Runtime implementation changes are limited to verify.sql and the wrapper's
manifest-hash literal. apply_schema.py, env.py, alembic-isolated.ini,
fresh-guard.sql, owned-child.ps1 and policy.ps1 remain byte-identical to rev02.
No transaction/guard/commit/rollback/cache/secret behavior was changed.
All original0001-0004 remain unchanged; no0005, model or old env edits.

## Rev02 preservation and historical tests

Before editing, c6a4e5/exit0 matched all68 inherited noncredential runtime pins
and exact own rev02 pair. Preserved all11 packet files plus own report/handoff
as13 historical artifacts in own evidence/source-revision-02/.
snapshot-pins.json1487/SHA256
f3e56835da35ce0573908f44d2de9a19f54b3c7e75787b54e14d51a79ec69d1e
binds those copies; final7c021f reconfirmed all13.

Historical own rev02 report15507/55003c352ead31a8bb35331fe1da0fa6a77beaf9dd1d8ca602902215e26d584c
is preserved as source-revision-02/owner-report.md; handoff4673/
b85569c73119d1ee97c00ee6320fa6c97f7025b784c89e94fedb146558886bb7
as source-revision-02/owner-handoff.md. This current pair supersedes them for
APL-01 submission only; prior descriptions/pins remain historical.

Prior pure-run-01.json208/3103aa71f2ab03ad1ce18457ca6022acf7875d6b472f0d2467f6baff58297a7d
(282PASS) and pure-run-02.json208/294519fd1d48c9cbc6cc9fd49bd466ef1a586773faeb764a5e8b33a1d1a7f9fe
(290PASS) were unchanged. They did not cover the language mismatch, are not
relabeled as current-revision coverage, and were not rerun. Earlier rev01/cache
snapshots and accepted DB/auth/observation receipts/consumed claims are retained.

## Current actual validation — one focused run

Existing pinned PS7, cwd C:/Dev/qa-visual-automation,869545/exit0,
wall0.4618801s, one invocation on corrected fixed revision03/purpose:

    & 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/test-function-language-pure.ps1'

Actual outer command captured that result and saved a new CreateNew/flushed
pure-run-03-APL01.json266/SHA256
f963e3679eb10ed555b16c92ee82701cfeeaf8b6548528025074bc788b9bb8fe.
Result:56 assertions PASS/0FAIL; extracted original8/expected8, sql1/plpgsql7.
No second related run was needed. This is not an unchanged rev02 third replay
or new runtime grant. This focused test does not load the credential helper,
Backend/Python/app/Settings/driver, or invoke another process.

Executed cases: correct source mapping; row-order independence; each of8 exact
tuples exists and rejects its independently wrong language; global-plpgsql
regression; SQL/plpgsql swap preserving totals but changing identities; wrong
argument signature/return; duplicate/missing/extra row; removal of each active
language/identity/namespace/kind/return/count predicate, including comment/string
attempts to restore it; original0004 hash and exact1/7 distribution/rounding SQL;
PS parsing of new focused test and changed broader suite; one verification
statement text. These are source/lexical/pure checks, not executed SQL semantics.
The existing broad290-case suite and a combined new broad suite are NOT_RUN here.

Read-only coverage helper01a14ded-06b0-7733-9dfe-5f09261f6a15(Mendel),
high/requested sol/high actualunverified, completed/closed/no edits/tests/runtime.
Its disjoint counterexample recommendations included identity-preserving count
swaps, removed predicates, comment/string traps and source-header grammar.
Main implemented and ran the correction; helper is not Reviewer08 approval.

## Current exact source pins

All12 files below under
C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/.

| File | Bytes | SHA256 |
| --- | ---: | --- |
| apply.ps1 | 5695 | a5984c018f9067bed415f9cbfd7968b645367f65f5986b0cd5fd0e2a314c8e40 |
| apply_schema.py | 15000 | ec45c34545a137f78224356c8459d194467add2decb772cf8ad956c503497492 |
| env.py | 1528 | 48a6627b4359d64774db981f08438ff6b7df762bf32f7af032105a057d2f49af |
| alembic-isolated.ini | 256 | 86416a694fcacc23c379437f4f48c7d44d2e2ed2bed57bf84b0aae88ac454f91 |
| fresh-guard.sql | 9379 | 2a6584e4d98e3dbc39c537068b30d3a2365efa03ae19505d9bbe90eee87e98c4 |
| verify.sql | 7168 | d2fc699cd351a501515bc277d96ba75f394c23c61239a362e87a13c3f5242303 |
| owned-child.ps1 | 3134 | 6642fd0edb60dcf9f708717078ad0408e7575e8938c1bcb0e3f22137c9be2504 |
| policy.ps1 | 11745 | e6dd915b48da14417bfe1b69e8cb47d949e72377c7ebd41d98506f7e9476d1ee |
| input-pins.json | 13310 | 4563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b |
| test-pure.ps1 | 15252 | ac62ddd09ccffdacfefc11468980b3d940fe9c68e3d4c8d2219fc22d8ec78ea0 |
| test-function-language-pure.ps1 | 9215 | 04180cb8ccf1ac0ffcffc90317f1494179b5fdfce3d03024e2dc5a64cffbd7dd |
| README.md | 14360 | 02d9e23adece36fc969ea73e8244c7928fbdb4aab6b16dc99b0549cc425ff9f0 |

a3845a updated only owned verify.sql pin, appended PM correction/08 review pair
authority pins (68→71), and rebound entry hash. No unrelated/nonowned repinning.
7c021f/exit0: all71 manifest inputs MATCH;13 rev02 copies MATCH; six other runtime
files identical; entry differs from rev02 only in manifest hash; original4 pins
still MATCH. verify.sql remains1statement/19lexicalSELECT tokens/9boolean outputs.
Runtime claim/result both absent. No source changed after the focused run.
Manifest contains nonsecret source/receipt pins, never a credential-file hash.

## Runtime contract retained, NOT_RUN boundaries and next owner

Proposed entry, NOT_RUN/NOT_ELIGIBLE pending corrected independent approval and
separate PM exact activation:

    & 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'

The existing contract is unchanged: one5434logicalconnection; initial dialect
metadata queries before owned root; same-root cooperative advisory lock/fresh
22flag guard before any DDL; dedicated explicitconnection environment/literal0004
using original4files;9flag PRECOMMIT_ONLY minimal verification of revision0004,
19app+versiontables/8functions/18triggers/selectedconstraints; mark commit attempt
before owned root call; confirmed commit distinct from acceptance/close/publication;
unknown COMMIT never inferred rolled back or automatically retried.
public-first write search path, exacttarget/secret/nonce/claim/process gates,
512cursorbudget/connect5s/statement5s/lock1s/idle5s/owned90s+3s remain.
These are not a universal DDL lock, builtin-integrity proof or hard-total/
server/descendant guarantee. Single-owner/cooperating-writer assumption persists.

NOT_RUN: actual new SQL parser/plans/catalog/migration/transaction/rollback/
commit/close behavior, Python syntax/import/cache-loader/Settings/driver ABI,
DPAPI/credential read/hash/decrypt/metadata access, owned child/DB/query/Docker,
original destructive fixtures, API/OCR/fullQ0/product. Source mapping conformance
is the only current targeted PASS; it is not migration success or formal08 closure.

No shared4/other-role edits/new chat/duplicate task, installation/deletion/cache
cleanup/securityACL/account/commit/push/deploy/old5433/storage/local/rootCompose/
DB reset/migration action. Original data and consumed history remain preserved.
Runtime activation=false/actual apply0, baseline_verified=false/system_integrity
UNVERIFIED scope remains. No permission failure/bypass/retry or user approval
question occurred. Next: PM intake corrected exactpair→existing08 delta review→
only after independent eligibility, separate PM exact runtime activation.
Delivery success does not imply independent acceptance or execution.