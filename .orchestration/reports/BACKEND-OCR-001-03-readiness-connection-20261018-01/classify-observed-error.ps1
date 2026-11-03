# Pure function only. Input is untrusted data; no I/O, command, or runtime activation.
function ConvertFrom-ReadinessObservedError {
    param([object]$Observation)

    $result = [ordered]@{
        schema_version = 1
        status = 'UNKNOWN_STOP'
        observed_error = 'UNKNOWN'
        root_cause = 'UNKNOWN'
        code = 'INVALID_INPUT'
    }
    # Exact plain map types prevent implicit parameter coercion and custom getters.
    if ($null -eq $Observation -or
        ($Observation -isnot [hashtable] -and
         $Observation -isnot [Collections.Specialized.OrderedDictionary])) { return $result }
    # Bypass PowerShell extended members when checking the CLR type.
    $mapType = $Observation.PSObject.BaseObject.GetType()
    if ($mapType -ne [hashtable] -and
        $mapType -ne [Collections.Specialized.OrderedDictionary]) { return $result }
    $keys = @('started','completed','parent_exit_confirmed','streams_drained',
        'timed_out','output_limit','truncated','cleanup_failed','cancel_requests',
        'native_exit','stdout','stderr')
    # CLR accessors use method dispatch; ordinary data keys cannot shadow them.
    # Dot-Count/dot-Keys are unsafe even on an otherwise plain dictionary (REC-01).
    if ($Observation.get_Count() -ne $keys.Count) { return $result }
    foreach ($key in $Observation.get_Keys()) {
        if ($key -isnot [string]) { return $result }
        $known = $false
        foreach ($required in $keys) {
            if ([string]::Equals($key, $required, [StringComparison]::Ordinal)) {
                $known = $true; break
            }
        }
        if (-not $known) { return $result }
    }
    foreach ($key in @('started','completed','parent_exit_confirmed','streams_drained',
        'timed_out','output_limit','truncated','cleanup_failed')) {
        if ($Observation[$key] -isnot [bool]) { return $result }
    }
    if ($Observation.cancel_requests -isnot [int] -or $Observation.cancel_requests -lt 0 -or
        $Observation.native_exit -isnot [int] -or
        $Observation.stdout -isnot [string] -or $Observation.stderr -isnot [string]) { return $result }
    if (-not $Observation.started -or -not $Observation.completed -or
        -not $Observation.parent_exit_confirmed -or -not $Observation.streams_drained -or
        $Observation.timed_out -or $Observation.cleanup_failed -or $Observation.cancel_requests -ne 0) {
        $result.code = 'INCOMPLETE_TRANSPORT'; return $result
    }
    # Callers must supply truthful completeness flags; lengths alone cannot prove completeness.
    if ($Observation.truncated -or $Observation.output_limit -or
        $Observation.stdout.Length -gt 4096 -or $Observation.stderr.Length -gt 4096) {
        $result.code = 'OUTPUT_TRUNCATED_OR_OVERSIZE'; return $result
    }
    if ($Observation.native_exit -ne 1) {
        $result.code = 'UNSUPPORTED_EXIT'; return $result
    }
    # A single empty formatting line is allowed, not whitespace or substantive stdout.
    if (-not [string]::Equals($Observation.stdout, '', [StringComparison]::Ordinal) -and
        -not [string]::Equals($Observation.stdout, "`n", [StringComparison]::Ordinal) -and
        -not [string]::Equals($Observation.stdout, "`r`n", [StringComparison]::Ordinal)) {
        $result.code = 'MIXED_STDOUT'; return $result
    }
    $message = $Observation.stderr
    # Remove at most one terminal line ending. Remaining/control/multiline text cannot match.
    if ($message.EndsWith("`r`n", [StringComparison]::Ordinal)) {
        $message = $message.Substring(0, $message.Length - 2)
    } elseif ($message.EndsWith("`n", [StringComparison]::Ordinal)) {
        $message = $message.Substring(0, $message.Length - 1)
    }
    $result.code = 'UNRECOGNIZED_MESSAGE'
    # Entire literal local-endpoint template; only bounded numeric API version varies.
    $prefix = '\Aerror during connect: Get "http://%2F%2F\.%2Fpipe%2Fdocker_engine/v[0-9]{1,3}\.[0-9]{1,3}/info": open //\./pipe/docker_engine: '
    if ($message -cmatch ($prefix + 'Access is denied\.\z')) {
        $result.observed_error = 'LOCAL_PIPE_ACCESS_DENIED_MESSAGE'
    } elseif ($message -cmatch ($prefix + 'The system cannot find the file specified\.\z')) {
        $result.observed_error = 'LOCAL_PIPE_NOT_FOUND_MESSAGE'
    } elseif ([string]::Equals($message,
        'Cannot connect to the Docker daemon at npipe:////./pipe/docker_engine. Is the docker daemon running?',
        [StringComparison]::Ordinal)) {
        $result.observed_error = 'LOCAL_DAEMON_CONNECT_MESSAGE'
    } else { return $result }
    # A message category never establishes cause, absence, readiness, or action authority.
    $result.code = 'OBSERVED_MESSAGE_ONLY'
    return $result
}
