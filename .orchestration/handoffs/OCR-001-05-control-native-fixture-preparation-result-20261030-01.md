# OCR-001 /05 benign native fixture harness preparation result

- Owner05/original chat `01a07127-0569-7a52-baa7-9829f2886e1b`; requested sol/high, actual unverified. Branch/commit null/null. IMPLEMENTED + NEW_PURE_PASS; native candidate PREPARED_NOT_AUTHORIZED, actual native runs0. Independent08 risk review requested through PM; source acceptance not claimed by owner.
- Activation full-read: `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-control-native-fixture-preparation-20261030-01.md`,4789/SHA256 `8653c75e8218dd7ff56c556d93debf46920748b3b935e21f477b5e59700f09a3`. New source/test absent before implementation. Exact fixture and negative names were observed absent before and after the pure run.

| New artifact | Bytes | SHA256 |
| --- | --- | --- |
| C:/Dev/qa-visual-automation/worker/ocr/preparation_control_native_fixture.py |12538|`4299a408ad31b386a69b5704993a7e5806b5214ae2419682129345ddbfeb1d0c`|
| C:/Dev/qa-visual-automation/tests/ocr/test_preparation_control_native_fixture.py |13528|`3091a84942460ab1e0c432a734a3c261ba8f98d2b276c17cb7e1029535d27942`|
| C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native01.ps1 |7577|`556bb66c84cb53f4178bb4cb1c76d708e6bcfa67e816eb9e13f9406f0acdf84f`|
| C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/native-candidate01.json |5893|`52745fa6ab05e71e78a8c9e3ae93832867addc496e4da793919cdb1f17e579d6`|

## Concrete source and prepared candidate

FixtureHarness directly composes accepted ControlOSSession. Its finite scope keeps fixed packet/five-source records without opening them; its only opens are the two new exact review names below. Positive flow: same owned handle metadata/size, exact immutable87 bytes, EOF, second identity/metadata, explicit confirmed close. It captures signatures, ABI dimensions, identity/path/size, byte SHA, counts, immediate last-error, partial raw bytes as hex and lease/close history. No collect/collect_fake/claim/result/payload code runs. Single-use with no reopen/reset/finalizer; only a definitely owned positive lease gets one cleanup close if not already attempted.

Negative flow opens the never-created allowed review path using OPEN_EXISTING. Expected only: INVALID_HANDLE_VALUE18446744073709551615, exact CreateFileW/INVALID_HANDLE/last-error2, one diagnostic capture, exact negative lease path and acquisition UNCERTAIN. Access-denied5, path-not-found3, NULL-with2, stale0 and API exception are infrastructure/protocol failures. If the negative path unexpectedly exists, no bytes are read; its definitely owned returned handle is closed once and the harness fails. Expected negative failure never clears provider stopped/UNCERTAIN history: mapping_match can be true while one invalid-handle lease remains retained. Positive closure and negative uncertainty remain explicitly separate.

Module import/construction/default main perform no OS/DLL/fixture work. Default CLI returns NATIVE_DISABLED; only exact `--native-benign-fixture-v1` enters the native branch. That branch imports stdlib, requires sys.platform win32, loads and verifies only three named accepted source files (entry/binding/provider), explicitly binds `ctypes.WinDLL("kernel32.dll", use_last_error=True)`, and records loader/name/ABI/runtime provenance. This is explicit known-name loading, not DLL image-identity proof. The inner port evidence stays INJECTED_FFI_UNQUALIFIED; the native envelope, if later run, identifies EXPLICIT_WINDOWS_CTYPES_CHILD_UNQUALIFIED. All paths remain native_status NOT_READY, execute=false, authority=false. Flags/manifest are effect opt-ins, not authorization.

The native parent wrapper is runnable source but **not invoked**, including its default branch. Its disabled guard precedes file/process work. Explicit future activation checks exact report ancestors for nonreparse metadata, five source/wrapper pins and candidate scope/body, exclusively creates/flushes/disposes the fixture, and launches only its returned hidden child. It records owned PID/handle/start/end/exit/logs; normal exit disposes that returned Process handle. Child positive CloseHandle evidence remains separate from parent process-handle disposal. Native wrapper parsed statically with PowerShell Parser:0 syntax errors; new pure tests inspect its source/manifest without execution.

### Exact future targets and command (NOT_RUN)

Root: `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/`.

- Positive `fixture.md`:87 bytes; SHA256 `09bdca282d1ea42f4b23f6ec8aebf0508aea75454b16077baed41a6ecf7c36d9`. Base64 and exact source pins are in native-candidate01.json. ASCII bytes contain CRLF and exactly:

```text
OCR-001 control provider benign fixture v1
No application data. Read-only ABI probe.
```

- Negative `missing-fixture.md`: NEVER_CREATE, no overwrite/read/delete. Actual CreateFileW failure, not a filesystem probe or fake native PASS, is the proposed negative observation.
- Parent command in existing project PowerShell: `& 'C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native01.ps1' -ActivateNativeFixture`.
- Child: `C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -I -S -B C:/Dev/qa-visual-automation/worker/ocr/preparation_control_native_fixture.py --native-benign-fixture-v1`, cwd project root; process-only env PYTHONDONTWRITEBYTECODE=1, PYTHONPATH='', PYTHONHOME=''. Interpreter binary SHA UNKNOWN_NOT_READ; no binary hash read added.
- Proposed count1, cycle maximum2 only after meaningful source correction, confirmed prior termination and newly fixed/reviewed exact activation. This wrapper has one immutable attempt01 and does not overwrite/recycle old fixture/evidence. No native attempt has been consumed here; pure attempt is a separate new purpose.
- Expected provider13 APIs:2 CreateFileW,2 each information/FileId18/final-path/size,2 ReadFile,1 CloseHandle. At most14 on unexpected-existing-negative cleanup (CloseHandle2). Immediate get_last_error accessor separately counted. No process/write/seek/privilege API added to provider. DLL loading, stdlib startup, parent source/ancestor reads, child source verification, fixture creation and own evidence writes are separate declared effects, not hidden inside13.
- Parent wait10000ms. Timeout/uncertain launch is UNKNOWN/failure; no kill is proposed. Returned Process/handle is retained by the interactive parent, with no overlap/retry/adoption/discovery. No proof of native closure follows from timeout. This is not a hard latency guarantee for synchronous native calls.
- Child evidence JSON<=16384 generated bytes; parent parses stdout only if<=32768 and stderr<=8192 after actual size checks. Redirected disk output is **not hard-capped**. Logs and native-invocation/attempt/launch-error/verification01 files are new own artifacts; no deletion. Mismatch is recorded and then throws, never qualified from outer exit0 alone.

This fixed candidate is for08 risk review, then PM's separate comparison with current autonomous-development authority. No user question or native execution is triggered by this submission.

## Actual confined pure execution

First necessary run only: **18 passed**, failure/error/skip0, stdout0.41s/XML0.381s. First PASS ends cycle; no second invocation. Own returned Process PID28940/handle2336, UTC2026-10-30T08:21:00.6975573Z–08:21:01.4933300Z, EXIT_OBSERVED/exit0/errornull. All14 fixed inputs/snapshots match before/after sizes+SHA256. Project interpreter hash UNKNOWN_NOT_READ. No actual native child/fixture creation/DLL/provider Win32 calls; pytest is the only owned launched test process.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_native_fixture.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-pure-20261030-01/pytest-01.xml
```

Cwd project root; process-only PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''. Four named source modules under host/native-effect tripwires; accepted provider fake utility source is pinned and AST-filtered to7 constants/9 classes only. No old tests/fixtures/imports execute. Only virtual positive/negative review paths can reach fake CreateFileW; all unexpected FFI/kernel/assertion violations are audited at teardown even if source catches them. Old38/43/60/70 suites rerun0.

Covered new behavior: disabled/default/invalid argument gate; positive concrete seven-API sequence and expected negative classification; last-error association versus denied/path/NULL/stale/exception; unexpectedly existing negative close/no-read; exact-body/size/identity/EOF failures; metadata/read/close failure with partial evidence/at-most-once closure; hidden partial acquisition and no guessed cleanup/retry; scope/digest faults; evidence JSON serialization; candidate byte/source pins and wrapper static safeguards. XML `fixture_harness_virtual_observation` stores fake signatures/ABI/counts/identity/closure/error/lifetime evidence. Actual owned-native termination or real ctypes marshalling is **NOT** established by these fake/static tests.

Pure evidence root `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-pure-20261030-01/` (separate from future native artifacts):

| Artifact | Bytes | SHA256 |
| --- | --- | --- |
| run01.ps1 |6613|`44ededac0974bcf102214c5052b77a1f23d61e175262cec2fd3741d4fe3ccbf3`|
| invocation01.json |6450|`a92df930244b545ae09d0e5efe8bafdf5ed9e9df22a2a2f1400a911385ac8ceb`|
| attempt01.json |548|`e9555f77442fa17e83ebbceedc265c2512bfb92133b3b83b8050f9e17f41c379`|
| verification01.json |9963|`ea53e32021aa2d686a8222219e7801f25c364b146115c0436d5c448ba02e3a72`|
| pytest-01.xml |8973|`e4374ec0f9858213160c53001a0e45beddcb69c7f22a19e2867a312a98d50abc`|
| stdout-01.txt |101|`49131cc9a9cd5cdf5dc236f99504683c71e364ac30de672bf0ee100d2de7d15b`|
| stderr-01.txt |0|`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`|

Invocation/verification bind all14 exact input pins and byte-identical snapshots, command/env/output/owned termination. Accepted entry/binding/provider and utility test source, their review, liveAGENTS31192/15ddc765…, pyproject/role prompt are unchanged. Parent wrapper/manifest also remained byte-identical during the pure run.

## Residuals / next owner

All six external conditions from the accepted composed-control handoff remain unresolved: actual DLL/ABI qualification; trusted issuer/current packet/reviewed native source inclusion; current environment/content identities; ancestor/name continuity; uncontrolled writable maps; synchronous-call wall latency. Even a future successful benign fixture observation can establish only this adapter's observed ABI/owned read boundary, without trusted activation/current packet/native app readiness. No generic host scan is proposed and native five-source pin contract is unchanged.

PM sole shared writer: send exact source/test/wrapper/manifest/pure pins to08 for risk review, then separately decide whether this exact native candidate fits current autonomous authority. Owner stops writing this fixed submission. No accepted-file/shared4/history edit, current packet/launcher/payload/model read, native/OCR/host/DB/HTTP probe, install/ACL/security/deletion/push or new chat. Actual fixture/negative remain absent, native branch/wrapper NOT_RUN; Phase3 BLOCKED, actual02 NOT_AUTHORIZED and historical DBclosure UNKNOWN/old consumed grants preserved.
