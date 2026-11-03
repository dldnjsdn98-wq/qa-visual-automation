# PM one minimum decision: a single narrow local host facts read

2026-10-03 KST. Root C:/Dev/qa-visual-automation. **PROPOSED / WAITING_USER_DECISION / NOT_AUTHORIZED / NOT_RUN**. This is a concrete permission packet, not another Q0 qualification specification or a new role/app task. Branch/commit null. Current Q0 and its accepted finite packet remain NO_GO/NOT_RUN.

## Why this decision

Direct usermessage01a1012f-aa3f-7211-b479-8ab6e1f52d1b in coordinator thread01a0d49d-f040-7e93-954c-25fcebdae0a8 asks to keep work moving. PM checked the existing Phase3/desktop gates and current roles. Backend runtime is blocked;OCR/UI are submitted;affected Web/final review wait corrected qualified Backend;core20 missing topology transitions is expressly held;desktop proof waits executable isolation. No current owner implementation/test lane can legitimately start. Prior completed tests/reviews do not reopen those lanes.

The first practical choice is to allow **one information-only read of this execution host's Windows version and Hyper-V service registration**, so PM obtains a few missing facts without asking the user to locate specialist guarantees. It will not prove a guest is usable or isolated, and it will not complete Q0. Its value is to separate an observed platform fact from a missing user choice and avoid proposing an incompatible next route.

## The one proposed exception

For this one fixed read only, waive the prerequisite for a previously certified Q0 driver and **a guaranteed all-times, entire-domain<=32 handles / hard64MiB memory / guaranteed30s complete stop**. Use a narrow ordinary tool process, a30s stop-request target and explicit observed/unknown/error outcomes instead. This is a real reduction of assurance, not equivalent enforcement or ratification of aggregate-commit64MiB. No replacement hard memory/handle number is invented.

Read termination can be requested using the tool's owned-process cancellation only; positive whole-domain stop by30s is not guaranteed. Startup, the existing tool host, PowerShell/registry provider and OS may use more handles/memory than the old caps, and may briefly continue after cancellation. Do not kill shared services, arbitrary PIDs or other chats to enforce this budget. If cancellation is unavailable or stop is unconfirmed, record STOP_UNCONFIRMED, stop follow-up admissions and report; do not retry. A command failure/permission denial stops the affected read and the attempt;no elevation,alternate runtime or blocked-operation repeat.

This one-time exception expires at the end/failure of the single attempt. All fullQ0,VM,isolation,sourcepreservation,fixture/materialization/export and product acceptance gates retain their existing requirements. Successful informational output cannot yield Q0 PASS, AVAILABLE, executable-route certification or phase acceptance. Further reads/implementation require their own concrete scope/disposition.

## Exact proposed targets and command text

Only the local Windows registry provider's default process view, with these literal keys/fields:

| Target | Fields / meaning | Does not establish |
| --- | --- | --- |
| HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion | ProductName,EditionID,CurrentBuildNumber,UBR | Approved expected tuple,independently bound host asset or full OS/hypervisor capability |
| HKLM:\SYSTEM\CurrentControlSet\Services\vmms | Key presence;Start when present | Installed Hyper-V role completeness,running service,firmware virtualization or any VM/guest availability |
| Existing process environment | COMPUTERNAME,PROCESSOR_ARCHITECTURE;bounded display labels only | Independent endpoint identity or proof of machine/guest architecture |

No Get-VM,SCM/CIM/RPC,service start,feature enable,VM enumeration,drive/image search,network,credential/license reads or configuration change is requested. Cmdlet/provider startup,OS audit/cache activity and ancillary runtime resource use are possible; 'read-only' refers to requested registry operations, not zero system side effects. Registry view and data freshness remain observation limits.

The following is **proposed text / NOT_RUN**, to be independently checked before the one attempt. It is not saved as a probe/harness or executed during this PM preparation. It uses ordinary existing PowerShell cmdlets and capped strings;no Console.OutputEncoding,customobject construction,new runtime/driver or security-setting change.

```powershell
$ErrorActionPreference = 'Stop'
function Write-ObservedValue($taskName, $taskValue) {
    $taskText = [string]$taskValue
    if ($taskText.Length -gt 256) {
        Write-Output ($taskName + '=TRUNCATED_VALUE')
        throw 'INCOMPLETE_VALUE'
    }
    $taskEncoded = ConvertTo-Json -InputObject $taskText -Compress
    Write-Output ($taskName + '=' + $taskEncoded)
}
try {
    Write-ObservedValue 'observed_process_computer_label' $env:COMPUTERNAME
    Write-ObservedValue 'observed_process_architecture_label' $env:PROCESSOR_ARCHITECTURE
    $taskOs = Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' -Name ProductName,EditionID,CurrentBuildNumber,UBR -ErrorAction Stop
    foreach ($taskName in @('ProductName','EditionID','CurrentBuildNumber','UBR')) {
        Write-ObservedValue ('observed_os_' + $taskName) $taskOs.$taskName
    }
    $taskVmKey = 'HKLM:\SYSTEM\CurrentControlSet\Services\vmms'
    if (Test-Path -LiteralPath $taskVmKey -ErrorAction Stop) {
        Write-ObservedValue 'vmms_registry_key' 'OBSERVED_PRESENT'
        $taskService = Get-ItemProperty -LiteralPath $taskVmKey -Name Start -ErrorAction Stop
        Write-ObservedValue 'observed_vmms_start_configuration' $taskService.Start
    } else {
        Write-ObservedValue 'vmms_registry_key' 'NOT_OBSERVED_NOT_CAPABILITY_ABSENCE'
    }
    Write-Output 'result=INFORMATION_ONLY_NOT_Q0_PASS'
} catch {
    $taskError = [string]$_.FullyQualifiedErrorId
    if ($taskError.Length -gt 256) { $taskError = $taskError.Substring(0,256) }
    Write-Output ('result=NOT_ESTABLISHED;error_id=' + $taskError)
    exit 1
}
```

Planned application output<=16KiB with bounded field strings and JSON-escaped values. This is an unexecuted writer target,not a certified tool-output cap. It does not bound allocation by the registry provider before string checking or bootstrap/tool error streams; any tool truncation,unexpected output or missing required field makes evidence incomplete. Exact command/routing/output cap and cancellation interface must be reviewed before execution; do not silently substitute another runtime if ordinary PowerShell is unavailable. Actual elapsed/result/error/observed resource coverage and unknown full-domain peaks must be recorded without asserting hard limits. Measurement coverage starts where the available tool evidence starts;it does not retroactively certify pre-entry bootstrap. Do not add resource-measurement probes to collect missing metrics. Expected values remain separately approved inputs;these observed values never automatically fill authority fields.

## What approval would enable

Human approval of this exact exception would permit one existing-role08 independent review of the proposed fixed read and cancellation/evidence boundary, then PM's exact one-attempt activation for owner03 **only if that review supports an executable scope**. No new user chat. Review must return a bounded finding/decision,not demand a new all-times32certificate or open another recursive spec chain. If the ordinary tool/cancellation contract cannot support this limited observational assurance, report the specific limitation instead of executing or re-searching. PM does not activate anything before the human decision. Additional implementation/VM/fixture/copy/build/ACL changes are outside the exception.

Requested future review high/gpt-6.1-sol/high because a misleading assurance could reopen prohibited host execution;bounded command execution medium/gpt-6.1-sol/medium if activated. Actual model unverified absent observable evidence. Current PM/support requests are separately recorded and do not count as review or execution.

## Recommendation and user-facing choice

Recommend this single informational exception rather than requiring the user to find an unknown driver certificate. Proposed question: **현재 컴퓨터의 Windows 버전과 Hyper-V 등록 여부만 한 번 읽도록, 이번 정보 확인에 한해 자원 제한을 사전 보증 대신 관측·중단 방식으로 바꿔도 될까요? 시작 과정의 순간 초과와30초 내 완전 종료는 보장되지 않으며,VM 생성·설정 변경·빌드로 이어지지 않습니다.**

This is the one decision pending. D1-D5 is already conditionally adopted and is not asked again. No grant or policy change has yet been applied to AGENTS/fullQ0;all existing owner publications remain unchanged.

PM consulted two disjoint supports using gpt-6.1-sol/high requested,actualunverified:Confucius01a10131-46b4-7dc0-a99d-02ba55c31f86 confirmed existingPhase3gate/holdanalysis;Dalton01a10133-7956-7313-8357-98c67955876b reviewed the proposed assurance reduction and observationlimits. Both completed/closed. Dalton's advice is not formal08approval of the command. Parent added the fixed command,explicit environmentaccess,unexecutedoutput-target qualification andbootstrap/measurement caveats. Support file-discovery hit protectedtmp os5;no retry/bypass,not a host-probe result or model failure. Exactnamedrecords remained readable.
