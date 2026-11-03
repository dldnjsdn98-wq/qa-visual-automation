# BACKEND-OCR-001 existing03 — actual revision03 schema apply

2026-10-18 Asia/Seoul. ACTUAL_COMMITTED_PRECOMMIT_VERIFIED_PENDING_08_RESULT_REVIEW.
Owner execution complete; independent actual-result acceptance is pending.
Difficulty medium/requested gpt-6.1-sol/medium, actual unverified. Existing high
implementation/review model history is unchanged. Branch/commit null/not queried.
Root C:/Dev/qa-visual-automation. No helper/new chat/duplicate runtime.

## Authority and unchanged admission

8965aa/exit0 whole-read live AGENTS/03prompt and exact PM-schema-apply-rev03-exact-activation-20261018-01.md:
3488 bytes/SHA256 6ee676d399d1b91ab6aab27cb1713f0523930e9137489371ed73f615af7445b1.
PM adopted scoped rev03 source/command approval and closed APL-01 for this exact
revision, then explicitly activated ONE reviewed apply invocation under the
existing isolated development DB/autonomous development/test authority.

93d9b4/exit0 whole-read independent rev03 delta report/handoff. Both hashes
matched at preflight: report17431/SHA256
1e7bcf18892a47eb0ba04a84847e8a01376db192ac7aae4fa4be9f2b4285f0ab;
handoff4567/8d4f1375fe62fee17a5d9fbc948e83054d0110c1f80d8eb1f22ac165ac18b98c.
That source approval was not substituted for actual execution evidence.

803021/exit0 preflight: current executable exactly the reviewed existing PS7
C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe,
current cwd project root/PS7; entry/manifest/review pair match;105 unique
noncredential pins MATCH(71manifest+34review supplementals), full ancestors
nonreparse. Original four revision files present, only allowed normal cache
directory; new claim/result and UNUSED-BYTECODE-CACHE absent. No source change,
repin, credential inspection/metadata/hash/decrypt or preliminary import/query.
Built-in runtime admission guards also remained in the reviewed entry.

Entry5695/SHA256 a5984c018f9067bed415f9cbfd7968b645367f65f5986b0cd5fd0e2a314c8e40;
manifest13310/4563d612b6c8145009a2121bae1b298ea5a0bfe50b3e9b460cca38e5dd9fd00b;
verify7168/d2fc699cd351a501515bc277d96ba75f394c23c61239a362e87a13c3f5242303.
Pinned preparation/review/source documents were not edited during this task.

## Exact command and completed output

One invocation, d48083, existing fixed PS7/current project root:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/schema-apply-20261018-01/apply.ps1'
```

Tool exit0, wall5.2948537s; no running session returned/poll/retry/second launch.
One canonical sanitized parent JSON, wrapper_exit0:
COMMIT_CONFIRMED_PRECOMMIT_SCHEMA_VERIFIED / database_outcome=COMMITTED.
Claim_created=true, no_retry=true. Apply noncec9e2416d56084c0e9fb2428c7d67eeac,
historical DB noncec85d2ff4075a401a99823b6cd657459e, targetISOLATED_5434,
literal revision0004_phase3_ocr_verification.
baseline_verified=false/system_integrity=UNVERIFIED,
ddl_scope=FRESH_ISOLATED_SCHEMA_ONLY. No pristine-system/fullPhase/product claim.

The reviewed helper performed the authorized in-invocation credential transfer
to the one fixed Python-I-S-B child. No credential was separately read/hashed/
decrypted/printed/transferred manually. No raw URL/DSN/error/user data/object-name
list/definitions or library logs were emitted. Saved receipt/claim hashes below
are nonsecret evidence artifacts, not credential hashes.

| Actual boundary/counter | Observed |
| --- | --- |
| owned process attempted / started | 1 / true |
| native_exit / wrapper_exit / tool exit | 0 / 0 / 0 |
| parent_exit_confirmed / streams_drained | true / true |
| failed / timed_out / output_limit / cleanup_failed | false / false / false / false |
| cancel_requests | 0 |
| stdout_chars_capped / stderr_chars_capped | 1407 / 0 |
| owned elapsed_ms | 4589 |
| descendant_termination | UNKNOWN |
| child stage | COMPLETE |
| connect_attempts | 1 |
| execute_attempts | 50 |
| upgrade_attempts / commit_attempts / rollback_attempts | 1 / 1 / 0 |
| graph_confirmed / password_used / identity_confirmed | true / true / true |
| transaction_started / advisory_lock / guard_confirmed | true / true / true |
| upgrade_completed / verification_passed / commit_confirmed | true / true / true |
| rollback_confirmed | false |
| connection_closed / close_failed / contract_violation | true / false / false |

50 is CountedCursor.execute API attempts across dialect startup, advisory/guard,
Alembic introspection/DDL/version work and precommit verification; it is not50
SELECTs,50DDL statements or a full wire-message count. A raw DDL block can contain
multiple statements in one execute. The three explicit application checks were
one advisory statement, one fresh-guard statement and one verification statement,
not a three-query-total claim. Implicit BEGIN/COMMIT/startup driver operations
are not counted as cursor API calls. rollback_attempts0 is owned recovery count,
not an assertion that dialect startup made no earlier rollback.

## Actual fresh guard and precommit verification

The same owned connection/root fresh guard completed before upgrade. All eleven
required flags were true; all eleven presence/ambiguity flags were false:

| Required true | Presence/ambiguity false |
| --- | --- |
| identity_ok | version_present |
| server_profile_ok | relations_present |
| encoding_ok | routines_present |
| search_path_ok | types_present |
| write_mode_ok | namespace_extras_present |
| timeouts_ok | unexpected_schemas_present |
| default_namespaces_ok | extensions_ambiguous |
| public_owner_ok | languages_ambiguous |
| plpgsql_ok | global_objects_present |
| core_functions_ok | normal_oid_objects_present |
| create_privileges_ok | normal_dependencies_present |

Target is the reviewed127.0.0.1:5434/qa_visual_proto_isolated/qa_visual route,
public-first write profile. Guard evidence is from this owned transaction, not
the historical read-only observation. Only original0001→0004 was requested.
No app data seeding or destructive backend fixture was used.

| Precommit verification flag | Observed |
| --- | --- |
| revision_ok | true |
| tables_ok | true |
| relation_kinds_ok | true |
| functions_ok | true |
| triggers_ok | true |
| key_fks_ok | true |
| constraints_ok | true |
| namespaces_ok | true |
| target_profile_ok | true |

These confirm the reviewed minimal predicates before commit: literal0004/one
version row, exact19application tables+version table,8function identities/returns/
kind/namespace/per-identity language(sql1/plpgsql7),18trigger identities/events/
enabled/deferred states, selected FK and screenshot/constraint/profile checks.
They do not prove complete column/index/function-body/FK-column/trigger behavior
or ORM/schema parity. Root commit then returned successfully and connection close
was confirmed. Verification is PRECOMMIT_ONLY; no independent postcommit query
or second connection was launched.

## Durable evidence and post-execution seal

bd06e3/exit0 only read new sanitized parent receipt/nonsecret claim and fixed
input files. Saved nonce/claim literal/outcome/scope fields and22/9 flag counts
match. All105 noncredential pins plus review pair remain unchanged after runtime;
UNUSED-BYTECODE-CACHE remains absent. No extra query/runtime/credential access.

Under C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-schema-apply-20261018-01/:

| Saved artifact | Bytes | SHA256 |
| --- | ---: | --- |
| schema-apply-result.json | 1979 | d541b061c936c05b1d5e41dd6f7a7f8114979d0479e1ee90e4e4164858d5d67f |
| schema-apply.claim | 58 | c51a566647c58c6f43697b671fd13ebac87b6609f4bd977fb6baec05fbcaa5c6 |

Receipt is successfully published CreateNew output, not transient stdout only.
Claim is consumed and preserved; no reset/rename/reuse/replay. No timeout,
cancellation, close/publication uncertainty or contract failure was observed.
Unknown descendant_termination is retained without claiming global termination.
The committed fact is the reviewed root commit return, not process exit alone.

## Actual validation versus remaining limits

This exact selected Python/Settings/driver/graph/dedicated-env/migration/guard/
verification/root-commit/close path completed successfully in this invocation.
This supplies actual execution evidence for this exact corrected SQL/target and
transaction path. No historical NOT_RUN/source/PURE verdict is retroactively
changed into success; APL-01rev02 finding and all earlier snapshots remain.
No new pure/pytest/regression suite was needed or run under this activation.

NOT_RUN: separate postcommit verification or live reread; rollback/unknown-commit/
timeout/close-failure recovery paths in real DB; full schema/ORM/trigger/API/OCR/
product/fullQ0/Phase acceptance. Current physical-container/builtin/low-OID/ACL/
security integrity, hostile concurrent writers and continuous liveness are not
attested. Cooperative advisory lock/single-owner assumption is not a global DDL
lock. Selected process/query bounds are finite targets, not universal OS/server/
descendant termination guarantees. No additional manual diagnostic query or
rollback/repair was used to broaden evidence.

Runtime created only exact new claim/result and performed the approved isolated
schema transaction. Owner adds only NEW actual report/handoff. All pinned source/
preparation/review documents/shared4/old claims/credentials/resources/original
0001–0004 retained. No old5433/storage/local/rootCompose changes, schema reset/
downgrade/stamp/create_all/new0005, app/API/OCR, install/Docker/restart/host query,
deletion/securityACL/account/Git commit/push/deploy/new chat/duplicate helper.
No permission block/workaround, rerun or routine approval question occurred.

Next: PM intake exact actualpair→existing08 independent result review→PM adoption.
Owner completion/message delivery does not itself grant result acceptance,
future execution or product/Phase3/fullQ0 acceptance.
