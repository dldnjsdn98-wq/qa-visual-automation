---
name: code-review-and-tdd
description: General-purpose coding discipline combining Red-Green-Refactor TDD and structured independent code review checklists for multi-agent or solo engineering. Adapted from obra/superpowers (MIT).
license: MIT
metadata:
  source: https://github.com/obra/superpowers
  adapted_for: qa-visual-automation
---

# Code Review & Test-Driven Development

Adapted from `obra/superpowers` (`test-driven-development` and `requesting-code-review`, MIT).

## 1. Red-Green-Refactor TDD Loop
1. **RED**: Write the smallest failing test proving the new behavior or bug reproduction first. Run it and confirm it fails for the expected reason.
2. **GREEN**: Write the minimal production code required to make the test pass—no speculative abstractions or unrelated refactors.
3. **REFACTOR**: Clean up duplication, naming, and boundaries while keeping all tests green.
4. **REGRESS**: Re-run related test suites and typecheck before reporting completion.

## 2. Independent Code Review Checklist
After completing a work package or before merging/committing, inspect the actual diff (ideally in a fresh review context such as `claude_ask` or cross-model review) across 5 axes:
1. **Correctness & Edge Cases**: Empty inputs, boundary values, concurrent requests, error/timeout paths, backward compatibility.
2. **Security & Boundaries**: Input validation, path traversal / symlink checks, `shell=False` subprocess safety, loopback-only binds, zero secret leakage in logs/bundles/errors.
3. **Contracts & Types**: Backend OpenAPI (`backend/openapi.json`) matches live routes; Frontend TypeScript (`lib/types.ts`, `lib/api.ts`) matches backend responses; Desktop preload IPC stays frozen whitelist-only.
4. **Maintainability**: Single responsibility, no god-components or duplicated business logic, clean file ownership.
5. **Evidence**: Fresh test/build output verified for every changed area (`PASS` / `SKIPPED` / `NOT_RUN` accurately reported).

## 3. Severity Triage
- **Critical**: Security flaw, data corruption, broken core flow -> fix immediately before proceeding.
- **Important**: Missing edge-case handling, contract mismatch, flaky async race -> fix before milestone close.
- **Minor**: Naming, cosmetic formatting, small non-blocking polish -> record briefly and batch later.
