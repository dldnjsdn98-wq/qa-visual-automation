# Pure seam only. Raw strings exist transiently in adapter.input, never in its final projection.
function ConvertTo-ReadinessErrorObservation {
    param([object]$Capture, [object]$ExpectedRequest)
    if ($Capture -isnot [hashtable] -and $Capture -isnot [Collections.Specialized.OrderedDictionary]) { return $null }
    $type = $Capture.PSObject.BaseObject.GetType()
    if ($type -ne [hashtable] -and $type -ne [Collections.Specialized.OrderedDictionary]) { return $null }
    $keys = @('request','attempted','started','native_exit','parent_exit_confirmed','streams_drained',
        'timed_out','output_limit','cancel_requests','cleanup_failed','stdout_chars_capped',
        'stderr_chars_capped','failed','finalized','stdout','stderr')
    if ($Capture.get_Count() -ne 16) { return $null }
    foreach ($key in $Capture.get_Keys()) {
        if ($key -isnot [string]) { return $null }
        $found=$false
        foreach ($required in $keys) {
            if ([string]::Equals($key,$required,[StringComparison]::Ordinal)) { $found=$true; break }
        }
        if (-not $found) { return $null }
    }
    if ($ExpectedRequest -isnot [string] -or $ExpectedRequest -cnotmatch '\AR[1-5]\z' -or
        $Capture.request -isnot [string] -or
        -not [string]::Equals($Capture.request,$ExpectedRequest,[StringComparison]::Ordinal)) { return $null }
    foreach ($key in @('started','parent_exit_confirmed','streams_drained','timed_out','output_limit','cleanup_failed','failed','finalized')) {
        if ($Capture[$key] -isnot [bool]) { return $null }
    }
    foreach ($key in @('attempted','cancel_requests','stdout_chars_capped','stderr_chars_capped')) {
        if ($Capture[$key] -isnot [int] -or $Capture[$key] -lt 0) { return $null }
    }
    if ($Capture.attempted -gt 1 -or $Capture.cancel_requests -gt 1 -or
        $Capture.stdout_chars_capped -gt 4097 -or $Capture.stderr_chars_capped -gt 4097 -or
        $Capture.stdout -isnot [string] -or $Capture.stderr -isnot [string] -or
        $Capture.stdout.Length -gt 4096 -or $Capture.stderr.Length -gt 4096 -or
        $Capture.native_exit -isnot [int]) { return $null }
    $truncated = $Capture.output_limit -or $Capture.stdout_chars_capped -gt 4096 -or
        $Capture.stderr_chars_capped -gt 4096 -or
        $Capture.stdout_chars_capped -ne $Capture.stdout.Length -or
        $Capture.stderr_chars_capped -ne $Capture.stderr.Length
    $completed = $Capture.finalized -and -not $Capture.failed -and $Capture.attempted -eq 1 -and
        $Capture.started -and $Capture.parent_exit_confirmed -and $Capture.streams_drained -and
        -not $Capture.timed_out -and -not $Capture.cleanup_failed -and
        $Capture.cancel_requests -eq 0 -and -not $truncated
    # Values have been validated; preserve actual flags/exit without string/bool coercion.
    $inputMap = [ordered]@{
        started=$Capture.started; completed=[bool]$completed
        parent_exit_confirmed=$Capture.parent_exit_confirmed; streams_drained=$Capture.streams_drained
        timed_out=$Capture.timed_out; output_limit=$Capture.output_limit
        truncated=[bool]$truncated; cleanup_failed=$Capture.cleanup_failed
        cancel_requests=$Capture.cancel_requests; native_exit=$Capture.native_exit
        stdout=$Capture.stdout; stderr=$Capture.stderr
    }
    return [ordered]@{request=$ExpectedRequest; input=$inputMap; eligible=[bool]$completed}
}

function Resolve-FixedReadinessCapture {
    param([object]$Capture, [object]$ExpectedRequest)
    $safe = [ordered]@{
        completed=$false; may_continue=$false
        classification=[ordered]@{request='UNVERIFIED';status='UNKNOWN_STOP';code='OWNED_CAPTURE_UNCONFIRMED'}
        error_annotation=[ordered]@{schema_version=1;status='UNKNOWN_STOP';observed_error='UNKNOWN';root_cause='UNKNOWN';code='CAPTURE_INVALID'}
    }
    $mapped=ConvertTo-ReadinessErrorObservation -Capture $Capture -ExpectedRequest $ExpectedRequest
    if ($null -eq $mapped) { return $safe }
    $safe.classification.request=$mapped.request
    $safe.completed=$mapped.eligible
    if ($mapped.eligible) {
        $safe.classification=ConvertFrom-FixedReadinessReply -Id $mapped.request -ExitCode $mapped.input.native_exit -Stdout $mapped.input.stdout -Stderr $mapped.input.stderr
        $safe.may_continue=$safe.classification.status -cin @('PRESENT','ABSENT')
    }
    if ($safe.may_continue) { $safe.error_annotation.code='NOT_APPLICABLE' }
    else { $safe.error_annotation=ConvertFrom-ReadinessObservedError -Observation $mapped.input }
    $mapped=$null
    return $safe
}

function New-FixedConnectionRecords {
    foreach ($id in @('R1','R2','R3','R4','R5')) {
        [ordered]@{request=$id;attempted=0;started=$false;completed=$false;native_exit=$null
            parent_exit_confirmed=$false;streams_drained=$false;timed_out=$false;output_limit=$false
            cancel_requests=0;cleanup_failed=$false;stdout_chars_capped=0;stderr_chars_capped=0;elapsed_ms=0
            descendant_termination='UNKNOWN';classification=[ordered]@{request=$id;status='NOT_RUN';code='UNREACHED'}
            error_annotation=$null}
    }
}
