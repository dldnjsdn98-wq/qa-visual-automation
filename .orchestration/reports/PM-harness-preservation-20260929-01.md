# PM01 authorized preservation check

2026-09-29, cwd C:/Dev/qa-visual-automation, PowerShell exec_command, exit0, chunk0767ac. User explicitly replied ㄱㄱ to one narrow read-only ordinary-PowerShell inventory request after design acceptance. This supersedes the no-repeat restriction for this one inventory only. No language-mode/security/permission change or alternate-runtime inventory; no recursive scan or evidence-original write. Earlier constrained-language failure remains historical.

Executed once: ErrorActionPreference Stop; iterate three fixed manifests; Get-FileHash SHA256 against pinned manifest hashes; Get-Content -Raw | ConvertFrom-Json; for each files entry use Join-Path/Get-Item and require project-prefix/non-reparse-file, Get-FileHash SHA256 and exact Length versus entry.bytes; throw on mismatch/missing bytes/error; verify expected counts; emit plain Write-Output lines. No pscustomobject serialization. No error or denial was returned.

Exact results:

- realrunner-manifest-17.json: e172d7a8b17d56fbef3f0fe6ca318d5e8a19c4266ce602510c9995893ccdd92a;25 entries size/hash PASS.
- publication-manifest-18.json:43f8a86ba1b306f0c4acd656fe04729352a7e8217e3f8e614ffc0ceba7e5dc0d;23 entries size/hash PASS.
- publication-fake-manifest-19.json:bbea7f4dc3b7fabd5a6d5d47d62b67508b99e6f512751220f8a4900448befa35;11 entries size/hash PASS.

All manifest paths are .orchestration/reports/BACKEND-OCR-001- plus the above suffix. Total59 manifest entries (overlaps retained, not59 unique files). Last output: PASS authorized single read-only preservation inventory:25+23+11 entries; no tests or permissions changed.

This resolves current named17/18/19 full preservation gate at this checkpoint, not repository-wide cleanliness, native qualification or future immutability. No product tests/candidate imports/DB/model/Docker/build/native/process-loss/ACL/security actions executed. Historical39/42/14 not rerun. Phase3 remains IN_PROGRESS/allAC NOT_RUN. Branch/commit null/null.
