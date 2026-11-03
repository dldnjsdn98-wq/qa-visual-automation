# r2 cleanup-policy slice — frozen handoff

2026-10-01 KST. Role03 disjoint support; requested high / gpt-6.1-sol/high; actual unverified. Own files only: cleanup_policy.py, test_cleanup_policy.py, cleanup-policy-notes.md under .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/. Parent owns candidate/report/matrix/static runner/raw log and final integration. No old-file or parent-candidate edits/read/import/execution in this r2 slice.

Authority read: AGENTS.md, docs/prompts/03_backend.md and PM rework disposition .orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-rework-r2-01.md. Disposition SHA256 matched 4bc92bf1507d2fa2781a2288b374130436634ce94b37b868bd56cb766d6d2d02. No independent08 review or finding CLOSED claim.

## Policy and source anchors

- cleanup_policy.py:9 — OperationFailure(operation, code, message) is optional. Wrappers may preserve original OSError/subclasses with operation attached; no forced exception translation.
- cleanup_policy.py:23 — error_record preserves exception class name and str(error); code precedence winerror, then errno, then code, using None checks so code0/False survive. Cleanup operation is the registered release_operation.
- cleanup_policy.py:70 — unique resource registration with obtained/attempted/succeeded/attempt-count/error fields. Use distinct logical lifetime tokens, including before/after descriptors if native pointer values are recycled.
- cleanup_policy.py:91 — mark attempted before zero-argument callback; capture Exception without throwing or retrying. Callback failure must raise an original annotated exception or OperationFailure; a raw False return alone is not interpreted as failure.
- cleanup_policy.py:112 and :116 — cleanup sentinel stops subsequent success-path work; release_all processes only pending resources in reverse acquisition order. Error order is release-attempt order; snapshots are acquisition ordered.
- cleanup_policy.py:123 — body primary and cleanup errors remain separate; final release_all runs once. STOP => NOT_ESTABLISHED/value=null; successful policy => PASS/POLICY_ONLY/bodyvalue. Bare CleanupStop without cleanup is an invariant error. Contract is limited to ordinary Exception, not BaseException/process termination or a hard I/O deadline.
- test_cleanup_policy.py:12 — explicit NEW sibling helper binding using importlib.util, compatible with -I -S -B; candidate never imported.
- test_cleanup_policy.py:332 and :357 — 21 declared fake cases; full per-case result/resources ledger/callback order/expectations/facts and raw JSON summary; nonzero on failure.

Parent-relayed candidate pattern: register self_file and each obtained descriptor before processing; nested finally release captures cleanup failure while an existing primary propagates; stop_if_cleanup_failed is reached only on the subsequent success path. Body success leaves outer close to run_policy finally, once. This is linkage guidance, not a candidate read or native qualification.

## 21 fake cases — NOT_RUN here

ReadFile-like primary5+CloseHandle6; body success+final close6 once; descriptor primary+LocalFree failure+outer close success; cleanup-only sentinel STOP; successful release once; repeated release/release_all; both resource failures with ordered cleanup and primary; acquisition failure with no obtained resource; descriptor success+LocalFree failure stops next processing; descriptor registered before processing; bare sentinel invariant; duplicate obtain; repeated failed release without retry; generic primary/bound cleanup operation; original boolean code type; annotated OSError5/6; PermissionError subclass+winerror0; errno0 before fallback; reentrant release; unknown release invariant; no-resource success.

Parent-only prospective command (parent must already bind its verified permitted interpreter; no runtime discovery/fallback here):

```powershell
& $parentApprovedPython -I -S -B 'C:\Dev\qa-visual-automation\.orchestration\reports\PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2\test_cleanup_policy.py'
```

Parent performs its planned final static/fake execution once and owns raw stdout/stderr/exit evidence and the actual runtime/command pin. This agent executed no Python, AST compilation, helper/test imports or fake tests. Actual checks: text readback/source-anchor inspection and SHA256 only; not syntax/test PASS. Native/API/resource calls, candidate imports/execution, old writers, external access and dependency/history inventories: NOT_RUN.

## Freeze and remaining gates

Source pins: cleanup_policy.py f3ea71cd812a0e342ec807f8f84936891c477e30ac3d0d6114b45ec914bfffe7; test_cleanup_policy.py 1c366c6bd9faf7f0c54a1b64f5ec104c5fd9e99c16c402275caec85245063977. This note's final hash is supplied externally; self-hash excluded. All three files frozen after final hash confirmation. Parent execution/integration and independent review remain pending, with no finding closure claim.

Pure bookkeeping supplies no native qualification or sandbox. Descriptor65536 is an admission/copied-byte bound, not a GetSecurityInfo pre-allocation cap; the latter remains UNQUALIFIED/BLOCKED where a hard cap is required. Whole172namespace/child remains NO_ADMISSIBLE_ROUTE; primitives AVAILABLE_UNQUALIFIED; unresolved enforcement/FSCTL behavior UNKNOWN. No fixture/native execution activation.
