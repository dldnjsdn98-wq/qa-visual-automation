# Function definitions only: no launch, input, background task or host query.
# Invariant applies while this parent/command host remains alive and uncancelled.
# Parent OS death, tool cancellation or a host which destroys yielded sessions
# cannot be defended here. A saved PID is not the live Process owner below.

function New-OwnedSupervisorState {
    [pscustomobject]@{
        Process=$null; OwnerPin=$null; PinConfirmed=$false; PinUnknown=$false
        LaunchAttempted=$false; LaunchUnknown=$false; Lifetime='UNKNOWN'; ExitCode=$null
        StartedUtc=$null; ExitObservedUtc=$null; DeadlineMissed=$false; WaitUnknown=$false
        EvidenceFailed=$false; AttemptWriteAttempted=$false; ErrorWriteAttempted=$false; TerminalWriteAttempted=$false
        DisposeAttempted=$false; DisposeConfirmed=$false; FailureCount=0; Polls=0
        Errors=[Collections.Generic.List[object]]::new()
    }
}

function Add-OwnedSupervisorError($State, [string]$Stage, $Failure) {
    $State.FailureCount++
    if ($State.Errors.Count -lt 16) {
        $State.Errors.Add([ordered]@{stage=$Stage;type=$Failure.Exception.GetType().Name;message=$Failure.Exception.Message})
    }
}

function Get-OwnedSupervisorSnapshot($State) {
    [ordered]@{
        parent_pid=$PID
        lifetime=$State.Lifetime; exit_code=$State.ExitCode; returned_process=($null -ne $State.Process)
        pid=$(if($State.PinConfirmed){$State.OwnerPin.Pid}else{$null})
        handle=$(if($State.PinConfirmed){$State.OwnerPin.Handle}else{$null})
        pin_confirmed=$State.PinConfirmed; pin_unknown=$State.PinUnknown; launch_unknown=$State.LaunchUnknown
        started_utc=$State.StartedUtc; exit_observed_utc=$State.ExitObservedUtc
        deadline_missed=$State.DeadlineMissed; wait_unknown=$State.WaitUnknown
        evidence_failed=$State.EvidenceFailed; failure_count=$State.FailureCount; errors=@($State.Errors.ToArray())
        dispose_attempted=$State.DisposeAttempted; dispose_confirmed=$State.DisposeConfirmed; polls=$State.Polls
        qualification='NOT_ASSERTED_BY_SUPERVISION_SNAPSHOT'
    }
}

function Start-OwnedSupervisor($State, $Ports) {
    if ($State.LaunchAttempted) { throw 'Supervisor launch is single-use; retain original owner state' }
    $State.StartedUtc = [DateTime]::UtcNow.ToString('o')
    $State.LaunchAttempted = $true
    try {
        # Retain the returned object BEFORE handle capture or fallible evidence.
        $State.Process = & $Ports.Launch
        if ($null -eq $State.Process) { throw 'Launch returned no Process' }
        try {
            $pin = & $Ports.Pin $State.Process
            if ($null -eq $pin -or -not [object]::ReferenceEquals($pin.Process,$State.Process) -or
                $pin.Pid -le 0 -or $pin.Handle -le 0) { throw 'Returned Process pin unconfirmed' }
            $State.OwnerPin = $pin
            $State.PinConfirmed = $true
        } catch {
            $State.PinUnknown = $true
            Add-OwnedSupervisorError $State 'PIN' $_
        }
    } catch {
        # There is no safe adoption/kill/discovery if launch did not return.
        $State.LaunchUnknown = $true
        Add-OwnedSupervisorError $State 'LAUNCH' $_
    }
}

function Pause-OwnedSupervisor($State, $Ports, [int]$Milliseconds) {
    try { $null = & $Ports.Pause $Milliseconds }
    catch {
        Add-OwnedSupervisorError $State 'PAUSE' $_
        # No input dependency. Only a bounded same-thread pause, no new owner.
        [Threading.Thread]::Sleep($Milliseconds)
    }
}

function Step-OwnedSupervisor($State, $Ports, [int]$Milliseconds) {
    if ($State.Lifetime -eq 'EXIT_OBSERVED') { return }
    $State.Polls++
    if ($null -eq $State.Process) {
        Pause-OwnedSupervisor $State $Ports $Milliseconds
        return
    }
    try {
        $signaled = & $Ports.Wait $State.Process $Milliseconds
        if ($signaled -isnot [bool]) { throw 'Wait did not return an exact Boolean' }
        if ($signaled) {
            $exit = & $Ports.Observe $State.Process
            if ($exit.HasExited -isnot [bool] -or -not $exit.HasExited -or $exit.ExitCode -isnot [int]) {
                throw 'Owned exit remains unconfirmed'
            }
            $State.ExitCode = $exit.ExitCode
            $State.ExitObservedUtc = [DateTime]::UtcNow.ToString('o')
            $State.Lifetime = 'EXIT_OBSERVED'
        }
    } catch {
        $State.WaitUnknown = $true
        Add-OwnedSupervisorError $State 'WAIT_OR_EXIT' $_
        Pause-OwnedSupervisor $State $Ports $Milliseconds
    }
}

function Write-OwnedSupervisorInitialEvidence($State, $Ports) {
    if ($State.AttemptWriteAttempted) { return }
    $State.AttemptWriteAttempted = $true
    try { $null = & $Ports.Attempt (Get-OwnedSupervisorSnapshot $State) }
    catch {
        $State.EvidenceFailed = $true
        Add-OwnedSupervisorError $State 'ATTEMPT_WRITE' $_
        # A second logging failure must never unwind the owner guard.
        $State.ErrorWriteAttempted = $true
        try { $null = & $Ports.LaunchError (Get-OwnedSupervisorSnapshot $State) }
        catch {
            $State.EvidenceFailed = $true
            Add-OwnedSupervisorError $State 'ERROR_WRITE' $_
        }
    }
}

function Complete-OwnedSupervisor($State, $Ports) {
    if ($State.Lifetime -ne 'EXIT_OBSERVED') { return }
    if (-not $State.DisposeAttempted) {
        $State.DisposeAttempted = $true
        try {
            $confirmed = & $Ports.Dispose $State.Process
            if ($confirmed -isnot [bool] -or -not $confirmed) { throw 'Process-handle disposal unconfirmed' }
            $State.DisposeConfirmed = $true
        } catch { Add-OwnedSupervisorError $State 'DISPOSE' $_ }
    }
    if (-not $State.TerminalWriteAttempted) {
        $State.TerminalWriteAttempted = $true
        try { $null = & $Ports.Terminal (Get-OwnedSupervisorSnapshot $State) }
        catch {
            $State.EvidenceFailed = $true
            Add-OwnedSupervisorError $State 'TERMINAL_WRITE' $_
        }
    }
}

function Test-OwnedSupervisorEligible($State) {
    # Even eventual exit does not erase a missed deadline or failed evidence.
    ($State.Lifetime -eq 'EXIT_OBSERVED' -and $State.ExitCode -eq 0 -and $State.PinConfirmed -and
     -not $State.PinUnknown -and -not $State.LaunchUnknown -and -not $State.DeadlineMissed -and
     -not $State.WaitUnknown -and -not $State.EvidenceFailed -and $State.DisposeConfirmed -and
     $State.AttemptWriteAttempted -and $State.TerminalWriteAttempted)
}

function Invoke-OwnedSupervisor($Ports, [int]$InitialWaitMilliseconds=10000, [int]$PollMilliseconds=1000) {
    $state = New-OwnedSupervisorState
    try {
        Start-OwnedSupervisor $state $Ports
        Step-OwnedSupervisor $state $Ports $InitialWaitMilliseconds
        if ($state.Lifetime -ne 'EXIT_OBSERVED') { $state.DeadlineMissed = $true }
        Write-OwnedSupervisorInitialEvidence $state $Ports
        while ($state.Lifetime -ne 'EXIT_OBSERVED') {
            Step-OwnedSupervisor $state $Ports $PollMilliseconds
        }
    } finally {
        # Secondary work or an ordinary throw cannot return a live/unknown owner.
        # No input, detached task, retry launch, PID adoption or process kill.
        while ($state.Lifetime -ne 'EXIT_OBSERVED') {
            try { Step-OwnedSupervisor $state $Ports $PollMilliseconds }
            catch { Pause-OwnedSupervisor $state $Ports $PollMilliseconds }
        }
        Complete-OwnedSupervisor $state $Ports
    }
    return $state
}
