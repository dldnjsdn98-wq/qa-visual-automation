$ErrorActionPreference = 'Stop'
$taskRoot='C:/Dev/qa-visual-automation'
$area=$taskRoot+'/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01'
$evidence=$area+'/F1-pure-r1'
[void][IO.Directory]::CreateDirectory($evidence)
$utf8=[Text.UTF8Encoding]::new($false)
function Write-NewF1Json($path,$value) {
    $raw=$utf8.GetBytes(($value|ConvertTo-Json -Depth 30))
    $stream=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$stream.Write($raw,0,$raw.Length)}finally{$stream.Dispose()}
}
function Get-F1Pin($path) {
    [ordered]@{path=$path;bytes=(Get-Item -LiteralPath $path).Length;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$paths=@(
    $area+'/owned-supervisor-r1.ps1'
    $area+'/run-native-r1.ps1'
    $area+'/native-candidate-r1.json'
    $area+'/check-supervisor-r1.ps1'
    $area+'/run-check-r1.ps1'
    $taskRoot+'/worker/ocr/preparation_control_native_fixture.py'
    $taskRoot+'/worker/ocr/preparation_native_entry.py'
    $taskRoot+'/worker/ocr/preparation_windows_binding.py'
    $taskRoot+'/worker/ocr/preparation_control_os_provider.py'
    $area+'/run-native01.ps1'
    $area+'/native-candidate01.json'
    $taskRoot+'/.orchestration/handoffs/PM-native-fixture-F1-correction-20261030-01.md'
    $taskRoot+'/.orchestration/handoffs/REVIEW-OCR-001-08-control-native-fixture-preparation-20261030-01.md'
    $taskRoot+'/AGENTS.md'
)
$before=@()
for($index=0;$index -lt $paths.Count;$index++) {
    $pin=Get-F1Pin $paths[$index]
    $snapshot=$evidence+'/input-'+$index.ToString('00')+'.snapshot'
    [IO.File]::Copy($paths[$index],$snapshot,$false)
    $copy=Get-F1Pin $snapshot
    if($copy.sha256 -cne $pin.sha256 -or $copy.bytes -ne $pin.bytes){throw 'Input snapshot mismatch before launch'}
    $pin.snapshot=$snapshot
    $before+=$pin
}
if($before[5].sha256 -cne '4299a408ad31b386a69b5704993a7e5806b5214ae2419682129345ddbfeb1d0c' -or
   $before[9].sha256 -cne '556bb66c84cb53f4178bb4cb1c76d708e6bcfa67e816eb9e13f9406f0acdf84f' -or
   $before[10].sha256 -cne '52745fa6ab05e71e78a8c9e3ae93832867addc496e4da793919cdb1f17e579d6'){throw 'Accepted or historical candidate changed'}
$checkExecutable=[IO.Path]::Combine($PSHOME,'pwsh.exe')
$arguments=@('-NoProfile','-NonInteractive','-File',($area+'/check-supervisor-r1.ps1'))
Write-NewF1Json ($evidence+'/invocation01.json') ([ordered]@{
    purpose='F1-r1 new injected PowerShell supervisor checks only';attempt=1;maximum_attempts=2
    executable=$checkExecutable;executable_hash='UNKNOWN_NOT_READ';arguments=$arguments;cwd=$taskRoot;environment_changes=@{}
    runtime='Same PowerShell runtime as invoking tool via PSHOME; no fallback or failed-runtime substitution'
    inputs=$before;scope='Fake process/wait/evidence ports plus named parser/static/source hashes; native wrapper/default and Python/native fixture never executed'
    initial_wait_ms=20000;owned_poll_ms=1000;timeout='UNKNOWN owner retained, no overlap/retry/kill/input'
})
$stdout=$evidence+'/stdout-01.txt';$stderr=$evidence+'/stderr-01.txt'
. ($area+'/owned-supervisor-r1.ps1')
$persist=${function:Write-NewF1Json}.GetNewClosure()
$ports=[pscustomobject]@{
    Launch={Start-Process -FilePath $checkExecutable -ArgumentList $arguments -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr}.GetNewClosure()
    Pin={param($process)[pscustomobject]@{Process=$process;Pid=$process.Id;Handle=$process.Handle.ToInt64()}}.GetNewClosure()
    Wait={param($process,$ms)$process.WaitForExit($ms)}.GetNewClosure()
    Observe={param($process)$process.Refresh();[pscustomobject]@{HasExited=$process.HasExited;ExitCode=$process.ExitCode}}.GetNewClosure()
    Pause={param($ms)[Threading.Thread]::Sleep($ms)}.GetNewClosure()
    Dispose={param($process)$process.Dispose();$true}.GetNewClosure()
    Attempt={param($snapshot)& $persist ($evidence+'/attempt01.json') $snapshot}.GetNewClosure()
    LaunchError={param($snapshot)& $persist ($evidence+'/launch-error01.json') $snapshot}.GetNewClosure()
    Terminal={param($snapshot)& $persist ($evidence+'/owner-terminal01.json') $snapshot}.GetNewClosure()
}
$guard=Invoke-OwnedSupervisor $ports 20000 1000
$after=@($paths|ForEach-Object{Get-F1Pin $_})
$stable=$true
for($index=0;$index -lt $before.Count;$index++){
    if($before[$index].sha256 -cne $after[$index].sha256 -or $before[$index].bytes -ne $after[$index].bytes){$stable=$false}
}
$stdoutPin=Get-F1Pin $stdout;$stderrPin=Get-F1Pin $stderr
$checks=$null
if($stdoutPin.bytes -le 65536){$checks=[IO.File]::ReadAllText($stdout)|ConvertFrom-Json}
$pass=((Test-OwnedSupervisorEligible $guard) -and $stable -and $stderrPin.bytes -eq 0 -and
       $checks.tests -eq 10 -and $checks.failures -eq 0 -and @($checks.checks|Where-Object{$_.result -ne 'PASS'}).Count -eq 0)
Write-NewF1Json ($evidence+'/verification01.json') ([ordered]@{
    attempt=1;pass=$pass;tests=$checks.tests;failures=$checks.failures;checks=$checks;inputs_stable=$stable
    before=$before;after=$after;stdout=$stdoutPin;stderr=$stderrPin;owned=(Get-OwnedSupervisorSnapshot $guard)
    native_wrapper_executed=$false;fixture_created=$false;old_suites='NOT_RUN';host_death_guarantee=$false
    output='Actual redirected sizes/hashes; no hard redirect cap claimed'
})
[ordered]@{pass=$pass;tests=$checks.tests;failures=$checks.failures;inputs_stable=$stable;owned_lifetime=$guard.Lifetime;exit_code=$guard.ExitCode;dispose_confirmed=$guard.DisposeConfirmed}|ConvertTo-Json
Get-Content -LiteralPath $stdout
Get-Content -LiteralPath $stderr
if(-not $pass){throw 'F1-r1 check failed; no automatic retry'}
