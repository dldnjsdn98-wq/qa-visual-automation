# FRONTEND-OCR-001 — stale polling response delta

Root C:/Dev/qa-visual-automation. PM activation 2026-10-14 Asia/Seoul. Existing04 owner; existing08 independent review only after submission. Completed poll-delay and PRV01 remain accepted; no old test rerun or reopening.

Evidence: screenshots.tsx RunDetail success path checks stopped only; error path checks stopped/current.signal.aborted. Visibility hidden aborts current; visible may start a replacement while the old promise remains pending. A late old success can overwrite a newer run and schedule another timer. This is a static candidate, not a reproduced failure yet. Poll-delay review NB-PD02 explicitly did not qualify in-flight races. Current source SHA256 5adae026232c386f5bd248cefb59036435239fd3ec595607a2465df150aa04e7; baseline accepted missing-header correction must stay intact.

Goal: reproduce stale-success overwrite with deferred fake API responses, then reject cancelled/superseded responses before state/timer mutation. Keep API, numeric delay policy, initial fetch, terminal handling and storage semantics unchanged. No arbitrary delay cap. If code evidence disproves the candidate, report no change and stop; do not invent a substitute scope.

Ownership: frontend/components/screenshots.tsx RunDetail only; new frontend/tests/poll-response.test.tsx; own FRONTEND-OCR-001-04-poll-response-20261014-01 report/handoff/evidence. Preserve all other changes and prior owner artifacts. PM alone shared4 writer. Read live AGENTS and docs/prompts/04_frontend.md. No other role currently active on these files per app snapshot; verify before edit if new activity appears.

Difficulty HIGH: async cancellation and timer ownership can cause stale results/repeated GETs. Requested gpt-6.1-sol/high; actual unverified absent tool evidence. Existing owner may use disjoint read-only support under the same model policy, not duplicate implementation. PM requested gpt-6-astra/medium, actual unverified.

Completion: minimal guard/fix supported by delayed old-success after hidden-visible/replacement; current result remains authoritative; stale success creates no extra timer; stale failure is ignored; terminal replacement remains stopped; unmount late completion does not restart polling. Use fake timers/deferred promises, mocked API and no-network traps. Do not expand to full browser qualification.

Verification: new fixed-purpose command npm.cmd test -- tests/poll-response.test.tsx, necessary1/max2 in frontend; typecheck npm.cmd run typecheck -- --incremental false. Record source revision/commands/environment/outcomes/counts; retain any initial failure. Actual permission denial stops, no retry/bypass without exact new human authorization. Previous poll-delay2/max2 is consumed and not reused. No unchanged completed tests/full suite/build/live browser/API/OCR/DB/native/host/Docker/install/security/ACL/delete/push. No duplicate or overlapping residual execution.

Submission: own pair with exact pins and saved actual outputs; READY_FOR_REVIEW is submission, not acceptance. PM intake then independent08 source/new synthetic review. Phase3/fullQ0/product acceptance unchanged. No user product decision required for rejecting cancelled responses; if implementation requires contract change, stop that dependent scope and report concrete choice.
