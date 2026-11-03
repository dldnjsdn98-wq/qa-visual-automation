# Benign native fixture preparation independent08 risk review

2026-10-30 / existing Reviewer08 / root C:/Dev/qa-visual-automation.

**Harness Python source + recorded new pure18: ACCEPTED_SOURCE_AND_RECORDED_PURE_PORT_RESULTS_ONLY. Exact parent wrapper/native candidate: CHANGES_REQUESTED, one required P1 correction. Actual native execution remains NOT_AUTHORIZED/NOT_RUN.** The preparation source and successful fake results do not establish the candidate parent's uncertainty-retention behavior in the app command host.

Requested gpt-6.1-sol/high, actual unverified. High complexity: native ABI/last-error boundary, partial acquisition and parent process lifetime. Branch/commit null/null. PM activation and owner result whole-read; source, test, native wrapper and manifest whole-read. Cwd matched the designated root. Reviewer changed no product/owner/shared/history file and executed no wrapper, including its default branch.

## Required correction F1 — preserve the owned parent independently of evidence/input failures

**[P1] C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native01.ps1:75–85 (especially81–85); native-candidate01.json termination contract.**

The no-kill timeout/partial-launch policy depends on retaining the original returned Process/handle while termination is UNKNOWN. The current wrapper first performs fallible Write-NewJson calls, then enters unguarded Read-Host loops. If an owned child has been returned but native-attempt01 persistence fails, control enters catch. If native-launch-error01 persistence also fails (for example the same unwritable/full evidence destination), line81 throws out of the handler before the retention loop. The script can unwind with an unconfirmed child and lose its only retained owner reference. There is no outer finally or protected supervisor state to enforce retention independently of logging success. This is a concrete control-flow defect; no native reproduction was run.

Even with writable evidence, Read-Host is an interactive-host dependency, not a demonstrated app-command lifetime guarantee. The exact submitted parent command is only an ampersand script invocation; it does not identify a persistent app execution session/owner or prove closed input, host input failure, command completion/cancellation behavior. If Read-Host throws under ErrorActionPreference Stop, the loop can unwind; if a host treats EOF as immediate completion, it can spin. The review does not assert which behavior this app host will exhibit. Merely having that literal or an integer PID/handle in a JSON file is not retained ownership.

**Minimum delta:** change only the parent supervision/evidence path and matching candidate contract/pins. Establish the returned owner/handle state before evidence persistence, make evidence-write failures unable to bypass the unresolved-owner guard, and use an explicit noninteractive retention/supervision strategy whose app invocation/session lifetime is specified. Keep UNKNOWN, no overlap/retry/adoption/discovery/kill on uncertainty. A launch that did not return a Process must remain “ownership/termination unknown,” not “no child exists.” Do not add a kill or detached unmanaged child as a shortcut. Provide a small injected supervisor check for a live returned child plus evidence-write failure, and unavailable/closed host input, or equivalent reviewable proof tied to the exact app command lifetime. No real native run is needed to fix or review this invariant.

The existing static test only checks wrapper literals/order (including Read-Host), not these failure paths; eighteen green tests do not contradict F1. Update that static expectation as appropriate without rewriting the historical pure18 result. Any new focused correction check belongs to a newly fixed, PM-scoped source purpose; reviewer reruns none here.

**Disposition:** do not activate the submitted wrapper7577/556bb66c… and manifest5893/52745fa6… as an executable native candidate. Their intended positive/negative scope is reasonable, but this lifetime correction and a precise parent execution contract must be reviewed before PM's separate authority decision. The Python harness does not need product changes for F1.

## Fixed submission and recorded input pins

All paths below are relative to the root above. Fourteen launch inputs independently matched invocation, verification.before/after, current bytes/hash and raw input-00 through input-13 snapshot bytes/hash. Full examined ancestry was nonreparse and text strict UTF-8.

| Pure launch input | Bytes | SHA256 |
| --- | ---: | --- |
| worker/ocr/preparation_control_native_fixture.py | 12538 | `4299a408ad31b386a69b5704993a7e5806b5214ae2419682129345ddbfeb1d0c` |
| tests/ocr/test_preparation_control_native_fixture.py | 13528 | `3091a84942460ab1e0c432a734a3c261ba8f98d2b276c17cb7e1029535d27942` |
| worker/ocr/preparation_native_entry.py | 48646 | `f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e` |
| worker/ocr/preparation_windows_binding.py | 27063 | `9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be` |
| worker/ocr/preparation_control_os_provider.py | 13475 | `8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8` |
| tests/ocr/test_preparation_control_os_provider.py | 28262 | `bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/run-native01.ps1 | 7577 | `556bb66c84cb53f4178bb4cb1c76d708e6bcfa67e816eb9e13f9406f0acdf84f` |
| .orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/native-candidate01.json | 5893 | `52745fa6ab05e71e78a8c9e3ae93832867addc496e4da793919cdb1f17e579d6` |
| .orchestration/handoffs/PM-control-native-fixture-preparation-20261030-01.md | 4789 | `8653c75e8218dd7ff56c556d93debf46920748b3b935e21f477b5e59700f09a3` |
| .orchestration/handoffs/REVIEW-OCR-001-08-control-os-provider-20261030-01.md | 3799 | `52b04fe7ea3a9ebe0c5cf5250afb8911267ca118dbb5a631feb425171e532a82` |
| AGENTS.md | 31192 | `15ddc765757fd28b7a0436747cb31b6b47cd706a3b635d5649881161597ad057` |
| pyproject.toml | 1064 | `55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57` |
| docs/prompts/05_ocr_verification.md | 2682 | `564238023e5c7ae3de5c4f1fe76ee107394516d4a58b36540ee3e493ebfe8e17` |
| .orchestration/reports/OCR-001-05-control-native-fixture-pure-20261030-01/run01.ps1 | 6613 | `44ededac0974bcf102214c5052b77a1f23d61e175262cec2fd3741d4fe3ccbf3` |
| .orchestration/handoffs/OCR-001-05-control-native-fixture-preparation-result-20261030-01.md | 11648 | `720218befb18c76870ff5da16ca0ba3ed0bbd246c8a5622d31a058f8c3946101` |

Owner result is additional submission evidence, not a fifteenth launch input. Candidate manifest's five exact source/wrapper pins also match; its base64 decodes to87 bytes/SHA25609bdca282d1ea42f4b23f6ec8aebf0508aea75454b16077baed41a6ecf7c36d9. Candidate directory inventory at review contains only run-native01.ps1 and native-candidate01.json; fixture, negative and native invocation/result artifacts are absent from that inventory. No target fixture was created/read by this reviewer.

Pure evidence root: C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-pure-20261030-01/.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| run01.ps1 | 6613 | `44ededac0974bcf102214c5052b77a1f23d61e175262cec2fd3741d4fe3ccbf3` |
| invocation01.json | 6450 | `a92df930244b545ae09d0e5efe8bafdf5ed9e9df22a2a2f1400a911385ac8ceb` |
| attempt01.json | 548 | `e9555f77442fa17e83ebbceedc265c2512bfb92133b3b83b8050f9e17f41c379` |
| verification01.json | 9963 | `ea53e32021aa2d686a8222219e7801f25c364b146115c0436d5c448ba02e3a72` |
| pytest-01.xml | 8973 | `e4374ec0f9858213160c53001a0e45beddcb69c7f22a19e2867a312a98d50abc` |
| stdout-01.txt | 101 | `49131cc9a9cd5cdf5dc236f99504683c71e364ac30de672bf0ee100d2de7d15b` |
| stderr-01.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

All three verification output artifacts match their raw bytes/hash. Interpreter binary SHA UNKNOWN_NOT_READ is preserved. No environment/binary investigation was added.

## Harness source boundary and accepted pure behavior

- **Disabled effect boundary.** Module definitions/construction and main() default do not load a DLL, query host/environment or access a fixture. Invalid argument forms return INVALID_ARGUMENTS. Only the exact tuple containing --native-benign-fixture-v1 enters _native_once. The __main__ sys argument/output plumbing is distinct from executing the native branch. Neither flag nor manifest is authority.
- **Finite direct provider composition.** FixtureHarness creates the required eight-record provider scope (fixed packet, five accepted source names, exact positive and missing review paths) but opens only the two review names. Positive target is the fixed87-byte BODY; missing target is NEVER_CREATE. No accepted allowlist extension, collection/claim/result/payload/native entry call or process creation occurs inside collect_injected.
- **Positive observation and closure.** Actual accepted provider classes over injected ports supply same-handle regular/nonreparse/single-link metadata, volume+128-bit identity, final path, bounded size/read, exact BODY/EOF, repeated metadata and one confirmed close. If observation fails after a definitely owned positive lease is returned, the finally path attempts its close only if no prior close attempt occurred. Uncertain acquisition is not guessed or closed.
- **Exact negative API classification.** Expected observation requires a retained missing-path lease, acquisition UNCERTAIN, exact integer INVALID_HANDLE_VALUE18446744073709551615, no close attempt, CreateFileW/INVALID_HANDLE/error2 and one immediate diagnostic accessor. Access denied5, path missing3, NULL with2, stale0 and API exception fail. Unexpectedly existing negative is never read: its definitely owned returned lease is closed once and the harness fails. An expected invalid sentinel is preserved as provider uncertainty, not promoted to confirmed acquisition or silently erased.
- **Accounting and evidence.** Normal mapping requires13 APIs:2create +2 each information/FileId18/finalpath/size +2read +1close, requested88/data87 and one retained negative lease. Unexpected existing negative cleanup is at most14 APIs/2closes. Positive closure and negative UNCERTAIN are separate. Errors, attempted close, partial data/count/raw_hex and unresolved leases survive in result/self.session. Single use and last_result prevent reset/retry.
- **Explicit native loader source.** _native_once imports stdlib only behind the opt-in, requires win32, verifies three accepted dependency files with bounded size+hash, and explicitly uses ctypes.WinDLL("kernel32.dll", use_last_error=True). ABI dimensions/signatures, reported loader name/runtime, dependency pins and unqualified origin are recorded. use_last_error provides the intended ctypes per-thread association; real marshalling/error association has not been exercised. Known-name DLL loading is not DLL image identity proof.
- **No promotion.** Inner result stays INJECTED_FFI_UNQUALIFIED/nativeNOT_READY/execute=false/authority=false; future native envelope is EXPLICIT_WINDOWS_CTYPES_CHILD_UNQUALIFIED. mapping_match means only that the expected fixture mapping was observed, including the expected negative sentinel. It is not trusted activation, app readiness, or closed lifetime of every retained lease.

No harness Python source blocker was found within its explicitly injected and preparation-only scope. Its native branch is reviewed source only, not qualified behavior.

## New18 tests and independent recorded-run checks

Entire new test source was read. It loads four named production sources, then AST-selects the same pinned seven constant assignments/nine fake classes from the old provider test. No old test/fixture/import definitions are executed, and no old suite is collected. The fixture kernel allows only the two exact review paths and enforces access/share/security/disposition/flags/template. Default/native factories, old open/entry methods and unexpected FFI/kernel effects are tripwired; teardown retains kernel assertion violations even if product exception handling catches them.

Tests check the real accepted provider sequence, scalar/structure ABI declarations, exact positive bytes/hash/EOF/identity/closure, negative sentinel/error association, wrong negative outcomes, unexpected existing negative no-read/one-close, positive body/size/identity/EOF mismatch, failed metadata/read/close and partial evidence, hidden acquisition/no guessed close, single use, scope/digest rejection and JSON serialization. Wrapper/manifest are read as static data only. Wrapper syntax/literal checks are not proof of live process retention; see F1.

XML independently contains **18 testcase records /8 groups /0 failures /0 errors /0 skips**, suite0.381s, stdout18 passed in0.41s, stderr0 bytes. fixture_harness_virtual_observation records13 fake APIs,87data/88requested, positive closed, negative error2/sentinel/UNCERTAIN/no close and one unresolved lease. Reviewer compared the negative integer through PowerShell System.Numerics.BigInteger invariant decimal text, matching18446744073709551615 exactly; no floating-point numeric round-trip was used as evidence. These are fake observations, not native execution.

Original05 thread01a07127-0569-7a52-baa7-9829f2886e1b:
- **exec-7779e9b0-a840-4706-87a1-aa91ed742992** actually invoked the saved pure run01.ps1, outer exit0/1195ms and raw18PASS0.41s with concrete18/0/0/0 result.
- **exec-4d0e316c-f74e-4a54-b8eb-4f580bc381b5** displays persisted termination/pins/XML and absent fixture/negative. Preparation commands and the source-only PowerShell parse are not native invocations or extra suite runs.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_native_fixture.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-pure-20261030-01/pytest-01.xml
```

Runner/invocation agree on root cwd and process-only PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS empty, PYTEST_PLUGINS empty. attempt01 equals verification.termination: returned_process true, PID28940/handle2336, UTC2026-10-30T08:21:00.6975573Z to08:21:01.4933300Z, EXIT_OBSERVED/exit0/errornull. XML0.381s, stdout0.41s, approximately0.796s owned observation and1.195s outer tool duration are distinct. First PASS closes this purpose; no second run.

The pure-run record establishes its observed normal exit only. Its similar uncertainty-loop pattern was not exercised by this completed run and is not used to justify the future native candidate's failure lifetime.

## Other candidate conditions and limits

The native wrapper's disabled guard precedes file/process effects. Under the explicit future opt-in it checks finite report ancestors, manifest paths and five input pins, decodes/checks BODY, exclusively creates/flushes/disposes fixture.md, never creates missing-fixture.md, sets isolated child flags/env and launches only its returned hidden Process. Normal path records child exit then disposes the parent Process handle; child file CloseHandle evidence is separate. Incomplete launch or unconfirmed close must remain UNKNOWN/failure. F1 concerns the error/retention paths, not the recorded pure normal exit.

Child JSON generation limit16384 and parent postexit parse limits stdout32768/stderr8192 are explicit. Redirected disk output is not hard-capped, and the parent pin/size parse is not a streaming disk bound. Parent10000ms wait is not a hard wall/cancellation guarantee for synchronous APIs. These declared limitations remain for PM's exact future decision; no new kill, installation, security or general host scan is implied.

After a corrected parent is reviewed, any future PM activation must bind exact revised wrapper/manifest/source pins, explicit parent-host/session lifetime, exact new target/87-byte BODY/negative never-create, one immutable attempt and returned ownership, output limits, normal closure versus timeout UNKNOWN, and no overlap/retry on uncertain termination. Any second attempt requires meaningful correction and confirmed previous termination under separately fixed scope; old evidence/fixture must not be overwritten or consumed grants reset. This report itself activates none of it.

All six external conditions remain unresolved: native DLL/ABI qualification; trusted issuer/current packet/reviewed native source inclusion; current content/environment identities; ancestor/name continuity; uncontrolled writable mappings; synchronous-call wall latency. Even future benign fixture PASS could establish only that adapter's observed ABI/owned read boundary. Existing native five-source contract remains unchanged.

## Scope and next owner

Only this new08 report and matching handoff are written. Source/test/wrapper/manifest/shared4/history unchanged by reviewer. Reviewer18/old38/43/60/70 reruns0; wrapper default/active/native/DLL/fixture execution0; current packet/payload/environment/DB/HTTP/host/EPERM/installation/security/ACL/delete/push/new chat/helper0. Work consisted of file reads, exact hash/raw snapshot comparisons, JSON/XML parsing, static control flow and synthetic base64/body hashing. One metadata-output helper was truncated by too small an output budget and its JSON parse failed; the bounded metadata read was corrected, with no product or suite execution.

Prior PM-reported capacity failure and completed one-time recovery remain history; no new capacity failure/model change/retry occurred in this review. Requestedsol/high actualunverified. Phase3BLOCKED/actual02NOT_AUTHORIZED/DBclosureUNKNOWN and six residuals/consumed grants remain.

Next owner PM01a06f36-8c18-7e01-8783-34f726415b9b: record limited harness/pure acceptance, send F1's minimal parent/manifest delta to05, and retain native candidate as CHANGES_REQUESTED. No new user authorization question or native execution was initiated by08.

