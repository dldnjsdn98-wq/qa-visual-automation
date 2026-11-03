# DIAG-EXIT-01. Definitions ONLY: dot-sourcing never starts a process.
# Parent owns source pins, the single harness invocation and all test execution.
# Historical Peirce static findings are reused, not rerun or proven here.

function Get-DiagExitPlan {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string] $FixtureSha256)
    if ($FixtureSha256 -cnotmatch '\A[0-9a-fA-F]{64}\z') { throw 'DIAG_EXIT_INVALID_PIN' }
    $executor = 'C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
    $cwd = 'C:/Dev/qa-visual-automation'
    $caller = "$cwd/backend/dev/isolated-db/api-ready-observation-20261025-01/caller.ps1"
    $modes = @('Explicit0', 'Explicit2', 'Explicit4', 'Explicit7', 'Stale7Explicit2',
        'UnsetReturn', 'Stale0Return', 'Stale0Missing', 'Stale0Throw')
    $exits = @(0, 2, 4, 7, 2, 91, 91, 91, 91)
    for ($index = 0; $index -lt 9; $index++) {
        $verified = $index -lt 5
        $forwarded = $null
        $outcome = 'UNKNOWN'
        if ($verified) { $forwarded = $exits[$index]; $outcome = 'EXPLICIT_EXIT' }
        [pscustomobject][ordered]@{
            mode = $modes[$index]
            executor = $executor
            cwd = $cwd
            argv = [string[]]@('-NoLogo', '-NoProfile', '-NonInteractive', '-File',
                $caller, '-Mode', $modes[$index], '-FixtureSha256', $FixtureSha256)
            expected_outer = $exits[$index]
            expected_outcome = $outcome
            expected_verified = $verified
            expected_forwarded_exit = $forwarded
            expected_target_invocations = 1
        }
    }
}

function ConvertFrom-DiagExitBody {
    # Strict five-property JSON; duplicate keys and non-integer tokens are rejected.
    # No raw parser exception or rejected body is emitted by this function.
    [CmdletBinding()]
    param([string] $Text, [object] $Case)
    $document = $null
    try {
        $options = [Text.Json.JsonDocumentOptions]::new()
        $options.MaxDepth = 2
        $options.AllowTrailingCommas = $false
        $options.CommentHandling = [Text.Json.JsonCommentHandling]::Disallow
        $document = [Text.Json.JsonDocument]::Parse($Text, $options)
        $body = $document.RootElement
        if ($body.ValueKind -ne [Text.Json.JsonValueKind]::Object) { return $null }
        $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        $allowed = @('mode', 'outcome', 'verified', 'forwarded_exit', 'target_invocations')
        $count = 0
        foreach ($property in $body.EnumerateObject()) {
            $count++
            if ($allowed -cnotcontains $property.Name -or -not $names.Add($property.Name)) {
                return $null
            }
        }
        if ($count -ne 5) { return $null }
        $mode = $body.GetProperty('mode')
        $outcome = $body.GetProperty('outcome')
        $verified = $body.GetProperty('verified')
        $forwarded = $body.GetProperty('forwarded_exit')
        $calls = $body.GetProperty('target_invocations')
        if ($mode.ValueKind -ne [Text.Json.JsonValueKind]::String -or
            $outcome.ValueKind -ne [Text.Json.JsonValueKind]::String -or
            $mode.GetString() -cne $Case.mode -or $outcome.GetString() -cne $Case.expected_outcome) {
            return $null
        }
        $expectedBoolKind = [Text.Json.JsonValueKind]::False
        if ($Case.expected_verified) { $expectedBoolKind = [Text.Json.JsonValueKind]::True }
        if ($verified.ValueKind -ne $expectedBoolKind) { return $null }
        $callCount = 0
        if ($calls.ValueKind -ne [Text.Json.JsonValueKind]::Number -or
            -not $calls.TryGetInt32([ref] $callCount) -or $callCount -ne 1 -or
            $calls.GetRawText() -cne '1') { return $null }
        $exitValue = $null
        if ($Case.expected_verified) {
            $integer = 0
            if ($forwarded.ValueKind -ne [Text.Json.JsonValueKind]::Number -or
                -not $forwarded.TryGetInt32([ref] $integer) -or
                $integer -ne $Case.expected_forwarded_exit -or
                $forwarded.GetRawText() -cne $integer.ToString([Globalization.CultureInfo]::InvariantCulture)) {
                return $null
            }
            $exitValue = $integer
        }
        elseif ($forwarded.ValueKind -ne [Text.Json.JsonValueKind]::Null) { return $null }
        return [pscustomobject][ordered]@{
            mode = $mode.GetString()
            outcome = $outcome.GetString()
            verified = $Case.expected_verified
            forwarded_exit = $exitValue
            target_invocations = $callCount
        }
    }
    catch { return $null }
    finally { if ($null -ne $document) { $document.Dispose() } }
}

function Invoke-DiagExitCases {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string] $FixtureSha256)

    $ErrorActionPreference = 'Stop'
    $observations = [Collections.Generic.List[object]]::new()
    $environmentAllowlist = [string[]]@('SystemRoot', 'WINDIR', 'TEMP', 'TMP')
    $environment = [ordered]@{}
    $plan = @()
    $stopReason = 'NONE'
    $attemptedCount = 0
    $startedCount = 0
    $exitConfirmedCount = 0
    $streamCap = 4096
    $runLimitMs = 10000
    $stopLimitMs = 3000
    $pollMs = 10

    try {
        # A second call in the same dot-sourced script scope never launches again.
        $previous = Get-Variable -Name DiagExitCasesInvoked -Scope Script -ErrorAction SilentlyContinue
        if ($null -ne $previous -and $previous.Value -eq $true) { throw 'DIAG_EXIT_ALREADY_INVOKED' }
        $script:DiagExitCasesInvoked = $true
        $plan = @(Get-DiagExitPlan -FixtureSha256 $FixtureSha256)
        $modes = @('Explicit0', 'Explicit2', 'Explicit4', 'Explicit7', 'Stale7Explicit2',
            'UnsetReturn', 'Stale0Return', 'Stale0Missing', 'Stale0Throw')
        $exits = @(0, 2, 4, 7, 2, 91, 91, 91, 91)
        if ($plan.Count -ne 9) { throw 'DIAG_EXIT_PLAN' }
        for ($index = 0; $index -lt 9; $index++) {
            $entry = $plan[$index]
            $argv = @('-NoLogo', '-NoProfile', '-NonInteractive', '-File',
                'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/caller.ps1',
                '-Mode', $modes[$index], '-FixtureSha256', $FixtureSha256)
            if ($entry.mode -cne $modes[$index] -or $entry.expected_outer -ne $exits[$index] -or
                $entry.executor -cne 'C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe' -or
                $entry.cwd -cne 'C:/Dev/qa-visual-automation' -or $entry.argv.Count -ne 9 -or
                $entry.expected_verified -ne ($index -lt 5) -or
                $entry.expected_target_invocations -ne 1) { throw 'DIAG_EXIT_PLAN' }
            for ($argIndex = 0; $argIndex -lt 9; $argIndex++) {
                if ($entry.argv[$argIndex] -cne $argv[$argIndex]) { throw 'DIAG_EXIT_PLAN' }
            }
            if ($index -lt 5) {
                if ($entry.expected_outcome -cne 'EXPLICIT_EXIT' -or
                    $entry.expected_forwarded_exit -ne $exits[$index]) { throw 'DIAG_EXIT_PLAN' }
            }
            elseif ($entry.expected_outcome -cne 'UNKNOWN' -or
                $null -ne $entry.expected_forwarded_exit) { throw 'DIAG_EXIT_PLAN' }
        }
        # Inherit ONLY these Windows plumbing values. No PATH, PSModulePath,
        # credentials, connection strings, profile, arbitrary command or extra probe.
        foreach ($name in $environmentAllowlist) {
            $value = [Environment]::GetEnvironmentVariable($name, [EnvironmentVariableTarget]::Process)
            if ([string]::IsNullOrWhiteSpace($value)) { throw 'DIAG_EXIT_ENVIRONMENT' }
            $environment[$name] = $value
        }
    }
    catch { $stopReason = 'PRECONDITION_UNKNOWN' }

    foreach ($case in $plan) {
        $observation = [pscustomobject][ordered]@{
            mode = $case.mode
            expected_outer = $case.expected_outer
            attempted = $false
            started = $false
            exit_confirmed = $false
            drain = $false
            stdout_drained = $false
            stderr_drained = $false
            timeout = $false
            cancel = $false
            kill_attempted = $false
            actual_exit = $null
            parsed_body = $null
            pass = $false
            stdout = ''
            stdout_bytes = 0
            stderr_bytes = 0
            stream_overflow = $false
            reason = 'NOT_ATTEMPTED'
        }
        $observations.Add($observation)
        if ($stopReason -cne 'NONE') { continue }

        $process = $null
        $clock = [Diagnostics.Stopwatch]::StartNew()
        $phaseDeadline = $runLimitMs
        $stopPhase = $false
        $runtimeError = $false
        $streams = @()
        try {
            $info = [Diagnostics.ProcessStartInfo]::new()
            $info.FileName = $case.executor
            $info.WorkingDirectory = $case.cwd
            $info.UseShellExecute = $false
            $info.CreateNoWindow = $true
            $info.RedirectStandardOutput = $true
            $info.RedirectStandardError = $true
            $info.StandardOutputEncoding = [Text.UTF8Encoding]::new($false, $true)
            $info.StandardErrorEncoding = [Text.UTF8Encoding]::new($false, $true)
            $info.Environment.Clear()
            foreach ($name in $environmentAllowlist) { $info.Environment[$name] = $environment[$name] }
            foreach ($argument in $case.argv) { $info.ArgumentList.Add($argument) }
            $process = [Diagnostics.Process]::new()
            $process.StartInfo = $info
            $observation.attempted = $true
            $attemptedCount++
            if (-not $process.Start()) { throw 'DIAG_EXIT_START' }
            $observation.started = $true
            $startedCount++
            foreach ($reader in @($process.StandardOutput, $process.StandardError)) {
                $buffer = [char[]]::new(256)
                $streams += [pscustomobject]@{
                    reader = $reader
                    buffer = $buffer
                    pending = $reader.ReadAsync($buffer, 0, $buffer.Length)
                    eof = $false
                    bytes = 0
                    text = [Text.StringBuilder]::new()
                    overflow = $false
                }
            }
            while ($true) {
                for ($streamIndex = 0; $streamIndex -lt 2; $streamIndex++) {
                    $stream = $streams[$streamIndex]
                    if (-not $stream.eof -and $stream.pending.IsCompleted) {
                        $read = $stream.pending.GetAwaiter().GetResult()
                        if ($read -eq 0) { $stream.eof = $true }
                        else {
                            $chunk = [string]::new($stream.buffer, 0, $read)
                            $bytes = [Text.Encoding]::UTF8.GetByteCount($chunk)
                            # Saturating byte counter; retained text never exceeds the cap.
                            if ($stream.bytes + $bytes -le $streamCap) {
                                if ($streamIndex -eq 0) { $null = $stream.text.Append($chunk) }
                                $stream.bytes += $bytes
                            }
                            else {
                                $stream.overflow = $true
                                $stream.bytes = $streamCap + 1
                            }
                            $stream.pending = $stream.reader.ReadAsync($stream.buffer, 0, $stream.buffer.Length)
                        }
                    }
                }
                $observation.stdout_drained = $streams[0].eof
                $observation.stderr_drained = $streams[1].eof
                $observation.drain = $streams[0].eof -and $streams[1].eof
                $observation.stream_overflow = $streams[0].overflow -or $streams[1].overflow
                if ($process.HasExited) { $observation.exit_confirmed = $true }
                if ($observation.exit_confirmed -and $observation.drain) { break }

                if (-not $stopPhase -and
                    ($clock.ElapsedMilliseconds -ge $runLimitMs -or $observation.stream_overflow)) {
                    $observation.timeout = $clock.ElapsedMilliseconds -ge $runLimitMs
                    $observation.cancel = $observation.stream_overflow
                    $stopPhase = $true
                    $phaseDeadline = $clock.ElapsedMilliseconds + $stopLimitMs
                    if (-not $observation.exit_confirmed) {
                        $observation.kill_attempted = $true
                        # Only THIS Process handle; never PID lookup, tree kill or host probe.
                        $process.Kill()
                    }
                }
                if ($stopPhase -and $clock.ElapsedMilliseconds -ge $phaseDeadline) { break }
                [Threading.Thread]::Sleep($pollMs)
            }
            if ($observation.exit_confirmed) { $observation.actual_exit = $process.ExitCode }
            $observation.stdout = $streams[0].text.ToString()
            $observation.stdout_bytes = $streams[0].bytes
            $observation.stderr_bytes = $streams[1].bytes
            if (-not $observation.stream_overflow -and $observation.drain) {
                $observation.parsed_body = ConvertFrom-DiagExitBody -Text $observation.stdout -Case $case
            }
            $observation.pass = $observation.exit_confirmed -and $observation.drain -and
                -not $observation.timeout -and -not $observation.cancel -and
                -not $observation.stream_overflow -and $observation.stderr_bytes -eq 0 -and
                $null -ne $observation.parsed_body -and $observation.actual_exit -eq $case.expected_outer
            $observation.reason = 'CASE_MISMATCH'
            if ($observation.pass) { $observation.reason = 'MATCH' }
            if ($observation.timeout) { $observation.reason = 'TIMEOUT' }
            if ($observation.stream_overflow) { $observation.reason = 'STREAM_CAP' }
        }
        catch {
            $runtimeError = $true
            $observation.cancel = $true
            $observation.reason = 'RUNTIME_UNKNOWN'
            $stopReason = 'RUNTIME_UNKNOWN'
            # No raw exception text/type, stderr or environment values escape.
        }
        finally {
            # On every abnormal route confirm the owned process exit before any
            # next case. One kill maximum; cleanup is bounded by one 3s deadline.
            $cleanupDeadline = $clock.ElapsedMilliseconds + $stopLimitMs
            if ($stopPhase) { $cleanupDeadline = $phaseDeadline }
            try {
                if ($observation.started) {
                    if (-not $process.HasExited -and -not $observation.kill_attempted) {
                        $observation.kill_attempted = $true
                        $process.Kill()
                    }
                    while ($clock.ElapsedMilliseconds -lt $cleanupDeadline) {
                        if ($process.HasExited) {
                            $observation.exit_confirmed = $true
                            $observation.actual_exit = $process.ExitCode
                        }
                        foreach ($stream in $streams) {
                            if (-not $stream.eof -and $stream.pending.IsCompleted) {
                                $read = $stream.pending.GetAwaiter().GetResult()
                                if ($read -eq 0) { $stream.eof = $true }
                                else {
                                    $chunk = [string]::new($stream.buffer, 0, $read)
                                    $bytes = [Text.Encoding]::UTF8.GetByteCount($chunk)
                                    if ($stream.bytes + $bytes -le $streamCap) {
                                        if ($stream -eq $streams[0]) { $null = $stream.text.Append($chunk) }
                                        $stream.bytes += $bytes
                                    }
                                    else { $stream.overflow = $true; $stream.bytes = $streamCap + 1 }
                                    $stream.pending = $stream.reader.ReadAsync($stream.buffer, 0, $stream.buffer.Length)
                                }
                            }
                        }
                        if ($streams.Count -eq 2) {
                            $observation.stdout_drained = $streams[0].eof
                            $observation.stderr_drained = $streams[1].eof
                            $observation.drain = $streams[0].eof -and $streams[1].eof
                        }
                        if ($observation.exit_confirmed -and $observation.drain) { break }
                        [Threading.Thread]::Sleep($pollMs)
                    }
                    if ($process.HasExited) {
                        $observation.exit_confirmed = $true
                        $observation.actual_exit = $process.ExitCode
                    }
                }
            }
            catch { $runtimeError = $true; $observation.cancel = $true; $stopReason = 'RUNTIME_UNKNOWN' }
            if ($streams.Count -eq 2) {
                $observation.stdout = $streams[0].text.ToString()
                $observation.stdout_bytes = $streams[0].bytes
                $observation.stderr_bytes = $streams[1].bytes
                $observation.stream_overflow = $streams[0].overflow -or $streams[1].overflow
            }
            if ($observation.started -and -not $observation.exit_confirmed) {
                $stopReason = 'EXIT_UNCONFIRMED'
                $observation.reason = 'EXIT_UNCONFIRMED'
            }
            elseif ($observation.started -and -not $observation.drain) {
                $stopReason = 'DRAIN_UNCONFIRMED'
                $observation.reason = 'DRAIN_UNCONFIRMED'
            }
            elseif ($runtimeError) { $observation.reason = 'RUNTIME_UNKNOWN' }
            if ($runtimeError -or $observation.kill_attempted -or
                -not $observation.exit_confirmed -or -not $observation.drain) {
                $observation.pass = $false
            }
            try { if ($null -ne $process) { $process.Dispose() } }
            catch {
                $observation.pass = $false
                $observation.cancel = $true
                $observation.reason = 'RUNTIME_UNKNOWN'
                $stopReason = 'RUNTIME_UNKNOWN'
            }
            $clock.Stop()
        }
        if ($observation.exit_confirmed) { $exitConfirmedCount++ }
        # Expected UNKNOWN cases are matches. A safely drained/exited mismatch
        # remains FAIL while the finite matrix continues; runtime/lifecycle
        # uncertainty stops all remaining starts above, without retry.
    }

    $passed = 0
    foreach ($observation in $observations) { if ($observation.pass) { $passed++ } }
    $status = 'FAIL'
    if ($stopReason -cne 'NONE') { $status = 'STOPPED' }
    if ($plan.Count -eq 9 -and $attemptedCount -eq 9 -and $startedCount -eq 9 -and
        $exitConfirmedCount -eq 9 -and $passed -eq 9 -and $stopReason -ceq 'NONE') { $status = 'PASS' }
    [pscustomobject][ordered]@{
        status = $status
        stop_reason = $stopReason
        planned_count = 9
        attempted_count = $attemptedCount
        started_count = $startedCount
        exit_confirmed_count = $exitConfirmedCount
        passed_count = $passed
        environment_allowlist = $environmentAllowlist
        environment_policy = 'ONLY_NONEMPTY_PARENT_VALUES_FOR_ALLOWLIST'
        run_limit_ms = $runLimitMs
        stop_limit_ms = $stopLimitMs
        stream_cap_bytes = $streamCap
        poll_ms = $pollMs
        cases = $observations.ToArray()
    }
}
