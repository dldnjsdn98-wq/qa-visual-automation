# PREP-DESKTOP-ISOLATION-MANIFEST-001 / actual command ledger /04

2026-10-01 KST. Cwd `C:/Dev/qa-visual-automation`. Requested gpt-6.1-sol/high; actual unverified. All writes are own preparation directory/report/handoff. Pinned host Node is used only for own generic filesystem/JSON/syntax code, never source dependency/import/resolver/native/TS/Next execution.

## Actual reads / failures / restrictions

- Exact `Get-Content -LiteralPath` reads: PM preparation disposition,02 ARCH report/handoff,08 design-only report,08 current-r2 report, original saved graph/files/binding/summary/manifest excerpts; frontend package.json/tsconfig.json/next.config.ts/next-env.d.ts/vitest.config.mts. Named saved/hash reads and own absent-target checks. PASS for the mandatory exact inputs.
- `rg --files .orchestration/reports .orchestration/handoffs -g '*ISOLATION*08*' -g '*DEPENDENCY*08-r2*'` returned exit1. Six unrelated protected temporary directories returned the exact suffix `액세스가 거부되었습니다. (os error 5)`:
  - `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08-receipt-tmp`
  - `.orchestration/reports/R08-WEB-002-review-08-tmp-20260912-a`
  - `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08-receipt-final-tmp`
  - `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08-b-win-tmp`
  - `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08-b-live-tmp`
  - `.orchestration/reports/REVIEW-UPLOAD-001-rereview-08-a-tmp`
  Purpose was optional report-name discovery. No mandatory target was blocked. No retry, traversal into those folders, alternative-runtime reconstruction, permission change or broad discovery followed. Not an auto-review rejection; no approval needed for the exact available inputs. PM later directed exact-file continuation; applied.
- `Get-Command node,python` returned exit1 because `The term 'python' is not recognized as a name of a cmdlet, function, script file, or executable program.` Node resolved to `C:/Program Files/nodejs/node.exe`. Python was optional discovery only; no Python acquisition/retry. This is environment availability, not permission or product/model failure.
- `git ls-files frontend` returned the tracked list. A bounded `rg -n` over explicit frontend app/components/lib/tests and vitest.config.mts read env/API/import usage; no sites/network or services accessed. No source dependency directory search occurred.
- `Get-FileHash -LiteralPath 'C:/Program Files/nodejs/node.exe' -Algorithm SHA256` returned `3602f2bb1a10f2cbab4c36886218a33c1ab3db87290e73b033c46c77147d0237`. Version v24.19.0 is observed in the first own-validator exception log, not a dependency runtime qualification.

## Actual own static commands

Paths below are the exact original command arguments relative to the stated cwd. Each invocation was separate and its status inspected; no package wrapper/import/compiler was invoked.

```powershell
& 'C:\Program Files\nodejs\node.exe' --check '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/model.mjs'
& 'C:\Program Files\nodejs\node.exe' --check '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/inventory-ui.mjs'
& 'C:\Program Files\nodejs\node.exe' --check '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/generate.mjs'
& 'C:\Program Files\nodejs\node.exe' --check '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/validate.mjs'
& 'C:\Program Files\nodejs\node.exe' '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/inventory-ui.mjs'
& 'C:\Program Files\nodejs\node.exe' '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/generate.mjs' --root 'C:/Dev/qa-visual-automation/.pytest_cache/i/11111111-1111-4111-8111-111111111111' --ui-sha256 '18ff4baaa14deba25f11c102bab9ab1b6464bb9b95fe20d13ce0cfdd464a230d'
& 'C:\Program Files\nodejs\node.exe' '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/validate.mjs'
```

| Run | Actual result / preserved evidence |
| --- | --- |
| Initial syntax checks | PASS; no fixture/runtime imports |
| Explicit UI helper once | exit0;21 files237842 bytes; ui-command-output.txt, ui-inputs.json. The executed source was preserved byte-for-byte as inventory-ui-executed-01.mjs. No repeat snapshot/source scan. Its pre-stat/read/post-stat caps are advisory under a file-growth race, not hard race-proof admission; actual saved sizes/identities checked and preserved |
| New generator initial | exit0,334ms;121 roots172 aliases14099 payload files/417985270 bytes. generate-command-output.txt and manifest-initial-01.json preserved |
| New validator attempt01 | exit1, `Error: INPUT_PIN_SCOPE` from own validator. Windows separators in own ui-inputs path were rejected by an overly narrow string comparison; validate-command-output-01.txt preserved. Not a permission rejection or denied historical command |
| Validator attempt02 after own check fix | exit0,PASS_STATIC_ONLY,1666ms,24 cases. validate-command-output-02.txt and validation-initial-02.json preserved |
| Support-informed new code changes | Source-case ambiguity, consumer slot/provider linkage, checks↔present-edge bijection, strict skip/null shape, bounded saved reads, monotonic deadlines/output caps and UI aggregate/delta/path constraints added. No original script/aggregate/source scan repeated |
| Final syntax checks | model.mjs/io.mjs/generate.mjs/validate.mjs PASS; pin-package.mjs PASS |
| Intermediate new generator | exit0,437ms; manifest-intermediate-02.json; generate-command-output-02.txt. Exact fixed root above; no root creation/reservation/existence check |
| Intermediate new validator | exit0,PASS_STATIC_ONLY,2229ms;29 cases:28 in-memory expected rejections+1 synthetic multi-package-context acceptance. validation-intermediate-03.json and validate-command-output-03.txt |
| Final delta gate refinement | Support noted target-count alone lacked delta bijection/cache protection. Added exact3 target bijection and CACHE suffix/known generated-type removals/export-only replacement guard, plus2 rejection cases. No new UI snapshot |
| Final generator | exit0,425ms; manifest.json and generate-command-output-03.txt; new same-data calculation with exact-delta guards |
| Final validator | exit0,PASS_STATIC_ONLY,1921ms;31 cases:30 in-memory expected rejections+1 synthetic multi-package-context acceptance. validation.json and validate-command-output-04.txt |

The final generator and validator invocations used exactly the argument spells above. Each raw output was retained with `2>&1 | Tee-Object -LiteralPath <own-log>`; no owned logs overwritten. Preliminary own manifest/validation and executed UI-helper source were moved to the explicitly named archived leaf files inside the verified own root with `Move-Item -LiteralPath`, after checking absolute source/destination membership and target absence. No recursive move/delete, original evidence overwrite or cleanup.

Publication helper actual command (after the documents in this directory are final):

```powershell
& 'C:\Program Files\nodejs\node.exe' '.orchestration/reports/PREP-DESKTOP-ISOLATION-MANIFEST-001-04/pin-package.mjs'
```

It reads saved graph/own manifest+validation/PM authority, writes NEW constraints.json and package-index.json, and hashes only own leaf artifacts. Its actual output/exit status and full index pin are recorded in report/handoff after execution. It does not visit D or read live dependencies. Original16 evidence/common pins are checked by the final generator and validator; final report/handoff readback/hash checks are publication checks.

## Explicit NOT_RUN / attribution

Original collector/projector/binder/verify.mjs,02 failed custom-object aggregate or its reconstruction, original dependency14k rescan/import/resolver/native/Node-package/TS/Next/SWC/tooling execution, Windows qualification/API probes, fixture/root/copy/link/junction/alias creation, npm/pnpm/install/network/build/typecheck/test/export/services, config/lock/ACL/security/account/Git/data changes: NOT_RUN. Node host ran only new own static tooling. This does not assert an unchanged live dependency state or source ACL baseline.

02 historical239/derived237 remains historical. Final237 payload/158 alias-entry/213 known-ingress/115 UI path maxima are THIS generator's calculations, not retrospective validation of02's interrupted run. Generated/native search/arbitrary subpath maxima remain UNKNOWN. Independent preparation review and PM condition/native-probe gates remain pending; current no-link/fixture unadopted/PROOF BLOCKED/12 AC NOT_RUN unchanged.

Later PM reference: bounded read of03 capability report first85 lines and exact report/handoff Get-FileHash matched `02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd` / `6cde04a5070e2f76dbc9166e1b04277cb5352b49bd150ff27c89f818ae30b31a`. Owner03 reports NO_ADMISSIBLE_ROUTE for current complete clone-alias route (172 individual guards>32, root nonrecursive, no qualified child confinement). This is an owner finding, not04 native qualification or independent integrated review. No03 code/evidence-directory read or edit occurred.
