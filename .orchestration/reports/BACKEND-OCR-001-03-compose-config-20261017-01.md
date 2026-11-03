# Backend03 — exact Compose config packet, PREPARATION ONLY

BACKEND-OCR-001 /03, 2026-10-17 Asia/Seoul. READY_FOR_REVIEW_COMMAND_ONLY.
Medium / gpt-6.1-sol medium requested; actual unverified. Branch/commit null/null.
PM preparation and next-decision handoffs read29082f/03091b. Human exact config
--quiet once approval is recorded by PM; no repeated question. Execution still
requires existing08 review and PM exact activation. Actual CLI/child count0.

## Fixed executable, inputs and script

Normal named Get-Command docker.exe resolution, file metadata/hash only03091b:
C:/Program Files/Docker/Docker/resources/bin/docker.exe,43247024bytes,
60028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599.
No version/status/daemon/probe, install, fallback or CLI launch.

Script: C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-compose-config-20261017-01/compose-config.ps1
7278bytes / SHA256adc000bd445427c4cac4ccc291e7655b3c3f0d245504ec85b957fcee6b56511c.
Existing PowerShell7 required; no alternative runtime/install. Future invocation
only after review/activation:

```powershell
& 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-compose-config-20261017-01/compose-config.ps1'
```

Pinned inputs checked before marker/start:
- compose.json881/540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7
- compose-inputs.env.example114/468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b

Absolute input paths beneath C:/Dev/qa-visual-automation/backend/dev/isolated-db/.
Executable/input hash mismatch or immediate file reparse boundary stops before
launch; marker/receipt already present stops. No changing target or repinning.
Pins are preflight checks, not atomic locks against concurrent changes. PM must
verify script pin too; script does not embed its own self-referential hash.

Exact ArgumentList, root cwd C:/Dev/qa-visual-automation:

```text
compose --project-directory C:/Dev/qa-visual-automation/backend/dev/isolated-db --env-file C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose-inputs.env.example --project-name qa-visual-proto-isolated-20261014 --file C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose.json config --quiet
```

No extra subcommand. Child-only QA_ISOLATED_DB_PASSWORD is
synthetic-config-validation-only; no real secret requested. Parent variable is
not explicitly inspected or modified, so its original presence/value is
preserved without restoration. Other child environment/config is normally
inherited; this is not a credential sandbox or plugin qualification.

## Proportionate max1/process/output handling

Runtime execution.claim in the packet folder is created exclusively CreateNew,
flushed/closed before the single Process.Start. Existing claim blocks all future
runs. Partial marker or failed launch does not authorize reset/removal/retry.
No counter renewal, process scan, global kill or generic execution framework.
Preparation has created neither execution.claim nor result.json.

One owned child; two asynchronous ReadAsync operations on512-character buffers,
contents cleared/discarded. Counts saturate4097 per stream; >4096 triggers STOP.
No raw diagnostic/config/exception/environment content is output or persisted.
The allowlisted JSON contains status/reason, claim/start flags/count, nullable
native exit, parent-exit/stream-drain flags, timeout/output-limit/cancel flags,
bounded counts/elapsed milliseconds and wrapper exit. config --quiet prevents
rendered config as intent; unexpected output is still suppressed.

30-second owned-child/output-drain monitoring deadline,10ms polling; on any
remaining live parent at cleanup, at most ONE Kill() of that owned parent and
one WaitForExit(3000). A completed parent is not killed. No tree/process-name
termination or retry. Parent completion is confirmed only by WaitForExit true;
otherwise UNKNOWN. Descendant termination is always UNKNOWN. Pipe drain can
remain unconfirmed; timeout/output-limit/incomplete/error never becomes success
merely because cancellation later ends the parent. Start attempt1 with started
false means not confirmed started, not proof the OS created no child.

This is a finite monitoring/cancellation policy, NOT hard total wallclock/Q0
containment: OS Start/Kill/file operations may block, parent termination does
not establish plugin/descendant termination, and disposal is not global cleanup.
Any uncertainty/denial consumes claim and stops route; no rerun or workaround.
Docker Compose plugin identity/selection/behavior is unverified; only docker.exe
was resolved/pinned, no plugin inventory/probe performed. No resource-free,
daemon-unavailable, port availability or DB-readiness claim.

Runtime result.json CreateNew records sanitized metadata after a claimed attempt.
Evidence write failure produces STOP_EVIDENCE_WRITE_FAILED/4 in chat output,
does not reset claim/retry. Precheck failures output safe JSON only, no receipt.
Wrapper0 requires native0, observed parent exit and fully drained streams with
no timeout/overflow; wrapper2 command/incomplete STOP; wrapper4 precheck/error/
receipt failure. No raw errors are exposed.

## Actual preparation checks and remaining gate

3eda04/exit0: ONE Parser.ParseFile static inspection using PowerShell7.6.5,
zero errors. Named source pin above; claimfalse/receiptfalse. No script
invocation/dot-source, Process.Start, surrogate child/helper compilation,
CLI/version/daemon/DB/host/native operation or dynamic timeout/output test.
Static grammar success is not runtime process-handling validation.

Only new own packet/report/handoff written with apply_patch. Acceptedconfig5,
dedicated tests and .gitignore unchanged. Historical permissions/grants/denials,
runtime0/fullQ0NO_GO/Phase3 preserved. No Docker/DB/container/volume/start/pull/
build/migration/install/security/ACL/delete/push/deploy. Existing08 should review
this exact command, claim/child environment, output/timeout and evidence delta;
PM then activates only this pinned max1 operation. Owner stops source writes.
