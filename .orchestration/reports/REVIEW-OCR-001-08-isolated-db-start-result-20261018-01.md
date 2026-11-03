# REVIEW-OCR-001 existing08 — actual isolated DB start result

2026-10-18 Asia/Seoul. Root C:/Dev/qa-visual-automation. **ACCEPTED_ACTUAL_ISOLATED_DB_START_RESULT_ONLY**; blocking findings []. The observed STARTED_SELECT1_AND_HOST_TCP_CONFIRMED result is accepted within the exact fresh-instance development cycle. Not host PostgreSQL/backend authentication, API/migration/OCR, Phase3/fullQ0 or product acceptance.

Resumed fixed-evidence review difficulty MEDIUM/requested gpt-6.1-sol/medium, actual unverified. Previous unfinished request high/sol-high is historical and is not rewritten. Reviewer owns only this NEW report and matching own handoff; branch/commit null/null, Git NOT_RUN. The completed historical MCP approval diagnosis is unrelated and is not a present blocker or basis for a retry.

## Authority and actual execution

PM exact activation .orchestration/handoffs/PM-isolated-db-start-exact-activation-20261018-01.md whole-read and pinned below: one unchanged approved start invocation, same-session polling allowed, no rerun/reset/cleanup. Prior08 ACCEPTED_SOURCE_PURE_ONLY / APPROVED_FOR_ONE_NEW_ISOLATED_DB_START_CYCLE is reused, not reopened. Its pair, all22 original bindings, Owner execution pair and manifest independently match; total28 named input bindings below. The previous consumed connection-cycle claim/result remain unchanged.

Direct app read of ONLY linked Owner03 turn01a14d77-a222-74d3-a6f8-b2d1542b960c confirms one exact launch, commandExecution exec-433c3d7d-d396-42fb-9adf-b63f24e58dbd, cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/start.ps1'
```

App record completed/exit0/output untruncated, durationMs15295 is app-reported execution duration, not an independently measured end-to-end wall-clock deadline. Narrow original Owner session records were also checked, without other chat history: call_86b59e5d085c4c938f2cfb08932afcbe at line24935 launches the exact command; output line24937 efdb5c returns session56026, 10.0085577 tool wait seconds and empty output. call_a778eb7cc1b048cb971bb9f1c10fddda line24941 polls that SAME session once; line24944 b97636 returns exit0 and final output. The poll tool wait was0.2165426 seconds. These waits are not summed into runtime. No second launch appears in the linked turn.

Owner session: C:/Users/dldnj/.codex/sessions/2026/09/05/rollout-2026-09-05T11-05-17-01a06f50-21ad-7d41-9c55-676bf7d3d4fd.jsonl. Whole mutable session is not hash-pinned; exact turn/calls/lines identify the observation.

App output and raw poll both have exactly three framing components: literal System.Threading.Tasks.VoidTaskResult line, one JSON line, then exit_code=0. Data-only exact character comparison independently confirms the JSON segment equals the saved9219byte start-result.json; printed exit0 and actual tool exit0 agree. Receipt contains NO wrapper_exit field; no persisted wrapper exit is invented.

## Counts and creation/connection evidence

Run c85d2ff4075a401a99823b6cd657459e. Final claim_created/mutation_attempted and volume_verified/network_verified/container_verified are true.

- Native18: every attempted1/started/parent_exit_confirmed/streams_drained true, failed/timed_out/output_limit/cleanup_failed false, cancel_requests0, descendant_termination UNKNOWN. Native15 exit0 plus3 scoped EXACT_ABSENT guard exit1. The latter are not mutation failures or generic nonzero success.
- Four mutation clients volume_create/network_create/container_create/container_start each attempted1/native0. Create return alone is not ownership: saved subsequent container_owned, volume/network rechecks and container_running classifications passed. Network_create and container_owned/running IDs equal final IDs.
- First health ready. health_second reservedfalse/statusSKIPPED_ALREADY_READY/processnull/decisionnull, BOTH claim/result paths absent. No second health action is counted.20 total planned slots,19 reached (18native+1managed).
- One container-loopback TCP password psql SELECT1 has exact approved classifier success/native0/stdout2,180ms. Raw Docker/SQL replies are not retained or reconstructed; review relies on the unchanged approved classifier plus actual sanitized receipt, not a new parse of unavailable raw text.
- One managed hostTCP attempt: completed/connected/disposed true, failedfalse, authenticated NOT_TESTED. No native exit or elapsed time is invented for it. backend_host_authenticated remains NOT_TESTED.

Selected project qa-visual-proto-isolated-20261014/service isolated-postgres; container qa-visual-proto-isolated-20261014-isolated-postgres-1; volume qa-visual-proto-isolated-20261014_isolated_pgdata; network qa-visual-proto-isolated-20261014_isolated_db. Approved source fixes local image sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73 and only127.0.0.1:5434→5432, DB qa_visual_proto_isolated/user qa_visual. Successful pinned image/absence/ownership/config/running classifiers support that selected boundary, not an independent global Docker inventory.

Container fullID 3f93f17d465f8d4ea54f31a9e49a297e7304f3173c20504da7df54e6dab7b506; network fullID f8feb88c00b01fa298a6a4cb0646ccd5827a94be486919107a3c676dc7ea410f. Pre-create absence/nonce/localdriver/nooptions/mount/config and pre/post-start rechecks are the approved provenance mechanism. Named-volume race, non-atomic physical-volume provenance and daemon continuation limits remain. Resources were intentionally left running by03; reviewer does not re-observe current liveness. Existing5433/storage/local/rootCompose were not selected by the fixed invocation.

| Native step | exit | elapsed ms | stdout/stderr capped chars |
| --- | ---: | ---: | --- |
| image_guard | 0 | 97 | 72/0 |
| container_guard | 1 | 73 | 1/101 |
| volume_guard | 1 | 81 | 1/98 |
| network_guard | 1 | 68 | 1/92 |
| port_guard | 0 | 1640 | 32/0 |
| config_quiet | 0 | 189 | 0/0 |
| volume_create | 0 | 5056 | 50/0 |
| volume_owned | 0 | 118 | 100/0 |
| network_create | 0 | 111 | 65/0 |
| network_owned | 0 | 79 | 163/0 |
| container_create | 0 | 391 | 0/149 |
| container_owned | 0 | 127 | 602/0 |
| volume_recheck | 0 | 93 | 100/0 |
| network_recheck | 0 | 100 | 163/0 |
| container_start | 0 | 425 | 65/0 |
| container_running | 0 | 101 | 690/0 |
| health_first | 0 | 119 | 0/0 |
| sql_select1 | 0 | 180 | 2/0 |

Compose container_create stderr149 is discarded bounded opaque progress, not reviewed raw text and not independently called harmless. The provisional CREATE_RETURNED_REQUIRES_IDENTITY result was followed by required identity checks. No timeout/overflow/cancellation/cleanup uncertainty is hidden by success; descendant/global termination and hard-total assurance remain unqualified.

## Artifact integrity and secret boundary

40 exact nonsecret runtime files independently allowlisted BEFORE reads/hashes: global claim+final receipt+19 reached-slot claim/result pairs. All40 size/SHA256 pins match the Owner manifest. Full parsed step objects (including process and decision) equal the corresponding final receipt objects for all19 reached slots; step order,32hex run, reservation text, statuses and counts independently checked. Native claims use RESERVED_NOT_PROOF_OF_CHILD; host claim ONE_MANAGED_ATTEMPT. Global claim58bytes is exactly c85d2ff4075a401a99823b6cd657459e|ONE_NEW_DB_CYCLE_NO_RESET, consumed/no redispatch. Skipped artifacts absent, no reset or renaming grant.

Each hashed nonsecret file is regular/full-ancestor nonreparse, strictUTF8 and stable across two identical raw reads. Manifest path set has no duplicates, outside paths or credential target; credential row contains metadata only, no hash/content. Credential .env.credentials.dpapi is separate41st existing runtime artifact, Get-Item ONLY712bytes; reviewer did NOT read/hash/decrypt it. Runner control flow plus later successful steps support that local persistence occurred before mutation; actual ciphertext validity/decryption/backend transfer are not independently tested. CurrentUser/same-user/Docker-admin environment exposure and lack of secure string erasure remain accepted limitations.

Observed stdout contains only fixed nonsecret type text, audited sanitized JSON and exit marker; no password/ciphertext/renderedconfig/fullinspect/Config.Env/rawlogs/parentenv is present. No secret-content inspection is used to make that comparison.

Runtime manifest9392/fab5c2fe93415532cf656ad2c21905c8bf405aa7f33cfa96aff717b54bb9e439 binds all40 runtime artifacts. Key runtime bindings:

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start.claim | 58 | 638eed1cb55afafcae3a48804d80f2420cff6c4ce807be575988b58904865b66 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/start-result.json | 9219 | 2f4fc6e3437ea53404a8b47bcee00bb2776bcb673fcc83aae476e9aaf52e2784 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/step-host_tcp-result.json | 246 | 040411c6fbdbd7aaf1cbeed59badd33a1c7d49e3af0eeef0b6b2d6e6938f94c6 |

## Nonblocking finding OUT-01 — stdout framing

Actual stdout is NOT all-JSON. The extra System.Threading.Tasks.VoidTaskResult line is an output-framing defect/limitation. Focused unchanged start.ps1:92–94 has an unsuppressed GetAwaiter().GetResult() in the managed TCP path, consistent with the observed type output; no dynamic reproduction is performed or exact origin overclaimed.

Nonblocking for THIS actual-result acceptance: full framing is preserved/disclosed, fixed text is nonsecret, JSON segment is byte-content-equivalent to independently persisted receipt and all19 step records/counts, actual/printed exits0 and completed TCP state agree. No acceptance of a strict whole-stdout JSON consumer is given. Consumers must use the saved receipt/explicit framing, never blindly parse entire stdout as JSON. A later source/output-contract cleanup needs separate owner change and risk-appropriate review if pursued; no fix, retest or new execution is authorized by this verdict.

## Actual reviewer checks and shared-state boundary

- Earlier7fa49a and current b48d70 whole-read role/template/Ownerpair/activation; liveAGENTS read in8923ac. Initial combined8923ac display was truncated around later material; selected instruction/authority files were fully reread b48d70. Existing source approval and saved pure99 cases are reused, not rerun.
- 4813d9 manifest schema and nonsecret claim/representative step receipts read; credential target never passed into generic hash helper.
- Saved-evidence audit independently PASS:27 previously expected bindings+new activation pin=28;40 allowlisted runtime pins;19 full step equality/nonce/claims/counts; skippedpairabsent; credential metadata-only712; own NEW targets absent.
- Linked app output exact comparison PASS and original launch/poll verified in9aae51/c21fcf/4584ce; data-only final ID/one-app-launch checks PASS. No Docker query/classifier/test/runtime executed. Initial read_thread maxOutputCharsPerItem24000 failed argument validation (supported≤20000); corrected read20000 returned exact untruncated linked execution, not a permission denial.
- 4584ce shared-text search printed overbroad/truncated embedded state; not treated as a whole shared-file read. Repaired09fd81 extracts ONLY four exact creation_start projections from PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS. All agree EXECUTED_SUCCESS_OBSERVED_PENDING_INDEPENDENT_RESULT_REVIEW, actual_creation_runs1, execution_activatedfalse, owner completed/claimconsumed/no redispatch, hostauthNOT_TESTED, PM_adoptedfalse, resumed08 result review. Historical submission.runtime_runs0 remains source-stage history, not current execution count.
- Reviewer changes only own NEW report/handoff. Final pair readback/seal, input stability recheck and PM delivery are recorded by subsequent actual tools, not prospectively claimed here. PM alone updates shared4/adopts actual verdict.

Reviewer pure/process/module/provider/Docker/DPAPI/crypto/TCP/SQL/DB tests0/NOT_RUN. No runtime/source fix/additional probes/new secret generation/credential transfer/install/pull/build/download/cleanup/deletion/securityACL/account changes/commit/push/deploy. No duplicate agent/task or automatic next action. Prior pure/source/read-cycle/failed-cycle/milestone/Phase3/fullQ0/product history preserved.

Acceptance IDs: REVIEW-OCR-001 scoped review of BACKEND-OCR-001 creation_start.actual_result only; no global acceptance entry promoted. Blocking findings []; outstanding nonblocking OUT-01 and explicit hostauthNOT_TESTED/accepted provenance/privacy/deadline limits remain. Next existing PM whole-read/pincheck/adopt this actual-result pair via PM-only shared writer; any host-auth/backend/API/migration/OCR or source repair is separately scoped. Delivery is not PM adoption or follow-up activation.

## Exact input bindings

Paths relative to C:/Dev/qa-visual-automation;28 named bindings. Runtime40 are independently checked against the pinned manifest above; credential is NEVER hash-bound. Mutable shared projections and original app/session execution are separately identified observations.

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| backend/dev/isolated-db/start-20261018-01/start.ps1 | 8920 | db8a5b4fc8b6169da89c33aea30b1fe51e15265d5ceff54ee50c37cf401ff200 |
| backend/dev/isolated-db/start-20261018-01/policy.ps1 | 11027 | 62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175 |
| backend/dev/isolated-db/start-20261018-01/owned-process.ps1 | 5136 | 036a090479397cb54081f49b756e04524caf973f6881c7b4a1804088cc4df64b |
| backend/dev/isolated-db/start-20261018-01/local-files.ps1 | 1818 | 35673d11c9032c732b403a617bce6da77517a198112c9b49da62c243631aad44 |
| backend/dev/isolated-db/start-20261018-01/credentials.ps1 | 2044 | 91f0591542f591be5fb9daf8d63db4cb16b4bbd870f78fcb6322bae3457e00d4 |
| backend/dev/isolated-db/start-20261018-01/compose.json | 1103 | ba2ed6adfdf71a07b1793d280fc3eaac238da3208e69d346c2cbc23dbfc7e4dd |
| backend/dev/isolated-db/start-20261018-01/compose-inputs.env.example | 71 | 5e36bfde39a9afe536435aff788872e314c86d9d8144bef1b82599366304b262 |
| backend/dev/isolated-db/start-20261018-01/read-port5434.ps1 | 1388 | b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a |
| backend/dev/isolated-db/start-20261018-01/README.md | 6879 | c615ad97d63bf12c4a80a27dfcb9a0c1c7f9acc71063057a1b549be6bf54adf4 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/test-start-policy.ps1 | 13526 | 503e64a74190b08eae0ab2eb99befba9205e4071c2cff8c945b5fc0cf69ab3f8 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/pure-results.json | 8950 | 0600a00716e36ae6c597eac226877a39f73c713ab535ea383f08ab6cf761c428 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01/pure-results-r1.json | 9092 | 74e07151c4a5486de02d5ed93be59c88e8862b6fca437c920008882f1a540925 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01.md | 17866 | 9955dd75bf7506d465e4f98f6e84ee3ffa9ec5ac93536f5b9a7f4d30ac352738 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-start-20261018-01.md | 3788 | cf95edf9f9917e916bd61ec0359129cfece2c816695b10b888b6bedcfa272d0e |
| .orchestration/handoffs/PM-isolated-db-start-preparation-20261018-01.md | 2679 | 6ff0ebb222e107629344d66c0068464fbc5ca3791315ca425deb6bcff05deba5 |
| .orchestration/handoffs/PM-isolated-db-create-scope-choice-20261018-01.md | 3195 | f093ed6284b1bc0fa0b024ca4ac6e362ba86e5d6bcb152950fee51983c272152 |
| AGENTS.md | 17925 | e06f3d00ec511ab8952fe11a8056b1aed89eebae594734feb84610eeab69e4d3 |
| .gitignore | 330 | c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c |
| docs/prompts/08_reviewer.md | 2740 | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| .orchestration/handoffs/TEMPLATE.md | 261 | c96c6986488e95cc0ef5042fdaa6f6568cfa37fafce4bc2de75ad595876d3b8f |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-connection-20261018-01/connection.claim | 38 | fdad912500b5ca1c81ed28814bda42367ef90924673e12be7569e5c1a6f41009 |
| .orchestration/reports/BACKEND-OCR-001-03-readiness-connection-20261018-01/connection-result.json | 3003 | 058d70fa1811d252148d0809be6fcdc26954d921d98abf7a32a5d244ca3286e4 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01.md | 10009 | 27fd76050a388f4dbd1abb68ba750c16f93de9aebcef5f8583217397e041eec1 |
| .orchestration/handoffs/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01.md | 3298 | ebfadb6c60f733a1c5c4b5409405800f9272c33abf0bd31dc12a0161b1617c65 |
| .orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-execution-20261018-01/artifact-manifest.json | 9392 | fab5c2fe93415532cf656ad2c21905c8bf405aa7f33cfa96aff717b54bb9e439 |
| .orchestration/reports/REVIEW-OCR-001-08-isolated-db-start-command-20261018-01.md | 15180 | 8f77956bc62f4711268c91a708e2036b61a10ddbd71a2adb68b026de19cfaffd |
| .orchestration/handoffs/REVIEW-OCR-001-08-isolated-db-start-command-20261018-01.md | 3986 | 2e68e7b668cbaa364679dbb09645501d6412e22b2b9654a24855918941b56c6f |
| .orchestration/handoffs/PM-isolated-db-start-exact-activation-20261018-01.md | 2813 | fbc91f6c3bb8d702e696624ce3ed4b2653def04972af5052a82ddc29e104e0f1 |

