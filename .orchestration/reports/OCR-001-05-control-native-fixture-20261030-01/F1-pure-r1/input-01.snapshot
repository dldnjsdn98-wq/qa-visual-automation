param([switch]$ActivateNativeFixture)
$ErrorActionPreference = 'Stop'
if (-not $ActivateNativeFixture) {
    Write-Output '{"status":"NATIVE_DISABLED","execute":false,"authority":false}'
    return
}
# Source preparation only. This switch is an effect opt-in, not authorization.
# PM must separately activate this exact reviewed candidate before invocation.
$taskRoot = 'C:/Dev/qa-visual-automation'
$evidenceRoot = $taskRoot + '/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01'
$fixturePath = $evidenceRoot + '/fixture.md'
$missingPath = $evidenceRoot + '/missing-fixture.md'
$manifestPath = $evidenceRoot + '/native-candidate-r1.json'
$utf8 = [Text.UTF8Encoding]::new($false)
function Write-NewJson($path, $value) {
    $bytes = $utf8.GetBytes(($value | ConvertTo-Json -Depth 30))
    $stream = [IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try { $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
}
function Pin($path) {
    $item = Get-Item -LiteralPath $path
    [ordered]@{path=$path; bytes=$item.Length; sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
# Exact finite metadata/source reads, never recursive discovery or ACL changes.
foreach ($path in @('C:/','C:/Dev',$taskRoot,($taskRoot+'/.orchestration'),($taskRoot+'/.orchestration/reports'),$evidenceRoot)) {
    $item = Get-Item -Force -LiteralPath $path
    if (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Noncanonical report ancestor; no launch' }
}
$manifest = [IO.File]::ReadAllText($manifestPath) | ConvertFrom-Json
if ($manifest.status -ne 'PREPARED_NOT_AUTHORIZED' -or $manifest.fixture.path -cne $fixturePath -or $manifest.negative.path -cne $missingPath) { throw 'Candidate scope mismatch' }
$inputPaths = @(
    $taskRoot + '/worker/ocr/preparation_control_native_fixture.py'
    $taskRoot + '/worker/ocr/preparation_native_entry.py'
    $taskRoot + '/worker/ocr/preparation_windows_binding.py'
    $taskRoot + '/worker/ocr/preparation_control_os_provider.py'
    $evidenceRoot + '/run-native-r1.ps1'
    $evidenceRoot + '/owned-supervisor-r1.ps1'
)
if ($manifest.inputs.Count -ne $inputPaths.Count) { throw 'Exact candidate inputs required' }
$before = @()
for ($index=0; $index -lt $inputPaths.Count; $index++) {
    $path = $inputPaths[$index]
    if ($manifest.inputs[$index].path -cne $path) { throw 'Candidate input path mismatch' }
    $pin = Pin $path
    if ($pin.bytes -ne $manifest.inputs[$index].bytes -or $pin.sha256 -cne $manifest.inputs[$index].sha256) { throw 'Candidate pin mismatch' }
    $before += $pin
}
$body = [Convert]::FromBase64String($manifest.fixture.base64)
$bodySha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($body)).ToLowerInvariant()
if ($body.Length -ne $manifest.fixture.bytes -or $bodySha -cne $manifest.fixture.sha256) { throw 'Fixture bytes mismatch' }
# Exclusive creation only; no overwrite/delete, no creation or read of negative.
$fixtureStream = [IO.File]::Open($fixturePath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try { $fixtureStream.Write($body,0,$body.Length); $fixtureStream.Flush($true) } finally { $fixtureStream.Dispose() }
$exe = $taskRoot + '/.venv/Scripts/python.exe'
$arguments = @('-I','-S','-B',($taskRoot+'/worker/ocr/preparation_control_native_fixture.py'),'--native-benign-fixture-v1')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONPATH = ''
$env:PYTHONHOME = ''
Write-NewJson ($evidenceRoot+'/native-invocation-r1.json') ([ordered]@{
    purpose='benign control provider fixture ABI only'; attempt=1; proposed_count=1; cycle_maximum=2
    command=$exe; arguments=$arguments; cwd=$taskRoot; inputs=$before; manifest=(Pin $manifestPath)
    environment=[ordered]@{PYTHONDONTWRITEBYTECODE='1';PYTHONPATH='';PYTHONHOME=''}
    fixture=(Pin $fixturePath); negative=$missingPath; interpreter_sha256='UNKNOWN_NOT_READ'
    timeout_ms=10000; termination='No input/kill; UNKNOWN retains same returned Process in noninteractive parent until owned exit; timed-out/evidence-failed outcomes cannot qualify'
})
$stdout = $evidenceRoot+'/native-stdout-r1.txt'
$stderr = $evidenceRoot+'/native-stderr-r1.txt'
. ($evidenceRoot+'/owned-supervisor-r1.ps1')
$writeJson = ${function:Write-NewJson}.GetNewClosure()
$ports = [pscustomobject]@{
    Launch = { Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr }.GetNewClosure()
    Pin = { param($process) [pscustomobject]@{Process=$process;Pid=$process.Id;Handle=$process.Handle.ToInt64()} }.GetNewClosure()
    Wait = { param($process,$milliseconds) $process.WaitForExit($milliseconds) }.GetNewClosure()
    Observe = { param($process) $process.Refresh(); [pscustomobject]@{HasExited=$process.HasExited;ExitCode=$process.ExitCode} }.GetNewClosure()
    Pause = { param($milliseconds) [Threading.Thread]::Sleep($milliseconds) }.GetNewClosure()
    Dispose = { param($process) $process.Dispose(); $true }.GetNewClosure()
    Attempt = { param($snapshot) & $writeJson ($evidenceRoot+'/native-attempt-r1.json') $snapshot }.GetNewClosure()
    LaunchError = { param($snapshot) & $writeJson ($evidenceRoot+'/native-launch-error-r1.json') $snapshot }.GetNewClosure()
    Terminal = { param($snapshot) & $writeJson ($evidenceRoot+'/native-owner-terminal-r1.json') $snapshot }.GetNewClosure()
}
# Returns only after exact returned Process exit; evidence/input cannot release
# an unknown owner. App must retain this same noninteractive parent session.
$guard = Invoke-OwnedSupervisor -Ports $ports -InitialWaitMilliseconds 10000 -PollMilliseconds 1000
$code = $guard.ExitCode
$ownerEligible = Test-OwnedSupervisorEligible $guard
$after = @($inputPaths | ForEach-Object { Pin $_ })
$stable = $true
for ($index=0; $index -lt $before.Count; $index++) {
    if ($before[$index].sha256 -cne $after[$index].sha256 -or $before[$index].bytes -ne $after[$index].bytes) { $stable = $false }
}
$stdoutPin, $stderrPin = (Pin $stdout), (Pin $stderr)
$fixtureAfter = Pin $fixturePath
$parsed = $null
$parseError = $null
if ($stdoutPin.bytes -le 32768 -and $stderrPin.bytes -le 8192) {
    try { $parsed = [IO.File]::ReadAllText($stdout) | ConvertFrom-Json } catch { $parseError = $_.Exception.GetType().Name }
} else { $parseError = 'OutputLimit' }
$match = ($ownerEligible -and $code -eq 0 -and $stable -and $stderrPin.bytes -eq 0 -and $null -ne $parsed -and
    $parsed.origin -ceq 'EXPLICIT_WINDOWS_CTYPES_CHILD_UNQUALIFIED' -and $parsed.result.mapping_match -eq $true -and
    $parsed.binding.target -ceq 'kernel32.dll' -and $parsed.binding.use_last_error -eq $true -and
    $parsed.result.positive.closed -eq $true -and $parsed.result.negative.expected_file_not_found -eq $true -and
    $parsed.result.negative.winerror -eq 2 -and
    $parsed.result.negative.close_attempted -eq $false -and $parsed.result.unresolved_leases -eq 1 -and
    $parsed.result.native_status -ceq 'NOT_READY' -and $parsed.result.authority -eq $false -and
    $fixtureAfter.sha256 -ceq $bodySha)
Write-NewJson ($evidenceRoot+'/native-verification-r1.json') ([ordered]@{
    observed_fixture_mapping_only=$match; native_status='NOT_READY';authority=$false;execute=$false
    before=$before;after=$after;inputs_stable=$stable;fixture_after=$fixtureAfter
    stdout=$stdoutPin;stderr=$stderrPin;parsed=$parsed;parse_error=$parseError
    process_handle_disposed=$guard.DisposeConfirmed; owner_guard_eligible=$ownerEligible; owner_guard=(Get-OwnedSupervisorSnapshot $guard); child_positive_closure=$(if($null -ne $parsed){$parsed.result.positive.closed}else{$null})
    negative_provider_uncertainty_retained=$true;output_capture='Redirect is not hard-capped; bounded parse after actual size checks'
})
[ordered]@{observed_fixture_mapping_only=$match;native_status='NOT_READY';authority=$false} | ConvertTo-Json
if (-not $match) { throw 'Fixture observation mismatch; evidence retained, no retry' }
