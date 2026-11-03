# PM isolated project Python start diagnostic

Later current evidence: the human reports the same base/project Python start succeeds in ordinary PowerShell and pytest9.1.1 loads; designated tests report179passed14errors/environment variable length. See PM-hyperv-user-console-intake-20261004-01.md. This document's app diagnostic and prior blocker consequence are historical scope; no app retry occurred. Source/hash/traceback missing, no independent PASS. Installation/venv repair is not justified by current console evidence.

Root: C:/Dev/qa-visual-automation. Date: 2026-10-04 Asia/Seoul. Scope: a separately approved single environment start diagnostic. This is not a pytest run, owner implementation review, management query, model capability check or Phase acceptance.

The human directly approved the asynchronous question with "단일 시작 진단 승인 (추천)". The question fixed this exact command, one invocation, no file modification/install/pytest retry/Hyper-V read, and no further invocation upon the same process creation failure. The existing r3 policy/implementation approval was not requested again. This diagnostic allowance is now consumed.

Command: `.venv\Scripts\python.exe -I -S -c 'import sys; print(sys.version_info[:3])'`

cwd: C:\Dev\qa-visual-automation. Tool: tools.exec_command, ordinary sandbox, no shell override or elevation. Actual result: receipt ca065f, exit1, wall0.1794253s. Diagnostic:

```text
Unable to create process using '"<configured base Python312 executable: system path redacted>" -I -S -c "import sys; print(sys.version_info[:3])"'
```

Original tool receipt retains the exact returned diagnostic. Saved report redacts only the system installation path under the Backend role's documentation rule. Python did not start; observed version is null. No retry/fallback, pytest/owner-code import, parser, native query or runtime installation followed. No assertion failure, permission rejection or automatic approval rejection is evidenced.

Earlier read-only metadata evidence is separate: b2e683 confirmed configured exe/home python/project launcher/project pytest visible; cfg3.12.10 is recorded version, not an execution result.790571 returned base exe104952bytes/file and product versions null/adjacent python312.dll exists. These facts do not prove binary or loader/dependency health.

Current consequence: PREP-HYPERV-READINESS-001 remains BLOCKED/SOURCE_SUBMISSION_WITH_ENVIRONMENT_FAILED_FAKE_VERIFICATION. The owner's one pytest attempt d1c637 failed before suite/collection; all18 F01-F13/T1-T5 and final corrected source NOT_RUN. Independent08 implementation review and exact one-attempt information read remain BLOCKED/NOT_ACTIVATED; actualmanagement0/grantUNCONSUMED.

Static diagnosis hypotheses and conditional repair proposals are in PM-hyperv-environment-static-20261004-01.md. No missing-file, corrupt-install, policy-denial or broken-venv cause has been established. No specific repair is sufficiently evidenced or currently activated: installer repair and venv upgrade would modify the shared environment and require a concrete owner-coordinated scope decision. The diagnostic approval authorizes neither. Do not guess installer paths, run alternate Python/pytest, change ACL/security or delete/recreate .venv.

Next: environment owner/PM establish a concrete repair disposition using the two preserved launch failures and named file facts; once recovery and exact test activation are authorized,03 obtains real meaningful pure fake evidence, then08 independently reviews the exact implementation, thenPM considers the separately pinned one-attempt read. No repeated Q0 certificate question; availability remains UNKNOWN_NOT_SUPPLIED.

Verification performed by PM:12artifact hash-size intake PASS182501/da5d73, metadata-only bounded5file checkpoint PASS/c969a1. Scoped git diff --check on PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS exit0/2fbe90; only LF-to-CRLF information on DECISIONS. These checks are separate from behavioral PASS. No Commit/Push, DB reset, user-data deletion, fixture/copy/build/export or VM/service/security changes.
