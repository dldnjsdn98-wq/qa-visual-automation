# PREP-DESKTOP-ISOLATION-CAPABILITY-001 / Backend03 r2

2026-10-01 KST. Existing task, new preparation revision only. Author correction READY_FOR_REVIEW, independent finding closure still pending. Parent requested high/gpt-6.1-sol/high; actual served model/reasoning unverified. Current root C:/Dev/qa-visual-automation confirmed. Branch/commit null/null. Old published03 package, original writers, source/product/04/PM/accepted bytes unchanged. No fixture rule amendment or execution activation.

**NO_ADMISSIBLE_ROUTE remains the decision for the currently evidenced complete clone-alias execution route under current constraints.** Correcting these preparation findings does not establish Windows native capability or a usable fixture.172 individually retained alias guards exceed32, root guarding is nonrecursive, and Job/cwd/TEMP/posthash do not enforce child/native/transitive filesystem confinement. Alternative precise already-provisioned enforcement is UNKNOWN; metadata primitives AVAILABLE_UNQUALIFIED. This is not universal Windows impossibility.

## Activation and preserved pins

PM r2 authority `.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-rework-r2-01.md` SHA256 `4bc92bf1507d2fa2781a2288b374130436634ce94b37b868bd56cb766d6d2d02`, read and matched. Exact independent initial CHANGES_REQUESTED report `44ce670ef9db5f61221d1f7704d3e2a3746b01dd4d677ab81a4eb841cabb7478` and handoff `2bf273ec616bed1b70da16737a6022902a693f93e3c49b121d7bd2415ad29db2`, read/matched. AGENTS and03 prompt applied; narrow static/fake-helper preparation scope supersedes product/database testing instructions.

Own NEW directory `.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/`, this report and paired own handoff only. `input-pins.json` explicitly binds nine original package leaves, original output manifest, review report/handoff, PM r2 authority, AGENTS,03 prompt and static interpreter. No recursive inventory,04 fresh reads or original writer rerun. Old report `02101fce1ac2ac92e32048c27e800c375d8fef8dc65a71fb58384d88d6e469dd`, handoff `6cde04a5070e2f76dbc9166e1b04277cb5352b49bd150ff27c89f818ae30b31a`, manifest `646cc21cd0d14f6bdfbc1e6cca5c788a6494d86e3cd1cc27b87749cbf0f64e03`, candidate `de5f7e23ccafcd81343eb409e5881b867126f718400f1ce530c1d56304362e7f` are retained historical inputs.

## Finding001 — owner correction, independent closure requested

Old candidate146–156 invokes successful-path CloseHandle before setting `closed`, then retries in finally on failure; old104–107 LocalFree can replace a descriptor-processing exception; old167–169 STOP records only the resulting error. Old report71 promises original-error/no-retry behavior. Those bytes are preserved, not silently repaired.

New source anchors are in own r2 `readonly_handle_probe.py`: descriptor obtain108, original-exception annotation/re-raise123–126, finally release127–129, cleanup-only stop130, sole CloseHandle callback142, self_file obtain143, policy invocation179 and STOP record200. Native CloseHandle/LocalFree occur only in callback definitions. The body does not perform success-path CloseHandle; `policy.run_policy(body)` releases pending resources once. `cleanup_policy.py` is the exact sibling helper loaded by explicit path inside the unexecuted sample, including under isolated Python; obtain70, release91/attempt-before-callback101, release_all116 and run_policy123 bind the policy. Line anchors refer to the final manifest-pinned source, not the old candidate.

The helper records each registered resource's obtained, release_attempted, release_succeeded, release_attempts and cleanup_error. It marks attempted BEFORE calling the callback; repeated/reentrant release and release_all cannot invoke the callback again. Pending resources release in reverse acquisition order, continuing after an ordinary cleanup exception. Callback return means success; a wrapper must raise its original operation-bearing exception when the real API signals failure. Native candidate wrappers immediately attach operation labels to OSError and preserve numeric code and original str/type; untagged descriptor-processing exceptions are labeled and re-raised as the same object.

`run_policy` separately records primary_error and ordered cleanup_errors with operation/type/code/message. Failed cleanup does not overwrite primary. Only cleanup failure returns STOP/NOT_ESTABLISHED with primary_error null. A body result is withheld on any primary/cleanup failure. Successful fake policy means POLICY_ONLY; future sample success means SAMPLE_MATCH_ONLY, never isolation qualification. The policy covers ordinary Python Exceptions in these callback paths, not force-kill recovery, hard I/O deadlines or native semantic validation. The acquired-native-resource behavior is NOT_RUN.

`test_cleanup_policy.py` imports only the NEW pure helper via exact file path and uses fake callbacks; candidate is never imported. Full fake ledgers, callback order/count and expected/actual results are preserved in raw output. Source coupling is demonstrated by the candidate's exact run_policy/obtain/release/stop calls and text AST checks; this does not substitute for future native integration testing.

## Finding002 — corrected allocation claim

Old candidate92 GetSecurityInfo allocates before100–103 length admission/copy; report73's bounded-kernel-buffer claim and matrix8's owner_dacl_bytes were inaccurate. Old API notes112's bounded representation wording is superseded for this r2 candidate by NEW `descriptor-api-claims.md`; old notes remain historical and unedited.

**65536 is the maximum accepted/copied descriptor bytes after GetSecurityInfo returns, not a native allocation cap.** r2 candidate comments and output use descriptor_accepted_copied_bytes_max=65536 and descriptor_native_allocation_bound=UNQUALIFIED. r2 matrix uses caps.descriptor_accepted_copied_bytes=65536 and caps.descriptor_native_allocation_bound=UNQUALIFIED; undifferentiated owner_dacl_bytes removed. The20..65536 test occurs before string_at copying/hashing, after native allocation. No caller ceiling is passed to GetSecurityInfo. A hard-native-allocation-dependent activation is BLOCKED until a separately bounded mechanism is independently qualified. No new API/design/native probe is proposed.

## Commands, environment and actual results

Only NEW r2 AST/JSON and NEW pure cleanup helper/fake callbacks may execute. Runtime `.pytest_cache/agent-clean-win/Scripts/python.exe`,274424bytes, SHA256 `0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14`. Commands use isolated/no-site/no-bytecode flags; exact Python/platform flags are emitted by the static utility. No alternate-runtime reconstruction of the earlier blocked aggregate.

```powershell
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/static_validate.py
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/test_cleanup_policy.py
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/publication_validate.py
```

Parent executed the first two commands once each, both exit0. Static result **R2_STATIC_AST_JSON_ONLY PASS**, Python3.12.14/Windows, isolated=1/no_site=1/dont_write_bytecode=true. Four NEW source ASTs and the matrix passed; candidate/helper source pins match the frozen snapshots. Fake result **FAKE_CALLBACK_POLICY_ONLY PASS**,21 cases passed/0 failed. Full case-by-case expected/actual primary/cleanup/ledger/callback evidence is in `raw-cleanup-output.txt`; complete static output in `raw-static-output.txt`. Decoded tool text is retained with normalized line endings; `static-result.json` and `cleanup-result.json` retain actual commands/exit codes/elapsed seconds and summaries. No rerun or failure occurred in these executions. Final publication checks bind explicit new output pins and old-package preservation; their result is delivered alongside final external manifest pin. Native14case statuses remain NOT_RUN regardless of fake-policy results.

The executed OSError5/6 simulation preserved primary operation ReadFile/type OSError/code5/message `[WinError None] fake ReadFile denied` and separate cleanup CloseHandle/type OSError/code6/message `[WinError None] fake CloseHandle failed`. This Windows-host string is the fake exception's original str after its winerror attribute is explicitly set to None; code5/6 still come from errno and are preserved independently. Its one file resource reports obtained=true, release_attempted=true, release_succeeded=false, release_attempts=1. Success-then-close-failure was STOP with null primary and one cleanup; nested descriptor-primary plus LocalFree failure retained both and released the outer file once. Code0, PermissionError subclass, repeated/reentrant release and reverse release ordering cases also passed. These are fake Python callbacks, not actual ReadFile/CloseHandle/LocalFree calls.

## Future self-file command — NOT_RUN, not activated

Only after PM independently reviews/activates the exact new package, binds interpreter/helper/candidate/root identity and resolves required allocation/deadline gates:

```powershell
& .pytest_cache/agent-clean-win/Scripts/python.exe -I -S -B .orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-r2/readonly_handle_probe.py --activate-readonly-sample --expected-sha256 d3764daf6f70e850ec2633dbf896a189b7326861e05f4d1e45b008ef3c9d8006
```

Current candidate11672bytes; pin `d3764daf6f70e850ec2633dbf896a189b7326861e05f4d1e45b008ef3c9d8006`. Own script regular self-file only; no arbitrary target argument, child/write/source scan/privilege/flush/reopen. READ_CONTROL/GENERIC_READ, SHARE_READ, OPEN_EXISTING, OPEN_REPARSE_POINT only. Read may change OS access-time bookkeeping and live sharing may temporarily deny edits. One explicit file handle; process total NOT_MEASURED;10s cooperative checkpoint is not hard synchronous-I/O supervision. Owner/DACL admission/copy65536 is not native allocation ceiling; source14099 baselines not established. Stop on original error/metadata-pin change/unexpected reparse or any cleanup failure; no retry/relaxation/elevation/fallback. The activation flag is an interlock only. No execution authority is granted by this command or new pins.

## Support attribution and next owner

Existing03 Dirac reused for disjoint NEW pure helper/tests/policy note, original requested high/gpt-6.1-sol/high, resumed actual model/reasoning unverified; parent owns candidate/static/data/report/publication.002 NEW bounded Nash requested low/gpt-6.1-sol/low because prior high-agent resume cannot set low override; note frozen `0cf846826bea24d5144bfb0bcfe4ccc2075ffb03a5e4292387106c0ae615b21c`, claims only, no tests. No new user-owned chat or duplicate slice. Internal support is not08 independent review. Parent author verification only; findings001/002 remain OPEN pending independent rereview. Finding003 correction is separately04-owned, untouched here.

Next PM receives completed exact03-r2 package and independent04-r2 package; verifies pins/prerequisites and explicitly activates08 r2 rereview if eligible. READY_FOR_REVIEW is an owner request, not accepted preparation or finding CLOSED/PASS. No08 task was dispatched here. Message delivery, PM intake, review start and verdict must be recorded separately.

Current no-link/no-shared-write, junctionUNADOPTED, Phase1/2 ACCEPTED, Phase3 IN_PROGRESS,12 desktop/P3 AC NOT_RUN, PROOF/export BLOCKED preserved. Unknown Sharp/full resolver/native/current source identity/ACL baselines/generated whitelist/supervision and namespace/child-confinement gates remain.

NOT_RUN: this candidate/import/sample, real Win32/native/ctypes/API/handle/security/child/grandchild/resource operations, native14behavioral cases, copied fixture/junction/links/compiler/build/export/install/helper acquisition, historical collectors/failed aggregate reconstruction, live dependency/source inventory, original writers, ACL/security/account/OS changes, Git/push/deployment/data deletion/DB reset, general backend tests/migrations (not activated by this narrow preparation scope). No permission escalation, repeated blocked access or runtime bypass occurred in this r2 parent work.
