# Independent lifecycle proposal17 and saved fake-result review

Final disposition: **PASS_CORRECTED_STATIC_PROPOSAL / PASS_SAVED_PURE_FAKE_RESULT; RUNTIME_HOLD_HOST_AND_EXTERNAL_PREREQUISITES**. The final frozen proposal resolves the requested code corrections and is ready for PM's separate source-application decision. It remains UNAPPLIED and is not executable on the current Windows host. No application, build or runtime execution is authorized by this review.

Earlier HOLD findings and provisional hashes below are retained as review history and superseded by the final corrected-candidate assessment at the end. They are not outstanding code corrections against the final bytes.

Authority: PHASE-3-realrunner-lifecycle-design-01.md. Reviewer read prospective core/runtime/supervisor/fixture/diff/documentation and saved fake evidence only, without importing or executing any of them. No tests, Docker, DB/model/network probes, source writes or reruns by reviewer. Own review outputs only. Requested Mill Sol/high configuration remains unverified.

## Actual one-shot fake result

Saved attempt records the exact approved interpreter command with `-I -S -B` and absolute fake-tests17 path, start `2026-09-27T13:36:13.6983810Z`, and boundary hash `d64160258fba2b8e194281b0b801b20001f4749a3b270a5b781c2d61267ff5e4`. Saved result records finish `2026-09-27T13:36:13.8815112Z`, exit0 and invocations1. stdout is zero bytes; stderr contains42 progress dots, `Ran 42 tests in 0.005s` and `OK`. The0.005s is unittest's reported duration, not the outer command duration. Subtests are not an additional advertised test count.

Core/test hashes before and after match the boundary-reviewed values and current readback. This supports **42 pure fake tests passed once**. They cover injected in-memory lifecycle permissions/ordering, input validation, deadline boundaries, publication failures, lost replies and strict result cleanup typing. They do not execute runtime adapters, PostgreSQL, Docker, model access, fixture migrations/body, real watchdog or filesystem durability. No repeated test run is needed or authorized by this finding.

## Required runtime corrections

1. **Attest resources and mounts before start.** Supervisor `Docker.inspect` returns only ID/name/image/nonce/running/exit/OOM. Extend restricted inspect and validation to actual memory2147483648, memory-swap2147483648, network and exact model/control/evidence mounts with expected read-only flags. Also bind image platform. Create argv alone does not establish the actual configuration of an object recovered after uncertain creation. Never inspect/persist Config.Env.

2. **Prove never-started creation state.** Both acknowledged and reconciled CREATE paths proceed directly to start after name/nonce/image/ID checks. Require created/not-running state and never-started timestamps before the one start, so a matching running or previously started object cannot be adopted or restarted. Retain unresolved identity/state rather than compensating through broader cleanup.

3. **Finish durable publication.** Runtime `durable_json`, supervisor `record` and control-file publication fsync file contents but not newly created directory entries. Add POSIX parent-directory durability before mutations that depend on those records, including new control/ownership directories where applicable. Document Windows-host durability limitations explicitly; do not use a directory-open pattern that fails on Windows. A visible file is not equivalent to a crash-durable ownership record.

4. **Preserve independently reviewable sanitized facts.** Inner result currently exports only counts/profile digest/process exit after dropping the database; raw XML is private and later removed with the container. Retain a closed, typed, bounded allowlist of the selected node's existing properties needed to assess the real-runner claim: isolated database identity tied to the ownership journal, owned child/cleanup facts, and durable OCR/verification result identities/observations. Missing/duplicate/malformed required properties must not produce scoped PASS. Export no arbitrary property values, SQL, traceback or raw model/text data. This preserves the chosen raw-output DISCARD policy while making the resulting packet reviewable.

These four findings apply to the exact runtime/supervisor versions below and are separate from the already approved pure boundary. Fake tests passing does not resolve them. No author files were changed by reviewer.

## Corrections already observed and interpretation

Core safe_result now requires actual bool cleanup; the numeric1/1.0 regression passes in the saved suite. Productive entry requires unexpired setup. Supervisor checks remaining time before observing new phase markers; runtime emits phase-expired and disqualifies clean/PASS when its previous phase expired. Guarded main functions preserve ordinary return codes rather than catching their own SystemExit. Documentary duplicate keys are rejected and approval/Architect comparisons distinguish JSON booleans from numbers. Approval binds every input except its own hash. Docker control wait includes a termination reserve instead of an unbounded extra grace period.

The cooperative advisory lock is not proof of exclusive PostgreSQL ownership. The separately attested dedicated-server/role/privilege policy remains necessary. The adapter retains one connection, sets finite SQL limits, poisons failed/timed-out operations and forbids reuse. An in-flight daemon thread may still complete; quarantine is appropriate and must not be reinterpreted as cancelled SQL or confirmed absence. Fencing ALLOW_CONNECTIONS false plus zero active sessions and repeated identity checks precedes the proposed FORCE drop. Unknown ownership is never repaired by guessing a name or broad prefix discovery.

The detached supervisor survives ordinary foreground exit by design; it does not survive host/daemon loss or its own forced death. Missing receipts/failure evidence remain unresolved. The proposed600s absolute and120/300/60/30/90 phase caps are code under static review, not experimentally demonstrated runtime bounds. The300s phase measures pytest call including upload/profile setup; it is not a full runner-only300s allowance or timeout-exhaustion result. The implementation note describes that limit accurately.

## Defaults, source and provenance

Actual `tests/backend/conftest.py` remains raw `5561e5cd0d490b9385075b9d8a34b725752223ffda695c8bf51c6c610e2da79b`. The inspected prospective diff adds an explicit environment opt-in/configure prefix, qualification database delegation and two opt-in hooks. Original ordinary database/client/catalog logic is retained; no default DB behavior was silently repaired or executed. Parent reports residual-AST equality; reviewer examined the source/diff without importing either fixture. This is static preservation evidence, not ordinary-fixture runtime validation.

The four eventual claims are conftest plus new backend/tools core/runtime/wrapper modules. All remain UNAPPLIED. Prospective120-file closure means inherited117 with changed conftest plus3 infrastructure modules. No new image or final source-manifest identity exists yet. The pure input parser rejects historical932; explicit new-image provenance, exact reviewed source/model manifests, Architect/PM documents and actual DB/model/network/evidence inputs remain required. An input hash is a binding, not self-issued authority. No model paths or credentials were probed.

Raw output DISCARD is a coherent secret policy: CLI stderr and pytest stdout/stderr are discarded, raw XML remains private, and fixed structured errors avoid exception-text leakage. A quarantined container may retain private XML and must not be publicly exported. Narrow sanitized result retention is still required by finding4. The source-manifest count120 and required infrastructure entries do not by themselves certify a future manifest's complete membership; the final exact manifest must receive its own closure review.

## Exact proposal identities reviewed

All paths below are under `.orchestration/reports/`, with prefix `BACKEND-OCR-001-realrunner-`.

| Suffix | Raw SHA256 |
|---|---|
| core-17.py | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |
| runtime-17.py | 798b4c9076646decf589db2c995c234683369e9ce4e5fcd91417187763659591 |
| wrapper-17.py | c7192ff515e23bf0ab1514c1d17c0338cbf48ff7ad489f179f5aa414bbe9fac9 |
| conftest-proposed-17.py | 789820644af712321f18ab0f19ab3e0eff7f0061f85fbaff687f2daf943b57f7 |
| fixture-17.patch | e7c9a582096da826458f94c499db4fcecd890085ff8d9c1b2bdf458b5e17decd |
| implementation-17.md | 3c969b4510421c6beafe5336bdeeffc036dcc56c4b048df8bc0b6150f03702fe |
| fake-tests-17.py | 4f11dcd4991bf3bd704d5b9afedd91d3fcee27342ede905e488b01717bd43184 |

Frozen fake-evidence17 identities:

| File | SHA256 |
|---|---|
| attempt.json | 0efd4c50f76caa2ed782423a529503532480257a271ae0b41996059387f0ef6b |
| result.json | bf9b325374f7b34125b34c99fbd0bbe6ef86f389dee0f6651bd8f140de7745d6 |
| stdout.log | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| stderr.log | bd6185d92603cc6eb21a3f831bec910c261f0e371b9c8804e5893eaee5dbac9b |

## Final scope

### Interim acceptance details and typed-diagnostic follow-up

Follow-up static read of runtime `572387bb28daadc2fa557fb8c1dd748bab21398c2f57a1c4f391490065362109` and wrapper `5b74a88e05bb376307b903ae57adad37c8c168e9a416e323f4fb9235e8fa4f6b` finds the four original corrections still outstanding. New error enums and SQLSTATE filtering are useful but not a resolution of those corrections. Concrete acceptance criteria:

- Resource attestation: restricted image metadata Id/Os/Architecture must match the approved new immutable image and linux/amd64. Before start, validate container identity plus HostConfig.Memory=2147483648, MemorySwap=2147483648, approved NetworkMode and the exact three bind destinations `/models/ocr`, `/control`, `/evidence`. Require model/control RW=false and evidence RW=true, each correct approved source and bind type, no duplicate/unexpected mounts. Docker daemon host-path representation may differ from the client spelling; define the reviewed representation/mapping instead of weakening comparison or guessing equivalence. Revalidate applicable facts before cleanup. Do not expose Config.Env. Read-only root was not proposed as a required change and is not added by this review.
- Never-started guard: require State.Status=created, Running=false, never-started StartedAt and FinishedAt, and preferably RestartCount=0, after acknowledged CREATE or the one exact-name reconciliation. Record confirmed identity/state before start. Reject previously started/exited/running/restarting objects; no restart or second start. Validate returned candidate ID before using it as an inspect selector. An uncertain lookup is not absence.
- Durability: after creating and fsyncing an ownership/journal/control file, fsync its parent directory on POSIX before dependent mutation. New directories also require the containing directory entry to be durable. Publication failure blocks dependent mutation; do not catch it and continue. On Windows do not attempt unsupported directory opens: record the exact file-fsync/host-directory limitation and obtain explicit acceptance of that limitation rather than claim power-loss durability. Atomic publication or acknowledgement is needed for interprocess readers to avoid treating a visible partial file as a completed record.
- Sanitized evidence minimum: preserve typed JUnit counts, selected node, pytest exit, launcher exit, fixed qualification profile/admission classification, and the existing properties listed below. Validate required values and emit a fixed-schema result; no arbitrary property keys/text or failure messages. Bind isolated_database_name to the exact ownership journal identity, and source hashes to the approved source manifest. Do not publish credentials, OCR text, raw paths, SQL or raw XML.

Existing properties available without changing the product test: `admission_mode`, `qualification_profile_id`, `isolated_database_name`, `profile_digest`, `observed_runner_elapsed_seconds`, `attempt_child_pid`, `attempt_child_exitcode`, `attempt_child_alive_after_cleanup`, `containment_elapsed_seconds`, `receiver_alive_after_cleanup`, `runner_quarantined`, `supervisor_identity`, `source_supervision_identity`, `ocr_worker_sha256`, `ocr_source_sha256`. Require exact fixed profile/supervisor strings, digest/source hashes, positive integer PID, integer exit, finite nonnegative elapsed values and strict parsed booleans; success requires child/receiver alive=false and runner_quarantined=false. Preserve measured times without promoting them into300s exhaustion evidence.

Important actual-source exception: `isolated_database_name` and `profile_digest` are each recorded twice on the success path. Accept their two identical values and reject conflicts; reject unexpected duplication of other required keys. Do not reject the unchanged test merely for these intentional duplicates, and do not silently last-value-win. Missing later properties in failed/setup runs must remain explicit unavailable evidence, not fabricated values.

The unchanged node does not publish run/OCR/verification result UUIDs or region counts. Do not invent them or add a DB query/test edit merely to satisfy review wording. For this narrow proposal, retain an explicit assertion-based witness tied to the exact test-source hash and clean setup/call/teardown result: the existing assertions verify SUCCEEDED/COMPLETE, result-link consistency, positive regions, UNVERIFIED/NO_EXPECTATIONS and API reads. Distinguish that witness from independently exported row identities. This clarification narrows finding4 to existing properties and source-bound assertions.

Three additional diagnostic corrections remain:

5. Preserve actual pytest exit independently of launcher exit. If pytest returns1 and XML parsing/profile extraction subsequently fails, do not replace its exit with2. Record stage, observed pytest exit or null, launcher exit and result/cleanup uncertainty separately.
6. Snapshot CREATE/START control error/exit before reconciliation; later inspect must not overwrite it. Retain bounded typed original-operation and reconciliation outcomes separately, including timeout with unknown original exit.
7. Pytest yield-fixture finalization resumes the generator; a test-body exception is not thrown into database_scope's generator except block. Therefore fixture-error only covers errors actually reaching that generator. Retain closed enums for setup/call/teardown outcomes from pytest reports or carefully parsed XML, no longrepr/message. Normal assertion failure before profile properties must still preserve observed counts/stage and pytest exit. Separately retain fixture/cleanup/release errors without replacing the original test result. If evidence cannot be written, remain unresolved; no false complete record.

These are actionable runtime-proposal corrections only. Pure core/tests and their42PASS are unchanged; no fake rerun is requested.

The packet can report42PASS for the one pure fake invocation and the above static findings. It must not report runtime proposal application-ready PASS until corrections are reviewed against new exact hashes. No runtime/DB/model/build checks occurred here; external prerequisites and separate application/execution gates remain. Historical279/14/service/fencing/parentOOM scopes are unchanged; Windows3/historical cleanup2/04/08/admission/allAC remain held. No production/platform acceptance follows from these fake results.

## Latest provisional application packet review

Independent static read/AST/text/hash checks confirm:

- All117 current baseline raw identities match inventory16; three new source targets are absent.
- All four map entries match their prospective raw bytes and sizes; prospective Python parses as AST without import.
- Source contract has exactly120 unique paths, equal to117 baseline with replaced conftest plus the three new infrastructure modules; each proposed hash matches.
- Regenerated unified diffs match the full application patch after CRLF-to-LF text comparison. No patch was applied. Raw-byte application authority is the map/prospective files; this textual diff check does not authorize newline normalization.
- Removing only the opt-in prefix/database branch and three opt-in hooks leaves the original fixture AST unchanged. This is static preservation only.

Exact packet identities:

| Artifact | SHA256 |
|---|---|
| application-map-17.json | 8eea23901a1562b32f0dd6d8d4e326749764937f71a6f4f8bd1b14810278011f |
| source-contract-17.json | 7178248a163a47a6f230bf40b541d15c051bac65c7a17f9ac2d9d98d3507dc8d |
| application-17.patch | f0c3902b1e1a46b466a59d85f6e533133f01511d207bc7bf68aecd80a37ba3cc |
| runtime-17.py | 3c6f7ad9f334f06809f855f0f11fbf38182b0ebd87186602b7dcbe69ce3827c3 |
| wrapper-17.py | e54d631af095d3219d445ba81e7d4ad9d744bc949d55f33c9185bb45c6b017f4 |
| conftest-proposed-17.py | d703687d35b974f95579da9dbc4999f6d161a55a832a4830b880ea0cc1de7347 |

Pure core/tests remain the frozen42PASS identities. Current code addresses resource/mount/platform inspection, never-started state, POSIX directory fsync, separate CREATE/START response retention, separate pytest/launcher exits, pytest phase-outcome hooks and sanitized child/source/result facts. New owned-database result SELECT is statically consistent with the model table/column names; native_packages is a list in paddle_engine. It is proposal code, not a query performed during review. Intentional duplicate DB/digest properties receive exact multiplicity/equality checks.

Two protocol blockers remain in these exact bytes:

1. `record` and `durable_json` publish the final name before write/flush/fsync completion. The watchdog acts on watchdog-owned/phase file existence, so it can consume a partial or not-yet-acknowledged publication. Require atomic complete visibility or an explicit completed-publication protocol before those readers act. Directory fsync alone does not fix the race. Keep no-overwrite ownership semantics and fail closed on publication errors.
2. Decoded CREATE candidate text is passed to container inspect before checking it is exactly64 lowercase hexadecimal characters. Validate first; malformed reply must enter only the existing one exact-name reconciliation path, never become an arbitrary inspect selector.

These are the only remaining code corrections requested by this provisional review; no runtime/fake expansion is requested. Corrections change runtime/wrapper identities and require map/contract/patch regeneration and exact rereview, without changing or rerunning frozen pure tests.

Implementation documentation correctly treats current Windows-host DIRECTORY_DURABILITY_UNSUPPORTED as a genuine blocker before root/watchdog/Docker operations (null inputs block earlier). The proposed host-specific publication interface is documentation only, with no alternate host/platform implementation or ACL workaround. POSIX fsync does not establish universal crash survival. Product Windows qualification/admission requirements remain separate. New-image, model/DB/network/approval prerequisites remain unresolved even after the two code corrections.

## Final corrected candidate: static PASS, execution HOLD

The final two protocol corrections are verified by static source inspection. Both writers create an exclusive same-directory temporary file, write/flush/fsync/close it, atomically link it to the final name without overwriting, fsync the directory, unlink only the owned temporary link and fsync again. Failures propagate; no broad cleanup or retry is introduced. Independently consumed receipts, phase/outcome/result records cross a directory-fsync barrier before parsing/acting. Phase content must equal the expected phase record before transition. Final-name visibility therefore no longer exposes a partial file; the consumer barrier handles visibility before the producer's directory flush returns. Filesystem support and actual crash behavior remain untested external conditions.

CREATE response candidate is now checked with fullmatch `[0-9a-f]{64}` before any candidate-based inspect. Invalid text enters the existing bounded exact-name reconciliation path. No arbitrary inspect selector is dispatched from malformed CREATE output.

Independent static binding checks were repeated only because these proposals changed: all117 baseline identities unchanged, three new target files absent, four prospective raw files equal their map sizes/hashes, four AST parses successful, exactly120 contract paths/hashes, and regenerated full unified patch text matches after newline comparison. No patch application or source normalization occurred. Fixture bytes remain unchanged from the independently checked three-hook residual-AST version. Pure core/test identities remain those of the one42PASS execution; no tests were rerun.

Final frozen identities, prefix `.orchestration/reports/BACKEND-OCR-001-realrunner-`:

| Suffix | SHA256 |
|---|---|
| conftest-proposed-17.py | d703687d35b974f95579da9dbc4999f6d161a55a832a4830b880ea0cc1de7347 |
| core-17.py | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |
| runtime-17.py | a651143082e5bdb8b8c17a01c4decf713cf28e5aa0f9d8eb4f4ef85d257f8fe6 |
| wrapper-17.py | 069abc4bf6b91ac7f6a5a92c72fa4ba456a4f9a7825f36694ec507f98aae4bca |
| source-contract-17.json | a19c92a0dc9631468f99bb52311124f5a2aa8d943461524469876f6fe61893dd |
| application-map-17.json | 70b888e25f2ab991398a3813362c5c0bd60407c6f268334f6c4ae0b9733f07a1 |
| application-17.patch | aeca3f2096571c613c98fa2f55cf41c974ba93ee840262362db1496b3f784b0e |
| implementation-17.md | cab08bdd22857d4b47f30d7eb8079feb031402f9d67c357ddbcf6bcd1441ea7e |
| fake-tests-17.py | 4f11dcd4991bf3bd704d5b9afedd91d3fcee27342ede905e488b01717bd43184 |

No further code correction is requested within this static proposal review. This is not proof that the real adapters, SQL, filesystem or watchdog work at runtime. The42 passing tests exercise only the unchanged pure core/fakes, not later runtime corrections. Source application needs separate authorization; a new image and its exact source/model/approval bindings remain future work.

Current Windows host fails the explicit POSIX directory-durability gate before root creation/watchdog/Docker; filling null inputs cannot remove it. The next host adapter remains an interface/conditions proposal only; no host switch, alternative platform implementation or security change is approved. Actual model access, dedicated PostgreSQL identity/role/exclusivity, controlled network, approved evidence storage and credential/Architect/PM inputs remain unresolved. Product Windows/Linux qualification and admission holds remain distinct and unchanged.
