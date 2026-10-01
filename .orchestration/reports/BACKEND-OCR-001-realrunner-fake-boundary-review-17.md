# Independent pure/fake boundary review17

Disposition: **PASS_EXACT_PURE_FAKE_BOUNDARY**. This gate covers only the one parent-owned scoped fake invocation permitted by PHASE-3-realrunner-lifecycle-design-01.md, after the parent's own static PASS. It is not approval of source application, runtime adapters, fixture execution, watchdog execution, build or native qualification.

Exact raw SHA256 bindings, under `.orchestration/reports/`:

| File | SHA256 |
|---|---|
| BACKEND-OCR-001-realrunner-core-17.py | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |
| BACKEND-OCR-001-realrunner-fake-tests-17.py | 4f11dcd4991bf3bd704d5b9afedd91d3fcee27342ede905e488b01717bd43184 |
| BACKEND-OCR-001-realrunner-fake-tests-design-17.md | a077543180ee0627c3166162fe1e2ba78659b6b678a2f8b95b81ea14193f9f5e |

## Side-effect inspection

Reviewer read the core and tests, their corrections and final design, and verified these hashes without importing or executing them. Core imports only json/re. Its module body defines literals, functions and classes; there is no resource operation or runtime-adapter import. Tests import stdlib importlib.util/json/pathlib/sys/unittest and load exactly the fixed adjacent core path. That load is intentional code execution in the future parent run, not a product/fixture/runtime-module import. No variable path or test discovery selects other project modules.

The injected clock stores an in-memory number. Journal and database adapter store synthetic dictionaries, lists and booleans; mutations are fake state changes. No test opens model/config/credential paths, changes environment, writes files, starts threads/processes, sleeps, connects to a database or network, or constructs real adapters. Path usage constructs the sibling module path; importlib performs the required code-file read. sys.modules registration is process-local. Standard-library module reads are expected, not model/source probes.

Use the existing approved interpreter in isolated, no-site, no-bytecode mode (`-I -S -B`), directly targeting this exact fake-tests file, optionally `-v`. Do not use pytest, broad unittest discovery, an adapter wrapper or product fixtures. No optimization flag: the fakes contain assertions. Parent captures stdout/stderr/exit and before/after hashes in fresh authorized evidence only. Frozen core/tests must be rechecked before dispatch; any identity change invalidates this gate. Stop on unexpected side effect, denied write or failure, with no automatic rerun/escalation. Runtime/proposed fixture modules stay unloaded.

Exact proposed one-shot PowerShell command, cwd `C:\Dev\qa-visual-automation` (NOT_RUN by reviewer):

```powershell
& 'C:\Dev\qa-visual-automation\.pytest_cache\agent-clean-win\Scripts\python.exe' -I -S -B 'C:\Dev\qa-visual-automation\.orchestration\reports\BACKEND-OCR-001-realrunner-fake-tests-17.py'
```

Parent shell may redirect stdout/stderr to its fresh own17 evidence and immediately retain the actual exit code; no additional test invocation or subprocess adapter is included. Parent has reported completion of its independent static boundary inspection. This report revision only makes the command explicit; core/test gate identities are unchanged.

## Corrected findings and coverage

The prior safe_result numeric-cleanup finding is corrected by `require(type(cleanup) is bool, 'RESULT_CLEANUP_TYPE')`. The independent rejection test for1/1.0 is preserved; its historical comment is explained by the current design. Productive deadline tests now enter setup first. Added tests cover absent/expired setup, exact120 equality and119.999 acceptance, and teardown/recovery entry after setup expiry within the absolute600 budget.

Source inspection counts42 test methods, with additional subTest iterations. This is not a collection count or42 PASS. No test was run by reviewer. The test design uses independent synthetic input and tests operation ordering/permission, prepublication failure, collision, ambiguous CREATE/DROP outcomes, identity drift, writer fencing, deadline boundaries, input validation and sanitized error classification. It does not merely assert a copied internal state machine.

## Limits retained

This gate establishes safe scope for the fake run, not complete correctness of lifecycle policy. In particular, allowing cleanup phases after expiry does not independently prove that an expired productive phase cannot later be promoted to success; that remains a runtime/supervisor integration review item. Boolean fake verifications do not establish real server lease/OID identity, writer termination or directory durability. Fake RuntimeError is not OS interruption or BaseException survival.

Migration/body execution, Docker resources/mounts, real DROP, watchdog survival, actual control-timeout enforcement, result retention and arbitrary log redaction are outside this pure test boundary. Earlier runtime-proposal correction findings remain separate until checked against a frozen corrected implementation. A passing fake result cannot resolve missing model/DB/network/evidence prerequisites or activate source application/native execution.

Reviewer performed read/hash inspection and wrote only this report. No imports/tests/runtime/probes were performed. Requested Mill Sol/high configuration is unverified. Broader review17 will separately evaluate corrected proposals and the parent's one saved fake result; all production/admission/platform holds remain unchanged.
