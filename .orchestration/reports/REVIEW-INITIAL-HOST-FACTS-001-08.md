# REVIEW-INITIAL-HOST-FACTS-001 / Reviewer08

2026-10-03 KST. Root: C:/Dev/qa-visual-automation. Branch/commit: null/null.

## Verdict and deliverable

**ACCEPTED — EXECUTABLE_WITHIN_APPROVED_EXCEPTION**, for exactly the corrected frozen command and the observational tool protocol below, after PM exact intake and explicit one-attempt activation of existing03.

This is Parent08's independent verdict. The command's required missing-value/error-output corrections have been applied within the authorized targets. No mandatory correction remains against the final plaintext. Actual host read and cancellation are **NOT_RUN by08**.

Accepted command:
C:/Dev/qa-visual-automation/.orchestration/reports/REVIEW-INITIAL-HOST-FACTS-001-08/reviewed-command.txt
SHA256 **3a4b50d5ba2e25a6cebb6c948337432a25f64c25bb4a695d349a61ce71d39506**, **2592 bytes**. This is plaintext future command input, not an installed probe, driver or executed script.03 must use these exact contents as the single exec_command cmd argument; no evaluation wrapper or alternate command is approved.

This one read uses the human-authorized waiver of pre-certified driver, entire-domain hard32 handles/hard64MiB memory and guaranteed30s complete stop. Review acceptance does not reinstate those waived premises or ask for a recursive specification/certificate. No resource guarantees are inferred from the waiver.

FullQ0 remains **NO_GO / NOT_RUN**, NOT_MATERIALIZED, executionGo=false, PROOF-DESKTOP-EXPORT-001 BLOCKED, Phase1/2 ACCEPTED, Phase3 IN_PROGRESS; AC-DESKTOP-01..08 and AC-P3-01..04 NOT_RUN. Host no-link/security/account/ACL/data restrictions and existing independent gates remain.

## Authority and exact inputs

PM activation records its direct verification of human01a101be-ceba-7be1-a84b-991c3d8ede08 following the specific one-read assurance reduction and08->PM->03 explanation. The fixed decision packet retains historical PROPOSED/NOT_AUTHORIZED text; the later activation and current PM state supply the approved one-attempt exception. This is a new task, not reopening the completed Q0 review.

| Named document, root-relative | SHA256 checked |
| --- | --- |
| .orchestration/handoffs/REVIEW-INITIAL-HOST-FACTS-001-01.md | 46fa51faabd6e09d2f1d5e9b1f60ccd6610206ad0664eb4d4ad72355541b291b |
| .orchestration/handoffs/PM-initial-host-facts-decision-20261003-01.md | f1850213b67c2319d4b4541e5fe412921b0cb2c4b60b3d4b010c17da02ac6902 |
| AGENTS.md, current live instructions | 622d7b46d2f59b53205c11ce9261657f37e9651fbab2e6e57ce28f147e01eb2e |
| docs/prompts/08_reviewer.md | 28384182d4a24d51f09bc4b62809bdfae68889e9efd21c72b520abd72caab951 |
| own final reviewed-command.txt | 3a4b50d5ba2e25a6cebb6c948337432a25f64c25bb4a695d349a61ce71d39506 |

Live AGENTS and reviewer prompt were read fully. Current relevant PROJECT_STATE/TASKS/ACCEPTANCE/DECISIONS were read by exact task searches. Initial review READY/PENDING_DISPATCH later became IN_PROGRESS/DELIVERED, while03 remained BLOCKED/NOT_RUN. No PM state was edited or frozen against legitimate later changes. Historical Q0 AGENTS snapshot handling is retained for that older task, not substituted for current operating instructions.

## Fixed read boundary

Only these local targets in the ordinary existing PowerShell process's default registry view are permitted:

| Target | Read fields / output use |
| --- | --- |
| HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion | ProductName, EditionID, CurrentBuildNumber, UBR |
| HKLM:\SYSTEM\CurrentControlSet\Services\vmms | Test-Path key observation; Start only when present |
| Current process environment | COMPUTERNAME, PROCESSOR_ARCHITECTURE as bounded observed labels |

The registry cmdlets request reads only. The command does not create/write files, registry keys, settings, accounts or services. Static AST inspection found only Get-ItemProperty, Test-Path, ConvertTo-Json, Write-Output and the local Write-ObservedValue function. No Get-VM/SCM/CIM/RPC/service query, feature/provider inventory, VM/guest action, disk/image/network/credential/license read or resource measurement was added.

Registry provider/runtime startup and audit/cache effects can occur. Default process view and freshness are observation limits. ProductName/build/edition/UBR are reported registry data, not independently approved expected values or an OS capability certificate. vmms registration/Start does not prove service running, installed Hyper-V feature completeness, firmware virtualization or usable/isolation-qualified guest. Environment labels are not an independently bound endpoint or a machine/guest architecture proof.

## Applied minimal corrections

The approved PM packet is unchanged. The final plaintext applies only the corrections permitted by the activation:

| Original weakness | Final command anchor and behavior |
| --- | --- |
| Null could cast to an empty string and appear as a fact | Lines3-10 reject null/empty with MISSING_VALUE and throw; legitimate numeric0 becomes the string0. This failure ends the single attempt. |
| vmms Test-Path false could still end with the informational terminal line | Lines31-33 preserve NOT_OBSERVED_NOT_CAPABILITY_ABSENCE then throw INCOMPLETE_VMMS_KEY; terminal result is NOT_ESTABLISHED. No query/retry is used to repair missing registration. |
| Raw error ID was concatenated without JSON escaping | Lines37-52 select FullyQualifiedErrorId and Exception.Message, cap each to256 UTF-16 units and JSON-escape both, preventing embedded newline/delimiter output from masquerading as another record. |
| Truncated error text lacked an explicit completeness marker | Lines39-53 emit selected_error_fields_complete=false on missing/clipped selected text. This flag describes those two fields only; it never claims the full ErrorRecord/stack/provider error stream was preserved. |
| Failure status and error ID were combined ambiguously | Lines51-55 emit separately named selected error fields, completeness and a terminal result=NOT_ESTABLISHED, then exit1. |

Normal path emits result=INFORMATION_ONLY_NOT_Q0_PASS. Missing OS/key/value, empty label, string over256 units, registry/provider error or escaping/output failure cannot establish complete information. Fatal errors in the catch/output machinery may prevent a terminal line;03 must preserve available tool errors and mark NOT_ESTABLISHED, rather than inventing a terminal result.

The256-unit cap acts after conversion to string. It is not a provider/native allocation bound. No Console.OutputEncoding, custom-object construction, new runtime/driver or security change is used.

## Tool surface and one-attempt protocol

The exposed existing exec_command/write_stdin/clock__curr_time descriptions were inspected. No dummy process, polling or Ctrl-C rehearsal was executed.

exec_command exposes tty, yield_time_ms, max_output_tokens, workdir and response metadata. tty:true provides a PTY. write_stdin writes bytes to the returned tool-owned session; metadata does **not** promise that Ctrl-C produces an interrupt or terminates the process. yield_time_ms requests how long a tool call waits before returning; it is not a process deadline. max_output_tokens is a potentially capped token budget, not a UTF-8 byte quota.

The following is the reviewed protocol03 may use once PM activates it. It is document text only at this review stage:

1. Read clock metadata immediately before the single launch. Record UTC t0 and target D=t0+30s. Use the frozen command contents, workdir C:/Dev/qa-visual-automation, tty:true, yield_time_ms:10000, max_output_tokens:2000 and ordinary default sandbox. Use the existing configured PowerShell invocation; no new shell binary, installer, elevation or runtime substitution.
2. Preserve each available response's chunk_id, output, original_token_count, wall_time_seconds, session_id and exit_code. Only the session returned by this exact attempt is owned for cancellation. No guessed, historical, other-chat or arbitrary PID target.
3. If exit_code is present, record observed command completion and end interaction. Otherwise, if an owned session exists, allow at most two sequential empty polls with chars:"", yield_time_ms:5000, max_output_tokens:2000. Check clock before each; another poll starts only while elapsed<20s and at least10s remain before D. Do not use the potentially long default empty-poll wait.
4. If unresolved, send **one best-effort Ctrl-C request** to that exact session: chars is the single U+0003 control character, yield_time_ms:250, max_output_tokens:2000. Aim to request by20s; if a prior call overruns, send at the first available response and record overshoot. Never send a second interrupt or launch the command again.
5. If the cancellation response lacks completion, permit at most one further empty poll with yield_time_ms:5000/max_output_tokens:2000 only when clock shows at least5s remain. Then end observation. If timing is missing/inconsistent, skip further waits, make the one owned-session cancellation request if available, and record timing UNKNOWN.
6. Missing owned session, input-write failure, session-not-found, silence, terminal text alone or missing exit_code cannot establish completion. With no explicit observed completion, record **STOP_UNCONFIRMED** and block automatic follow-up admissions. A tool error/denial stops interaction; no repeat, elevation, alternative-runtime or PID/shared-service kill.
7. With exit_code, record tool-observed command completion and its code. Keep cancellation attribution and whole-domain stop separate: cancellation_sent may be true while whether it caused exit is UNKNOWN; full_domain_stop remains UNVERIFIED. A nonzero code is command failure, not permission to retry.

Maximum requested waits are10+5+5+0.25+5=25.25s. Clock calls, startup, transport and processing may exceed the30s target. The clock tool provides second-resolution UTC, not a monotonic deadline or cancellation mechanism. Tool wall_time_seconds describes its observed span, not pre-entry/bootstrap/provider coverage. The report must disclose actual timestamps/available wall time and any missing coverage or overshoot. No new process/resource probes are permitted to fill UNKNOWN metrics.

## Output and evidence boundary

Application output uses line names plus JSON strings,256 UTF-16 units per selected string. Ten possible string rows have a conservative escape bound of6*256+2 bytes per JSON string. With exact labels, "=" and CRLF, the string-row bound is15,652 bytes; completeness and failure terminal lines add38+24, yielding **15,714 bytes**. Parent independently recomputed this arithmetic. Conservatively adding a possible already-emitted informational terminal before a later output-path error gives15,751 bytes, still below16,384.

This is a static bound for expected application records under the stated writer behavior, not a certified cap on registry allocation, PowerShell/provider errors, tool output, PTY echo, startup, stderr or transport. Extra output must be captured where available and marked unexpected/incomplete. A token limit or tool truncation may lose content before03 receives it. Exact returned text is evidence of what the tool returned, not proof that all process output was preserved.

After the attempt,03 may create only its separately PM-owned new evidence/report/handoff in the current root. The planned16KiB raw-evidence budget includes UTF-8 serialization/header/metadata overhead within that bounded evidence artifact. If the returned text and metadata cannot fit, preserve an explicitly marked prefix/partial excerpt under budget, with omitted-content/completeness fields. Do not allocate another uncounted raw sidefile or claim full-sized preservation. The report/handoff can reference the tool's existing transcript separately. There is no cleanup deletion/overwrite or configuration write.

Required attempt record:
- Exact command/activation/decision pins, single-launch count and tool routing.
- Observed values and literal raw returned output where available; any excerpt boundaries/truncation/unexpected output/missing fields.
- UTC t0/response/cancel/final timestamps and tool wall-time/chunk/session/exit metadata; unavailable metrics UNKNOWN.
- Application result, evidence completeness, primary selected errors, cancellation request count/result, tool-observed completion and whole-domain-stop coverage as separate facts.
- Any incomplete terminal/error/provider/tool output yields NOT_ESTABLISHED. Any unconfirmed command completion yields STOP_UNCONFIRMED and blocks automatic follow-up, regardless of apparently matching facts.

No observed field becomes an approved expected value, capability AVAILABLE, fullQ0 PASS, executable-isolation certificate or phase acceptance.

## Static checks, support and NOT_RUN

Actual Parent08 work:
- Get-Location confirmed C:/Dev/qa-visual-automation. Get-Content fully read current AGENTS, reviewer prompt, review activation and decision packet. Scoped rg -n with context read current four PM state files and own command.
- Get-FileHash -Algorithm SHA256 on exact activation/decision/currentAGENTS/prompt and frozen command. Authority pins matched. New report/handoff/evidence-directory absence was checked before writes.
- apply_patch created only new reviewed-command.txt and own final report/handoff.
- Get-Content -Raw read command as data. System.Management.Automation.Language.Parser.ParseInput parsed its text without evaluation. No Invoke/Invoke-Expression/script execution occurred. Parse errors0; PASS_SYNTAX_ONLY.
- Static regex assertions verified exactly two literal registry paths and two expected environment references. AST command-name inspection found the narrow set above. PASS_STATIC_SCOPE_ONLY.
- functions.exec literal-string arithmetic reproduced15,714/15,751-byte planned output bounds. No sample command or serializer was run.
- Final own publication checks/hash readback are supplied with the handoff/PM submission. Shell reads/hash/parse-only/scope checks exited0.

No new external source retrieval was required. Existing tool metadata, current approval records and plain PowerShell source were enough for this finite observational review. Old Q0/route conclusions are reused only to preserve their full-scope boundaries. Their waived prerequisites are not imposed on this new read.

Two disjoint newly unreviewed slices were delegated:
- Feynman01a101c5-59ad-7ca1-b738-f268cf97144b: command syntax/missing/error escaping/output arithmetic; medium/gpt-6.1-sol/medium requested, actualunverified. Final plaintext hash/size checked; scoped ACCEPTED, no remaining correction.
- Singer01a101c5-5aad-77e2-86fd-14f507684812: exposed tool metadata/cancellation/timing/evidence; medium/gpt-6.1-sol/medium requested, actualunverified. Scoped ACCEPTED subject to the protocol now incorporated.
Both read only, no file changes/host reads/rehearsal/product tests, completed and closed. Parent owns final policy/pins/corrected command/executable verdict. Previously completed support was reused as boundary context; earlier agents were unavailable after a prior not-found result and were not repeatedly resumed. No completed analysis was duplicated.

Parent task high/gpt-6.1-sol/high requested; actual model/reasoning/routing unverified. Temporary Astra policy is expired. No historical requested/actual result changed.

**NOT_RUN:** the reviewed command, registry/environment facts read, actual exec PTY launch for host facts, polling/Ctrl-C/stop rehearsal, native/API/provider/hostinventory tests, new driver/runtime/installer, VM/guest/Get-VM/CIM/SCM/RPC/feature/disk/network/credential/license inventory, fixture/copy/link/build/export/security/ACL/account/Git/commit/push/deployment/DB/user-data operations and product tests. The AST parser ran only on saved source text; it is not a host-read runtime test.

## Completion and PM handoff

Changed artifacts only:
- .orchestration/reports/REVIEW-INITIAL-HOST-FACTS-001-08.md
- .orchestration/handoffs/REVIEW-INITIAL-HOST-FACTS-001-08.md
- .orchestration/reports/REVIEW-INITIAL-HOST-FACTS-001-08/reviewed-command.txt

No approved packet, live AGENTS, other-role/old publication/product/config or PM shared state was edited. Contract effect is only the already approved one-attempt information-read assurance reduction and the narrow corrected text. FullQ0 NO_GO/NOT_RUN, PROOF BLOCKED and12AC NOT_RUN remain.

Next PM01: exact three-artifact intake -> record scoped ACCEPTED/EXECUTABLE_WITHIN_APPROVED_EXCEPTION -> explicitly activate existing03 INITIAL-HOST-FACTS-001 once with exact command and protocol.08 does not execute it or activate03. This review does not authorize any follow-up read, VM/fixture/copy/build or policy expansion. Delivery receipt, PM adoption,03 start and attempt completion require separate evidence.

Report hash belongs in paired handoff; command hash is frozen above; handoff hash is submitted externally without circular self-hashing.
