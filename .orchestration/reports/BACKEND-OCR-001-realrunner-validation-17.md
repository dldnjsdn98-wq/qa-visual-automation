# Proposal17 one scoped fake validation

Actual result:42 tests PASS,0.005s, process exit0, exactly1 invocation. These are independently authored in-memory lifecycle/input/result tests, not the29 unexecuted proposal16 cases and not OCR/native/DB tests.

Required gates were read before dispatch: parent static fake boundary JSON and Mill independent PASS_EXACT_PURE_FAKE_BOUNDARY SHA256 `d64160258fba2b8e194281b0b801b20001f4749a3b270a5b781c2d61267ff5e4`.

Exact command, cwd `C:\Dev\qa-visual-automation`:

```powershell
& 'C:\Dev\qa-visual-automation\.pytest_cache\agent-clean-win\Scripts\python.exe' -I -S -B 'C:\Dev\qa-visual-automation\.orchestration\reports\BACKEND-OCR-001-realrunner-fake-tests-17.py'
```

Parent PowerShell redirected stdout/stderr to the freshly created own directory `.orchestration/reports/BACKEND-OCR-001-realrunner-fake-evidence-17/`, with attempt.json written before dispatch and result.json immediately after capturing LASTEXITCODE. Retained files are attempt.json, stdout.log, stderr.log and result.json. The script's stderr states `Ran 42 tests in 0.005s` and `OK`. No second invocation occurred.

Before and after hashes:

| Loaded evidence file | SHA256 |
|---|---|
| Pure core17 | c9afdbc33e26dac3df6284a39b2c867511817e78a96162e1883ed0c7ce598dd6 |
| Independent fake tests17 | 4f11dcd4991bf3bd704d5b9afedd91d3fcee27342ede905e488b01717bd43184 |

Only fixed adjacent pure core was loaded using importlib; its dependencies are stdlib json/re. Tests use in-memory clocks, journals and adapters. No proposed or product fixture/runtime/wrapper import, pytest discovery, real DB connection, network/native/subprocess adapter, model access or source application occurred. Parent shell launching this approved interpreter and capturing fresh evidence is the explicit one-shot authorization, not use of the actual subprocess adapter.

Coverage includes publication failure before resource access, exact-name collision, ambiguous CREATE/DROP with either actual fake outcome, ownership changes, unconfirmed/interrupted writer fence, mutation-intent publication failure, exact deadline equality and absolute600 limit, no phase reset, strict input size/types/duplicates/unknown/null validation, nonsecret error classification and numeric1 not accepted as boolean cleanup attestation.

Not demonstrated: actual SQL timeout/cancellation, server exclusivity/lease, filesystem durability, Docker identity/resource/mount enforcement, watchdog survival, native/model OCR, real teardown, log/XML sanitization implementation, applied imports or image contents. Those runtime adapters were inspected only. A42 PASS result cannot authorize source application or activate real qualification; separate exact source review and PM gates remain mandatory.

Other parent static work: AST parsed all four prospective files; ordinary fixture AST compared equal after removing the opt-in prefix/branch/no-op hooks; current fixture raw hash remained5561e5cd0d490b9385075b9d8a34b725752223ffda695c8bf51c6c610e2da79b. The first fixture text read used host cp949 and failed decoding Japanese text; the UTF-8 static read succeeded. This was not a fixture import/test failure or retry of a denied operation.
