# NOT_RUN. Only exact independently reviewed PM one-attempt activation may invoke.
# Fixed local reads only. No external stop latch; receiver loss is not writer fault.
$ErrorActionPreference = 'Stop'
$script:fixedIdentity = 'HYPERV-READINESS-001/r3/one'
$script:identity = $script:fixedIdentity
$script:next = 'R1'
$script:counts = @(0, 0, 0) # Local attempted dispatch counts, NOT native-entry proof.
$script:rows = 0
$script:stop = $false
$script:writerOk = $true
$script:priorOk = $true
$script:primaryError = $null
$script:primaryCategory = $null
$script:primaryCode = $null
$script:secondaryError = $null
$script:stopReason = $null
$script:overall = 'NOT_ESTABLISHED'
$script:p0 = $null
$script:previous = $null
$script:deadline = $null

function Test-ClockValue($now, $p0, $previous, $deadline) {
    if ($null -eq $now -or $now -isnot [long] -or $now -le 0) { return 'LOCAL_CLOCK_ERROR' }
    if ($now -lt $previous -or $now -lt $p0) { return 'LOCAL_CLOCK_ERROR' }
    if ($now -ge $deadline) { return 'LOCAL_TARGET_REACHED' }
    return 'ALLOW'
}

function Test-ScalarAdmission($label, $value, $rowCount) {
    if ($label -isnot [string] -or $label -notmatch '^[A-Za-z0-9_]{1,64}\z') { return 'LOCAL_WRITER_ERROR' }
    if ($value -isnot [string] -or $value.Length -gt 256) { return 'LOCAL_WRITER_ERROR' }
    if ($rowCount -isnot [int] -or $rowCount -lt 0 -or $rowCount -ge 64) { return 'LOCAL_WRITER_ERROR' }
    return 'ALLOW'
}

function Test-ReadAdmission($step, $next, $count, $identity, $stop, $writerOk, $priorOk) {
    if ($identity -cne 'HYPERV-READINESS-001/r3/one') { return 'LOCAL_STATE_ERROR' }
    if ($step -cne $next -or $count -ne 0) { return 'LOCAL_STATE_ERROR' }
    if ($stop -or -not $writerOk -or -not $priorOk) { return 'LOCAL_DENIED' }
    return 'ALLOW'
}

function Set-FirstError($errorId, $category, $code) {
    if ($null -eq $script:primaryError) {
        $script:primaryError = $errorId
        $script:primaryCategory = $category
        $script:primaryCode = $code
    } else {
        $script:secondaryError = $errorId
    }
    $script:overall = 'ERROR'
    $script:stop = $true
}

function Write-ScalarRow($label, $value) {
    if (-not $script:writerOk) { return }
    try {
        if ((Test-ScalarAdmission $label $value $script:rows) -cne 'ALLOW') { throw 'LOCAL_WRITER_ERROR' }
        $encoded = ConvertTo-Json -InputObject $value -Compress -ErrorAction Stop
        if ($encoded -isnot [string]) { throw 'LOCAL_WRITER_ERROR' }
        $ascii = ''
        for ($i = 0; $i -lt $encoded.Length; $i++) {
            $unit = [int][char]$encoded[$i]
            if ($unit -gt 127) { $ascii += '\u' + $unit.ToString('x4') }
            else { $ascii += [string][char]$encoded[$i] }
        }
        $script:rows++ # All header/admission/error/omission/terminal rows count.
        Write-Output -InputObject ($label + '=' + $ascii) -ErrorAction Stop
    } catch {
        Set-FirstError 'LOCAL_WRITER_ERROR' 'Writer' ([string]$_.FullyQualifiedErrorId)
        $script:writerOk = $false
        $script:stopReason = 'LOCAL_WRITER_ERROR'
        # No output retry or terminal-write fallback after this fault.
    }
}

function Write-SelectedError($label, $value) {
    if ($null -eq $value) {
        Write-ScalarRow ($label + '_omitted') 'MISSING_ERROR_FIELD'
        return
    }
    $text = [string]$value
    if ($text.Length -gt 256) {
        Write-ScalarRow $label $text.Substring(0, 256)
        Write-ScalarRow ($label + '_clipped') 'true'
    } else { Write-ScalarRow $label $text }
}

function Check-LocalClock {
    try { $now = [DateTime]::UtcNow.Ticks }
    catch {
        Set-FirstError ([string]$_.FullyQualifiedErrorId) 'LocalClock' ([string]$_.Exception.HResult)
        $script:stopReason = 'LOCAL_CLOCK_ERROR'
        return $false
    }
    $decision = Test-ClockValue $now $script:p0 $script:previous $script:deadline
    if ($decision -cne 'ALLOW') {
        $script:stop = $true
        $script:stopReason = $decision
        if ($decision -ceq 'LOCAL_CLOCK_ERROR') { Set-FirstError $decision 'LocalClock' $null }
        return $false
    }
    $script:previous = $now
    return $true
}

function Write-NoStart($step, $reason) {
    Write-ScalarRow ($step + '_execution') 'NOT_RUN'
    Write-ScalarRow ($step + '_count') '0'
    Write-ScalarRow ($step + '_outcome') 'NOT_RUN'
    Write-ScalarRow ($step + '_reason') $reason
}

function Enter-Read($step, $index) {
    $decision = Test-ReadAdmission $step $script:next $script:counts[$index] $script:identity $script:stop $script:writerOk $script:priorOk
    if ($decision -cne 'ALLOW') {
        $script:stop = $true
        if ($null -eq $script:stopReason) { $script:stopReason = $decision }
        if ($decision -ceq 'LOCAL_STATE_ERROR') { Set-FirstError $decision 'LocalState' $null }
        return
    }
    if (-not (Check-LocalClock)) { return }
    Write-ScalarRow ($step + '_admission') 'INTENT_ONLY'
    if (-not $script:writerOk -or $script:stop) { return }
    # Recheck AFTER admission writer, BEFORE count increment/query dispatch.
    if (-not (Check-LocalClock)) { return }
    $script:readAdmitted = $true
}

function Write-ReturnedEntry($step, $intent) {
    Write-ScalarRow ($step + '_intent_count') ([string]$intent)
    Write-ScalarRow ($step + '_entry') 'RETURNED_QUERY'
    Write-ScalarRow ($step + '_execution') 'START_OBSERVED'
    Write-ScalarRow ($step + '_count') '1'
}

function Set-InvalidResult($step, $reason) {
    $script:stop = $true
    $script:stopReason = $reason
    $script:priorOk = $false
    Write-ScalarRow ($step + '_outcome') 'NOT_ESTABLISHED'
    Write-ScalarRow ($step + '_reason') $reason
}

function Write-InvocationError($step, $index, $errorId, $category, $code) {
    Set-FirstError $errorId $category $code
    $script:stopReason = 'INVOCATION_ERROR'
    $script:priorOk = $false
    Write-ScalarRow ($step + '_intent_count') ([string]$script:counts[$index])
    # A caught error alone does not establish native/provider entry or count.
    if ($errorId -like 'CommandNotFoundException*' -or $errorId -like 'ParameterBinding*') {
        Write-ScalarRow ($step + '_dispatch_failure') 'OBSERVED_RUNTIME_DISPATCH_ERROR'
    } else { Write-ScalarRow ($step + '_dispatch_failure') 'UNRESOLVED_ENTRY_ATTRIBUTION' }
    Write-ScalarRow ($step + '_execution') 'UNKNOWN'
    Write-ScalarRow ($step + '_count') 'UNKNOWN'
    Write-ScalarRow ($step + '_outcome') 'ERROR'
    Write-SelectedError ($step + '_error_id') $errorId
    Write-SelectedError ($step + '_error_category') $category
    Write-SelectedError ($step + '_error_code') $code
}

try {
    # Local p0 is AFTER startup. It is unrelated to controller c0/timer origin.
    $script:p0 = [DateTime]::UtcNow.Ticks
    if ($script:p0 -isnot [long] -or $script:p0 -le 0 -or $script:p0 -gt ([long]::MaxValue - 300000000)) { throw 'LOCAL_CLOCK_RANGE_ERROR' }
    $script:previous = $script:p0
    $script:deadline = $script:p0 + 300000000
    Write-ScalarRow 'schema_version' '3'
    Write-ScalarRow 'attempt_id' $script:identity
    Write-ScalarRow 'purpose' 'INFORMATION_ONLY'
    Write-ScalarRow 'local_origin_ticks' ([string]$script:p0)
    Write-ScalarRow 'local_deadline_ticks' ([string]$script:deadline)
    $steps = @('R1', 'R2', 'R3')
    for ($index = 0; $index -lt 3; $index++) {
        $step = $steps[$index]
        # Scalar control is separate from Enter-Read's forwarded evidence rows.
        $script:readAdmitted = $false
        Enter-Read $step $index
        if (-not $script:readAdmitted) {
            for ($remaining = $index; $remaining -lt 3; $remaining++) {
                Write-NoStart $steps[$remaining] ([string]$script:stopReason)
            }
            break
        }
        try {
            if ($step -ceq 'R1') {
                $script:counts[0]++
                $selected = @(Get-Service -Name vmms -ErrorAction Stop)
                Write-ReturnedEntry 'R1' $script:counts[0]
                if ($selected.Count -ne 1 -or $selected[0].Name -isnot [string] -or $selected[0].Name -cne 'vmms' -or $null -eq $selected[0].Status) {
                    Set-InvalidResult 'R1' 'R1_INVALID_RESULT'
                } else {
                    Write-ScalarRow 'R1_Name' $selected[0].Name
                    Write-ScalarRow 'R1_Status' ([string]$selected[0].Status)
                    Write-ScalarRow 'R1_outcome' 'OBSERVED'
                    if ([string]$selected[0].Status -cne 'Running') {
                        $script:stop = $true
                        $script:stopReason = 'R1_NOT_RUNNING'
                        $script:priorOk = $false
                    }
                }
            } elseif ($step -ceq 'R2') {
                $script:counts[1]++
                $selected = @(Get-CimClass -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -ErrorAction Stop)
                Write-ReturnedEntry 'R2' $script:counts[1]
                if ($selected.Count -ne 1 -or $selected[0].CimClassName -cne 'Msvm_VirtualSystemManagementService' -or $selected[0].CimSystemProperties.Namespace -cne 'root/virtualization/v2') {
                    Set-InvalidResult 'R2' 'R2_INVALID_SCHEMA'
                } else {
                    Write-ScalarRow 'R2_class_name' $selected[0].CimClassName
                    Write-ScalarRow 'R2_namespace' $selected[0].CimSystemProperties.Namespace
                    Write-ScalarRow 'R2_outcome' 'OBSERVED'
                }
            } else {
                $script:counts[2]++
                $selected = @(Get-CimInstance -Namespace root/virtualization/v2 -ClassName Msvm_VirtualSystemManagementService -Filter "Name = 'vmms'" -Shallow -Property Name -ErrorAction Stop)
                Write-ReturnedEntry 'R3' $script:counts[2]
                Write-ScalarRow 'R3_cardinality' ([string]$selected.Count)
                if ($selected.Count -ne 1 -or $selected[0].Name -isnot [string] -or $selected[0].Name -cne 'vmms') {
                    Set-InvalidResult 'R3' 'R3_INVALID_RESULT'
                } else {
                    Write-ScalarRow 'R3_Name' $selected[0].Name
                    Write-ScalarRow 'R3_outcome' 'OBSERVED'
                }
            }
        } catch {
            Write-InvocationError $step $index ([string]$_.FullyQualifiedErrorId) ([string]$_.CategoryInfo.Category) ([string]$_.Exception.HResult)
        }
        # Advance only after all selected rows were locally accepted/validated.
        if (-not $script:writerOk -or $script:stop -or -not $script:priorOk) {
            for ($remaining = $index + 1; $remaining -lt 3; $remaining++) {
                Write-NoStart $steps[$remaining] ([string]$script:stopReason)
            }
            break
        }
        if ($index -lt 2) { $script:next = $steps[$index + 1] }
        else { $script:overall = 'OBSERVED' }
    }
} catch {
    Set-FirstError ([string]$_.FullyQualifiedErrorId) 'RuntimeOrInitialization' ([string]$_.Exception.HResult)
    if ($null -eq $script:stopReason) { $script:stopReason = 'PRE_QUERY_ERROR' }
    # Only counts==0 AND this established local branch can publish no-start.
    for ($index = 0; $index -lt 3; $index++) {
        if ($script:counts[$index] -eq 0) {
            $deniedStep = @('R1','R2','R3')[$index]
            Write-NoStart $deniedStep ([string]$script:stopReason)
        }
    }
}
if ($script:writerOk) {
    if ($null -ne $script:p0 -and $null -ne $script:previous) {
        Write-ScalarRow 'local_last_ticks' ([string]$script:previous)
        Write-ScalarRow 'local_elapsed_ticks' ([string]($script:previous - $script:p0))
    }
    if ($null -ne $script:primaryError) {
        Write-SelectedError 'primary_error_id' $script:primaryError
        Write-SelectedError 'primary_error_category' $script:primaryCategory
        Write-SelectedError 'primary_error_code' $script:primaryCode
    }
    if ($null -ne $script:stopReason) { Write-ScalarRow 'local_stop_reason' $script:stopReason }
    Write-ScalarRow 'overall' $script:overall
    Write-ScalarRow 'result' 'INFORMATION_ONLY_NOT_READINESS_PASS'
}
if ($null -ne $script:primaryError -or -not $script:writerOk) { exit 1 }
exit 0
