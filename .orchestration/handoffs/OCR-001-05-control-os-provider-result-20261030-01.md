# OCR-001 /05 control OS provider: implementation and focused fake result

- Owner05, original chat `01a07127-0569-7a52-baa7-9829f2886e1b`; requested gpt-6.1-sol/high, actual unverified. Branch / commit null / null. Status IMPLEMENTED + PURE_PASS; independent08 review requested through PM, owner acceptance not claimed.
- Activation read in full: `C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-control-os-provider-implementation-20261030-01.md`,5004 bytes/SHA256 `3b6cb90fd597dd96baa161870b334536d19e4c1259dde2ce840bdc974cbfac1c`. Both target files were absent before creation.
- NEW `C:/Dev/qa-visual-automation/worker/ocr/preparation_control_os_provider.py`,13475 bytes/SHA256 `8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8`.
- NEW `C:/Dev/qa-visual-automation/tests/ocr/test_preparation_control_os_provider.py`,28262 bytes/SHA256 `bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064`.

## Contract delta

`ControlOSSession(entry,binding,ffi,kernel,allowed,owner)` now implements the four ControlReader ports. It validates an explicit detached eight-record packet/source/review scope with caps no greater than32768/five262144/two131072; accepted entry canonical path rules, fixed ordered packet/sources, two distinct orchestration MD reviews, no arbitrary/payload/device/UNC/traversal paths. No imports/default dependencies/DLL load/OS lookup occur. Construction checks scalar64-bit/WCHAR2 layouts, reuses accepted `_CtypesWin32Ops` structure checks and inspect/close implementation, and declares the two extra size/read signatures. It never calls its unrelated old open or changes accepted payload allowlists.

Concrete seven-API mapping: CreateFileW access0x80000080(READ+ATTRIBUTES), share1(READ only), NULL security(noninherit), OPEN_EXISTING3, OPEN_REPARSE_POINT0x00200000, NULL template; GetFileInformationByHandle; GetFileInformationByHandleEx(FileIdInfo18/24bytes); GetFinalPathNameByHandleW(513WCHAR/flags0); GetFileSizeEx(signed64); ReadFile(bounded synchronous buffer/uint32 received/NULL overlapped); CloseHandle. No additional OS API is needed. An injected `ffi.get_last_error` diagnostic accessor is captured immediately once per failed API response/exception, separately counted.

Each successful acquisition returns a fresh opaque lease object to the reader; numeric handle equality never grants ownership. Foreign/session/forged/numeric/closed/close-attempted leases fail before API use. One open per exact path. Known active numeric aliases are retained UNCERTAIN without adopting/closing the ambiguous acquisition. Partial/invalid acquisition returns and exceptions retain history. Metadata and bytes use the identical owned handle; strict final-path equality, FILE/nonreparse/single-link, bounded size, stable64-bit volume+128-bit ID and size checks apply. Duplicate file identities across leases are rejected. The final-path match is deliberately exact/case-sensitive, a conservative restriction.

Read schedule is bounded to inspected size, chunks<=65536 plus one one-byte EOF request. Short/non-EOF returns preserve observed bytes but stop further acquisition/observation; invalid counts/buffers and failed APIs also stop. Failed ReadFile may retain partial raw/count evidence as unconfirmed. Caller explicitly closes known owned leases once, including after stopped observations. False/exception close never erases mapping/history or permits a retry. Uncertain leases remain available through `unresolved_leases`; no destructor/cleanup/reset/reopen fallback exists.

Provider OS API budget is separate from reader logical calls: at most8 CreateFileW,16 each information/identity/final-path/size,33 ReadFile,8 CloseHandle =113 attempted APIs; requested-byte budget1,605,640 includes8 EOF bytes. The maximum fake case observed113 APIs,1,605,632 returned data bytes and1,605,640 requested bytes. Reader remains unchanged. Every session is `INJECTED_UNQUALIFIED_CONTROL_OS` and `native_status=NOT_READY`; source/FFI declarations are not native qualification or capabilities.

## Actual execution and evidence

New purpose `control-os-provider-20261030-01`, attempt1 only. **70 passed**, failure/error/skip0; stdout1.10s, XML1.068s. First PASS ends the cycle; no second invocation. Returned own Process PID58468, retained handle2336; UTC2026-10-30T07:23:33.7218584Z–07:23:36.2586934Z, EXIT_OBSERVED/exit0/errornull. No discovery/adoption/kill. All11 exact input files and snapshots have matching before/after sizes+SHA256. Actual redirected sizes/hashes are recorded; no hard output cap claimed. Interpreter binary SHA UNKNOWN_NOT_READ.

```text
C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -rs -p no:cacheprovider --noconftest --maxfail=1 tests/ocr/test_preparation_control_os_provider.py --junitxml=C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-os-provider-20261030-01/pytest-01.xml
```

Cwd `C:/Dev/qa-visual-automation`; process-only env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS='', PYTEST_PLUGINS=''. Only four named source modules are loaded by confined loader. Binding's json import is supplied explicitly; default/host imports/effects and old open/native factories are tripwired. Fake FFI computes independent structure alignment; every fake FFI/kernel unexpected-access or assertion violation is audited at fixture teardown, even if production catches the exception. No real ctypes import/DLL/Win32 call occurs. Only one small new reader+provider compatibility case runs; accepted reader43/native-entry60 suites are not imported or rerun.

Coverage: flags/API mapping, pointer types/scalar/structure sizes, scope rejection, final-path/count/identity/size/type/reparse/link mismatches, metadata API failures and immediate last-error, read schedule/partial/oversize/bad-buffer/false/exception/EOF, invalid/recycled/live-alias numeric handles, foreign owner/session/forged leases, partial acquisition, close false/exception/no retry/history, per-lease limits, full finite provider budget, and one virtual-byte reader compatibility result remaining NOT_READY. Two XML suite properties preserve the maximum and minimal-composition virtual input bytes/hashes/API counts with fake provenance.

Evidence root `C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-os-provider-20261030-01/`:

| Artifact | Bytes | SHA256 |
| --- | --- | --- |
| run01.ps1 |6146|`b040243885455426be6b28a87af4852eda22d3b8d3b53548a49ec6d5cdb0bd88`|
| invocation01.json |5117|`e54568d89523b77da930d3d846ad0d59e2cc353774e25dfcd1836052c3e46a7c`|
| attempt01.json |532|`b2133663708c956358aa3618528575ce13ac2c3918dfbc000f3ff3f752ec41a3`|
| verification01.json |7919|`0f50106b3755a68fe5601e983429c0e904aa3be106d035ac967d89994b2dfce2`|
| pytest-01.xml |15520|`78bee70f594b9a99143c75d60a802db89d7395a7b8b0b7f1fbc8c303c315167a`|
| stdout-01.txt |101|`f344bd420edde7e395ad00bc606b1ccbdd7668889c17944713fcaf6ea4e3da88`|
| stderr-01.txt |0|`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`|

`invocation01.json` binds all11 before pins/snapshots, exact args/environment/scope; `verification01.json` preserves after pins/artifact pins/counts and process evidence. Accepted entry48646/f6b84238…, binding27063/9338f17a…, reader9228/4f73f7b9… and reader-review2888/4c603c16… are read-only. Full hashes reside in invocation/verification. Live AGENTS31192/15ddc765… unchanged across execution. Shared4 and accepted source/tests are untouched; old grants/results are preserved.

## Remaining / next owner

The concrete control IO provider prerequisite is implemented and fake-tested, independently from native admission. Native composition/collect wiring, external authenticated activation/current packet, ancestor/name continuity, existing writable-map exclusion, hard wall deadline and actual Windows qualification remain UNBOUND/NOT_RUN. The implementation assumes cooperative FFI/kernel ports and ordinary in-process Python; it does not claim hostile-Python protection. No extension to native source pins or capability issuance.

PM is sole shared writer: send these exact source/test/result pins for one risk-based independent08 ABI/ownership/failure review, then decide limited source adoption. Owner stops writing this fixed submission. No real packet/launcher/payload/model read, native/OCR process, DB/HTTP/host probe, install/security/ACL change, deletion, push or new chat. Phase3 BLOCKED, actual02 NOT_AUTHORIZED, historical DBclosure UNKNOWN remain. Pure70 PASS does not imply independent acceptance or native qualification.
