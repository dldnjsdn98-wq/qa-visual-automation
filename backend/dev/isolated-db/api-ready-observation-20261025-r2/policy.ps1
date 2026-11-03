# Reuse CLOSED strict protocol/snapshot predicates. No process or fixture caller.
. 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/policy.ps1'
function Test-DiagTransport {
    param([object]$Reply)
    # Literal typed/zero-cancel/bounded-character guards from the retained original.
    if ($null -eq $Reply -or $Reply.record -isnot [Collections.Specialized.OrderedDictionary] -or
        $Reply.stdout -isnot [string] -or $Reply.stderr -isnot [string]) { return $false }
    $r=$Reply.record
    foreach($k in @('started','parent_exit_confirmed','streams_drained','timed_out','output_limit','cleanup_failed','failed')) {
        if($r[$k] -isnot [bool]){return $false}
    }
    foreach($k in @('attempted','native_exit','cancel_requests','stdout_chars_capped','stderr_chars_capped')) {
        if($r[$k] -isnot [int]){return $false}
    }
    return $r.attempted -eq 1 -and $r.started -and $r.parent_exit_confirmed -and $r.streams_drained -and
        -not $r.failed -and -not $r.timed_out -and -not $r.output_limit -and -not $r.cleanup_failed -and
        $r.cancel_requests -eq 0 -and $Reply.stdout.Length -le 4096 -and $Reply.stderr.Length -le 4096 -and
        $r.stdout_chars_capped -eq $Reply.stdout.Length -and $r.stderr_chars_capped -eq $Reply.stderr.Length
}
function Resolve-DiagTransportReply {
param([object]$Reply,[string]$Cycle)
$unknown=Resolve-DiagReply -Text '' -Cycle $Cycle
try {
    if(-not (Test-DiagTransport $Reply) -or $Reply.record.native_exit -notin @(0,2) -or $Reply.stderr.Length -ne 0){return $unknown}
    $result=Resolve-DiagReply -Text $Reply.stdout -Cycle $Cycle
    $expected=if($result.accepted){0}else{2}
    if($null -eq $result.child -or $Reply.record.native_exit -ne $expected){return $unknown}
    return $result
}catch {return $unknown}
}
