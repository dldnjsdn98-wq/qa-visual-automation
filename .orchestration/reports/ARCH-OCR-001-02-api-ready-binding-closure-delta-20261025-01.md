# ARCH-OCR-001 /02 - binding and closure delta

Revision api-ready-binding-closure-delta-20261025-01; completed 2026-10-30 Asia/Seoul.
READY_FOR_REVIEW_DESIGN_ONLY. Root C:/Dev/qa-visual-automation.
HIGH / requested gpt-6.1-sol/high / actual unverified; PM Astra/medium. Temporary policies expired. Branch/commit null/null, not queried.

## Decision

Propose one new03 source/fake slice: a small bridge from the accepted observation gate to real application interfaces and parent completion handling. No implementation or execution occurs in this02 assignment. Actual02 remains NOT_AUTHORIZED: source progress cannot satisfy the failed predecessor's closure guard.

Reuse prior analysis,08 actual01 failure acceptance and03/08 r2 submissions. Do not repeat the completed next-slice design or24/172/9 and8/120 tests/reviews. TRANSPORT/WIRE CLOSED applies to r2 inert source/recorded fakes; SNAP remains inert-only, EXIT fixed-fixture -File-only. Real app/driver/ASGI binding and historical -Command exit cause are unproven.

Current targeted measurements match the delegated pins:
-08 r2 report14274 / eb306ec770f74d977951b73ec05e44cbe68a49baea0ed4acd5cd92c638882913;
-matching handoff5265 / a0dae524e5447e1b7ae24b00d0770de32456f362e246612a75ee7dec44deda51;
-original20261023 check.ps1:7004 / 3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e.
The08 pair lives under .orchestration/{reports,handoffs}/REVIEW-OCR-001-08-api-ready-observation-20261025-r2.md.

## Exact proposed03 scope

NEW files after08 independent delta review, PM adoption and exact implementation activation:
- backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py
- backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1
- tests/backend/test_prototype_ready_runtime_binding_delta.py
- backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1
- Own BACKEND-OCR-001-03-api-ready-binding-delta-20261025-01 pair/new bounded evidence.

03 alone owns these changes;04/05 need no files. PM remains shared4 writer. Preserve existing r1/r2 sources, caller fixture, cases, validation entries, manifests/seals, original ready/check/policy, actual01 and old reports. Bind new dependencies in new owner evidence; no r1/r2 copy, new general runner or regenerated old manifest.

runtime-binding.py has definitions only, no executable real entry or automatic app/driver import:
1. BoundObservations wraps/subclasses the pinned r1 ConnectionGate; r2 re-exports record decisions but NOT ConnectionGate. Load the explicit named dependency. Preserve r2 strict protocol2/transport resolution.
2. bind_engine_events(engine,event_api,gate,target) maps do_connect to gate.connect(lambda:dialect.connect(**fixed)), with target rejection before connector. This brackets DBAPI entry, authentication/identity, handoff and owner close. Never use old gate.open or duplicate verify_connection.
3. One checkout latch checks raw identity; checkin calls gate.checked_in(raw); cursor/error callbacks use gate.sql and gate.sql_finished. Dialect/native setup and SQLAlchemy callback counts are distinct.
4. bind_lifecycle(app,socket,cycle,uvicorn,gate) reuses original20261023 observe/parse_response via a narrow lifecycle-record/request adapter, never original run(). Legacy RequestGate assigns .active: forward that property assignment to gate.active(bool), rather than overwrite its method.
5. Lifecycle fields and request counts use the SAME gate lock with exact field/type bounds. Never mutate a detached snapshot or expose an unlocked authoritative dict. r1 mark excludes failure, so a small binding-local failure latch must set failure under that lock, preserve the first DB failure and avoid inventing a DB diagnosis. Do not reacquire the nonreentrant lock through base methods while holding it.
6. finish_observation uses gate.outer_cleanup(dispose), then gate.wire and r2 decisions only after the request completes. Busy/no valid snapshot/no handle/unconfirmed close remains incomplete or UNKNOWN. No second speculative close/dispose.

Reuse existing helper definitions and fixed5434 DB/user,0004 head, read-only bounds, loopback8003, dedicated absent storage and root.env/secrets-dir suppression. Do not copy the old run orchestration into another executable path. If observe cannot be reused through the small adapters,03 reports the precise interface conflict before expanding scope.

caller-binding.ps1 is a fixed bridge, not a replacement launcher:
- Get-ReadyBindingDescriptor returns only fixed source/dependency/protocol2 descriptors, no arbitrary command/path/argv.
- Resolve-ReadyBindingCompletion calls accepted r2 Resolve-DiagTransportReply and preserves child(all53 fields or null), accepted, health and lifecycle. Old protocol1 Resolve-ReadyReply must not consume protocol2.
- Invoke-ReadyBindingFake exposes only fabricated monitor/exit adapters to the focused harness. No real-command branch, credential loader or process launch.
- Keep actual outer exit, wrapper decision and native exit distinct. Specify immediate exact-int capture and explicit eventual outer exit forwarding; the real topology remains unproven. Existing caller.ps1's complete no-native fixture checks cannot be parameterized into production under its old acceptance.

## Minimal future fake validation

Proposed fixed command, NOT_RUN:
~~~powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1'
~~~
Only new pure PS bridge assertions plus this single fixed project child:
~~~text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short
~~~
Existing PS7/project root; clean fixed pytest controls, no bytecode/cache/autoload. Tripwires deny real app/driver imports, network, credentials and file mutation; no child beyond the fixed pytest child.

Cover the NEW glue: event registration/fake ASGI request through the actual new callbacks; target rejection before connector; normal ownership/checkin/SQL/full53 outcome; connector raise before handle preserving NO_HANDLE_UNKNOWN; returned-handle failure/first-failure/once-close mapping; late callback and snapshot locking; PS bridge full/partial/UNKNOWN and outer/native mismatch; one exact-int fabricated exit capture. No old matrices or nine exit processes.

Necessary1/max2 per fixed new purpose, stop on sufficientPASS. Preserve any failed source/results; no unchanged rerun or counter reset. Count actual wrapper/Python starts and confirmed completion. Owner implementation/fake review is not real caller/DB qualification.

## Closure blocker and evidence limits

actual01 cycle64d70621207a4af1a926f312dbb24656 / grant2914e77b1d294548a18d6d787dbaff57 stays CONSUMED. Accepted failed evidence records request1, connect_attempts1, physical_connections0, connection_closedfalse, DBcompletionUNKNOWN and parent exit/draintrue.

physical0 means no normally returned handle observation, not no network/DB/authentication contact. Saved evidence does not identify the exact connector cause, actual HTTP status/body, a completed in-flight driver call or attributable handle closure. Process exit/drain, engine.dispose, no log, elapsed time and fakePASS cannot fill that gap.

Original check49 rejects connect_attempts>0 with connection_closed!=true; current actual01 satisfies this rejection. Both reused predecessor-safe functions keep this conjunct. Retain actual02NOT_AUTHORIZED/readinessFAIL/finalPhase3BLOCKED. New fields/paths, grants or renamed purposes cannot route around it. New source must reject this predecessor before any credentials/child/socket/DB work.

Stored evidence can establish the recorded owned process's completion and honest failed publication. It cannot establish historical client-handle closure or exhaustive server/global quiescence. Even an independently reviewed contemporaneous supplementary close event would not automatically satisfy the current guard: it has no supplemental-evidence input and the original receipt remains immutable.

No separate live observation is necessary for source/fake development, so no collector is commissioned or executable command/query proposed. Current scoped server-session absence would only answer a present visibility question, not prove past closure, unauthenticated/in-flight absence or permanent safety, and would not pass check49. Any later genuinely needed read-only observation needs its own exact question/target/query/privacy/count/termination contract. Do not expand into host/Docker/process inspection or session termination.

Under the current contract and record, actual follow-up is unavailable. Recommend retaining the block. If PM seeks a different disposition of irrecoverable historicalUNKNOWN, that needs a separate exact policy decision and independent review. This delta proposes no check49 change, historical false rewrite, grant reset, new-path bypass or normal development reapproval question.

## Completion and actual work

This pair -> existing08 independent delta review -> PM adoption -> exact03 source/fake implementation activation ->08 minimum implementation/result review. Do not activate03 merely on02 delivery. Track BIND-SOURCE separately from ACT01-CLOSE(UNKNOWN) and CALLER-REAL(unproven); closing source work does not release actual execution.

Architect02 actual work: prior successful reads/analysis reused; current liveAGENTS/02 role read, selected public hashes/guard lines compared, finite destination ancestry/absence checked. No source implementation/import/parser/test/Python/native/HTTPDB/hostDocker/processprobe/credentialread-stat-hash-decrypt/install/ACL/security/delete/commit/push/deploy. Tests NOT_RUN. No shared4/other-role/history changes, helper restart or new chat.

Old10/25 write request had no terminal approval/denial/success in this context. A result-only query on old cell10 returned "cell 10 belongs to a stale code-mode host generation". This is an environment result, not permission or file-write evidence. The old command was not reissued; no old approval is inferred. Current own-document authority derives from liveAGENTS/10/18 and10/30 delegation; any current tool permission is separate. Both destinations were absent before this publication.

Only this NEW report and matching handoff are published; whole-read/bytes/hash are delivered to PM. Completion date is10/30; the10/25 filename is the retained assigned revision identifier.
