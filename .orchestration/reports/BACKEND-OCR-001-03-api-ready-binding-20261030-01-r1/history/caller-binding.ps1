# Definitions only. Fabricated completion bridge, never a launcher or credential entry.
. 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/policy.ps1'
function Get-ReadyBindingDescriptor {
    [ordered]@{
        scope='SOURCE_BINDING_NO_REAL_ENTRY';protocol_version=2;child_keys=53
        root='C:/Dev/qa-visual-automation'
        binding_source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/runtime-binding.py'
        decision_source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-r2/ready.py'
        gate_source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/ready.py'
        lifecycle_source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-20261023-01/ready.py'
        real_entry=$false
    }
}
function Resolve-ReadyBindingCompletion {
    param([object]$Reply,[string]$Cycle,[object]$ActualOuterExit,[object]$WrapperExit)
    $outcome=Resolve-DiagTransportReply -Reply $Reply -Cycle $Cycle
    $native=$null
    if($null -ne $Reply -and $null -ne $Reply.record -and $Reply.record.native_exit -is [int]){$native=$Reply.record.native_exit}
    $verified=($ActualOuterExit -is [int] -and $WrapperExit -is [int] -and $native -is [int] -and
        $WrapperExit -in @(0,2) -and $ActualOuterExit -eq $WrapperExit -and $WrapperExit -eq $native -and $null -ne $outcome.child)
    [ordered]@{outcome=$outcome;actual_outer_exit=$ActualOuterExit;wrapper_exit=$WrapperExit;native_exit=$native
        completion_verified=[bool]$verified;completion_accepted=[bool]($verified -and $outcome.accepted)}
}
function Invoke-ReadyBindingFake {
    param([scriptblock]$MonitorAdapter,[scriptblock]$ExitAdapter,[string]$Cycle,[object]$WrapperExit)
    $invalid=[object]::new();$captured=$invalid;$reply=$null
    try {
        # Exactly one fabricated monitor and one immediate fabricated exit observation.
        # This provides no proof that an arbitrary real/native command reached explicit exit.
        $reply=& $MonitorAdapter
        $captured=& $ExitAdapter $invalid
        if($captured -isnot [int]){$captured=$null}
    }catch {$captured=$null}
    Resolve-ReadyBindingCompletion -Reply $reply -Cycle $Cycle -ActualOuterExit $captured -WrapperExit $WrapperExit
}
