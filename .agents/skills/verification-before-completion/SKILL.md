---
name: verification-before-completion
description: Enforce fresh, complete verification evidence before claiming any work package, bug fix, build, or milestone is complete. Adapted from obra/superpowers (MIT) for qa-visual-automation.
license: MIT
metadata:
  source: https://github.com/obra/superpowers/tree/main/skills/verification-before-completion
  adapted_for: qa-visual-automation
---

# Verification Before Completion

**Core principle:** Evidence before claims, always. Never claim PASS, fixed, or complete without running the exact verification command after the latest edit and reading its full output.

## Gate Checklist (Before Reporting Done)
1. **Identify** the exact command(s) proving the change:
   - Backend Python: `.\.venv\Scripts\python.exe -m pytest -o cache_dir=.pytest_cache/<tag> --basetemp=.pytest_cache/<tag>-tmp <targeted tests> -q --tb=short`
   - Frontend types & tests: `npm.cmd run typecheck` and `npm.cmd test` (or targeted `npx.cmd vitest run <files>`) in `frontend/`
   - Desktop shell: `npm.cmd run build:app`, `npm.cmd run typecheck`, and CJS load check `node -e "require('./desktop/dist/main/app.cjs')"`
   - API contract changes: confirm `backend/openapi.json` matches live `backend.app.main:app.openapi()`
   - PowerShell scripts: AST parse check (`Parser::ParseFile`) + `-DryRun` where supported
2. **Run** the command fresh after the final edit.
3. **Read** exit code, pass/fail/skip counts, and warnings. Distinguish `PASS`, `FAIL`, `SKIPPED`, and `NOT_RUN` explicitly.
4. **Verify subagent / delegated work independently**: When `claude_work` reports success, inspect the actual changed files or run the verification command from the orchestrator before marking a work package `DONE`.
5. **Never extrapolate**: Linter PASS != typecheck PASS != build PASS != runtime PASS.

## Red Flags (Stop and Re-Verify)
- Saying "should pass", "probably fixed", or "looks good" without running the command
- Relying on a test run from *before* the last edit
- Reporting a skipped environment test (e.g., Windows symlink / Docker PG) as PASS instead of explicitly recording `SKIPPED` / `NOT_RUN`
- Marking a multi-file delegation complete without checking `git status` / target test suite
