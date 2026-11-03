# Run child-page recovery — existing contract verification

FRONTEND-OCR-001/04,2026-10-30. READY_FOR_REVIEW source+result submission; PM intake→08 independent case/result review pending. MEDIUM requested sol/medium, actual unverified; branch/commit null/null. User/PM exact activation in this chat, previous read-only plan preserved.

Requirement: docs/architecture/phase-3-ocr-contract.md245 "Preserve current screenshot view when a child page errors";138–139 distinct current catalog/snapshot and paged error behavior. No new feature or product defect claim.

Changed only NEW frontend/tests/run-child-page-recovery.test.tsx11468/SHA256e9450764436f7a6662edb277b7961b914a6d434a181a598941c4f8d9c6d4e777. Exactly one it. Productscreenshots/common/API/config unchanged; no preemptive source patch/requirements weakening.

Case uses typed Screenshot/current ExpectedStrings/terminal SUCCEEDED Run/profile/OCR+verification summaries/51 ExpectedItems and supporting verification rows. Explicit selected run prevents history auto-selection; initial all/succeeded queries are separately asserted. All needed read APIs mocked, extra API/fetch/create/upload trapped with final0 assertions. Synthetic storage writes/removals0; cleanup precedes globals restoration. No actual HTTP/DB/OCR/browser.

Flow actually exercised:
- Original image/current-only catalog text/selected run+snapshot/source hashes+navigation hash settle. Run Expected Snapshot page0 has50 rows,total51,limit50.
- Exactly one next click requests offset50; synthetic typed503 appears within that child. Image DOM identity/src and current expectations remain visible, run status/metadata/hash unchanged, other read-query baselines unchanged, no automatic child retry/POST.
- Exact alert-local manual retry returns the same project/screenshot/run/query offset50/limit50 and last entry, range51–51 /51; error gone. Entire child call sequence0→50→50 asserted; all other reads remain at initial counts.
- Successful processing terminal with failed quality remains correctly distinct; this fixture does not qualify real OCR accuracy or live lifecycle/backend behavior.

Frozen existing15 runtime/config/source/evidence plus newtest16 before/after MATCH. inputs-before saved before either execution; no intervening source changes. Each check independently passed on its first invocation and stopped.

1. Typecheck: npm.cmd run typecheck -- --incremental false, cwdfrontend, command-process QA_API_BASE_URL=''. UTC 2026-10-30T10:05:33.0352306Z→2026-10-30T10:05:37.7110861Z. Rawf96589 exit0/no session/wall4.8949127s. This is project typechecking including the new test, not a behavior result.
2. Targeted: npm.cmd test -- tests/run-child-page-recovery.test.tsx, samecwd/QAempty and private inherited NODE_OPTIONS+approvedtrace only. UTC 2026-10-30T10:05:49.8076285Z→2026-10-30T10:05:53.1132763Z. Rawcbb460 exit0/no session/wall3.5389938s; Vitest5.0.1,1file/1testPASS,reported duration2.31s. No second run.
3. Original app items confirmed in01a18c42-cf50-73c0-b6f2-aae6f578a093: exec-7acc2b8b-893f-4cff-8d17-fbd1ed7c1381(typecheck,completed0/4894ms),exec-25d275ec-461f-493a-9aea-14f6b3eb4dbc(test,completed0/3538ms). No returned ongoing session; no global host-tree absence claim.

Both raw returns contain no truncation indicator, complete returned displays retained;4000-token budget is display only, no hard aggregate/disk capture guarantee. Test trace is sanitized attemptpid13492/call1/WINDOWS_SYSTEM32_CMD/constantTOKEN/argc5; no existing env values/connection listing collected. No root-cause/enforcer inference.

Own evidence directory: inputs-before/after.json16pins,typecheck-tool-result.json,test-tool-result.json,receipt.json, all CreateNew. Old image/preview/poll/VM/full suites not rerun; previous failures/consumed rights remain.
No dimensions feature/source fix, build/native/DB/host/install/ACL/security/delete/push/shared4/master/other-role edits. Native/actual02/DBclosure histories unchanged. Writer idle after submission, awaiting08 review before next work.
