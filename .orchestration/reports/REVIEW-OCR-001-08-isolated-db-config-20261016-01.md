# REVIEW-OCR-001-08 — isolated-db-config-20261016-01

## Decision and authority

**ACCEPTED_CONFIG_SOURCE_ONLY; blocking findings [].** This accepts the exact five configuration/example source files as preparation only. It is not complete BACKEND-OCR-001 acceptance, adapter/unit/Compose-engine validation, runtime data-isolation proof, DB readiness or product/Phase3/fullQ0 acceptance. Missing behavioral evidence remains NOT_RUN, not waived or converted to PASS.

2026-10-16 Asia/Seoul. Root/cwd C:/Dev/qa-visual-automation verified04fccb. Existing08 independent review, MEDIUM/requested gpt-6.1-sol/medium; actual unverified. No newly established active data-boundary violation requiring HIGH reassessment; the future storage exclusion gate below remains explicit. Branch/commit null/null, Git NOT_RUN.

Original PM activation20261014, route-choice and revised resume20261016 are read in full. The resume authorizes remaining new configuration/examples/README plus separately permitted saved-config inspection, while preserving the denied tests/backend/test_isolated_db_config.py route. PM review activation20261016 explicitly requests source/config acceptance despite unavailable unit testing and forbids new runtime/test execution. Thus this scoped acceptance is within the revised source-only milestone; it does not satisfy the original broader pure behavioral checks or unblock the denied test.

Four bounded shared projections da5a63 agree: isolated_db_config CONFIG_SOURCE_UNDER_REVIEW, review IN_PROGRESS, live_authorized=false; source_resume READY_FOR_REVIEW, original owner turn01a1452b-e872-7e71-bed1-664c82808ff0, seven-pin intake MATCH, metadata12 PM-verified, unit NOT_RUN_BLOCKED, tests_file BLOCKED_NO_RETRY; reviewer08 turn01a1452f-e11b-7762-9b55-e12c95b2652e. PM remains sole shared writer. Earlier READY-literal absence is bookkeeping, not absent authority: PM states it had already promoted the lane; current status has since advanced to review. Neither observation is rewritten.

Only this new own report and matching handoff are writable. No owner/product/shared4 changes or completed poll-response/PRV01/poll-delay/permission-review reopening, no new chat/support/runtime or downstream activation.

## Independent source review

Paths in this section are under backend/dev/isolated-db unless stated otherwise.

| Boundary | Exact inspected source and conclusion |
| --- | --- |
| Explicit selection, not root merge | README9–23 names one standalone compose.json with explicit --project-directory/--env-file/--project-name/--file, NOT_EXECUTED and not a launch instruction; forbids another -f/root compose or project override. No runnable startup/cleanup wrapper supplied. Default root compose remains unchanged. |
| Data ownership and service | compose.json2–14 fixes project qa-visual-proto-isolated-20261014, sole service isolated-postgres, DB qa_visual_proto_isolated and login qa_visual. Port127.0.0.1:5434:5432 differs from existing root127.0.0.1:5433:5432. No host data bind/import or old postgres_data reference. Existing5433 server/ownership/data is not queried or reused by these sources. |
| Volume and network | compose23–24 uses project-scoped isolated_pgdata and bridge isolated_db, external=false, no explicit shared resource name, host networking/privileged/build/API service. New standalone project selection is essential. Project scoping is naming, not proof of fresh/absent volumes or safe ownership. Bridge is not an air-gap/host security boundary; availability/provenance remain UNKNOWN. |
| Secret source | compose10 uses required QA_ISOLATED_DB_PASSWORD :? expression, no default; env example1–2 contains comments only. Password-free connection JSON; no actual .env/credential read. README19–23 forbids credentials in chat/rendered-config output. Missing/empty rejection is source-level intended Compose semantics, actual interpolation NOT_RUN; whitespace-only secrets are not rejected by :? alone. |
| Image/driver and health | compose5 postgres:17-alpine matches unchanged root image. connection JSON2 postgresql+psycopg matches Settings URL.create driver and pyproject psycopg dependency/Python3.12 convention. Same pg_isready health expression with $$ escaping and fixed user/DB; it checks readiness, not password authentication. Image tag mutable, no digest/current availability assertion. restart=no is source policy, not observed stop/termination. |
| Host/container split | connection JSON6–18 uses host127.0.0.1:5434 vs containerisolated-postgres:5432, with distinct explicit storage paths. README35–61 explains service DNS needs future approved network membership/mount; container loopback would be itself. api_origin8003 is a proposal/UNKNOWN, not an implemented API or Settings key. |
| Adapter correctness by inspection | connection_settings.py6–17 validates target host/container, rejects non-string or blank/whitespace secret, reads only adjacent trusted saved JSON using __file__, copies selected five string settings, inserts POSTGRES_PASSWORD and returns six keys. Invalid target/secret raises before reading JSON. No environment reads, app/driver imports, URL interpolation, execution, connection, env mutation, logging or persistence in source. Supplied nonblank secret is preserved exactly, not stripped/escaped into a URL. This is static reasoning, not executed tests or a demonstrated fail-closed integration. |
| Existing Settings and data paths | backend/app/config.py has six corresponding fields and original5433/storage/local/backend .env defaults. Adapter is not integrated, so defaults/root .env are not silently replaced. Future caller must supply all six keys explicitly, not just password or partial host overrides, to avoid falling back to the existing target. No new API container or storage mount is configured here. |
| Preservation and scope | All five source sizes/hashes match Owner table and PM intake; Owner pair matches PM pins. Current docker-compose.yml, backend/app/config.py, pyproject.toml and .gitignore hashes match Owner pre/post record. Reviewer did not edit these files. This does not prove physical DB/data state or repository-wide absence of unrelated changes. |

No blocker is found in these pinned preparation sources. The adapter intentionally trusts its adjacent pinned JSON rather than validating hostile configuration or providing a security sandbox. It has no caller here; behavior for import/path errors, malformed/replaced JSON, all targets/secret cases and Settings integration remains unexecuted. No claim of synthetic verification merely from reading Python.

## Saved evidence attribution and unexecuted gates

Owner report/handoff describe one permitted metadata cycle89d4a2 exit0, PowerShell7.6.5, cycle1/max2, twelve boolean checks true and four existing hashes unchanged. PM review handoff explicitly attests it read the untruncated actual command output: owner turn01a1452b-e872-7e71-bed1-664c82808ff0, exec-16086214-25e5-4f51-acc4-4264de6f72b3. Reviewer reads/pins that attestation and Owner pair, not an independently obtained raw output file; metadata12 is PM-verified historical evidence, NOT reviewer tests or adapter execution. No runtime/approval provenance is inferred beyond those documents.

Reported Owner commands Get-Content -Raw | ConvertFrom-Json on the two JSON files, saved env-text inspection/boolean comparisons and Get-FileHash only. These can establish saved fields, not Compose interpolation/schema/engine, actual authentication, endpoint reachability, isolation or connection_settings.py behavior.

Reviewer file-only audit8a2aa0 exit0 verifies seven submitted artifacts independently (five sources+pair), all five Owner table bindings, four existing hashes and eight authority/policy inputs. Nineteen unique exact file bindings below, regular files/full ancestor nonreparse, strictUTF8, two identical raw reads; own targets absent. This is evidence integrity inspection, not a newly run version of the blocked test or another metadata12 cycle.

Actual review reads:

- 04fccb exit0 cwd/live AGENTS/08 prompt/review activation.
- 26c704 exit1: whole Owner pair read and named handoff inventory succeeded; final exact earlier IN_PROGRESS literal search had no match because status had advanced. Not a test failure or permission denial.
- 34aeea exit0: whole activation/resume/template, all five numbered sources and four original config files.
- 9f8623 overall exit0 for compound read command, but its intermediate broad report filename enumeration emitted seven access errors. Affected enumeration stopped/not retried; overall exit0 is not all-success. Other named-file text reads succeeded.
- b31434 exit0: initial shared lane extraction plus activation receipt/route-choice read; combined tool output truncated. No truncated full-lane claim is used: da5a63 exit0 obtains compact four relevant projections without truncation and checks lane agreement, plus .gitignore20/22 evidence.
- 8a2aa0 exit0: exact input integrity and preservation audit described above.

The enumeration access errors were at unrelated historical evidence directories, not these five files:
.orchestration/reports/BACKEND-OCR-001-native-diagnostic-evidence-03/windows-identity-03-mokoyye2;
backend-review-rework-03-targeted-tmp; BACKEND-OCR-001-observer-validation-evidence-12/primary/basetemp;
backend-review-rework-03-full-final-tmp; backend-review-rework-03-regression-tmp;
backend-review-rework-03-risk-tmp; backend-review-rework-03-full-tmp (all under .orchestration/reports).
Original error wording: 액세스가 거부되었습니다. (os error 5).
No reread/alternate route/runtime/agent, ACL/security/permission diagnosis or escalation was attempted for those paths. This is distinct from the separately preserved denied test-file creation. No further report-tree enumeration is needed.

NOT_RUN: blocked test-file creation/execution, all adapter imports/syntax/AST/synthetic unit tests/Python or Node execution, actual Compose interpolation/schema/CLI/provider/socket, DB/auth/app startup/storage/migrations, browser/native/host/process query, build/install/security/ACL/deletion/Git/push/deploy/product tests. Reviewer behavioral executions0. Historical failed writes/grants and metadata cycle counts remain unchanged, not reset or used to authorize a retry. No product test rerun.

## Nonblocking future gates

NB-IDC01 — Proposed host storage C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014 is outside existing .gitignore20 storage/local/*;22 only re-includes its local .gitkeep. No current source provisions/writes the proposed path and no actual QA data is introduced. Therefore this is nonblocking for source-only preparation, not evidence of a current data leak. Before any future storage-producing integration, PM/owner must explicitly cover that exact path under the project's no-QA-data-in-Git policy (coordinate appropriate exclusion or another approved nontracked storage location) and verify it before writing data. This review does not edit root ignore or approve those writes. Do not assume that choosing any directory under storage makes it ignored.

Other retained gates: resource/name/port5434/API8003/capacity availability, physical-volume provenance, existing5433 ownership, original dbguard exit5/containerSTOP/terminationUNKNOWN remain UNKNOWN/historical, not solved by project names. Compose/adapter behavior and safe full Settings integration require an exact separately authorized next step; the blocked test cannot be moved/retried elsewhere. README states these limits and no cleanup/delete instructions are added. Required future review does not imply runtime/task/product completion or fresh authority.

PM next action: whole-read and pin-check the new own pair, adopt only source/config acceptance, retain unit BLOCKED/NOT_RUN and all runtime gates. PM-only shared updates; no ACK or direct03 reactivation. Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN/live0 preserved.

Final own-pair readback/seal/input stability and actual PM delivery occur after this report write and are recorded in subsequent actual tool results; no prospective PASS, self-hash or circular binding.

## Exact inputs

Paths relative to C:/Dev/qa-visual-automation; mutable shared projections are observed separately, not immutable source pins.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-config-resume-20261016-01.md | 5982 | 9b1c1e263ae3d917c315b09e23a1d4573c65a1cadaee2b136f0effb4ac9528c7 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-config-resume-20261016-01.md | 2019 | e2730de4edf2f4bd00299bee828738ca1a49fc586efa02e86c174d79cdcec8b0 |
| backend/dev/isolated-db/compose.json | 881 | 540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7 |
| backend/dev/isolated-db/compose-inputs.env.example | 114 | 468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b |
| backend/dev/isolated-db/connection-settings.example.json | 638 | fd131570ab40853b303877215551cb94d71b7c4f74c281be50ce9920287473c7 |
| backend/dev/isolated-db/connection_settings.py | 719 | 125f2641ffb5a423f144facf95dfefb4acf28f027389b62720042ee84961a415 |
| backend/dev/isolated-db/README.md | 4333 | b3a04109b9e42076f526a043bf25943c28b7d48fcdb98d0a21f73b57df53f8f7 |
| pyproject.toml | 1064 | 55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57 |
| backend/app/config.py | 850 | a2cb11dbd6772352a96086860fb2bfba30d54ef6b44dfd737f44466fa992ba28 |
| .gitignore | 292 | c068019f935cf13647b81c2ad3cdf79d784a27bd3952c22efeaaab73e74e04e9 |
| docker-compose.yml | 1325 | 6d981dad7ddce50c529efef35ca7b603f889d9608cf07c1e79abe140744122c1 |
| AGENTS.md | 15721 | 99145b016db5b87c3f37bddd9bda2d8118d57ec0a626b433773bc4b4c38e89be |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| .orchestration/handoffs/PM-isolated-db-config-review-20261016-01.md | 2940 | 4c8439f2b909845eb9e91af4f463e7b1220ebffb32eaf8be69d332b74a29e5a8 |
| .orchestration/handoffs/PM-isolated-db-config-activation-20261014-01.md | 3793 | b4e01ed471e3d6de2380e1f6d8ac921714b5310890a863f4131c85dabcec6d24 |
| .orchestration/handoffs/PM-isolated-db-config-resume-20261016-01.md | 2714 | 91a5ddd754cbf9bb8e8b933bfc2caf26fcacda2e2a77b740fcfb919303f24e8a |
| .orchestration/handoffs/PM-isolated-db-route-choice-20261014-01.md | 3723 | f7cba45f055c05fb9f1e77e22f43b0876034bb7ba9206c08bb6644e33a8beb8c |
| .orchestration/reports/PM-first-execution-route-20261009-01/prototype-isolated-db-config-activation-20261014-01-receipt.json | 611 | a4b144ec429ac165273b42705792b9ec25b840f17015d370ddc6125adc6f67af |
