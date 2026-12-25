---
name: orchestra
description: Operate the 5-seat Hybrid Development Agent Orchestra (conductor + backend/frontend/qa implementation workers + read-only independent reviewer, all workers and reviewer running Claude Opus 5.5 High) via runner.py or run_workflow.
---

# Hybrid Development Agent Orchestra (`qa-visual-automation`)

Use this skill whenever orchestrating multi-role development, parallel worktree implementation, or independent review cycles in `C:/Dev/qa-visual-automation`.

## Seats & Default Models
- **conductor**: Current Antigravity session (breaks down tasks, enforces ownership, single writer of `.agents/orchestra/board.json`).
- **backend** (`backend/**`, `worker/**`, `shared/**`): `claude-opus-5-5` (`--effort high`, `acceptEdits`, no-delete hook).
- **frontend** (`frontend/**`, `desktop/**`): `claude-opus-5-5` (`--effort high`, `acceptEdits`, no-delete hook).
- **qa** (`agent/**`, `scenarios/**`, `demo_game/**`, `tests/**`): `claude-opus-5-5` (`--effort high`, `acceptEdits`, no-delete hook).
- **reviewer** (read-only): `claude-opus-5-5` (`--effort high`, `--permission-mode plan`, `Read/Grep/Glob` only, emits structured JSON verdict).

## Hybrid Operating Rules
1. **Single-role short cycle (`direct`)**: Run `python .agents/orchestra/runner.py cycle --role <role> --mode direct --task "..." --verify-cmd "..."` or `run_workflow` with `.agents/orchestra/workflows/feature_cycle.py`.
2. **Parallel multi-role edits (`worktree`)**: Use `run_workflow` with `.agents/orchestra/workflows/feature_cycle.py` (`mode: "auto"` automatically isolates >1 concurrent writers into `.agents/orchestra/worktrees/`). Inspect with `runner.py worktree list` / `diff` before merging.
3. **Safety & Honesty**: Never touch `.orchestration/**`, never delete files permanently, never `git push`, cap retry cycles at 2, and always separate real test output from `NOT_RUN`.
