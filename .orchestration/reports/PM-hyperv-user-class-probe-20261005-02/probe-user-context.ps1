# Candidate only. Independent STATIC review and PM activation precede human -Run.
[CmdletBinding()]
param([switch]$Run)

# A new map in this script's scope excludes inherited cmdlet parameter defaults.
# Do not mutate the caller's map, profile, session or global settings.
$script:PSDefaultParameterValues = @{}

if (-not $Run) {
    Microsoft.PowerShell.Utility\Write-Output 'PREPARATION_ONLY'
    return
}

# Literal admission paths: no discovery, scan, alternate target, reset or retry.
$expectedDirectory = 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02'
$expectedScript = 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02\probe-user-context.ps1'
$reservationPath = 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02\attempt-reservation.txt'
$evidencePath = 'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02\evidence.json'
$namedDirectories = @(
    'C:\',
    'C:\Dev',
    'C:\Dev\qa-visual-automation',
    'C:\Dev\qa-visual-automation\.orchestration',
    'C:\Dev\qa-visual-automation\.orchestration\reports',
    'C:\Dev\qa-visual-automation\.orchestration\reports\PM-hyperv-user-class-probe-20261005-02'
)

function Assert-LeafAbsent {
    param([string]$LiteralPath)
    try {
        $leafAttributes = [System.IO.File]::GetAttributes($LiteralPath)
    } catch [System.IO.FileNotFoundException] {
        return
    } catch [System.IO.DirectoryNotFoundException] {
        # A missing parent is not permission to create it at runtime.
        throw 'ADMISSION_PARENT_MISSING'
    }
    # Any existing leaf, including a reparse point or directory, is refused.
    throw 'ADMISSION_LEAF_EXISTS'
}

function Assert-Admission {
    if (-not [string]::Equals($PSScriptRoot, $expectedDirectory,
            [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'ADMISSION_UNEXPECTED_DIRECTORY'
    }
    if (-not [string]::Equals($PSCommandPath, $expectedScript,
            [System.StringComparison]::OrdinalIgnoreCase)) {
        throw 'ADMISSION_UNEXPECTED_SCRIPT'
    }
    foreach ($namedDirectory in $namedDirectories) {
        $directoryAttributes = [System.IO.File]::GetAttributes($namedDirectory)
        if (($directoryAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
            ($directoryAttributes -band [System.IO.FileAttributes]::Directory) -eq 0) {
            throw 'ADMISSION_DIRECTORY_NOT_PLAIN'
        }
    }
    $scriptAttributes = [System.IO.File]::GetAttributes($expectedScript)
    if (($scriptAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($scriptAttributes -band [System.IO.FileAttributes]::Directory) -ne 0) {
        throw 'ADMISSION_SCRIPT_NOT_PLAIN'
    }
    Assert-LeafAbsent -LiteralPath $evidencePath
}

function Assert-ReservationPlain {
    $reservationAttributes = [System.IO.File]::GetAttributes($reservationPath)
    if (($reservationAttributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or
        ($reservationAttributes -band [System.IO.FileAttributes]::Directory) -ne 0) {
        throw 'RESERVATION_NOT_PLAIN'
    }
}

# The five error fields are the only exception-derived data retained.
# Never emit exception messages, stacks, inner exceptions, identity names or SIDs.
function Set-SelectedError {
    param($Record)
    try {
        $selectedId = [string]$Record.FullyQualifiedErrorId
        $selectedCategory = [string]$Record.CategoryInfo.Category
        $receipt.error_id = $selectedId.Substring(0, [Math]::Min(160, $selectedId.Length))
        $receipt.error_category = $selectedCategory.Substring(0, [Math]::Min(32, $selectedCategory.Length))
        $receipt.exception_hresult = [string]$Record.Exception.HResult
        $receipt.error_id_truncated = ($selectedId.Length -gt 160)
        $receipt.error_category_truncated = ($selectedCategory.Length -gt 32)
    } catch {
        $receipt.error_id = $null
        $receipt.error_category = $null
        $receipt.exception_hresult = $null
        $receipt.error_id_truncated = $null
        $receipt.error_category_truncated = $null
        $receipt.error_fields_status = 'UNKNOWN'
        return
    }
    $receipt.error_fields_status = 'SELECTED_FIELDS_RECORDED'
}

function Write-NewEvidence {
    $jsonText = $receipt | Microsoft.PowerShell.Utility\ConvertTo-Json -Depth 4 -Compress -ErrorAction Stop
    $jsonBytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes($jsonText)
    if ($jsonBytes.Length -gt 8192) { throw 'EVIDENCE_BYTE_CAP_EXCEEDED' }
    # Repeat the named no-link checks immediately before CREATE_NEW.
    # Checks are not handle-relative traversal; the documented ancestor race remains.
    Assert-Admission
    Assert-ReservationPlain
    $evidenceStream = $null
    try {
        $evidenceStream = [System.IO.FileStream]::new(
            $evidencePath, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        $evidenceStream.Write($jsonBytes, 0, $jsonBytes.Length)
        $evidenceStream.Flush()
    } finally {
        if ($null -ne $evidenceStream) { $evidenceStream.Dispose() }
    }
}

$receipt = [ordered]@{
    attempt_identity = 'PM-USER-CLASS-METADATA-20261005/one'
    reservation_status = 'RESERVED_NO_RESET_NO_RETRY'
    status = 'NOT_STARTED'
    stage = 'ADMISSION_AFTER_RESERVATION'
    failure_kind = 'NONE'
    context_matches = $null
    admin_role_enabled = $null
    class_name_matches = $null
    token_read_intent_count = 0
    admin_role_check_intent_count = 0
    query_intent_count = 0
    actual_token_read_count = $null
    actual_cim_call_count = $null
    provider_entry = 'UNKNOWN'
    error_fields_status = 'NOT_APPLICABLE'
    error_id = $null
    error_category = $null
    exception_hresult = $null
    error_id_truncated = $null
    error_category_truncated = $null
}
$reservationStream = $null
$reserved = $false
$consoleStatus = 'ADMISSION_FAILED_NO_QUERY'

try {
    # Filesystem metadata only. No current-token or CIM operation before the latch.
    Assert-Admission
    $consoleStatus = 'RESERVATION_REFUSED_NO_QUERY'
    $reservationStream = [System.IO.FileStream]::new(
        $reservationPath, [System.IO.FileMode]::CreateNew,
        [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    $reserved = $true
    $consoleStatus = 'RESERVED_NO_EVIDENCE'
    # ASCII literal is 35 UTF-8 bytes; no BOM, newline, append or second write.
    $reservationBytes = [System.Text.UTF8Encoding]::new($false, $true).GetBytes(
        'PM-USER-CLASS-METADATA-20261005/one')
    $reservationStream.Write($reservationBytes, 0, $reservationBytes.Length)
    $reservationStream.Flush()

    $diagnosisIdentity = $null
    try {
        Assert-Admission
        Assert-ReservationPlain
        $receipt.stage = 'TOKEN_CONTEXT'
        $receipt.token_read_intent_count = 1
        $diagnosisIdentity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
        $diagnosisPrincipal = [System.Security.Principal.WindowsPrincipal]::new($diagnosisIdentity)
        $receipt.context_matches = ($diagnosisIdentity.Name -ieq 'wonwoo\dldnj')
        if (-not $receipt.context_matches) {
            $receipt.status = 'USER_CONTEXT_MISMATCH'
            $receipt.failure_kind = 'CONTEXT_REJECTED'
        } else {
            $receipt.stage = 'ADMIN_ROLE_GUARD'
            $receipt.admin_role_check_intent_count = 1
            $receipt.admin_role_enabled = $diagnosisPrincipal.IsInRole(
                [System.Security.Principal.WindowsBuiltInRole]::Administrator)
            if ($receipt.admin_role_enabled) {
                $receipt.status = 'ADMIN_ROLE_ENABLED_CONTEXT_NOT_APPROVED'
                $receipt.failure_kind = 'CONTEXT_REJECTED'
            } else {
                # Recheck filesystem admission immediately before the single query.
                $receipt.stage = 'ADMISSION_BEFORE_CIM'
                Assert-Admission
                Assert-ReservationPlain
                $receipt.stage = 'CIM_METADATA'
                $receipt.query_intent_count = 1
                $diagnosisClass = CimCmdlets\Get-CimClass -Namespace 'root/virtualization/v2' -ClassName 'Msvm_VirtualSystemManagementService' -ErrorAction Stop
                $receipt.stage = 'CLASS_NAME_OBSERVATION'
                if ($null -eq $diagnosisClass -or $diagnosisClass -is [array]) {
                    $receipt.status = 'CLASS_NAME_OBSERVATION_UNKNOWN'
                    $receipt.failure_kind = 'UNEXPECTED_RESULT_SHAPE'
                } else {
                    $observedClassName = $diagnosisClass.CimClassName
                    if ($observedClassName -isnot [string] -or $observedClassName.Length -eq 0) {
                        $receipt.status = 'CLASS_NAME_OBSERVATION_UNKNOWN'
                        $receipt.failure_kind = 'UNEXPECTED_RESULT_SHAPE'
                    } else {
                        $receipt.class_name_matches = ($observedClassName -ceq 'Msvm_VirtualSystemManagementService')
                        $receipt.status = 'CLASS_NAME_OBSERVED'
                    }
                }
            }
        }
    } catch {
        $receipt.status = 'ERROR'
        switch ($receipt.stage) {
            'TOKEN_CONTEXT' { $receipt.failure_kind = 'TOKEN_CONTEXT_ERROR' }
            'ADMIN_ROLE_GUARD' { $receipt.failure_kind = 'ADMIN_ROLE_GUARD_ERROR' }
            'CIM_METADATA' { $receipt.failure_kind = 'CIM_METADATA_ERROR' }
            'CLASS_NAME_OBSERVATION' { $receipt.failure_kind = 'CLASS_NAME_OBSERVATION_ERROR' }
            default { $receipt.failure_kind = 'FILESYSTEM_ADMISSION_ERROR' }
        }
        Set-SelectedError -Record $_
    } finally {
        if ($null -ne $diagnosisIdentity) {
            try { $diagnosisIdentity.Dispose() } catch {
                # Preserve any earlier error and its stage/fields.
                if ($receipt.status -ne 'ERROR') {
                    $receipt.status = 'ERROR'
                    $receipt.stage = 'IDENTITY_DISPOSE'
                    $receipt.failure_kind = 'IDENTITY_DISPOSE_ERROR'
                    Set-SelectedError -Record $_
                }
            }
        }
    }

    # Writer failure is independent: only a fixed console status, no second writer.
    try {
        Write-NewEvidence
        $consoleStatus = 'EVIDENCE_WRITTEN'
    } catch {
        $consoleStatus = 'EVIDENCE_WRITE_FAILED_RESERVED_UNKNOWN'
    }
} catch {
    # Pre-admission/reservation failures never proceed to token guards or CIM.
    # A successful CREATE_NEW consumes the attempt even if its write failed.
    if ($reserved) { $consoleStatus = 'RESERVED_NO_EVIDENCE' }
} finally {
    if ($null -ne $reservationStream) {
        try { $reservationStream.Dispose() } catch {
            $consoleStatus = 'RESERVATION_CLOSE_FAILED_UNKNOWN'
        }
    }
}
Microsoft.PowerShell.Utility\Write-Output $consoleStatus
