# PREPARATION ONLY. Run only after existing08 review and exact PM activation.
# Requires existing PowerShell7; no install/fallback. Never delete/reset claim marker.
$ErrorActionPreference = 'Stop'
$packetRoot = 'C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-compose-config-20261017-01'
$projectRoot = 'C:/Dev/qa-visual-automation'
$cli = 'C:/Program Files/Docker/Docker/resources/bin/docker.exe'
$claim = $packetRoot + '/execution.claim'
$receipt = $packetRoot + '/result.json'
$process = $null
$claimed = $false
$monitorSucceeded = $false
$result = [ordered]@{
    stage='compose-config'; status='STOP_NO_START'; reason='PRECHECK_FAILED'
    claim_created=$false; start_attempts=0; started=$false; exit_code=$null
    parent_exit_confirmed=$false; streams_drained=$false
    timed_out=$false; output_limit=$false; cancel_requests=0
    cleanup_failed=$false
    stdout_chars_capped=0; stderr_chars_capped=0
    elapsed_ms=0; diagnostics='RAW_OUTPUT_SUPPRESSED'
    descendant_termination='UNKNOWN'; wrapper_exit=4
}
$clock = [Diagnostics.Stopwatch]::new()
try {
    if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'EXISTING_PS7_REQUIRED' }
    if ($PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $packetRoot) { throw 'FIXED_PACKET_PATH_REQUIRED' }
    if (Test-Path -LiteralPath $claim) { throw 'ALREADY_CLAIMED_NO_RETRY' }
    if (Test-Path -LiteralPath $receipt) { throw 'EXISTING_RECEIPT_PRESERVE' }
    $pins = [ordered]@{
        'C:/Program Files/Docker/Docker/resources/bin/docker.exe'='60028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599'
        'C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose.json'='540f19115b88a7c8cddf61a0482130bc291cdc2e21e4af1163cf26cc6e2e4ae7'
        'C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose-inputs.env.example'='468829a9d28f234b97ecccd4e68a52dfa6fa0a557223a5861ec4f31685fbc87b'
    }
    foreach ($pin in $pins.GetEnumerator()) {
        $item = Get-Item -LiteralPath $pin.Key -Force
        if ($item.PSIsContainer -or (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)) { throw 'INPUT_BOUNDARY_CHANGED' }
        if ((Get-FileHash -LiteralPath $pin.Key -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.Value) { throw 'INPUT_PIN_CHANGED' }
    }
    $start = [Diagnostics.ProcessStartInfo]::new()
    $start.FileName = $cli
    $start.WorkingDirectory = $projectRoot
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    foreach ($argument in @('compose', '--project-directory', 'C:/Dev/qa-visual-automation/backend/dev/isolated-db', '--env-file', 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose-inputs.env.example', '--project-name', 'qa-visual-proto-isolated-20261014', '--file', 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/compose.json', 'config', '--quiet')) {
        $start.ArgumentList.Add($argument)
    }
    # Only child environment changes. Parent value/presence is never read or changed.
    $start.Environment['QA_ISOLATED_DB_PASSWORD'] = 'synthetic-config-validation-only'
    $claimStream = [IO.File]::Open($claim, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
    $claimed = $true
    $result.claim_created = $true
    try {
        $claimBytes = [Text.Encoding]::UTF8.GetBytes('CLAIMED_MAX1_NO_RESET')
        $claimStream.Write($claimBytes, 0, $claimBytes.Length)
        $claimStream.Flush($true)
    }
    finally { $claimStream.Dispose() }
    $process = [Diagnostics.Process]::new()
    $process.StartInfo = $start
    $result.start_attempts = 1
    $clock.Start()
    if (-not $process.Start()) { throw 'OWNED_CHILD_NOT_STARTED' }
    $result.started = $true
    $outBuffer = [char[]]::new(512)
    $errBuffer = [char[]]::new(512)
    $outTask = $process.StandardOutput.ReadAsync($outBuffer, 0, 512)
    $errTask = $process.StandardError.ReadAsync($errBuffer, 0, 512)
    $outEof = $false
    $errEof = $false
    while ($true) {
        if (-not $outEof -and $outTask.IsCompleted) {
            $count = $outTask.GetAwaiter().GetResult()
            $result.stdout_chars_capped = [Math]::Min(4097, $result.stdout_chars_capped + $count)
            [Array]::Clear($outBuffer, 0, 512)
            if ($count -eq 0) { $outEof = $true }
            else { $outTask = $process.StandardOutput.ReadAsync($outBuffer, 0, 512) }
        }
        if (-not $errEof -and $errTask.IsCompleted) {
            $count = $errTask.GetAwaiter().GetResult()
            $result.stderr_chars_capped = [Math]::Min(4097, $result.stderr_chars_capped + $count)
            [Array]::Clear($errBuffer, 0, 512)
            if ($count -eq 0) { $errEof = $true }
            else { $errTask = $process.StandardError.ReadAsync($errBuffer, 0, 512) }
        }
        $result.parent_exit_confirmed = $process.HasExited
        $result.streams_drained = $outEof -and $errEof
        if ($result.stdout_chars_capped -gt 4096 -or $result.stderr_chars_capped -gt 4096) {
            $result.output_limit = $true
            break
        }
        if ($result.parent_exit_confirmed -and $result.streams_drained) { break }
        if ($clock.ElapsedMilliseconds -ge 30000) { $result.timed_out = $true; break }
        [Threading.Thread]::Sleep(10)
    }
    $result.reason = 'CLI_NONZERO_OR_INCOMPLETE'
    $result.status = 'STOP'
    $result.wrapper_exit = 2
    if ($result.parent_exit_confirmed) { $result.exit_code = $process.ExitCode }
    if ($result.parent_exit_confirmed -and $result.streams_drained -and -not $result.timed_out -and -not $result.output_limit -and $result.exit_code -eq 0) {
        $monitorSucceeded = $true
    }
}
catch {
    # Never relay exception messages, raw stdout/stderr, environment or credentials.
    $monitorSucceeded = $false
    $result.reason = 'PRECHECK_OR_OWNED_CHILD_ERROR'
    if ($claimed) { $result.status = 'STOP_CLAIMED_NO_RETRY' }
    $result.wrapper_exit = 4
}
finally {
    if ($null -ne $process -and $result.started) {
        try {
            if (-not $process.HasExited) {
                $result.cancel_requests = 1
                $process.Kill() # Only owned parent; no process scan/tree kill or retry.
            }
            $result.parent_exit_confirmed = $process.WaitForExit(3000)
            if ($result.parent_exit_confirmed) { $result.exit_code = $process.ExitCode }
        }
        catch {
            $result.cleanup_failed = $true
            $result.parent_exit_confirmed = $false
            $result.exit_code = $null
        }
    }
    if ($null -ne $process) {
        try { $process.Dispose() }
        catch { $result.cleanup_failed = $true }
    }
    try {
        $clock.Stop()
        $result.elapsed_ms = $clock.ElapsedMilliseconds
    }
    catch { $result.cleanup_failed = $true; $result.elapsed_ms = $null }
}
# Authoritative verdict only after guarded cleanup; no prior STOP is promoted.
if ($result.cleanup_failed) {
    $result.status = 'STOP_CLEANUP_ERROR'
    $result.reason = 'OWNED_CHILD_FINALIZATION_ERROR'
    $result.wrapper_exit = 4
}
elseif ($monitorSucceeded -and $result.wrapper_exit -eq 2 -and $result.parent_exit_confirmed -and $result.streams_drained -and -not $result.timed_out -and -not $result.output_limit -and $result.exit_code -eq 0) {
    $result.status = 'CONFIG_VALIDATED'
    $result.reason = 'EXACT_CONFIG_QUIET_EXIT0'
    $result.wrapper_exit = 0
}
$json = $result | ConvertTo-Json -Compress
if ($claimed) {
    try {
        $receiptStream = [IO.File]::Open($receipt, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try {
            $receiptBytes = [Text.Encoding]::UTF8.GetBytes($json)
            $receiptStream.Write($receiptBytes, 0, $receiptBytes.Length)
        }
        finally { $receiptStream.Dispose() }
    }
    catch {
        $result.status = 'STOP_EVIDENCE_WRITE_FAILED'
        $result.wrapper_exit = 4
        $json = $result | ConvertTo-Json -Compress
    }
}
Write-Output $json
Write-Output ('exit_code=' + $result.wrapper_exit)
exit $result.wrapper_exit
