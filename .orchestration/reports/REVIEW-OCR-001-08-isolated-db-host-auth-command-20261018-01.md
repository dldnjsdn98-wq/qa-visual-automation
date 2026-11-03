# REVIEW-OCR-001 existing08 — host-auth source and exact command

2026-10-18 Asia/Seoul. C:/Dev/qa-visual-automation. **ACCEPTED_SOURCE_PURE_ONLY / APPROVED_FOR_ONE_HOST_AUTH_CHECK_AFTER_PM_EXACT_ACTIVATION**; blocking findings []. HIGH/requested gpt-6.1-sol/high, actual unverified. Review only: execution_activated=false, actual host authentication NOT_TESTED, current DB liveness UNKNOWN. This verdict makes the fixed packet eligible for PM adoption/exact activation; it does NOT itself launch/decrypt/connect or accept runtime success.

Existing08 owns only this NEW report and matching own handoff. Branch/commit null/null; Git NOT_RUN. Adopted DBstart result/source/OUT-01 evidence and consumed start/read claims remain closed and unchanged. No Owner/shared4/product edits or duplicate formal review/helper runtime.

## Scope, authority and exact future entry

Whole-read liveAGENTS,08 role/template, PM-isolated-db-result-adoption-host-auth-preparation-20261018-01.md and Owner report/handoff; inputs independently pinned below. The PM authority adopts prior08 actual-start result and asks for a separate Settings/driver/secret-safe host check, not DB recreation or application startup. Four bounded current shared projections (1d2f8e) independently show adopted DBstart/runs1 and host_auth SOURCE_PURE_SUBMITTED_INDEPENDENT_REVIEW_DISPATCHED, execution_activatedfalse/actual_runs0/hostauthNOT_TESTED. Only those lanes are relied on; PM alone changes shared4.

After PM adopts this scoped verdict, checks fixed input/marker conditions, and explicitly activates existing03, ONE invocation in the existing pinned PS7, cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check.ps1'
```

Parent4944/SHA256 d86925ee7548090d5b5b2efb452625190d8843c0f731e3824ed25a7d224362c4. Manifest5150/c6bf04110baa23ce92768e72aa1ad998ff6d0d484fcf2e2dcaba8cfeba767a02. Parent pins manifest, verifies28 selected source/runtime/reference inputs and fixed current PS7 path, then loads only bound helpers. Parent itself is externally bound by this pair/PM preflight, not recursively self-hashed. No changed-input repin, fallback interpreter, preliminary Docker/provider/port query, install, restart, retry or alternate command.

Exactly one future child argument vector, no password/DSN/URL arguments:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01/check_host_auth.py
```

Input checks/credential metadata/start-receipt binding and new claim/result collision check precede decryption or child launch. Runtime preflight must preserve these guards and exact sources. Missing/changed input or an existing host-auth.claim/result means STOP/preserve, not permission to reset or use a new name. After successful CreateNew Open, check.ps1:39 immediately marks claim_created=true before write/Flush/Dispose; a partial claim consumes the cycle. A reservation is not proof that a child started. Unknown/partial exit or missing receipt never grants overlap/retry.

## Changed-source review

1. **Settings without Backend engine startup.** Python:79–100 manually inserts only the fixed existing .venv site-packages into the -I/-S path and private-origin loads backend/app/config.py as _isolated_backend_settings. Actual config.py is850bytes/pinned; its six defaults include5433/storage/local and its model_config points at root .env, but Python:92–96 supplies ALL six values with _env_file=None/_secrets_dir=None. It never calls get_settings(), imports backend.app.db/app startup or constructs an engine. SQLAlchemy import/URL.create is not application engine creation. URL backend/driver/host/port/database/user/password are checked by fields, never repr/str/logged. backend/app/db.py source separately confirms why importing it would create an engine; that path is absent here.

2. **Explicit routing and local dependency selection.** Child requires runtime3.12.10/isolated/no_site/no-bytecode and exact __file__, fixed site path and PSYCOPG_IMPL=binary. Parent retains only nine named Windows/system environment keys, removing inherited PG*,Python/DSN/alternate-driver/unrelated secret controls before adding check/db nonces and six reviewed values. Child pops the six values and check/db nonce from its own os.environ, refuses any remaining PG* or wrong binary implementation, and refuses target/default/storage/password mismatch. No parent environment mutation. Source host is127.0.0.1 and port5434; fixed hostaddr avoids DNS/service/multiple-host routing, passfile=os.devnull prevents password-file fallback. Pinned psycopg pq loader confirms explicit binary selection fails rather than silently selecting system/native/python libpq.

3. **Credential boundary.** check.ps1:44–46 uses the unchanged reviewed Set-IsolatedBackendEnvironment directly on one child ProcessStartInfo after a new consumed claim. Accepted helper checks local path, success receipt/run and CURRENT_USER_DPAPI association, decrypts only locally, validates43char base64url password and calls pure six-key setter. No secret argv/parentenv/returned map/URL/error/log/print. The parent's own finally and owned-child remove POSTGRES_PASSWORD from PSI; child input environment is popped. Existing ignored .env.credentials.dpapi remains metadata-only for THIS review: Get-Item712bytes, NEVER read/hash/decrypt. .gitignore .env.* excludes it; no Git operation or forced add. Immutable strings/library buffers/child-memory erasure and same-user/Docker-admin access are not secure-isolation guarantees.

4. **One logical connect and read-only assertions.** Python:104–110 marks connect_attempts1 before one psycopg.connect call, supplying validated Settings URL fields, hostaddr127.0.0.1/port5434/db qa_visual_proto_isolated/user qa_visual/password, connect_timeout5/client_encodingUTF8/autocommitTrue. sslmode/gssencmode/channel_binding are explicitly disabled for this approved local development endpoint, not a server/account/ACL/security configuration mutation. Startup options set default_transaction_read_only=on, statement_timeout5000, lock_timeout1000, idle_in_transaction_session_timeout5000/timezoneUTC. No app pool/engine/table/write/schema/migration/startup/API/OCR.

5. **Authentication/identity/close success gates.** Python:113–127 requires client conn.info.hostaddr127.0.0.1/port5434, conn.pgconn.used_password true, then ONE constant cursor.execute of SELECT1/current_database/current_user/serverport/read-only/effective statement+lock timeouts. Exact tuple expected1/qa_visual_proto_isolated/qa_visual/server5432/true/true/true. Host5434 and in-container server5432 are deliberately distinct. The query uses no interpolated data. Successful close and conn.closed true are required in finally; close failure overrides success. Known failure stages are fixed enums, not exception root-cause diagnoses. One logical connect/one explicit SQL does not claim one wire/authentication message or universally no import/library side effects.

6. **Historical association, not current physical identity.** Adopted start receipt hash/run c85d2ff4075a401a99823b6cd657459e and container3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506 are checked BEFORE credential use. Credential/run binding and new check nonce prevent mixing historical inputs/protocol responses. They do NOT reverify current Docker identity/liveness or uniquely prove the same physical volume/container. Future success would establish password-used logical DB identity at the fixed host endpoint, not exact SCRAM/HBA method, container provenance, full transport security or product integration. No Docker lookup is introduced to erase that explicit limit.

## Output privacy and owned process boundary

Python:40–49/130–149 emits only13 known keys with fixed enums/counts/booleans/nonces/driver/target. Libraries' Python stdout/stderr go to discard-only sinks; no exception/object/Settings/URL/row serialization. Native extension writes could bypass that Python redirection, so the parent captures both streams and NEVER relays/persists raw text.

policy.ps1:25–74 independently requires typed owned transport fields, attempted1/started/final parent/drains, no failed/timeout/overflow/cleanup/cancel, native0or2, bounded exact length counts and empty stderr. JsonDocument rejects nonobject/multiple-document/prefix/comments/trailing garbage; depth4, exact case-sensitive13-key set rejects duplicates/unknown keys. Fixed schema/run/db/driver/target, exact scalar kinds and0or1 integer tokens are checked before safe projection. Success needs native0/connect1/query1/readonly+identity+password+closedtrue/close_failedfalse. A recognized failure needs native2 and remains nonaccepted STOP_CHILD_REPORTED_FAILURE; its stage is self-reported, not independently diagnosed or permission to connect again. Contradictory/incomplete output becomes STOP_UNKNOWN. Some failure enums can describe broad progress rather than exact chronology; no successful authentication is inferred from them.

owned-child.ps1 uses one owned Process,512char async readers, at most4096 retained chars per stream/saturating4097 counts and20s monitored limit. Overflow/timeout/read fault cannot become success. Finally removes secret PSI, may issue one Kill on only that known parent, waits3000ms, records final exit/disposal/cleanup/elapsed BEFORE policy classification. No process enumeration/tree/global kill. On timeout/death it does not guarantee child descendants, pending async-read termination, server cancellation or confirmed connection-close; all uncertain progress stops without overlap. Synchronous OS/process/DPAPI/import calls and end-to-end duration are not hard-total bounded by20s+3s.

Input hash/path checks are preflight observations, not an atomic locked snapshot across hashing, helper loading, Settings/driver imports and credential use. Same-user filesystem replacement/TOCTOU and unpinned transitive dependencies remain outside this single-owner development check's guarantees. No adversarial same-user sandbox or cryptographic current-container identity is claimed.

check.ps1:53–62 emits ONE canonical sanitized JSON, including wrapper_exit; no exitmarker or unsuppressed managed-task return. Receipt CreateNew failure becomes STOP_RECEIPT_UNCERTAIN/exit4 and cannot support durable success. Old OUT-01 runner/source is untouched. Runtime may still fail to start/import/parse/close; those unknowns are not converted into preparation PASS.

## Evidence, verification and findings

- 4f077d liveAGENTS/role/template/authority read, followed by9bfe46 whole authority/parent/Python and a9c4cc whole new policy/owned/manifest. 006b71 fully rereads08prompt and exact .gitignore; no missing-instruction gap remains. cd0612 whole Ownerpair;583b2b whole README/new test/saved receipt/config/db/accepted credential+localfile sources;cc2211 actual package-loader/interface sources and accepted setter inspected without imports.
- a466c3 independent28 manifest bindings MATCH plus17 named packet/authority/history bindings and3 focused additional references; after removing three overlaps,45 UNIQUE noncredential input pins below. Regular/full-ancestor nonreparse/two identical raw reads; binary inputs hash only, never loaded. Read text sources/manifest/metadata as text, not native/DPAPI execution. Initial2b12d4 reviewer audit joined an absolute manifest path under root twice and failed read-only; helper corrected to explicit rooted-path handling. This was a reviewer audit-path bug, not a product/environment/permission defect and not a runtime retry.
- New host-auth.claim/result and own report/handoff absent at audit. Credential712bytes Get-Item only. Old adopted result pair/start source/claim/receipt unchanged; no reopening/retest.
- Metadata-only pyvenv3.12.10/include-system-site-packagesfalse; saved packageMETADATA psycopg/binary3.3.5, pydantic-settings2.15.0, SQLAlchemy2.0.52 support3.12. Explicit entry/native files present. This establishes no new install requirement. Base runtime/ABI/transitive stdlib/package/DLL closure/PATH import environment remain unqualified until gated execution; manifest deliberately is selected surfaces, not a hermetic runtime proof.
- Direct read of ONLY linked Ownerturn01a14d87-1a17-7cc1-8a7f-ab2ff4744df2, commandExecution exec-d262aa58-0c89-4349-a3b5-d7b757a49293 completed/tool0/untruncated, observes PS7.6.5 and69 pure cases. Exact emitted69-case JSON equals saved6260byte receipt. Test source extracts ONLY3 new pure functions+accepted pure setter and parses4 PS files; Python clauses are string/static checks. Owner69PASS is not reviewer reexecution, Python syntax/import/driver/DPAPI/process/SQL verification.
- Manual data-only case/source review finds no new safety counterexample requiring a second test cycle. No routine suite rerun, new dynamic test or helper task. Owner Russell support is historical disjoint analysis, not this formal acceptance.
- **DOC-01 nonblocking:** Owner report says “hostaddr127.0.0.1, host5434” in one prose sentence. Actual Python:106–107 has host=url.host, hostaddr127.0.0.1, port=url.port and URL port5434 validation. Therefore prose typo, not actual host value/routing defect. README/command/source are unambiguous. Use separate host/port source contract; owner document not edited and no source/test rerun required solely for this wording.
- Blocking findings []; no required source correction. Final ownpair readback/seal and input stability/delivery are subsequent recorded tool evidence, not prospective PASS.

Actual reviewer runtime/child/Python parser/import/driver/DPAPI/decryption/crypto/TCP/DB/SQL/pure-suite executions:0/NOT_RUN. Only read-only source/metadata/hash/data comparisons performed; do not label unexecuted Python/connection functionality verified.

## Runtime eligibility and mandatory handoff conditions

1. PM whole-read/pincheck/adopt this exact pair and activate existing03 once using the command above and unchanged input pins. No routine repeat user approval question is required; no activation is issued by reviewer.
2. Confirm host-auth.claim and host-auth-result.json absent and original start/credential metadata/bindings unchanged through existing runner guards. Preserve all consumed read/start/auth reservations and partial resources; never retry/overlap/reset/rename after uncertain progress.
3. Future actual check is one child/one logical connect5s/one explicit read-only assertion SQL5s; monitored parent20s and owned kill/wait3s are finite targets, not hard OS/global/server guarantees. Do not start application/API/migration, query Docker, recreate DB, install/fallback/repair opportunistically, alter account/ACL/security, delete or push/deploy.
4. Existing03 reports actual invocation/session/exit, strict sanitized parent+child/count/close/password/identity/readonly results and receipt/claim pins WITHOUT secret content/hash or raw output. Preserve unknown failure; no diagnosis by leaking exception. Actual Settings/driver/DPAPI compatibility and live host authentication stay UNKNOWN/NOT_TESTED until that evidence exists and08 independently reviews it before PM adoption.
5. No promotion of Phase1/2/Phase3/fullQ0/product acceptance or reopening of adopted DBstart follows. All prior requested/actual model records and histories preserved.

Acceptance IDs: REVIEW-OCR-001 source/command review of BACKEND-OCR-001.host_auth only. PM is next owner for adoption/exact activation, not reviewer runtime execution. Delivery != PM adoption, activation, actual start or result acceptance.

## Exact input bindings

45 unique pins. Paths relative to C:/Dev/qa-visual-automation except one exact permitted existing PS7 binary. The manifest28 is a subset; no credential content/hash or user base-interpreter path is recorded. Extra driver/db.py references support focused static comparisons, not whole-package qualification.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/host-auth-20261018-01/check.ps1 | 4944 | d86925ee7548090d5b5b2efb452625190d8843c0f731e3824ed25a7d224362c4 |
| backend/dev/isolated-db/host-auth-20261018-01/check_host_auth.py | 7266 | b75f874213abdfc0ea4390405a5ffe98157d7dfabd052e8bd021028589882ddc |
| backend/dev/isolated-db/host-auth-20261018-01/policy.ps1 | 6842 | c4ce2719e593e274b2e0738555a1aad086d97babec37382e74adb05956678be3 |
| backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1 | 3131 | 8275d94af40ddf9a63e5c7428e73ff149c6aaa950e44d600e3d9aafb99aca2de |
| backend/dev/isolated-db/host-auth-20261018-01/input-pins.json | 5150 | c6bf04110baa23ce92768e72aa1ad998ff6d0d484fcf2e2dcaba8cfeba767a02 |
| backend/dev/isolated-db/host-auth-20261018-01/README.md | 5524 | 9cfa1dd3464480785406e8ba69d3c36f558dde54b94d1aa131a2e0a729659172 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/test-host-auth-policy.ps1 | 9847 | 618723d0cfa9bd57a73d9917f2a29c0a57421fffc067642e902e51a853e44c3b |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01/pure-results.json | 6260 | 4917f52c722b17bebb3b15f4c1d3808a1b2321a79693add98691bbdade950bfb |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01.md | 14550 | a302fef13e4116face4e8d3595c746422a3ade9997c13b79b52db253c32eef6c |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-host-auth-20261018-01.md | 3775 | 183b01b2f117aee9440b75c6b4dc9acfcfe5526093487e9be943abd9f32253ff |
| .orchestration/handoffs/PM-isolated-db-result-adoption-host-auth-preparation-20261018-01.md | 3459 | 90d41dddd8e8baceb06a6e85b60701cb61bcef2e1aeba3e8ad5c43efb4f89bfe |
| AGENTS.md | 17925 | e06f3d00ec511ab8952fe11a8056b1aed89eebae594734feb84610eeab69e4d3 |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| backend/dev/isolated-db/start-20261018-01/start.ps1 | 8920 | db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 |
| .orchestration/reports/REVIEW-OCR-001-08-isolated-db-start-result-20261018-01.md | 17297 | a6b49ecccd882ffd6fd2a26905f99c138ce962a8fdcf14309bf93a0e2f755ab5 |
| .orchestration/handoffs/REVIEW-OCR-001-08-isolated-db-start-result-20261018-01.md | 4667 | 415ff7e394ff2dd18c014d7b71fb533fd03934502c98e3502d81d2df85ede4df |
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
| backend/app/db.py | 459 | 0939d944182a656d6274b44439976471a877f61cae8bd9bfdd5cf20a9251bcf4 |
| .venv/Lib/site-packages/psycopg/connection.py | 19666 | 5dfacd2ef35f748c5a60c07c8bf5d6e6a2fa25438ee1794591b4a4e4e70afd7e |
| .venv/Lib/site-packages/psycopg/_connection_base.py | 24435 | c235d3bdab18c7cd9ddefa4104515ba8f4dc031346f2d72d6c44ee98f393f429 |

