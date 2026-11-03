# Ordinary user console class-metadata candidate

Preparation only; independent STATIC review and explicit PM activation remain required before external human execution. The parent's latest direct-human authority interpretation, policy/state/history and independent08 dispatch are outside this worker's ownership. Conditional user authorization does not waive those gates. The source proposal is `.orchestration/reports/PM-hyperv-minimal-diagnosis-20261005-01.md`; its historical NOT_AUTHORIZED wording is not rewritten here.

branch: null; commit: null; difficulty: HIGH; requested_model: gpt-6.1-sol; requested_reasoning: high; actual_model: unverified. Complexity reflects account admission, irreversible one-attempt consumption, evidence failure and unknown provider entry. CommitPush: none.

## Owned candidate and review path

Only these two authored files belong to this preparation:

- `C:/Dev/qa-visual-automation/.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/probe-user-context.ps1`
- `C:/Dev/qa-visual-automation/.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/PREPARATION.md`

The parent pins these exact final files externally and obtains independent STATIC review before PM activation. There is no self-hash, generated manifest, writer-dependent hash or executable review harness. Frozen grants, earlier consumed identities, source/history, shared PM files and prior results are preserved. No messages are sent to other roles by this worker.

## Human commands: ONLY AFTER review and PM activation

Use an ordinary, already open PowerShell console as `wonwoo\dldnj`, without Administrator role enabled. The script checks the account and WindowsPrincipal.IsInRole(Administrator); this is not a direct TokenElevation measurement. No agent execution or alternate runtime, RunAs/UAC, sandbox admin change, permission repair, install or settings change is authorized by this candidate.

The following commands are text for that future human console, not author-time verification. Default invocation prints only PREPARATION_ONLY, with no filesystem admission, current-token or CIM queries:

```powershell
& 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-01\probe-user-context.ps1'
```

Only after both gates, invoke the same pinned candidate once:

```powershell
& 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-01\probe-user-context.ps1' -Run
```

No execution-policy workaround, alternate command path or second -Run is supplied. Console status is a fixed literal, not an exception dump or a success inference about readiness. The human reports the status to the parent; the parent owns evidence intake and state adoption.

## Admission, one-attempt consumption and output bounds

- Fixed identity: `PM-USER-CLASS-METADATA-20261005/one`. Atomic FileMode.CreateNew reserves only `attempt-reservation.txt` in this exact directory, before any current-token guard or CIM operation. The handle remains open with FileShare.None through the operation and receipt attempt, then closes on normal paths. Reservation content is the identity literal in UTF-8 without BOM or newline. One write, 35 bytes; no append, reset, delete, repair, alternate reservation or retry.
- Before reservation, before token, before CIM and before evidence creation, the script checks its literal directory/script paths and the named ancestor chain `C:\`, `C:\Dev`, project root, `.orchestration`, `reports`, and this own directory with GetAttributes. Every directory must exist, be a directory and lack ReparsePoint. The script leaf must be a plain file. The evidence leaf must be absent. After reservation, the reservation leaf must also be plain. Metadata reads use exact names, with no directory scan; filesystem admission/evidence operations are separate from token/CIM counts. Missing parents or access errors stop without directory creation or fallback.
- Existing reservation or access-blocked CreateNew stops before token/CIM. Any existing evidence, including a directory or reparse leaf, blocks admission without replacement. Context mismatch or admin-role-enabled context consumes the new reservation and performs no CIM query. An unavailable token/context check remains ERROR or UNKNOWN; no inference from account registration or earlier observations.
- Only one WindowsIdentity.GetCurrent intent, one principal construction, account comparison, and (only for a matching account) one IsInRole intent are present. Only after accepted guards is one `Get-CimClass -Namespace 'root/virtualization/v2' -ClassName 'Msvm_VirtualSystemManagementService' -ErrorAction Stop` intent present. Identity.Dispose is attempted in finally on normal/caught-error paths. No services, instances, VM lists, ACL/group/whoami/feature/version/environment/network/process/runtime probes or external processes.
- Receipt path is exactly `C:/Dev/qa-visual-automation/.orchestration/reports/PM-hyperv-user-class-probe-20261005-01/evidence.json`. It serializes one compressed UTF-8 JSON, no BOM/newline, depth 4, and rejects more than 8192 encoded bytes before file creation. Repeated no-link admission checks follow serialization immediately before FileMode.CreateNew/FileShare.None. One bounded byte-array write, flush and close; never overwrite, append, delete, replace, emit a second receipt or retry. An interrupted/failed write may leave a zero-length or partial file up to that cap; this is not a transactional commit or power-loss durability guarantee.
- Receipt retains fixed identity/status/stage/failure kind, selected context/admin/class-match booleans (null when unobserved), intent counters and explicit UNKNOWN actual-entry data. Five exception-derived fields only: error_id (maximum 160 UTF-16 code units), error_category (maximum 32), exception_hresult (the observed Exception.HResult as a string, never relabeled as a WMI code), error_id_truncated, error_category_truncated. Null fields with error_fields_status UNKNOWN mean extraction failed. No identity name/SID, group/class dump, exception message, stack or inner exception is retained. JSON escaping and UTF-8 expansion are covered by the whole-file byte cap. Truncated identifiers are not complete identifiers.
- Intent counters describe the point before a call, never actual native/provider entry. actual_token_read_count and actual_cim_call_count remain null, provider_entry UNKNOWN even when a name is observed. A missing/array result or missing, empty or non-string class name is observation UNKNOWN. Selected query/guard errors and their stage remain intact unless the independent writer fails; writer failure surfaces only EVIDENCE_WRITE_FAILED_RESERVED_UNKNOWN, with no exception details or recovery writer. Reservation-close failure surfaces only RESERVATION_CLOSE_FAILED_UNKNOWN and does not authorize retry.

## Cancellation and races

Manual cancellation target: if still running after approximately 30 seconds, the human requests cancellation with Ctrl+C in that same ordinary console and reports the observed outcome. There is no timer, extra application code, job, background task, additional provider query, hard stop, Stop-Process, resource cap or full-domain-stop guarantee. The 30-second target does not establish completion or bounded provider cleanup. Cancellation/abrupt termination can interrupt finally/disposal or the writer and leave a consumed reservation with no valid receipt: RESERVED_NO_EVIDENCE / UNKNOWN, never a second run. A partial receipt is also UNKNOWN and must be preserved. No timestamp or version probe is made.

CreateNew gives atomic exclusivity for each leaf at its creation; the reservation blocks cooperating concurrent attempts. Holding its no-share handle reduces reservation replacement during a normal Windows execution. Named GetAttributes checks reject observed links but are not atomic handle-relative ancestor traversal: an ancestor can be renamed/replaced with a reparse point between check and open. Concurrent evidence creation causes refusal or writer failure, never intentional replacement. There is no claim of protection against an adversarial namespace mutation, hard-link tampering, a modified candidate or power loss. A deleted/moved latch must not be treated as permission to run again. Independent review must assess these residual races before activation; an unresolved gate leaves this candidate NOT_RUN. No permission fix or runtime workaround is included.

## Author-time evidence and limitations

Candidate/runtime/tests: NOT_RUN. No invocation including default mode; no PS/JS parser, app/owner/project Python, pytest, host/token/CIM/runtime probe or prior native/test492 rerun. This worker read live root AGENTS and the concrete proposal, checked only ancestor instruction-file presence/target absence, created the owned directory and authored these two texts. Initial filename search reported access denied in unrelated pre-existing report directories; none was retried or repaired. Actual checks are limited to text/file metadata and final UTF-8 byte bounds, not syntax acceptance or execution correctness.

Author-time size requirements: script <=16384 UTF-8 bytes; both authored files combined <=24576 UTF-8 bytes. Runtime writes are limited to the new 35-byte reservation and one evidence file <=8192 bytes in this exact directory; runtime creates no directories or other files. Parent authority/policy/history changes, pins, independent review, activation and external human results are not produced here. Review/runtime uncertainty and cancellation/ancestor-race limitations remain unresolved pending that process.
