# PREPARATION ONLY: existing08 review and exact PM activation required.
# Five fixed requests, each max1. No claim reset, resource mutation or retries.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation'
$packet=$root+'/.orchestration/reports/BACKEND-OCR-001-03-readiness-connection-20261018-01'
$docker='C:/Program Files/Docker/Docker/resources/bin/docker.exe'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$claim=$packet+'/connection.claim'
$receipt=$packet+'/connection-result.json'

function Invoke-OneFixedRead {
    param($Record, [string]$Exe, [string[]]$Arguments, [bool]$LocalDocker)
    $p=$null; $clock=[Diagnostics.Stopwatch]::new()
    $outText=''; $errText=''; $failed=$false
    $outBuffer=[char[]]::new(512); $errBuffer=[char[]]::new(512)
    try {
        $start=[Diagnostics.ProcessStartInfo]::new()
        $start.FileName=$Exe; $start.WorkingDirectory=$root
        $start.UseShellExecute=$false; $start.CreateNoWindow=$true
        $start.RedirectStandardOutput=$true; $start.RedirectStandardError=$true
        foreach ($arg in $Arguments) { $start.ArgumentList.Add($arg) }
        if ($LocalDocker) {
            # Child-only local endpoint selection; never contact configured remote context.
            foreach ($key in @('DOCKER_TLS','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH')) {
                if (-not [string]::IsNullOrEmpty($start.Environment[$key])) { throw 'LOCAL_PIPE_TLS_OVERRIDE_STOP' }
            }
            $null=$start.Environment.Remove('DOCKER_CONTEXT')
            $start.Environment['DOCKER_HOST']='npipe:////./pipe/docker_engine'
        }
        $p=[Diagnostics.Process]::new(); $p.StartInfo=$start
        $Record.attempted=1; $clock.Start()
        if (-not $p.Start()) { throw 'START_NOT_CONFIRMED' }
        $Record.started=$true
        $outTask=$p.StandardOutput.ReadAsync($outBuffer,0,512)
        $errTask=$p.StandardError.ReadAsync($errBuffer,0,512)
        $outEof=$false; $errEof=$false
        while ($true) {
            if (-not $outEof -and $outTask.IsCompleted) {
                $n=$outTask.GetAwaiter().GetResult()
                $Record.stdout_chars_capped=[Math]::Min(4097,$Record.stdout_chars_capped+$n)
                if ($Record.stdout_chars_capped -le 4096 -and $n -gt 0) { $outText += [string]::new($outBuffer,0,$n) }
                [Array]::Clear($outBuffer,0,512)
                if ($n -eq 0) { $outEof=$true } else { $outTask=$p.StandardOutput.ReadAsync($outBuffer,0,512) }
            }
            if (-not $errEof -and $errTask.IsCompleted) {
                $n=$errTask.GetAwaiter().GetResult()
                $Record.stderr_chars_capped=[Math]::Min(4097,$Record.stderr_chars_capped+$n)
                if ($Record.stderr_chars_capped -le 4096 -and $n -gt 0) { $errText += [string]::new($errBuffer,0,$n) }
                [Array]::Clear($errBuffer,0,512)
                if ($n -eq 0) { $errEof=$true } else { $errTask=$p.StandardError.ReadAsync($errBuffer,0,512) }
            }
            $Record.parent_exit_confirmed=$p.HasExited
            $Record.streams_drained=$outEof -and $errEof
            if ($Record.stdout_chars_capped -gt 4096 -or $Record.stderr_chars_capped -gt 4096) { $Record.output_limit=$true; break }
            if ($Record.parent_exit_confirmed -and $Record.streams_drained) { break }
            if ($clock.ElapsedMilliseconds -ge 30000) { $Record.timed_out=$true; break }
            [Threading.Thread]::Sleep(10)
        }
    }
    catch { $failed=$true }
    finally {
        if ($null -ne $p -and $Record.started) {
            try {
                if (-not $p.HasExited) { $Record.cancel_requests=1; $p.Kill() }
                $Record.parent_exit_confirmed=$p.WaitForExit(3000)
                if ($Record.parent_exit_confirmed) { $Record.native_exit=$p.ExitCode }
            }
            catch { $Record.cleanup_failed=$true; $Record.parent_exit_confirmed=$false; $Record.native_exit=$null }
        }
        if ($null -ne $p) { try { $p.Dispose() } catch { $Record.cleanup_failed=$true } }
        try { $clock.Stop(); $Record.elapsed_ms=$clock.ElapsedMilliseconds } catch { $Record.cleanup_failed=$true }
        [Array]::Clear($outBuffer,0,512); [Array]::Clear($errBuffer,0,512)
    }
    # Pure mapping happens only after the complete finally/owned-parent cleanup block.
    $capture=@{
        request=$Record.request;attempted=$Record.attempted;started=$Record.started;native_exit=$Record.native_exit
        parent_exit_confirmed=$Record.parent_exit_confirmed;streams_drained=$Record.streams_drained
        timed_out=$Record.timed_out;output_limit=$Record.output_limit;cancel_requests=$Record.cancel_requests
        cleanup_failed=$Record.cleanup_failed;stdout_chars_capped=$Record.stdout_chars_capped
        stderr_chars_capped=$Record.stderr_chars_capped;failed=$failed;finalized=$true;stdout=$outText;stderr=$errText
    }
    $final=Resolve-FixedReadinessCapture -Capture $capture -ExpectedRequest $Record.request
    $Record.completed=$final.completed
    $Record.classification=$final.classification
    $Record.error_annotation=$final.error_annotation
    $outText=$null; $errText=$null; $capture=$null
    return $final.may_continue
}

$requests=@(foreach ($id in @('R1','R2','R3','R4','R5')) {
    [ordered]@{request=$id;attempted=0;started=$false;completed=$false;native_exit=$null
        parent_exit_confirmed=$false;streams_drained=$false;timed_out=$false;output_limit=$false
        cancel_requests=0;cleanup_failed=$false;stdout_chars_capped=0;stderr_chars_capped=0;elapsed_ms=0
        descendant_termination='UNKNOWN';classification=[ordered]@{request=$id;status='NOT_RUN';code='UNREACHED'}
        error_annotation=$null}
})
$result=[ordered]@{stage='connection-readiness';status='STOP_NO_START';claim_created=$false
    observation_utc=$null;docker_target='LOCAL_NAMED_PIPE_REQUESTED';requests=$requests;wrapper_exit=4}
try {
    if ($PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh) { throw 'FIXED_EXISTING_PS7_REQUIRED' }
    if ($PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $packet) { throw 'FIXED_PACKET_PATH_REQUIRED' }
    if ((Test-Path -LiteralPath $claim) -or (Test-Path -LiteralPath $receipt)) { throw 'EXISTING_CYCLE_PRESERVE_STOP' }
    $pins=[ordered]@{
        $docker='60028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599'
        $pwsh='362a356ce7f0940ec74f73a8fc2c990a2cc24a38a11c90bbd8eca947110ad139'
        ($packet+'/classify.ps1')='5aee285ce81e6e7f652f124a203b83bd485ac885370e78c2220d484f9b13b6d0'
        ($packet+'/read-port5434.ps1')='b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a'
        ($packet+'/classify-observed-error.ps1')='771e23474a1938704ac74e96267cadf8d76468d10b6903281d8caf00bbf0fb10'
        ($packet+'/integrate-capture.ps1')='24be40925929f7abb25e32e3b84fe94a9a01cf82d7063f3b655d6fa1734b64da'
    }
    foreach ($pin in $pins.GetEnumerator()) {
        $item=Get-Item -LiteralPath $pin.Key -Force
        if ($item.PSIsContainer -or (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0)) { throw 'PIN_BOUNDARY_CHANGED' }
        if ((Get-FileHash -LiteralPath $pin.Key -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.Value) { throw 'PIN_CHANGED_STOP' }
    }
    . ($packet+'/classify.ps1')
    . ($packet+'/classify-observed-error.ps1')
    . ($packet+'/integrate-capture.ps1')
    $requests=@(New-FixedConnectionRecords)
    $result.requests=$requests
    $claimStream=[IO.File]::Open($claim,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $result.claim_created=$true
    try {
        $bytes=[Text.Encoding]::UTF8.GetBytes('CONNECTION_20261018_MAX1_EACH_NO_RESET')
        $claimStream.Write($bytes,0,$bytes.Length); $claimStream.Flush($true)
    }
    finally { $claimStream.Dispose() }
    $result.observation_utc=[DateTime]::UtcNow.ToString('o')
    $vectors=@(
        @('info','--format','{{.ServerVersion}}|{{.OSType}}'),
        @('image','inspect','postgres:17-alpine','--format','{{.Id}}'),
        @('volume','inspect','qa-visual-proto-isolated-20261014_isolated_pgdata','--format','{{.Name}}'),
        @('network','inspect','qa-visual-proto-isolated-20261014_isolated_db','--format','{{.Name}}'),
        @('-NoLogo','-NoProfile','-NonInteractive','-File',($packet+'/read-port5434.ps1'))
    )
    $result.status='READS_COMPLETED'; $result.wrapper_exit=0
    for ($i=0; $i -lt 5; $i++) {
        $exe=if ($i -lt 4) {$docker} else {$pwsh}
        $mayContinue=Invoke-OneFixedRead -Record $requests[$i] -Exe $exe -Arguments $vectors[$i] -LocalDocker ($i -lt 4)
        if (-not $mayContinue) {
            $result.status='STOP_UNKNOWN_REMAINING_NOT_RUN'; $result.wrapper_exit=2; break
        }
    }
}
catch { $result.status='STOP_ERROR_NO_RETRY'; $result.wrapper_exit=4 }
$json=$result | ConvertTo-Json -Depth 10 -Compress
if ($result.claim_created) {
    try {
        $s=[IO.File]::Open($receipt,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
        try { $b=[Text.Encoding]::UTF8.GetBytes($json); $s.Write($b,0,$b.Length) } finally { $s.Dispose() }
    }
    catch { $result.status='STOP_RECEIPT_ERROR'; $result.wrapper_exit=4; $json=$result | ConvertTo-Json -Depth 10 -Compress }
}
Write-Output $json
Write-Output ('exit_code='+$result.wrapper_exit)
exit $result.wrapper_exit
