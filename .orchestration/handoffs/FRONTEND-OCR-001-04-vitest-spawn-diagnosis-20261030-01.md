# Vitest spawn EPERM — bounded diagnosis

2026-10-30, FRONTEND-OCR-001/04. HIGH/requested gpt-6.1-sol/high, actual unverified. PM direct delegation confirms human request01a18b28-5039-7cc2-8327-7629a39ff977; current activation is read-only diagnosis/necessary justified correction/proposal, not execution. Branch/commit null/null.

**Finding:** recorded failure is Vite Windows realpath optimization trying to start a shell command, before test execution. Exact enforcing policy remains UNKNOWN. No justified project patch; no configuration/dependency/security changes made.

## Facts

- Original command: cwd C:/Dev/qa-visual-automation/frontend; command-process QA_API_BASE_URL=''; npm.cmd test -- tests/image-recovery.test.tsx. Saved c37ff3 exit1/config startup [plugin externalize-deps] Error: spawn EPERM. Receipt source .orchestration/reports/FRONTEND-OCR-001-04-image-recovery-20261030-01/vitest-attempt1.json. Prior08 source/failure review already independently matched original exec-823b549e-40f5-4337-b81f-407ec4bf3d08 to this saved output. This diagnosis reread the saved exact output; no new reproduction.
- Installed stack file: frontend/node_modules/.pnpm/vite@8.3.0_@types+node@24.13.6/node_modules/vite/dist/node/chunks/node.js. Line18 imports exec from node:child_process. Lines2422–2438: windowsSafeRealPathSync first calls optimizeSafeRealPathSync; line2438 calls exec("net use", { windowsHide: true }, callback). Callback intentionally ignores asynchronous command errors; there is no try around this exec call to absorb a synchronous spawn throw.
- Config bundle externalize-deps handler37379 onward resolves bare imports via nodeResolveWithVite. getRealPath28972 calls safeRealpathSync unless preserveSymlinks. Config imports vitest/config; therefore ordinary dependency resolution reaches the Windows helper. Rolldown1.2.10 wrapping that plugin error is visible in recorded stack and installed #build133; not evidence of esbuild.exe failure. Vite8 runtime config bundler here is Rolldown. Named top-level frontend/node_modules/esbuild/package.json absent; this does not prove esbuild absent everywhere.
- Logical child command established from exact failed callsite: net use, no explicit shell override, windowsHide true. This lists mapped network connections, not a project write. Original low-level shell executable/full spawn args, executable search result, working directory inherited at that specific child and child environment were not captured. Current read-only ComSpec value is C:\WINDOWS\system32\cmd.exe; it is not proof of the failed Node process's original ComSpec. Actual net.exe/shell creation was NOT probed.
- Launcher frontend/node_modules/.bin/vitest.CMD points to pnpm-linked Vitest5.0.1. Its peer Vite junction points to above Vite8.3.0; observed Rolldown1.2.10. npm package-lock instead pins Vitest5.0.0/Vite8.2.2/Rolldown1.2.7, with top-level installed vite8.2.2. These are two distinct dependency paths; saved stack agrees with pnpm-linked path, not top-level Vite. This reproducibility difference is a fact, NOT a demonstrated cause of EPERM.
- Current package.test=vitest run; config valid typed defineConfig import and QA_API_BASE_URL-based include. No test case/decoder/API phase reached. Underlying OS error is observed; no product approval-review rejection text exists in this receipt.

## Classification / no speculative edits

Strongly localized: child-process startup rejection in tool/dependency configuration loading, not a product UI assertion. Execution sandbox restriction, Windows process policy/security enforcement or shell/child executable permissions remain hypotheses; cannot distinguish from static code and EPERM alone. Do not mark any ACL, antivirus, account, installation or application approval setting as the proven cause.

Removing defineConfig import, changing config loader/preserveSymlinks/pool/runtime, swallowing permission errors, patching node_modules or reinstalling solely to skip this call would not establish a root fix and may bypass the denied path. None performed. Lock/install reconciliation is a separate reproducibility decision, not an evidence-backed repair for this error.

## Exact bounded verification proposal — NOT_ACTIVATED

PM must decide the applicable permission boundary first; this report supplies no grant.
If an exact fresh approved execution context is available, proposed command remains PowerShell command-process QA_API_BASE_URL='' then npm.cmd test -- tests/image-recovery.test.tsx, cwdfrontend, same pinned current files/launcher/config/runtime. One necessary attempt only; stop after PASS or denial; never overlap unknown termination. Current diagnosis attempts0, old counters/grants unchanged. Dedicated UTC start/end/raw output/exit/session/pre-post hashes required.
This would intentionally disclose/authorize the dependency's shell net use read and normal local test workers/cache effects, with mocked API/fetch traps. It is permissible only through actual applicable approval/disposition, not a loader/runtime/config bypass or generic autonomy inference. If this cannot be authorized, leave behavior NOT_RUN. No standalone net use/host inventory/spawn probe is proposed as already permitted.
No source/environment change is claimed; the only proposed difference is an explicitly authorized execution permission context. Until PM's risk decision, no command is executed and no second slot is consumed.

## Evidence / next owner

Own named pins: .orchestration/reports/FRONTEND-OCR-001-04-vitest-spawn-diagnosis-20261030-01/pins.json (13 input/source/receipt entries). Key Vite chunk1369132/SHA2562d7a6a7a48f06baada8f6ceec415505c2426aa308fd23b8ace5da443bc7a9673; saved failure3619/434447ef6030484730bc04f37ac0fd8a5d71461c6ca17c51ce1bb1c58d6322fa.
Actual read tools c0a546/e18bb2/82639e/323d22/b85cd4/0ecbef/46f386/f724ab: named source slices/package/lock/junction metadata/ComSpec/hash only. No runtime import/execution, npm/pytest/probe/build or broad report/secret/environment enumeration.
Project/test/config edits0; own new diagnosis MD/pins only. Product preview31601/852687... and corrected tests69d332.../3b695d... preserved. All behavior NOT_RUN; previous type/source acceptance/history retained.
PM intake→risk-specific exact next step/08 diagnosis review as needed. No installation/admin/ACL/security/delete/push/shared/05/11 changes, no new helper/chat.
