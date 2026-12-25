---
name: systematic-debugging
description: Structured 4-phase root-cause investigation before proposing fixes for test failures, runtime errors, flaky polling, or cross-layer Electron/FastAPI/ADB/iOS bugs. Adapted from obra/superpowers (MIT).
license: MIT
metadata:
  source: https://github.com/obra/superpowers/tree/main/skills/systematic-debugging
  adapted_for: qa-visual-automation
---

# Systematic Debugging

**Core principle:** Never patch symptoms blindly. Find the root cause across component boundaries first.

## Four-Phase Workflow

### Phase 1 — Root Cause Investigation
1. **Read full error output & stack traces** (do not skim past line numbers, exit codes, or stderr).
2. **Reproduce deterministically** with the smallest failing test or command.
3. **Inspect recent diffs** (`git diff`, last modified files, env vars, PATH differences between shells).
4. **Instrument multi-layer boundaries** before guessing — in this repo, trace data across:
   - `Electron main (runtime-supervisor.ts)` -> `backend.desktop.all_in_one` -> `EmbeddedPostgresSupervisor` / `FastAPI` -> `Next.js standalone` -> `Frontend api.ts`
   - `Frontend UI` -> `FastAPI router` -> `device_manager` / `qa_runner` / `recorder` -> `AdbBlackBoxAdapter` / `IosWdaAdapter` / `OCR subprocess`
5. **Trace backward to origin**: Find where the invalid path, port, coordinate, or state first entered.

### Phase 2 — Pattern Analysis
1. Find a working sibling module/test in the codebase and compare every difference (env vars, `shell=False`, loopback URL rules, `ProcessEnv`, symlink/reparse guards).
2. Check environment realities on Windows: PowerShell quoting, `node`/`npm.cmd` PATH, symlink permissions, 260-char paths, `ELECTRON_RUN_AS_NODE=1`.

### Phase 3 — Single Hypothesis & Minimal Test
1. State one falsifiable hypothesis ("X fails because Y").
2. Prefer **condition-based waiting** (bounded polling on `/ready`, file existence, or state match) over arbitrary `sleep()` delays.
3. Change one variable at a time.

### Phase 4 — Root-Cause Fix & Architectural Stop Rule
1. Write or run a failing regression test proving the symptom first.
2. Apply a single targeted fix with defense-in-depth validation at the boundary.
3. Re-run full relevant verification (`verification-before-completion`).
4. **3-Fix Stop Rule**: If 3 consecutive fix attempts fail or create new symptoms elsewhere, STOP and reconsider the underlying architecture/contract before trying fix #4.
