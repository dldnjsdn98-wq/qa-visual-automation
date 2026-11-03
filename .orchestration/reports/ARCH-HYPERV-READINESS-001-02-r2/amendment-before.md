# Hyper-V readiness: one information session

ARCH-HYPERV-READINESS-001 / Architect02, 2026-10-03 KST. **Design submitted for independent08 review; no management execution.** Requested gpt-6.1-sol/high; actual unverified. FullQ0 remains NO_GO/NOT_RUN; Phase3 IN_PROGRESS, AC-DESKTOP-01..08 and AC-P3-01..04 NOT_RUN, PROOF BLOCKED.

## Authority and reduced assurance

Apply only PM activation `.orchestration/handoffs/ARCH-HYPERV-READINESS-001-01.md`, SHA256 `31ef3e2443beee0e04b0fcba9947769ef62e889733d1f2452588b5aaea7ecb59` /4065bytes, and adopted packet `.orchestration/handoffs/PM-guest-setup-next-step-20261003-01.md`, SHA256 `41eb4d909af78e39ece27ba905499d0a50e60e815c0cdd1fa728cf2cbf612cc1` /9508bytes. PM verified human approval01a10204-f7d6-7bd2-838d-dcdfe77f89d0; historical packet's PROPOSED heading is superseded by activation, not edited.

This session waives the whole-domain hard32-handle/aggregate64MiB and guaranteed30s-complete-stop pre-certificates. Replace them with named observations/UNKNOWN and a30s same-interaction input-cancellation **request target**. Dedicated cancellation APIs, cancellation success and full provider termination are not prerequisites. PM clarification during this task and previously accepted INITIAL-HOST-FACTS request semantics inform this binding; that older read grant is exhausted and is not reused. No new approval question or fullQ0 certification loop.

Only the currently selected local PC, using its existing configured PowerShell and token. No OS/environment-label requery, VM enumeration/IDs, disks/images, alternative hypervisors, remote providers/credentials, feature install/enable, service start, account/security/ACL/network changes, fixture/copy/build/export, product/core20, Git/push/deploy or data/DB actions.

## Fixed reads inside one launch

The signatures below are specification data, not executable02 implementation.03 must freeze the complete payload before08 implementation review. Use no wildcards, unlisted commands, resource probes, association queries or method invocations. Cmdlet/module autoload and COM/WMI/provider activity remain named runtime effects; metadata preparation is not permission for extra probes.

| Step | Exact call | Required observation and stop rule |
| --- | --- | --- |
| R1 | `Get-Service -Name vmms -ErrorAction Stop` | Exactly one named ServiceController; publish only Name and Status. Running permits R2. Stopped/transition/other status is OBSERVED but ends session; later reads NOT_RUN. Missing/denied/unavailable/error ends session. No Refresh, WaitForStatus, service start or second query. |
| R2 | `Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop` | Exactly one class definition with matching class/namespace, read from returned metadata only. Record accessible schema registration. Missing namespace/class, denied, unsupported command or other failure ends session; R3 NOT_RUN. Do not dump properties/qualifiers or enumerate classes. |
| R3 | `Get-CimInstance -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -Filter "Name = 'vmms'" -Shallow -Property Name -ErrorAction Stop` | Exactly one service instance with Name=vmms establishes this local provider read. Zero/multiple/malformed results leave access NOT_ESTABLISHED and end; no association/VM query or fallback. Publish only Name and cardinality. |

Both CIM reads omit ComputerName/CimSession/InputObject: documented local COM/WMI. Adding localhost changes to WSMan and is prohibited. Property Name still retrieves all key properties internally, including SystemName; neither publish nor reuse them as environment labels/host identity. No Hyper-V module import, feature inventory, Get-VM, Msvm_ComputerSystem query or hardware probe.

Documented API minimum: Windows8/Server2012 desktop applications, Root/Virtualization/V2, WindowsVirtualization.V2.mof, Vmms.exe. Cmdlet signatures bind to Windows PowerShell5.1 documentation; current runtime support is unobserved. Missing cmdlet/module is UNSUPPORTED and stops without runtime substitution. WMI namespace/provider/UAC and service security can deny existing-token access; no universal group/admin entitlement is assumed. API support minima do not prove complete feature installation, current edition/lifecycle eligibility or working virtualization.

R1 is the actual returned service-state observation, potentially stale as service state changes. R2 establishes installed accessible **API schema**, R3 establishes a readable **management-service endpoint**. Complete feature installation, supported host eligibility, hypervisor operation and guest isolation stay UNKNOWN/NOT_ESTABLISHED. Msvm service Started/EnabledState/HealthState/OperationalStatus constants are not actual state/health evidence. API documentation and source limits are in own `api-support-notes.md`; actual reads all NOT_RUN here.

## Domains and observations

| Named domain | Observation available without another host call | Unmeasured facts |
| --- | --- | --- |
| Launcher: Codex tool host and configured shell launcher | Returned tool routing, chunk/session/exit and wall_time_seconds | Whole process handles/memory/peak UNKNOWN |
| Controller: same live functions.exec orchestration;03 pure policy | Launch/read/input counts, relative timer state, retained owned session | Runtime overhead, monotonic measurement/latency when unavailable UNKNOWN |
| Runtime: existing PowerShell and built-in cmdlets | Selected payload records or unsupported/error response | Full runtime closure/handles/memory/peak UNKNOWN |
| Loader: CLR, cmdlet/COM/native loading, serializers | Only known declared components, no load inventory | Loaded closure/allocations/peak UNKNOWN |
| Local providers: SCM/services.exe, vmms/Vmms.exe, COM/WMI/CIM infrastructure | R1 status; R2 schema; R3 selected instance | Actual provider process topology/request resources/quiescence UNKNOWN |
| Kernel/COM/RPC, existing hypervisor if involved | No extra measurement | Attribution/resources/peak/continued activity UNKNOWN |

Zero resource polling is deliberate: current tool metadata supplies no handles/memory samples. Observe only the initial response and, if sent, the one input-write response (maximum2 transport samples); no sampling interval or hard cap is invented. Shared processes are included as named domains, never dismissed as unrelated. No process/PID inventory or resource query is added. Command exit never establishes provider stop; provider_stop and full_domain_stop remain UNKNOWN.

## Actual transport and target-only timing

03 fixed prospective production input: `exec_command` with cmd equal to `& 'C:\Dev\qa-visual-automation\.orchestration\reports\PREP-HYPERV-READINESS-001-03\readiness.ps1'`, workdir `C:\Dev\qa-visual-automation`, login:false, tty:true, yield_time_ms:10000, max_output_tokens:2000, ordinary sandbox. Omit shell override/elevation. This target file is not created by02 and is NOT_RUN.03 must supply exact bytes/hash and supported payload writer; implementation08/PM must pin them before execution. No unreviewed wrapper or interpreter substitution.

`yield_time_ms` is a return-wait setting, not a command timeout. The permitted cancellation request is exactly `write_stdin` to the session returned by this launch, chars equal to one U+0003, yield_time_ms:250, max_output_tokens:2000. It is an input-write request; no tool declaration promises an interrupt, cancellation success or provider stop. No empty polls/confirmation loops.

Implement this finite event sequence, without new tool methods:

1. Validate pinned static inputs and03/08/PM admission without host probes. If routing cannot retain this session, arm the relative timer, or issue the supported input request, return NOT_EXECUTABLE before management launch. No fake result closes this transport check.
2. In the same live functions.exec orchestration, arm its documented relative setTimeout delay of30000ms immediately before invoking the single exec_command. Retain/await launch, timer and any one input request so isolate exit cannot discard pending work. Timer uses relative delay, not UTC subtraction.03 policy uses an injected monotonic elapsed clock for fake tests; actual timing is not certified by those tests.
3. Initial response with explicit exit_code: cancel timer, record COMMAND_EXIT_OBSERVED(code), end. Nonzero is ERROR. A response with no exit and no owned session is NO_SESSION plus STOP_UNCONFIRMED; disarm timer and end. Tool error/permission denial: disarm timer, stop with ERROR and, if no explicit completion, STOP_UNCONFIRMED; no further tool calls. Disarming the local timer is not a process/transport cleanup call.
4. A response with session_id but no exit: retain only that session, await timer, send at most one U+0003 at the30s target. If initial tool response arrives after timer, send at first availability; record delayed dispatch and elapsed/overshoot if measured, otherwise UNKNOWN. If a late initial response already reports exit, do not send input. Never guess a session or launch again.
5. Successful input-write response: CANCEL_INPUT_SENT; explicit exit_code in that same response separately establishes command exit. Input-write failure is CANCEL_INPUT_FAILED. Missing exit, session-not-found, silence, or terminal text alone is STOP_UNCONFIRMED. End immediately; no further calls, result retrieval, cleanup/PID kills or follow-up execution. Local publication of already received evidence remains permitted and invokes no live transport.

The scheduling target is monotonic elapsed30s in policy, with relative setTimeout binding on actual orchestration. The tool contract does not certify timer clock provenance, live monotonic measurement or dispatch latency. Record real elapsed/overshoot UNKNOWN if unavailable; wall_time_seconds is only a returned observation. Timer/launch/provider delays may exceed30s.08 must explicitly assess this limitation for the target-only exception. If03 cannot implement this relative-timer/session retention binding with supported operations, its actual scope is NOT_EXECUTABLE; do not demand waived success/full-stop certificates or invent APIs to make it executable. Dedicated cancellation acknowledgement is unnecessary.

Maximum management launch1, read counts R1/R2/R3 each0 or1 in this order, input-write count0 or1, empty-poll count0. Controller publication/serialization is local data work, not a second attempt. On unsupported/absent/denied/unavailable/incomplete output or deadline stop, admit no further payload read. Cancellation request cannot forcibly guarantee that an already-running provider/payload stops; no proof of that guarantee is claimed.

## Result and evidence contract

03 produces one versioned information record with task/activation/command/implementation pins, routing, counts, ordered R1-R3 records (status/value or selected raw error ID/category/code), events, session/exit fields, timer/request states, available elapsed metadata, domain metrics/UNKNOWN reasons, completeness and byte counts. Separate `overall` (INFORMATION_ONLY with OBSERVED/NOT_ESTABLISHED/ERROR), `transport_status` (NOT_EXECUTABLE/NO_SESSION/COMMAND_EXIT_OBSERVED/STOP_UNCONFIRMED), and `cancel_status` (NOT_REQUESTED/CANCEL_INPUT_SENT/CANCEL_INPUT_FAILED). Provider/full-domain stop and whether input caused exit remain UNKNOWN. OBSERVED is field evidence, never readiness PASS.

Freeze these types in03's versioned schema; missing is never numeric0, false or an empty success value:

| Field | Type / semantics |
| --- | --- |
| schema_version, task_id, purpose, overall | Fixed version1, HYPERV-READINESS-001, INFORMATION_ONLY; overall enum OBSERVED/NOT_ESTABLISHED/ERROR |
| pins, routing, counts | Exact bounded path/hash/version metadata; counts launch0..1, input0..1, empty_poll=0; each named read0..1 |
| reads | Fixed R1/R2/R3 entries: outcome OBSERVED/ERROR/UNKNOWN/NOT_RUN, nullable selected value, reason, nullable selected error ID/category/code; no arbitrary provider object |
| transport_status, no_session, exit_code, session_id | Status enum above; no_session boolean; exit_code integer or null; session_id returned integer or null. Test presence/null explicitly so exit0 is observed completion. NO_SESSION reason may coexist with STOP_UNCONFIRMED. |
| cancel_status, input_attempted, input_response_ok | Enum above; booleans distinguish dispatch, successful tool response and failure. At most one dispatch even if request errors. No cancellation-success boolean inferred. |
| timing, domains, provider_stop, full_domain_stop | Available numeric elapsed/delay or null+UNKNOWN reason; relative target30000ms; UTC optional observations only; each domain metric value or null+UNKNOWN. Provider/full-domain stop fixed UNKNOWN. |
| evidence, events | evidence completeness RETURNED_RECORDS_COMPLETE/EVIDENCE_INCOMPLETE; all serialized byte totals and omitted/truncated booleans; bounded ordered events, known omitted-byte count or null+UNKNOWN. Complete means only returned declared records, never proof of full upstream capture. |

Outcome precedence: primary observed errors stay ERROR even if later terminal/publication work succeeds; evidence loss otherwise forces NOT_ESTABLISHED; transport STOP_UNCONFIRMED is always retained independently and blocks successors. Available returned-record completeness cannot silently establish underlying stdout completeness.

Absent/unsupported/denied must carry exact observed error identity; do not translate generic failure into complete Hyper-V absence. Unattempted later reads use NOT_RUN plus reason. Partial/zero/missing/ambiguous output is UNKNOWN/NOT_ESTABLISHED. Resource UNKNOWN alone is allowed by the exception. STOP_UNCONFIRMED blocks all automatic successor admission regardless of plausible observed values.

Total newly published execution evidence, including raw returned text, JSON escaping, headers, metadata, error/terminal records and03 report/handoff, must be <=1,048,576 UTF-8 bytes. Allocate <=983,040 bytes to evidence.json, including a32,768-byte reserved terminal/metadata envelope; <=65,536 bytes combined to report/handoff/integrity summary. No uncounted raw sidefiles or duplicated transcript. Count final serialized bytes, not characters or max_output_tokens.03 prepares bounded metadata before launch; if it cannot fit, reject without launch.

Projected scalar writer should reject values beyond256 UTF-16 units, preserve literal selected error fields with explicit clipping markers and emit a recognizable versioned terminal; it must never serialize full service/CIM/error graphs or set Console.OutputEncoding.03 proves its writer/serialization through fake records, including JSON-escape and non-ASCII cases. No pscustomobject aggregation or reproduction of historically blocked graph operations.

Receiver enforces the publication cap; upstream stdout/stderr volume and buffering are not hard-bounded by this cap. Unexpected tool/runtime/provider output, token truncation, missing raw source bytes, overflow or dropped prefix/suffix requires EVIDENCE_INCOMPLETE and overall NOT_ESTABLISHED. Retain a byte-fitting excerpt with explicit omitted/truncated fields, source-total bytes UNKNOWN when unknowable, and keep terminal/primary error coverage distinct. Never mark complete/PASS because a clipped file fits. Aggregate final sizes/hashes/readback are publication integrity only. A known oversized response to an ongoing session may use its one permitted input request early; no extra retrieval. Tool error/STOP_UNCONFIRMED still ends all live calls.

## 03 implementation boundary and fake matrix

03 owns only prospective NEW `.orchestration/reports/PREP-HYPERV-READINESS-001-03/`: readiness.ps1 (frozen payload), readiness_policy.py (pure event policy/serializer), test_readiness_policy.py (fakes), invocation.json (exact supported tool arguments and relative timer routing), fake-results.json. Fixed fake invocation target is project `.venv/Scripts/python.exe -m pytest .orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py -q`; runtime is not probed or used by02.03 must report environment unavailability rather than silently choose another runtime. Actual invocation is the exec_command target above, not the fake command.03 cannot call tool methods from Python by assumption: invocation.json must bind the real agent-side functions.exec execution; pure policy success alone is insufficient.

| Fake case | Required assertion (not a mirrored happy-path check) |
| --- | --- |
| F01 unsupported adapter/missing admission | NOT_EXECUTABLE, launch0/read0/input0; no fallback |
| F02 all three reads, explicit exit0 before30s | launch1, R1-R3 exactly once/in order, timer disarmed/input0; field OBSERVED, providers UNKNOWN |
| F03 unresolved owned session; monotonic29.999 then30s | no input before30; exactly one U+0003 at30 to same session; successful write plus exit records both independently |
| F04 launch response after30s | no invented session; first available owned session gets at most one delayed request; late explicit exit gets none; overshoot recorded |
| F05 NO_SESSION / missing exit / terminal text only | STOP_UNCONFIRMED; no poll, retry, cleanup or successor |
| F06 write fails / session not found / write response without exit | CANCEL_INPUT_FAILED or SENT as applicable; STOP_UNCONFIRMED; total writes1, later calls0 |
| F07 permission block/tool error | stop immediately, no input/fallback/elevation after error; service absence not inferred |
| F08 R1 stopped/missing/denied/transition; R2 missing/unsupported/denied | exact error/state preserved; R2/R3 or R3 NOT_RUN as appropriate; no start or reread |
| F09 empty/multiple/malformed R3; omitted property/schema/terminal | UNKNOWN/NOT_ESTABLISHED; no VM/association/property follow-up |
| F10 UTF-8/escaping boundary, metadata and aggregate1MiB edge | serialized totals include all artifacts; exact boundary fits, boundary+1 drops marked data, never completeness PASS |
| F11 upstream truncation/oversized error/unexpected PTY output | EVIDENCE_INCOMPLETE even if published excerpt fits; source byte total UNKNOWN if unavailable |
| F12 clock wall-time reversal/missing elapsed/timer dispatch delay | policy uses monotonic injected elapsed; actual-clock limitations UNKNOWN, overshoot never concealed; no time-based retry |
| F13 every stop branch and terminal race | deny every extra call; launch<=1, input<=1, polls0; real adapter missing does not become supported through fake success |

Fake tests must assert call trace and absence of successors, not execute native/host/provider reads, sleep30s, start a child, or import payload. All F01-F13 are NOT_RUN by02. No executable implementation is written here. PM pins this amendment -> existing08 independent review ->03 fake implementation ->08 exact implementation/transport verdict ->PM exact one-attempt activation ->03 information intake. All downstream scopes remain BLOCKED until their respective activation;02 does not activate them.
