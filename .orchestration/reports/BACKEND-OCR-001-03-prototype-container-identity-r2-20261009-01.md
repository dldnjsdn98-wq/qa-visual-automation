# Backend03 — container identity r2 reducer delta

BACKEND-OCR-001 /03 / prototype-container-identity-r2-20261009-01, 2026-10-09 KST.
READY_FOR_REVIEW preparation only; live NOT ACTIVATED, remaining0. Difficulty 중 / requested gpt-6.1-sol medium / actual unverified. Branch/commit null/null. No duplicate/new-chat/subagent work; existing08 independent review belongs to PM after submission.

Root confirmed C:/Dev/qa-visual-automation. PM r2 activation read first (cc363a); live AGENTS and role03 read. PM activation SHA256342503cbb05d1f69e9403ed2b3c5f488553445ef570b4cceff4b78e4752038d4. Direct human resume authorizes source/pure tests/review only. Existing source/DB packet, original container packet and old failure/review/consumed authority are preserved.

## Narrow derivative

New files only under own r2 packet folder, plus matching own report/handoff. Original packet remains5000bytes/e38950df36530258eaec0c7cac07eed160a1d2374eced12fcc4e0b2b905e447c; exact old hash/readback verified before derivative creation (3b0402), old pin rechecked by pure test.

Only preparation comment and reducer error classification changed. All provider/main text from $identityProcess = $null onwards is byte-for-text identical to original, asserted in saved test. Fixed local pipe/container/three fields/override guard/Windows arguments/one child/output boundaries unchanged. Normal match0, mismatch2, native CLI error3, reducer error4 and preflight5 meanings retained.

Reducer catches emit fixed codes only: OUTPUT_TOO_LONG (>4096), EXPECTED_THREE_LINES, NAME_JSON_INVALID, WORKING_DIR_JSON_INVALID, PORT_JSON_INVALID, PORT_NULL, PORT_NOT_ARRAY, REDUCER_EXCEPTION. JSON conversion uses -ErrorAction Stop; port JSON is parsed before null/nonarray classification. Existing empty-array result is metadata mismatch2. No raw input, exception message, name/label/env/stderr or credential in any error JSON; no measured raw lengths/input fragments added. Generic main LOCAL_OR_CHILD_FAILURE is unchanged and remains possible. New classification is not an explanation of the historical failure.

Example synthetic output (not live evidence):
{"stage":"container-identity","status":"STOP","reason":"PORT_NULL","exit_code":4}
The packet would still print exit_code=4 on its next line. No current packet execution command is issued to the user.

## New fixed pins

Folder: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01/

| File | Bytes | SHA256 |
| --- | ---: | --- |
| container-identity.ps1 | 5463 | a2211eb97e8d9dcd8520d81ad425354a0fee0141f28a473316af96de8e725d50 |
| test-reducer.ps1 | 5632 | 35c38bae6a04f6068dcb3f9c33ec240a450adf06d49dda747730e6c0c62cab46 |
| pure-test-results.json | 2036 | 5cd9be0c59d156f7613f240200cb78d6b3bb50da41116e87fa2998c5c5e1135a |

Scripts ASCII/LF; evidence UTF8 without BOM. Exclusive CreateNew outputs; pre-run test fixture simplified without any test invocation. No original artifacts overwritten. Report/handoff pins supplied separately at submission.

## Actual command and evidence

Pure reproduction command, not a provider invocation:
```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-container-identity-r2-20261009-01/test-reducer.ps1'
```

0012e2/exit0: ONE pure synthetic cycle, attempt1/max2, 21/21 PASS, zero failed attempts. Saved summary at pure-test-results.json. Test source pins packet, calls Parser.ParseFile (engine7.6.5/errors0), extracts ONLY reducer FunctionDefinitionAst, asserts no provider symbols there, invokes function-only ScriptBlock. Whole packet is never invoked/dot-sourced. It asserts old pin and unchanged provider suffix. No Process.Start/Get-Command/Docker/host/native/provider calls.

Cases: LF match, Windows JSON backslash/CRLF match; exact4096 valid/4097 rejected; empty/two/four lines; each of three invalidJSON locations; port null/object/string; empty array; secret-sentinel name/path mismatches; missing path; nonloopback; wrong port; CLI nonzero. Last pure fault-injected derivative throws sentinel inside evaluation to exercise REDUCER_EXCEPTION; this injection is test-only, not production packet. Every case asserts reason/code and sentinel absence from safe JSON. Existing mismatch semantics retained.

PS5.1 source review: same ASCII/source APIs and ConvertFrom-Json without PS7-only flags, original bracket-prefix array check preserved because PS5.1 lacks newer no-enumerate handling. Actual Windows PowerShell5.1 runtime NOT_RUN; PS7 parser/pure results are not PS5.1 runtime proof. Real JSON/CLI/quoting/context/pipe outcomes unverified. No broadened product tests or prior PASS reattribution.

## Remaining limits and handoff

Actual r2 fullscript invocations0; Docker/DB/host/network/provider/native queries0. No permission blocks or bypass during this delta. Old actual user-reported STOP4/causeUNKNOWN/remaining0 and DBownershipUNKNOWN/additionalactivationfalse preserved. The user saying stopped is not proof of provider/child termination. Metadata match still not listener/provenance/ownership proof. Original unbounded WaitForExit, post-collection length check, no hardtotal timeout/output memory cap/autokill limits unchanged.

No shared4/product/config/AGENTS/other-role/old-file modification, install/start/admin/ExecutionPolicy/account/ACL/DB/create/delete/CommitPush. No deletion needed; root-only exact approved Recycle Bin policy retained. Phase1/2 ACCEPTED, Phase3 IN_PROGRESS/fullQ0 NO_GO/product12AC NOT_RUN remain.

PM intake → existing08 narrow independent delta/pins/secrecy/pure-evidence review → PM. Review pending; no runtime activation. Any user action requirement is collected by PM, no direct rerun instruction from03.
