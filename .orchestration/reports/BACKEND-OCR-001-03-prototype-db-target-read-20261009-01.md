# Backend03 — readonly DB packet preparation

Task BACKEND-OCR-001 / owner03 / revision prototype-db-target-read-20261009-01.
2026-10-09 KST. READY_FOR_REVIEW (preparation only). Difficulty 중: fixed readonly packaging with credential/ownership guards. Requested gpt-6.1-sol / medium; actual unverified. Branch/commit null/null. No duplicate support agent assigned for this small owner task. Next owner PM → existing08 independent delta review → PM exact local activation.

## Fixed inputs and output

- PM activation handoff: 3378 bytes / SHA256 31c8a5381dd64481d70e5b4f076713f3048cff7f1c4641a8aa0737eff28d4ab5.
- Human authority JSON: 1240 bytes / e47688b8fd2acc0b669f86917178cb4530e0bba451767627a3e55e8d7b78f073. Target selected and ONE readonly check approved; server ownership NOT_CONFIRMED. Exact packet review/PM activation still required.
- Original preparation report: 15013 bytes / 077b38f2c0090f9949b5df62d8ec2ea82bfc765337ec388c55fe2cf296555167. Source hash rechecked and original block read.
- Live AGENTS operating policy preserved; historical input pins are not rewritten.
- New packet: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01/readonly-db-check.ps1
- Packet: **4521 bytes / SHA256 b17c0e72581117d807ab60794c8c0c304c6a4ae3cbb7da0c480aa2faeeab5ecc**, ASCII without BOM, LF. ASCII prompts/Python source avoid PowerShell5.1 script-encoding ambiguity.

## Minimal delta and preserved scope

Added local exact YES ownership gate: no/unknown/anything else returns STOP_NO_QUERY/5 before password input, Python or SQL. Missing project Python and preexisting password environment return STOP_NO_QUERY/6; existing environment is preserved. Restored original Set-Location to project root inside try, before ownership/password/launch, per PM final delta request; failure returns safe STOP. This preserves Python stdin current-directory/import lookup behavior.

Read-Host -AsSecureString supplies password only locally. Temporary process environment is cleared in finally on owned paths; BSTR is zeroed and SecureString disposed, including ordinary failures. No password in arguments, files, reports or output. Parent terminal and its one Python child temporarily inherit plaintext environment; this is not an OS isolation guarantee. No forced-termination cleanup guarantee.

Kept one .venv Python launch, one psycopg connection, all three original SQL strings/parameters and original PASS predicate unchanged. Fixed host127.0.0.1:5433/database postgres/login qa_visual/candidate qa_visual_proto_20261009_03. Readonly session, connect_timeout5, statement_timeout5000. These are NOT a hard total runtime limit.

Moved import into safe exception handling; capture one JSON result, discard native stderr, validate stage/status/exit consistency, and emit a safe generic STOP on malformed output/local launch failure. Numeric exit_code is visible, then script exits with that number. On PS5.1 native stderr semantics may yield a generic STOP instead of a specific child diagnostic; no diagnostic traceback is relayed. No counter/lock/receipt executor, no alternative runtime or install.

ONE actual invocation operational maximum; failure, permission denial or uncertain residual process means STOP and no retry. Do not overlap a residual attempt. No CREATE, migrations, storage creation, API/services, OCR/native, account/ACL, VM/hostprobe, source changes, deletion, commit or push. Previously denied backend runbook remains abandoned; no retry/bypass.

## Future local invocation — NOT activated now

Only after existing08 exact packet review and PM activation, use a dedicated ordinary local Windows PowerShell terminal (no admin or execution-policy bypass required/instructed):

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-prototype-db-target-read-20261009-01/readonly-db-check.ps1'
```

Input order: confirm intended developer server ownership by exact YES; then existing qa_visual password at masked local prompt. If ownership is uncertain, do not enter YES. Never send password in chat or save it in transcripts. If execution policy/permission denies launch, stop and report the exact block; do not bypass.

Safe output examples below are illustrative only:
- ownership unknown: {"stage":"target-read","status":"STOP_NO_QUERY","reason":"SERVER_OWNERSHIP_NOT_CONFIRMED"}, exit_code=5.
- expected identity/name/role predicate matches: {"stage":"target-read","endpoint":"127.0.0.1:5433","identity":["postgres","qa_visual",170000,"UTF8"],"can_create":true,"new_database_exists":false,"status":"PASS"}, exit_code=0.
- mismatch: same safe fields with status STOP, exit_code=2.
- DB error: {"stage":"target-read","status":"STOP","sqlstate":"28P01"}, exit_code=3.
- import/general/local failure: safe error_type only, exit_code=4. Preflight missing Python/env collision: STOP_NO_QUERY, exit_code=6.

Reply with execution time KST, attempt1/1, packet SHA, ownership confirmation, JSON and exit_code only. PASS means this narrow check matched; it does not authorize DB creation/migration or prove physical-volume provenance.

## Actual checks and unresolved status

- Exclusive CreateNew packet write, named hash and source readback: completed (19292c, 7ce35f); revised-source exact readback/hash matched (9b6630).
- Initial fixed version static Parser.ParseFile inspection (7ce35f/exit0), then ONE revised-source-only static inspection after PM cwd correction (9b6630/exit0): PowerShell engine **7.6.5**, **0 parser errors**. No script invocation/dot-source/native/Python/provider DB execution.
- PS5.1 compatibility: source uses PS5.1-era syntax/APIs, ASCII; **actual Windows PowerShell5.1 runtime NOT_RUN**, newer-engine parse is not a runtime proof.
- DB/psycopg/Python launch/password collection/SQL: **NOT_RUN, actual attempts0**. Backend tests and native/product tests NOT_RUN for this preparation; prior results preserved, not rerun.
- Independent08 delta review and PM execution activation PENDING. Server ownership/authentication/current server/name/createdb rights UNKNOWN until approved local check.
