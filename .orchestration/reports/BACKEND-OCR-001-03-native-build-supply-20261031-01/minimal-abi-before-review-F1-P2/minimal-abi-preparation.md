# BACKEND-OCR-001 /03 — MSVC14.51 minimal compile/link preparation

Preparation only, requested gpt-6.1-sol/high, actual unverified. PM dispatch turn
01a19291-cfb9-7b23-8bad-62c2e39c3693 adopted02/08's bounded14.51 candidate.
Independent08 source-delta review and PM exact activation are still required.
No compiler, host preflight, staging, image execution, or installation was run.

## Concrete path and honest coverage

`desktop/bootstrap/` currently lists only its four source/configuration files.
Trust policy is UNCONFIGURED_NOT_FOR_DISTRIBUTION; the accepted supply derivative
is DERIVATIVE_CANDIDATE_UNRESOLVED_NOT_BUILDABLE, compiler/SDK fields null.
No legitimate generated manifest/resource pair is available in that listing.
Do not synthesize publishers, edit those gates, or invoke the product builder.

A scoped read-only subagent search found no pre-existing minimal ABI TU or
fixed compile/link command in desktop/, tests/backend/, the three known03 native
supply/import report folders and relevant03 handoffs/top-level reports. This is
a bounded search result, not an exhaustive filesystem claim. `minimal-abi.cc`
is therefore **new preparation**, not an existing accepted test. It references
PyConfig_InitIsolatedConfig/Py_InitializeFromConfig/PyConfig_Clear/
PyStatus_Exception and statically requires x64, CPython3.12.10 and release /MT.
Its main would initialize Python if launched: **launching it is prohibited**.
This test cannot establish the actual b_host TU compiles, trust/resource handling,
dynamic initialization, CRT ownership correctness, or native/product acceptance.

The existing accepted receipt214headers+1lib and original local package are
reused. Future activated preflight maps only those pinned entries under a NEW
test directory's build/include and build/lib. No vendor/ or product-generated/
output is modified and no NuGet/props code is executed. This is test-local staging,
not product native_build_inputs/prepare or production supply qualification.

## Fixed invocation and inputs

`minimal-abi-plan.json` pins this runner, TU, static checker, existing accepted
receipt, candidate/source-binding and supply reviews, product source/policy
evidence and original NuGet bytes. `minimal-abi-submission.json` pins the final
plan and this handoff. There is no circular self-pin. PM activation must name
the exact final plan SHA256; no placeholders are executable authorization.

Future exact command, cwd C:/Dev/qa-visual-automation:

```powershell
& 'C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe' -NoProfile -NonInteractive -File 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01/run-minimal-abi.ps1' -PlanSha256 '<the final plan SHA256 from minimal-abi-submission.json>'
```

The command executable path is reused from recorded PM callers, not newly probed
here. No alternate shell, PATH-based executable lookup, vcvars batch invocation,
UAC/ACL change, fallback, or source invocation is part of preparation validation.
Full compiler argv and the sanitized child environment are fixed by runner source
and emitted in preflight.json and individual intent.json files before Start.

1. Preflight binds installationPath through at most4 existing VS instance state
   files (8MiB each, no productId/packages fallback), exactly one recorded root
   under the standard C: VS prefix. No guessed edition path. Required MSVC folder
   14.51.36231, cl FileVersion19.51.36260.0/ProductVersion14.51.36260.0 and link
   FileVersion/ProductVersion14.51.36260.0 remain separate. Executable bytes must
   statically identify AMD64. Registry32 KitsRoot10 binds SDK Include/Lib
   directory10.0.26100.0. rc is unused and its FileVersion is not invented.
2. Hold read-only-share file handles to fixed workspace inputs, tool-bin EXE/DLL
   files, all files in four actual include search trees and six exact release
   libraries. Capture length/SHA256; deny new write/delete sharing. Directory
   traversal is nonrecursive per level, ancestor-first no-reparse before descent,
   max1024dirs/4096entries per dir/10000selectedfiles/1GiB per tree; files32MiB.
   Pre/post exact-name reopen plus held-handle digest catches observed drift.
   **These are not atomic directory namespace locks or whole installed-toolchain
   supply/signature/OS qualification.** OS DLL bytes are outside this test binding.
3. Stage exact reviewed214+1 members only; check pin/count/path/name/length/hash
   and bound each decompression. No outside archive member is extracted.
4. Direct owned cl.exe `/c /O2 /MT /EHsc /std:c++17 /W4 /Z7 /Brepro /showIncludes`
   produces one OBJ; separate owned link.exe uses `/MACHINE:X64`, console,
   `/INCREMENTAL:NO /DYNAMICBASE /NXCOMPAT /Brepro /NODEFAULTLIB`,
   `/DELAYLOAD:python312.dll /DEPENDENTLOADFLAG:0x800` and exact absolute library
   inputs: pinned python312.lib; MSVC libcmt/libvcruntime/oldnames/delayimp;
   SDK libucrt/kernel32. No implicit default-library expansion or debug CRT.
   The child environment is cleared, then only SystemRoot/WINDIR/PATH/TEMP/TMP/
   VSLANG/INCLUDE/empty LIB are populated. CL/_CL_/LINK and other inherited
   compiler injection variables are absent. Cwd/temp/output remain test-local.
5. New read-only PE checker validates AMD64 PE32+, normal/delayed imports,
   Python delay target/symbols and absence of dynamically imported CRT. It never
   loads the output. Checker source here is new and still requires08 review.
   No EXE, Python DLL, addon, Python or product import
   is executed. The checker implementation's exact scope is its source/plan.

## Termination, budgets and next owner

Fixed new output: `compile-link-14-51-execution-1`. Any existing path stops before
writing it; never delete/reset/overwrite. This is one new cycle after actual new
installed inputs and14.51 policy adoption, not reuse of a metadata/observer grant.
One necessary attempt, maximum2 only after meaningful correction and fresh exact
PM decision. Runner supports attempt1 only; first sufficient PASS closes cycle.

Five-minute monotonic overall observation checks, each child60s and common
COPY/FLUSH/async DISPOSE10s. File reads, process start and OS I/O are not hard
interruptible; elapsed checks are **not a hard wall-clock termination guarantee**.
Capture is saved raw; >32MiB final capture cannot be accepted (this is an acceptance
limit, not a hard write quota). Child identity includes retained Process handle,
PID/startUTC, actual ExitCode, capture completion and hashes. No process-name/PID
reacquisition, global process query or kill permission is introduced. /c and /Z7
avoid driver auto-link and PDB-server work; only two explicit Start calls exist.
Owned exit plus pipe EOF is not a global descendant-process census. A timeout,
unconfirmed exit/capture or evidence failure stops NO_OVERLAP; retain partial
bytes and references. Never retry/link on an uncertain compiler return.

Known saved owner exits are listed in plan; PM must confirm there is no known
still-running conflicting action before activation. Installer termination,
reboot, global quiescence and earlier compiler/interop/TEMP unknowns stay UNKNOWN;
they are not silently cleared. Conflicting actual file sharing/pins stop this
test rather than trigger an installer or another metadata-repair chain.

Pending:08 independently reviews only these new preparation sources/plan, then
PM exact activation can permit integrated preflight + stage + two owned tool
invocations + static output check. Actual caller completion/exit is a separate
required outer evidence layer. On execution submission require preflight input
manifest, both terminal/raw streams, static PE result, unchanged pins and real
caller completion. Full b_host/source/signing/CRT/runtime/OS/trust/namespace and
production qualification remain separate NOT_RUN/UNKNOWN/HOLD.

Changes are only new preparation files in the existing03 supply report folder.
Product sources, historical reports, shared execution board, TASKS and grants are
unchanged. No download/install/DB/security/delete/commit/push/deploy occurred.

The static-checker subagent's AGENTS filename inventory (`rg --files --hidden
.orchestration -g AGENTS.md`) returned exit1 and `액세스가 거부되었습니다.
(os error 5)` for these historical directories: reports/backend-review-rework-03-
risk-tmp, regression-tmp, full-tmp, full-final-tmp and targeted-tmp (same prefix);
reports/BACKEND-OCR-001-native-diagnostic-evidence-03/windows-identity-03-mokoyye2;
reports/BACKEND-OCR-001-observer-validation-evidence-12/primary/basetemp.
All are relative to .orchestration/. No denied target was retried, read by another
route, or modified. These unrelated inventory failures did not block the assigned
preparation writes; they do not establish a current ACL/root cause or universal
filesystem access. Main's own assigned-path reads/writes succeeded. Subsequent
main static review tightened the checker's legacy msvcrt rejection, and ParseFile
then reported0errors for both runner/checker (caller ccef8d exit0); checker behavior
remains NOT_RUN. Static workspace pin check fe1f1e matched12/12, no build performed.
