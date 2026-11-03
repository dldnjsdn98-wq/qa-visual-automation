$ErrorActionPreference = 'Stop'
$area = 'C:/Dev/qa-visual-automation/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01'
. ($area+'/owned-supervisor-r1.ps1')
$script:checks = [Collections.Generic.List[object]]::new()
$script:controls = [Collections.Generic.List[object]]::new()
function Assert-F1($condition, [string]$message) { if (-not $condition) { throw $message } }
function Record-F1([string]$name) {
    foreach($control in $script:controls) { Assert-F1 (-not $control.ForcedTestExit) 'fake wait script exhausted; no PASS' }
    $script:checks.Add([ordered]@{name=$name;result='PASS';provenance='INJECTED_PROCESS_WAIT_EVIDENCE_ONLY'})
}
function New-FakeCase($WaitValues=@($true)) {
    $queue = [Collections.Generic.Queue[object]]::new()
    foreach($value in $WaitValues) { $queue.Enqueue($value) }
    $control = [pscustomobject]@{
        Process=[pscustomobject]@{kind='opaque-fake-process'};Queue=$queue
        LaunchCalls=0;PinCalls=0;WaitCalls=0;DisposeCalls=0;PauseCalls=0;InputCalls=0
        AttemptWrites=0;ErrorWrites=0;TerminalWrites=0;OwnerBeforeLogging=$false
        AttemptFails=$false;ErrorFails=$false;TerminalFails=$false;DisposeFails=$false
        PinFails=$false;LaunchFails=$false;MalformedExit=$false;Signaled=$false;InputClosed=$true;ForcedTestExit=$false
    }
    $ports = [pscustomobject]@{
        Launch = { $control.LaunchCalls++; if($control.LaunchFails){throw 'injected unknown launch'}; $control.Process }.GetNewClosure()
        Pin = { param($process)
            $control.PinCalls++
            if(-not [object]::ReferenceEquals($process,$control.Process)){throw 'foreign owner pin'}
            if($control.PinFails){throw 'injected handle capture failure'}
            [pscustomobject]@{Process=$process;Pid=123;Handle=[long]456}
        }.GetNewClosure()
        Wait = { param($process,$milliseconds)
            if(-not [object]::ReferenceEquals($process,$control.Process)){throw 'owner lost during wait'}
            $control.WaitCalls++
            # Bounded test escape only: never let a broken fake script produce
            # an unattended infinite check. Record-F1 rejects this as FAIL.
            if($control.Queue.Count -eq 0){$control.ForcedTestExit=$true;$control.Signaled=$true;return $true}
            $next=$control.Queue.Dequeue()
            if($next -is [string]){throw 'injected wait failure'}
            if($next){$control.Signaled=$true}
            return $next
        }.GetNewClosure()
        Observe = { param($process)
            if(-not [object]::ReferenceEquals($process,$control.Process) -or -not $control.Signaled){throw 'unconfirmed process observation'}
            [pscustomobject]@{HasExited=$true;ExitCode=$(if($control.MalformedExit){'0'}else{[int]0})}
        }.GetNewClosure()
        Pause = { param($milliseconds) $control.PauseCalls++ }.GetNewClosure()
        Dispose = { param($process)
            if(-not [object]::ReferenceEquals($process,$control.Process) -or -not $control.Signaled){throw 'foreign/live process disposal'}
            $control.DisposeCalls++
            if($control.DisposeCalls -gt 1){throw 'duplicate disposal'}
            if($control.DisposeFails){throw 'injected disposal failure'}
            $true
        }.GetNewClosure()
        Attempt = { param($snapshot)
            $control.AttemptWrites++
            $control.OwnerBeforeLogging = ($control.PinCalls -eq 1 -and $snapshot.returned_process)
            if($control.AttemptFails){throw 'injected attempt write failure'}
        }.GetNewClosure()
        LaunchError = { param($snapshot)
            $control.ErrorWrites++
            if($control.ErrorFails){throw 'injected launch-error write failure'}
        }.GetNewClosure()
        Terminal = { param($snapshot)
            $control.TerminalWrites++
            if($control.TerminalFails){throw 'injected terminal write failure'}
        }.GetNewClosure()
        # Closed input would fail if consulted. Production never calls this port.
        Input = { $control.InputCalls++; throw 'closed/unavailable input' }.GetNewClosure()
    }
    $script:controls.Add($control)
    [pscustomobject]@{Control=$control;Ports=$ports}
}

$case=New-FakeCase
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Assert-F1 (Test-OwnedSupervisorEligible $state) 'normal exit eligibility'
Assert-F1 ($case.Control.OwnerBeforeLogging -and $case.Control.DisposeCalls -eq 1 -and $case.Control.InputCalls -eq 0) 'normal ownership/input/disposal'
Record-F1 'normal owned exit and no input'

$case=New-FakeCase @($false,$false,$true)
$case.Control.AttemptFails=$true; $case.Control.ErrorFails=$true
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Assert-F1 ([object]::ReferenceEquals($state.Process,$case.Control.Process)) 'original Process lost after two failed writes'
Assert-F1 ($case.Control.OwnerBeforeLogging -and $case.Control.WaitCalls -eq 3 -and $case.Control.LaunchCalls -eq 1) 'owner guard did not continue'
Assert-F1 ($case.Control.AttemptWrites -eq 1 -and $case.Control.ErrorWrites -eq 1 -and $case.Control.TerminalWrites -eq 1) 'evidence retry/omission'
Assert-F1 ($state.EvidenceFailed -and $state.DeadlineMissed -and $state.Lifetime -eq 'EXIT_OBSERVED') 'failure history or eventual exit lost'
Assert-F1 (-not (Test-OwnedSupervisorEligible $state)) 'two failed writes falsely qualified'
Assert-F1 ($case.Control.DisposeCalls -eq 1 -and $case.Control.InputClosed -and $case.Control.InputCalls -eq 0) 'closed input/disposal invariant'
Record-F1 'F1 two evidence failures plus closed input retain owner until eventual exit'

$case=New-FakeCase
$case.Control.AttemptFails=$true
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Assert-F1 ($state.EvidenceFailed -and $case.Control.ErrorWrites -eq 1 -and -not (Test-OwnedSupervisorEligible $state)) 'attempt failure hidden by fallback log'
Record-F1 'successful fallback log does not erase first evidence failure'

$case=New-FakeCase
$case.Control.TerminalFails=$true
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Complete-OwnedSupervisor $state $case.Ports
Assert-F1 ($state.EvidenceFailed -and $case.Control.TerminalWrites -eq 1 -and $case.Control.DisposeCalls -eq 1) 'terminal failure retried/disposed twice'
Assert-F1 (-not (Test-OwnedSupervisorEligible $state)) 'terminal failure falsely qualified'
Record-F1 'terminal publication failure no retry/no false success'

$case=New-FakeCase
$case.Control.DisposeFails=$true
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Complete-OwnedSupervisor $state $case.Ports
Assert-F1 ($state.DisposeAttempted -and -not $state.DisposeConfirmed -and $case.Control.DisposeCalls -eq 1) 'failed disposal retried'
Assert-F1 (-not (Test-OwnedSupervisorEligible $state)) 'disposal uncertainty falsely qualified'
Record-F1 'disposal failure once and retained evidence'

$case=New-FakeCase @('throw',$true)
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Assert-F1 ($state.WaitUnknown -and $state.Lifetime -eq 'EXIT_OBSERVED' -and $case.Control.PauseCalls -eq 1) 'wait failure lost ownership'
Assert-F1 (-not (Test-OwnedSupervisorEligible $state)) 'failed wait erased'
Record-F1 'wait exception retains owner then observes actual same fake exit'

$case=New-FakeCase
$case.Control.PinFails=$true
$state=Invoke-OwnedSupervisor $case.Ports 10000 1000
Assert-F1 ([object]::ReferenceEquals($state.Process,$case.Control.Process)) 'pin failure discarded returned object'
Assert-F1 ($state.PinUnknown -and $state.Lifetime -eq 'EXIT_OBSERVED' -and -not (Test-OwnedSupervisorEligible $state)) 'pin uncertainty falsely qualified'
Record-F1 'handle capture failure retains returned Process'

$case=New-FakeCase
$case.Control.LaunchFails=$true; $case.Control.AttemptFails=$true; $case.Control.ErrorFails=$true
$state=New-OwnedSupervisorState
Start-OwnedSupervisor $state $case.Ports
Write-OwnedSupervisorInitialEvidence $state $case.Ports
Step-OwnedSupervisor $state $case.Ports 1000
Step-OwnedSupervisor $state $case.Ports 1000
$duplicateRejected=$false
try { Start-OwnedSupervisor $state $case.Ports } catch { $duplicateRejected=$true }
Assert-F1 ($state.LaunchUnknown -and $null -eq $state.Process -and $state.Lifetime -eq 'UNKNOWN') 'unknown launch fabricated owner/exit'
Assert-F1 ($duplicateRejected -and $case.Control.LaunchCalls -eq 1 -and $case.Control.WaitCalls -eq 0 -and $case.Control.DisposeCalls -eq 0) 'unknown launch retried/adopted/closed'
Assert-F1 ($case.Control.PauseCalls -eq 2 -and -not (Test-OwnedSupervisorEligible $state)) 'unknown launch falsely completed'
Record-F1 'bounded injected steps leave unknown launch UNKNOWN without adoption or retry'

$case=New-FakeCase
$case.Control.MalformedExit=$true
$state=New-OwnedSupervisorState
Start-OwnedSupervisor $state $case.Ports
Step-OwnedSupervisor $state $case.Ports 1000
Complete-OwnedSupervisor $state $case.Ports
Assert-F1 ($state.Lifetime -eq 'UNKNOWN' -and $state.WaitUnknown -and $case.Control.DisposeCalls -eq 0) 'malformed exit converted to termination'
Record-F1 'malformed exit is not termination'

$helperText=[IO.File]::ReadAllText($area+'/owned-supervisor-r1.ps1')
$parentText=[IO.File]::ReadAllText($area+'/run-native-r1.ps1')
foreach($name in @('owned-supervisor-r1.ps1','run-native-r1.ps1')) {
    $parseTokens=$null; $parseErrors=$null
    [void][System.Management.Automation.Language.Parser]::ParseFile(($area+'/'+$name),[ref]$parseTokens,[ref]$parseErrors)
    Assert-F1 (@($parseErrors).Count -eq 0) ('parse: '+$name)
}
Assert-F1 ($helperText -notmatch 'Read-Host|ReadLine|Get-Process|Stop-Process|\.Kill\(') 'input/discovery/kill dependency'
Assert-F1 ($parentText -notmatch 'Read-Host|ReadLine|Get-Process|Stop-Process|\.Kill\(') 'parent input/discovery/kill dependency'
Assert-F1 ($parentText.Contains('$ownerEligible -and') -and $parentText.Contains('Invoke-OwnedSupervisor')) 'parent guard result not bound'
Assert-F1 ($parentText.IndexOf('if (-not $ActivateNativeFixture)') -lt $parentText.IndexOf('[IO.File]::ReadAllText')) 'default side effect guard'
$manifest=[IO.File]::ReadAllText($area+'/native-candidate-r1.json')|ConvertFrom-Json
Assert-F1 ($manifest.status -eq 'PREPARED_NOT_AUTHORIZED' -and $manifest.host.exec_command.tty -eq $false) 'candidate activation/session contract'
Assert-F1 ($manifest.host.exec_command.yield_time_ms -eq 10000 -and $manifest.host.poll.tool -eq 'write_stdin' -and $manifest.host.poll.chars -eq '') 'same parent poll contract'
Assert-F1 ($manifest.termination.kill_proposed -eq $false -and $manifest.termination.input_required -eq $false) 'unsupported lifetime action'
foreach($pin in $manifest.inputs) {
    $raw=[IO.File]::ReadAllBytes($pin.path)
    $sha=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($raw)).ToLowerInvariant()
    Assert-F1 ($raw.Length -eq $pin.bytes -and $sha -ceq $pin.sha256) ('candidate pin: '+$pin.path)
}
foreach($old in @(
    @('run-native01.ps1','556bb66c84cb53f4178bb4cb1c76d708e6bcfa67e816eb9e13f9406f0acdf84f'),
    @('native-candidate01.json','52745fa6ab05e71e78a8c9e3ae93832867addc496e4da793919cdb1f17e579d6')
)) {
    $sha=(Get-FileHash -LiteralPath ($area+'/'+$old[0]) -Algorithm SHA256).Hash.ToLowerInvariant()
    Assert-F1 ($sha -ceq $old[1]) 'historical native candidate overwritten'
}
Record-F1 'r1 parser/static binding/exact session contract and historical preservation'

[ordered]@{purpose='F1-r1 injected supervisor checks';tests=$script:checks.Count;failures=0;checks=@($script:checks.ToArray())
    native_executed=$false;fixture_created=$false;real_native_termination='NOT_RUN';host_death_guarantee=$false
    unknown_launch_case='Bounded virtual steps only; production retains UNKNOWN until external state change/host failure; no infinite test'
}|ConvertTo-Json -Depth 20
