# PM Hyper-V minimal diagnosis support - 2026-10-05

Support only. Parent PM owns decision/recommendation, direct-human authority transcript, phase/future-git policy and shared state.
Root: C:/Dev/qa-visual-automation.
Complexity HIGH: cross-layer error interpretation with uncertain attribution and security consequences.
Requested: gpt-6.1-sol/high. Actual: unverified.
No independent approval, grant/admission, READY, native activation or security remedy is issued.

## One minimal saved-only recommendation

Retain "R2 returned a CIM/WMI access-denied error; its enforcement layer and cause are not established." Preserve ERROR, EVIDENCE_INCOMPLETE, native readiness NOT_ESTABLISHED, R2 execution/count UNKNOWN/null and R3 NOT_RUN. This artifact supplies interpretation to the parent; no further query is needed to support that conclusion.

Do not select elevation, ACL repair, provider repair or feature installation from these facts. The accepted08 report records CONSUMED_NO_RESET_NO_RETRY and NOT_AUTHORIZED_GRANT_EXHAUSTED. It supplies no authority for another diagnostic query or Get-CimClass attempt. No consumed reservation is cleared.

## Input boundary and work performed

Live AGENTS.md was read first. Exactly these assigned saved artifacts were read as TEXT/DATA, without imports, evaluation, PowerShell/JavaScript parsing or tests:

1. .orchestration/reports/PREP-HYPERV-READINESS-001-03/readiness.ps1
2. .orchestration/reports/PREP-HYPERV-READINESS-001-03/agent-binding.js.txt
3. .orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/invocation-r5.json
4. .orchestration/reports/HYPERV-READINESS-001-03-native-one-shot-20261005-01/evidence.json
5. .orchestration/reports/REVIEW-HYPERV-READINESS-001-08-native-result-20261005-01.md

Initial combined tool presentation was truncated. Bounded text reads supplied obscured agent/invocation/evidence text; this completed reading, not native retry, hash intake or repeated source verification. No saved source was executed. No extra evidence files, transcripts, shared state or sites were queried.

Accepted r5 implementation and accepted08 result-record review are reused, not reopened/reapproved. invocation-r5.json is a PREP snapshot; its historical UNCONSUMED/NOT_RUN/open-findings fields do not override later accepted08 consumed-grant/implementation history.

## Observed facts and source interpretation

Saved evidence: controller launch1/input0/poll0; exit1; COMMAND_EXIT_OBSERVED. R1 returned Name=vmms, Status=Running. R2 returned no successful selected class/namespace value. Its retained fields are exactly:

~~~text
error_id: HRESULT 0x80041003,Microsoft.Management.Infrastructure.CimCmdlets.GetCimClassCommand
error_category: PermissionDenied
error_code: -2146233088
~~~

The R2 source command is local Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop, without explicit CimSession/ComputerName. This identifies the attempted operation, not successful namespace opening, provider entry or an exact native count.

readiness.ps1 passes three different catch fields to Write-InvocationError:

~~~text
([string]$_.FullyQualifiedErrorId)
([string]$_.CategoryInfo.Category)
([string]$_.Exception.HResult)
~~~

Therefore error_code is the caught .NET exception's HResult string, not a value extracted from the identifier. The selected identifier's 0x80041003 is WMI WBEM_E_ACCESS_DENIED. Decimal -2146233088 corresponds to 0x80131500, generic .NET COR_E_EXCEPTION. These are distinct values from distinct fields. A generic outer exception HResult can coexist with a more specific CIM/WMI status in FullyQualifiedErrorId. No inner exception chain or concrete exception runtime type is independently established.

The selected identifier plus PermissionDenied support the coarse access-denied classification. The generic exception code neither negates that classification nor identifies its security layer. It is also not Win32/E_ACCESSDENIED 0x80070005. Neither selected field is a token/ACL measurement.

agent-binding.js.txt copies scalar error fields into the projected read/primary error; it does not translate the code into WMI status or inspect security. The payload catch emits UNKNOWN execution/count, ERROR and UNRESOLVED_ENTRY_ATTRIBUTION. Admission/intent1 is not an entry witness. R3 explicitly emits NOT_RUN/count0 due to INVOCATION_ERROR.

Raw PTY has an earlier complete R2_error_id and a later primary_error_id split across CRLF/cursor bytes. Accepted08 retains the earlier complete field and EVIDENCE_INCOMPLETE. The wrap/parser events do not identify the R2 security cause or justify recapture/reconstruction. truncated=false/omitted=false are publication flags, not upstream-completeness proof. Accepted interpretation remains intact.

## Determination limits and strongest counterarguments

| Question | Supported conclusion | Missing fact / strongest counterargument |
| --- | --- | --- |
| Is this access denied? | Yes at the saved CIM error-record level. | Exact enforcement layer and native/provider entry remain unresolved. |
| Was the token elevated/filtered? | Not determined; no token, integrity or elevation observation exists. | Ordinary sandbox, login=false and absence of an elevation request describe routing, not inherited effective token. A filtered administrator token is plausible, but elevated/delegated tokens can also be denied. R1 read success does not decide this. |
| Is the namespace ACL defective/insufficient? | Not determined; no descriptor, principal mapping or effective-rights calculation is saved. | Namespace checking is plausible for this metadata operation, but other access checks can return denial. A non-elevated token would not prove an ACL defect; denial may match intended policy. |
| Was a Hyper-V provider entered or did it deny access? | Not determined; no entry trace or returned class exists. | A namespace/schema operation does not necessarily invoke the management provider. The cmdlet suffix identifies a cmdlet, not provider-entry evidence. Provider authorization remains a hypothesis. |
| Is Hyper-V installed/registered correctly? | Only vmms Running was observed. Feature installation, v2 registration, endpoint and hypervisor readiness remain unestablished. | Running vmms argues against "no vmms service exists"; it is not a feature/component inventory or successful schema/endpoint read. Access denial is not an installation-state test. |
| Does absence of InvalidNamespace/InvalidClass establish existence? | No. | Access enforcement can precede resolution; denial cannot prove existence, absence or registration completeness. |
| Was this Auto-review/approval rejection? | Accepted08 identifies a returned CIM permission error, not an observed approval rejection. | No new approval event was inspected; this support does not infer or repair product policy. |

Do not assign a unique cause, probability ranking, required administrator membership or guaranteed elevation remedy. The token hypothesis is supported only by the general dependence of access checks on tokens; its strongest objection is the absence of a captured token and the possibility of denial with any token class. The namespace hypothesis fits the target but lacks ACL/entry evidence. Feature presence has Running vmms as limited positive evidence but lacks component/schema/endpoint evidence. Generic exception HResult settles none of these disputes.

## Conditional future candidate: NOT_AUTHORIZED / NOT_RUN

No missing fact is unavoidable for the saved-only recommendation. Only if the parent's next decision requires distinguishing enabled administrator role from a standard/filtered token, consider this single bounded candidate under separate explicit authorization and gates. It is not an execution request, remedy or activation.

One question: "Does the diagnostic child's current effective Windows token have the built-in Administrators role enabled?"

Target: current process token in the same ordinary launcher/sandbox context. No WMI/provider, account-directory, feature, runtime-version or environment inventory. No elevation, alternate runtime, shell override, RunAs, UAC interaction or context-changing fallback. Historical token equivalence is unproven; without continuity the result describes only the future diagnostic child.

Exact proposed PowerShell command, TEXT ONLY:

~~~powershell
try {
    $diagnosisIdentity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    try {
        $diagnosisPrincipal = [System.Security.Principal.WindowsPrincipal]::new($diagnosisIdentity)
        if ($diagnosisPrincipal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
            Write-Output 'ADMIN_ROLE_ENABLED=true'
        } else {
            Write-Output 'ADMIN_ROLE_ENABLED=false'
        }
    } finally {
        $diagnosisIdentity.Dispose()
    }
} catch {
    Write-Output 'ADMIN_ROLE_ENABLED=UNKNOWN'
    exit 1
}
~~~

This is a standard effective-role discriminator, not a direct TokenElevation/TokenElevationType measurement. false is compatible with a standard user or UAC-filtered administrator and cannot distinguish them. true establishes enabled role membership in the queried context, not unrestricted CIM/provider access or the historical failed token. Neither answer authorizes elevation, ACL changes, installation or retry.

Proposed boundary IF separately authorized: one tools.exec_command with that exact command, workdir C:/Dev/qa-visual-automation, login=false, tty=false, yield_time_ms=10000, max_output_tokens=256, ordinary sandbox, no shell/sandbox override. No second launch, polling, input, retry or fallback. If a session ID, block or failure returns, stop and report unresolved outcome. tty=false avoids PTY wrapping but does not prove identical historical token context.

Privacy/output: one fixed ASCII scalar true/false/UNKNOWN; no identity name, SID, groups dump, token attributes, ACL, environment, exception message or stack. Tool transport metadata may accompany it. Capture limits are not a guaranteed host-duration ceiling.

Risk: read-only token access/.NET method use may be unsupported or denied by future language/runtime policy. UNKNOWN/error does not establish non-elevation. No language-mode/version probe or alternate implementation follows a block. Current assignment excludes this new token query: futurecandidate NOT_AUTHORIZED, NOT_RUN. The consumed Hyper-V grant cannot be reused/reset.

## Execution accounting and delivery

Performed: assigned text/data reads and one NEW support report creation. Manual source/error interpretation only. Accepted reviews/tests/hash intake were not repeated.

NOT_RUN: readiness/native/CIM/service/host/account/token/ACL/provider/feature/runtime/version/environment queries; imports/evaluator/PowerShell-JavaScript parsers/pytest; candidate command; source/shared-state edits; grant/admission/store changes; elevation/remediation; role messages; Commit/Push/deploy. No tests claimed PASS.

Unresolved: historical effective token, enforcement point, namespace ACL/effective rights, provider entry/access, component installation/registration and full readiness. Parent owns subsequent decision/authority assessment.

Changed path only: .orchestration/reports/PM-hyperv-minimal-diagnosis-support-20261005-01.md
