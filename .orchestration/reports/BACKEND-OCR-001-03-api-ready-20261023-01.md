# BACKEND-OCR-001 / 03 — API-ready source and pure validation

Owner: Backend03. Submission: SOURCE_AND_PURE_READY_FOR_REVIEW; independent08 verdict PENDING. This submission completes the activated source/synthetic preparation only. Real readiness execution is NOT_RUN. Branch: null; commit: null.

Implementation difficulty: HIGH, because the original readiness route, authenticated single DB connection, HTTP admission, synchronous cancellation and evidence publication must agree. Requested implementation model: gpt-6.1-sol/xhigh under the temporary implementation policy; actual: unverified. Completed work is retained without model-driven restart.

## Implemented behavior

The new isolated development harness prepares one nonce-bound GET `/ready` through the original application route and engine. Product API, schema, readiness implementation and dependencies are unchanged. Fixed future target: 127.0.0.1:5434, database `qa_visual_proto_isolated`, user `qa_visual`, head `0004_phase3_ocr_verification`, DB run `c85d2ff4075a401a99823b6cd657459e`; private HTTP listener 127.0.0.1:8003. Separate storage target: C:/Dev/qa-visual-automation/storage/prototype-api-ready-20261023-01. These are source settings, not observations of a running service.

The parent verifies nonsecret input pins and full ancestor paths before the later credential-provider step. A separately activated real run would reuse the existing credential loader, pass the password only in child environment, clear that environment in finally, and avoid password argv, raw exceptions, logs or credential hashes. The child uses the project Python with `-I -S -B`, a fixed clean environment and process-local suppression of ambient .env/secrets-directory settings. No real credential file was read, decrypted, statted or hashed for this preparation.

A do_connect gate installed before application import admits at most one connection during the admitted ready request, and rejects premature or second connections before the callback. The returned DBAPI connection belongs to the original engine. It requires observed `pgconn.used_password is True` and strict typed identity results on that same connection: database/user, server port5432, read-only transaction/session defaults, fixed timeouts and exactly the expected public alembic head. A strict-row fix, including bool/int/float distinctions, was completed before the first validation and final pinning.

The identity query has a separate native-cursor counter. SQLAlchemy cursor events require the same raw connection, SELECT/SHOW statements, no executemany, and a bounded count of 2..32 for full PASS; checkout/checkin must refer to that same raw connection. This does not count every dialect-native startup operation or establish universal direct-native DB isolation.

The retained HTTP socket admits one nonce-bound request with no query; there are no other routes, health polls or retries. Full PASS requires exact HTTP200/ready JSON/UUID4 X-Request-ID plus independent DB, drain, close, disposal and child-publication evidence. The flat result protocol checks 47 exact keys and types, including mode, nonce, positive/failure flags and counters. Publication failure exits4 without replacing prior observations with success.

Synchronous connect/cursor/return guards prevent unsafe close/dispose from the event loop while completion is unconfirmed. An async timeout does not prove termination of synchronous DB work. Startup2s, request10s, client-close1s, shielded shutdown4s and cancellation observation0.5s are finite targets. Parent monitoring remains20s+3s with bounded streams and owned-child termination only. Slow imports, OS scheduling and descendants do not acquire hard termination guarantees from these values.

## Exact new source pins

| Absolute path | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/check.ps1 | 7004 | 3c1dc5072556efe13002f0388eb08c04cc5983bffb28ebaade2d0e1e79c4999e |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/policy.ps1 | 6483 | e07d976d20b18c93aeeaa0444499b3493f6e07dc03dc945767755eb943212dbe |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/ready.py | 20252 | d10a2efa22b1cc1c7e3c295e39491a77472a8dd8bab2812fc0bd924564be01fe |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/validate-pure.ps1 | 9532 | 5f446312faf9a34aed0b0d0eee2c9d917629577527260191266f0e43f6287c40 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/input-pins.json | 26354 | a1658704874abdbc3e6efbe04c1d240ff72b178b40ffb3c83de8b67d5849865d |
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_slice.py | 39798 | 9d9b30184a001eb4ffa4adb0096135824633d5bb178abe1341cf5c02c99e22f7 |

The new manifest binds151 selected inputs; final151 hashes matched after the validation. This is selected input binding, not exhaustive transitive-package or ABI attestation. Historical health manifests and consumed results remain unchanged. The preliminary new manifest before the strict-row correction is preserved separately; final rebinding preceded validation and did not reset a consumed cycle.

Architecture input: C:/Dev/qa-visual-automation/.orchestration/reports/ARCH-OCR-001-02-prototype-next-slice-20261023-01.md SHA256 b53b88052dc374d09b7e11fd92a8eaeac7109cea69ce7a27478c9c8ce2dce4d9, matching handoff at C:/Dev/qa-visual-automation/.orchestration/handoffs/ARCH-OCR-001-02-prototype-next-slice-20261023-01.md SHA256 aebb7ebf5fd46faa888504dda39aa68af02ab1959f92c28ae9b95c86199b7236. Historical pending health wording does not reopen its already accepted actual result.

## Actual validation and evidence

Exactly one invocation, maximum2 for this fixed purpose/source cycle; sufficient PASS closes further validation. No second test invocation was made.

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/validate-pure.ps1'
```

Inner command, working directory C:/Dev/qa-visual-automation:

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_slice.py --tb=short
```

Clean child environment includes PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='' and PYTEST_PLUGINS=''; unrelated inherited variables are stripped. Backend conftest is excluded. Pure seams are loaded inertly; effect tripwires prohibit actual app/driver imports, network, subprocesses, threads and filesystem mutations and retain a denied-effects list even when an exception is caught.

Result: PASS, PowerShell63 assertions; Python36 tests and521 subtests PASS in0.36s. Python attempts1, exit0, termination_confirmed=true; stderr empty, error null. UTC start2026-10-23T14:58:20.4813269+00:00, end2026-10-23T14:58:21.7478855+00:00; elapsed1250ms. Actual tool06d3d0 exit0, wall1.5071235s. Dispatch reservation preceded execution. Saved stdout exactly equals the receipt plus its final CRLF.

All following evidence is under C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-20261023-01/:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| pure-dispatch-01.json | 1696 | 4b736b7fd968d5159275db5d4a1ce42831a32750438818968cae901cfc1e55eb |
| pure-01.claim | 1496 | 61e0312b40abdd570bb6a524b3680268520bd8bd4477c67ea6fd6546d332cb51 |
| pure-01-result.json | 1667 | 7137b1413f755a6e5d2f5670053a50271d5610246cc766a7e31da1ab10bbd9b6 |
| pure-01-stdout.txt | 1669 | 2055213de63558b8d21549558c0dfb0e5c5b31e8b8787ce0f53ce16803d0f98a |
| input-pins-before-strict-row.json | 26354 | 67fd85ca7fd7d98a5060e7129e84aa10d2db999606cc31de11d2eb85a8082c7d |
| source-evidence-seal.json | 2748 | 848577ec16550e767ce66d4577ec54c6b47aa10df9b26e4f4b30648a514332c9 |

On continuation, readback9f8e19 verified all11 seal entries unchanged, exit0. It was saved-file read/hash only, not another test. The report/handoff targets were absent before creation. No new runtime, install, deletion, ACL/security change, commit, push or deployment occurred.

Completed helper Jason/01a16938-6339-73a3-bdb7-9f45374a18b0 authored only the focused test source, with requested gpt-6.1-sol/xhigh and actual unverified. Helper executions0; completed/closed. Parent incorporated the strict-row correction before validation. Helper review does not replace independent08. No duplicate helper was created on continuation.

## Limits and next gate

Real credential access, driver/app/native imports, DB connections, HTTP/socket probes and actual ready runtime: NOT_RUN, actual invocations0. Synthetic tests cover pure policy/protocol/counterexamples, not real SQLAlchemy hook wiring, driver startup, password authentication, credential loading or lifecycle. There is no physical-container identity, global quiescence, write/ORM/OCR/fullPhase3 or product acceptance claim. No acceptance ID is promoted.

Next: existing08 reviews these source pins, pure evidence and exact future command; PM then decides an exact real activation under the existing internal gate; Backend03 executes only that activation;08 reviews its actual result. No additional user approval question is introduced for ordinary in-scope development. Submission delivery, reviewer start, acceptance and runtime activation are separate states.

The following is a future command for review, NOT_RUN:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/check.ps1' -ActivationSha256 '<PM_EXACT_ACTIVATION_SHA256>'
```

The fixed future activation path is C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-api-ready-exact-activation-20261023-01.json. Backend03 has not created an activation or actual claim/result. Source expects API_READY_EXACT_ONE_ATTEMPT, execution_authorized=true,32hex cycle/grant IDs, typed attempt1/2 and the exact manifest/entry pins above. Attempt2 additionally needs a pinned previous result, explicit remaining-attempt disposition and confirmed safe prior termination/DB cleanup; prior PASS prevents it. No automatic retry/reset or reuse of consumed health/schema/pure grants is allowed. New actual evidence would be actual-01.claim/actual-01-result.json in the own evidence directory, with02 only if separately activated.
