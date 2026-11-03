# BACKEND-OCR-001 /03 — binding candidate handoff

2026-10-30 Asia/Seoul. SOURCE_IMPLEMENTED / FIXED_FAKE_CANDIDATE_PREPARED; all imports, compilation, pytest collection/execution, product parsing and harness execution NOT_RUN. No fake/runtime PASS is claimed. Difficulty high for correlated callbacks, nonreentrant locks and once-only finalization; requested gpt-6.1-sol/high, actual unverified. PM requested gpt-6-astra/medium unchanged.

Owner/original thread: 01a06f50-21ad-7d41-9c55-676bf7d3d4fd. Existing PM: 01a06f36-8c18-7e01-8783-34f726415b9b. Authority: C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-source-activation-20261030-01.md. This authorizes source and candidate preparation only. Accepted02 architecture20261030r1 and08 matching review are reused; BIND-CALLBACK-01/BIND-FINISH-01 CLOSED_DESIGN only.

Whole-read report: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01.md — 12257 bytes / SHA256 441d0d75ce76bb4dcbcda80a7977930d85142eed5073cf0e16a6e9f54f140ea6. The unsubmitted report's activation field spelling was corrected to maximum_this_dispatch; frozen source/candidate pins were not changed.

## Completed files and scope

| New file | Bytes | SHA256 |
| --- | ---: | --- |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py | 27805 | 32e7b42863f5e42a191095d2115a05a22f6a4e4ccfb0658d46835e80cea6efb8 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/caller-binding.ps1 | 2336 | 31cb205fa4b700d736c550aac11386cda4c40e0b99553ac80e6ffc250f219ef0 |
| C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1 | 8398 | 0e81d2bdf96962297816208ec8bae2fa9e3f2341b5c1987a588a612ec160d9a2 |
| C:/Dev/qa-visual-automation/tests/backend/test_prototype_ready_runtime_binding_delta.py | 23382 | 478245fc0cd8a14ee6c501ebd5347eda59bacf0af0d729cc652b081ea537cb9c |

The runtime adapter registers actual callbacks with correlated identity/lease/generation reservations, rejects ambiguous reused contexts, passes actual many/read-only eligibility and keeps foreign/base work outside locks in control->gate order. Only a matched successful SQL begin may finish once. Finish claims before gate access, observes setup/storage/listener/lifecycle ownership, separately records disposal entry/result and publishes immutable terminal outcomes only after resolver/commit revalidation. Existing r1/r2/legacy definitions are reused without invoking legacy run(). The fabricated-only caller bridge preserves full53-or-null child/public outcomes and separates actual outer/wrapper/native exit layers. No real launcher was added.

Tests are prepared for actual installed callbacks, rejected/late/reused/mismatched events, phase errors, once-finish/reentry/lock/deferred/publication failures and fake legacy observe. Planned23 functions/31 pytest cases plus25 pure parent assertions over four selected existing synthetic records; none collected or executed. Network/process/thread/driver and file-mutation tripwires are source assertions, not execution evidence.

## Fixed future fake candidate — NOT_RUN

Candidate: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01/candidate-pins.json — 6972 bytes / SHA256 8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1. It binds26 public inputs with regular/full-ancestor nonreparse checks, environment and finite process/output/time bounds. It is not execution authority.

Future executor: C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe; loginfalse; cwd C:/Dev/qa-visual-automation. Fixed payload below remains NOT_RUN:

```powershell
& 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/validate-binding-fake.ps1' -PinsSha256 '8ddf8a768fcbc3b6c380c6961ce6cd42d244f4c7bb269526b46a21fb26e2d4e1' -ActivationSha256 '<PM_EXACT_FAKE_ACTIVATION_SHA256>'
exit $LASTEXITCODE
```

One outer PS and one fixed Python child; additional PS0, old suite/exit fixture replay0, actual runtime0. Python argv: C:/Dev/qa-visual-automation/.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider --noconftest tests/backend/test_prototype_ready_runtime_binding_delta.py --tb=short.

Cleared Python environment has only pinned existing SystemRoot/WINDIR/PATH/TEMP/TMP/USERPROFILE/LOCALAPPDATA/APPDATA/PROGRAMDATA plus PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, PYTHONDONTWRITEBYTECODE=1, empty PYTEST_ADDOPTS/PYTEST_PLUGINS. Environment SHA256 2de517776cb3a8527433dc0b4737884550ba5c8705b2e5cf0d6eb037c493ca99; drift STOPs. No settings changed. Preserved owned-child monitor:20s plus3s owned-exit allowance,512-character reads,4096 retained characters/stream,10ms polling, at most one kill of its owned handle. Unconfirmed exit/drain STOPs with no overlap/retry; no hard OS/tree guarantee. Compare actual outer exit/output and final receipt after an authorized run.

PM-owned future exact activation file: C:/Dev/qa-visual-automation/.orchestration/handoffs/PM-binding-fake-activation-20261030-01.json. Required scope BINDING_FOCUSED_FAKE_ONE; execution_authorized boolean true; pins_sha256 exact candidate hash; maximum_this_dispatch=1; attempt=1; grant_id32 lowercase hex. The activation file/hash has not been authored by03. No routine user approval question is required for this internal next step.

Future CreateNew claim and result: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01/fake-01.claim and fake-01.result.json. Neither created. A claimed/preflight failure is not a free retry; no consumed allowance reset. Sufficient PASS stops testing; further justified scope needs exact internal review/activation.

## Remaining review, preserved state and checkpoint

Next: PM minimum independent source review of these pins, then PM exact fake activation, assigned bounded execution and independent result review. No self-acceptance or extra design round. Actual work was source authoring/static reading, public path/size/hash checks and candidate publication (0fc4d4 exit0), not test execution. Prior support is reused; no duplicate agent/new chat or process is running.

actual01 remains CONSUMED/readiness FAIL/DBclosure UNKNOWN; original check49 unchanged; actual02 NOT_AUTHORIZED; Phase3 BLOCKED. No actual DB/HTTP/host/Docker/credential read-stat-hash-decrypt/nativeOCR, installation/ACL/security/deletion/commit/push/deploy. Accepted sources/manifests/results and other-role files/shared4 are preserved; PM is sole shared writer. No deletion was necessary; future required internal deletion must follow exact-path/recycle policy, external deletion needs explicit permission.

MD-first safe checkpoint: source/candidate complete, review/activation/results remain. Whole-read this pair and pins before any necessary successor; original writer stops at submission boundary and must not overlap a successor. Preserve requested/actual records, historical evidence, NOT_RUN and consumed rights. Any actual transfer requires PM registry/single-writer coordination; no successor was created, no pending product approval or unconfirmed process was transferred. Delivery success, actual PM start and completion must be recorded separately.
