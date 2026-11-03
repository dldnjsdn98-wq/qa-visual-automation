# BACKEND-OCR-001 existing03 — host authentication preparation

2026-10-18 Asia/Seoul. SOURCE/PURE ONLY / READY_FOR_INDEPENDENT08_REVIEW. High: credential transfer, existing Backend Settings/driver, target/failure/privacy boundaries; requested gpt-6.1-sol/high, actual unverified. Actual host authenticated connection remains NOT_TESTED. No new start/restart/decryption/child/DB execution is activated by this submission.

## Authority and explicit preparation inputs

3868e9 whole-read PM-isolated-db-result-adoption-host-auth-preparation-20261018-01.md, pyproject/liveAGENTS and accepted credential helper source. PM records whole independent actual-start pair/pin adoption as ACCEPTED_ACTUAL_ISOLATED_DB_START_RESULT_ONLY. That adoption is reused, not another completed review. Initial guessed backend/app/core/config.py did not exist; f7cb9b scoped backend filename lookup identified actual backend/app/config.py/db.py. Missing guessed path is not a runtime environment deficiency. c7856f read actual Settings/db/package-init/psycopg loader sources; bf5388 read saved used_password/hostaddr interfaces. No app/dependency import.

Existing Settings defaults port5433/root .env/storage/local; db.py constructs an engine on import. New check therefore loads ONLY exact config.py through a private origin-checked spec, never db.py/get_settings/app startup. All six settings values are explicit and _env_file=None/_secrets_dir=None; no fallback defaults or cached settings. SQLAlchemy database_url is validated by individual fields and never stringified/repr/logged.

New owned source backend/dev/isolated-db/host-auth-20261018-01/: check.ps1, check_host_auth.py, policy.ps1, owned-child.ps1, input-pins.json, README. New evidence/test packet .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/ plus matching own pair. Shared4/product/old source untouched. OUT-01 addressed ONLY in the new strict single-output path; sealed successful start script/claims/credential preserved.

## Existing runtime/driver availability — metadata, not imports

f7cb9b/ebec2b inspected only explicit .venv/pyvenv.cfg, interpreter/package entry/metadata and selected native-package files. pyvenv version3.12.10/include-system-site-packages=false; saved distribution metadata psycopg3.3.5/psycopg-binary3.3.5/pydantic-settings2.15.0/SQLAlchemy2.0.52. Required local files exist and stated Requires-Python supports3.12. pyproject requires3.12 and psycopg[binary]/pydantic-settings/SQLAlchemy. No Python --version/import/probe, install, global host/package inventory or alternate runtime.

| Explicit local runtime surface | Bytes | SHA256 |
| --- | ---: | --- |
| .venv/Scripts/python.exe | 274424 | 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14 |
| .venv/pyvenv.cfg (no user base-interpreter path echoed) | 319 | 105b80924da90a9db4628d1ee6a6e7cf3518243aca2c39d2301db9aa6a93d1ca |
| backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| psycopg_binary/pq.cp312-win_amd64.pyd under site-packages | 238592 | 1141d1a9dbd40cbfa2be83f4d9a42c19a634c107b04faf63d54e8f9a51fda5f8 |
| psycopg_binary.libs/libpq-97bb14fd52b34626d924eb73630ba725.dll | 334848 | 5f082128167a5c9985ee13e4473b1a732bb31b25db925570593377c87c069b7d |
| pydantic_core/_pydantic_core.cp312-win_amd64.pyd | 5157888 | 28fd1266fb9946fe61775505a13c0bf803f6932b51b306a0032687393d9a558b |

28 exact source/runtime/reference pins are stored in input-pins.json, including selected package entrypoints/metadata, existing reviewed policy/local-files/credentials helpers, adopted start receipt/claim, ignore and current PS7. No ciphertext pin/hash. These are explicit surfaces, not exhaustive transitive stdlib/DLL/import-environment qualification. Virtualenv base runtime/package import/ABI compatibility remains UNKNOWN until the gated child runs. No concrete installation requirement is established by these successful file reads.

## Future exact command and target — NOT_RUN

After08 changed-source/command/secret review and PM exact activation only, existing pinned PS7/cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check.ps1'
```

Sole child argument vector, no password or DSN:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check_host_auth.py
```

Only127.0.0.1:5434 / qa_visual_proto_isolated / qa_visual with the adopted credential. Successful start receipt9219/SHA2562f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784, db nonce c85d2ff4075a401a99823b6cd657459e and container ID3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506 bound before credential use. This binds historical association, not current container liveness or physical identity; no new Docker query.

New host-auth.claim/CreateNew/fresh check nonce is marked consumed immediately after exclusive Open, before write/flush. Claim/result collision, changed inputs or metadata stops without overwrite/repin/fallback. Claim precedes actual DPAPI decryption/child launch. One child/one logical connect/one explicit read-only SQL statement max; no retry/overlap on timeout, missing receipt or uncertain exit. Old start/read claims are never reused/reset.

Child environment starts with only nine Windows/system keys; unrelated API secrets, libpq PG*, Python/.pth selectors, alternate driver/DSN/protocol variables are removed. Then fixed check/db nonce controls and reviewed Set-IsolatedBackendEnvironment fill six explicit keys directly on that child PSI. No parent environment modification, secret argv/console/map/exception/URL output. Runtime helper decrypts only the existing ignored CurrentUser file and requires successful matching receipt. Setter is reused unchanged; no actual decryption/transfer here.

-I -S -B avoids user path/site/.pth/bytecode effects. Child manually adds only fixed .venv site-packages and checks actual3.12.10/isolated/no-site/no-bytecode mode. It loads exact existing Settings source, not Backend package/engine startup; confirms postgresql+psycopg URL fields/password internally. PSYCOPG_IMPL=binary forces the observed existing binary driver, no native-system-libpq fallback.

## Bounded connection/query and assertions

psycopg.connect called once with individual validated Settings URL fields, hostaddr127.0.0.1, host5434, explicit db/user/password, connect_timeout5, UTF8, autocommit=True, passfile=os.devnull, sslmode/gssencmode/channel_binding disabled for the local development endpoint. Startup session options fix default_transaction_read_only=on, statement_timeout5000, lock_timeout1000, idle_in_transaction_session_timeout5000/timezoneUTC. These are connection/session parameters, not persistent server/account/ACL changes.

Client conn.info.hostaddr/port must equal127.0.0.1/5434 and libpq used_password must be true before querying. One constant SQL:

```sql
SELECT 1, current_database(), current_user, inet_server_port(),
       current_setting('transaction_read_only') = 'on',
       current_setting('statement_timeout') = '5s',
       current_setting('lock_timeout') = '1s'
```

Require exact tuple1/qa_visual_proto_isolated/qa_visual/server5432/true/true/true, then successful close. Server5432 is expected behind host5434. No application engine/pool/migration/table/write/server startup/API/OCR. Password-use indication verifies use of a password, not a particular SCRAM/HBA mechanism, unique physical container or full transport security. One explicit SQL is not a claim about the number of authentication/wire protocol messages.

## Privacy, output, failure and termination contract

Child output has exactly13 fixed/allowlisted keys: schema_version/check_run/db_run/status/connect_attempts/query_attempts/connection_closed/readonly_confirmed/identity_confirmed/password_used/close_failed/driver/target. No row, exception, URL, credential, settings or arbitrary token echoed; invalid check nonce becomes fixed UNVERIFIED. Python libraries' standard output/error is discarded, not accumulated; native-extension writes may escape Python redirection, so parent still continuously captures both streams without relaying raw data.

Parent strict JSON parser rejects duplicate/unknown/changed-case keys, extra documents/prefix (including OUT-01), stderr, wrong scalar types/non0or1 counts, target/run mismatch and contradictory exit/status/close/count assertions. Accepted success requires childnative0, expected success enum/counts1+1, password+identity+readonly+close true, close_failedfalse, AND parent/drain/cleanup confirmation. Fixed childnative2 failure enums are reported as STOP_CHILD_REPORTED_FAILURE, not a diagnosed root cause. Other/incomplete/conflicting output is STOP_UNKNOWN. No raw buffers attached to result; only fixed safe projection/process metadata.

Owned child512-char readers, retained4096/saturating4097 per stream;20s monitor, one owned-parent Kill and3000ms wait. Final wait/exit/drain/secret PSI removal/disposal/clock flags precede classification. No process enumeration/tree kill/alternate child or unconditional retry. Pending reads/descendants/OS calls/server cancellation/global hard-total termination remain UNKNOWN; partial SELECT/close after timeout is not success or permission to overlap.

New parent writes ONE canonical sanitized JSON (wrapper_exit included), no exit marker/task return. host-auth-result.json CreateNew; publication failure produces STOP_RECEIPT_UNCERTAIN/exit4, not durable acceptance. Parent claim/result remain consumed/preserved on errors. Old OUT-01 source and evidence untouched. Same-user/Docker-admin/immutable-memory and non-atomic input-locking limitations remain; no credential/security boundary sandbox claim.

## Actual pure verification

**b72b07/exit0: ONE fixed-source cycle1, PS7.6.5, PASS69/69.** Three new PS source scripts and accepted pure-setter source parsed zero-error (4). Test extracts ONLY three new pure parent functions and the unchanged accepted Set-IsolatedBackendValues function, never loads runtime/decryption/owned-child helpers. Existing old suites not rerun. Python checker is static text only: Python syntax/parser/import/runtime NOT_RUN, not represented as passed.

Actual test invocation inside the source-pin/result driver:

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/test-host-auth-policy.ps1'
```

69 cases cover complete success, all missing success assertions, schema/target/run/type/null/extra/duplicate-key/secret/prefix/multiple-JSON rejection, OUT-01 regression, exit/result contradictions,10 allowlisted failure stages, incomplete/timeout/cleanup/overflow/count/cancel states, null reply, reviewed child setter+system-only env controls, PGHOSTADDR/DSN/default5433/missing password/storage/default/alternate-driver rejection and no output from setters. Static checks bind one psycopg connect/one execute, explicit Settings/no .env/db.py import, read-only/timeouts/password-use/close and new single JSON output. Secret values are synthetic sentinels/dummy43char string only. Python/DPAPI/process/DB semantics are not dynamically verified by these cases.

Support Russell01a14d87-c1bc-7791-a9e8-838246f3edaf requested gpt-6.1-sol/high actual unverified, supplied disjoint read-only counterexample analysis, completed/closed with no writes/import/test/runtime. Incorporated explicit all-field Settings/origin/skip-site, system-env allowlist/libpq suppression, individual URL fields, host-vs-server ports, read-only/effective timeouts, close/failure/output/receipt guarantees. Not formal08 review or duplicate implementation.

## Exact new packet pins

c9c12b verified all28 manifest entries unchanged, six named adopted-start inputs unchanged, new auth markers absent. Source paths below relative to backend/dev/isolated-db/host-auth-20261018-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| check.ps1 | 4944 | d86925ee7548090d5b5b2efb452625190d8843c0f731e3824ed25a7d224362c4 |
| check_host_auth.py | 7266 | b75f874213abdfc0ea4390405a5ffe98157d7dfabd052e8bd021028589882ddc |
| policy.ps1 | 6842 | c4ce2719e593e274b2e0738555a1aad086d97babec37382e74adb05956678be3 |
| owned-child.ps1 | 3131 | 8275d94af40ddf9a63e5c7428e73ff149c6aaa950e44d600e3d9aafb99aca2de |
| input-pins.json (28 bindings) | 5150 | c6bf04110baa23ce92768e72aa1ad998ff6d0d484fcf2e2dcaba8cfeba767a02 |
| README.md | 5524 | 9cfa1dd3464480785406e8ba69d3c36f558dde54b94d1aa131a2e0a729659172 |

Evidence paths relative to .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| test-host-auth-policy.ps1 | 9847 | 618723d0cfa9bd57a73d9917f2a29c0a57421fffc067642e902e51a853e44c3b |
| pure-results.json | 6260 | 4917f52c722b17bebb3b15f4c1d3808a1b2321a79693add98691bbdade950bfb |

Authority handoff3459/SHA25690d41dddd8e8baceb06a6e85b60701cb61bcef2e1aeba3e8ad5c43efb4f89bfe. Existing start main8920/db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 and reused policy/local-files/credentials hashes match previous acceptance; old claim58/638eed1cb55afafcae3a48804d80f2420cff6c4ce807be575988b58904865b66 and receipt9219/2f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784 unchanged. Credential Get-Item metadata ONLY: exists712bytes, content not read/hashed/decrypted. No secret generated/replaced.

## NOT_RUN and next owner

New host-auth.claim/result absent; new parent/child invocation, Python syntax/import/dependency probe, actual Settings/driver, DPAPI/decryption/transfer, child/process/TCP/DB/SQL, Docker query/create/restart/reuse, install/download/pull/build, API/migration/OCR/server startup, existing DB write/reset/security/ACL/account modification, deletion/commit/push/deploy: NOT_RUN0. No actual permission denial, alternate runtime or unchanged-source retry. No implementation/test edits after69PASS.

Current DB liveness not queried or assumed. Runtime compatibility and host authentication remain UNKNOWN/NOT_TESTED; no real environment deficiency established from these file reads. If gated execution fails, preserve/report exact fixed bounded failure, do not install or repair opportunistically. Source/pure review→PM exact activation→03 one check→08 actual-result review. Shared4 PM only; Phase1/2/Phase3/fullQ0/product histories unchanged. Own final readback/seal/delivery are evidenced subsequently, not prospective acceptance.
