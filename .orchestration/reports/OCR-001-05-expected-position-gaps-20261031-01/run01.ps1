$ErrorActionPreference='Stop'
$taskRoot='C:/Dev/qa-visual-automation'
$area=$taskRoot+'/.orchestration/reports/OCR-001-05-expected-position-gaps-20261031-01'
$supervisor=$taskRoot+'/.orchestration/reports/OCR-001-05-control-native-fixture-20261030-01/owned-supervisor-r1.ps1'
$utf8=[Text.UTF8Encoding]::new($false)
function Write-NewJson($path,$value) {
    $bytes=$utf8.GetBytes(($value|ConvertTo-Json -Depth 30))
    $stream=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$stream.Write($bytes,0,$bytes.Length)}finally{$stream.Dispose()}
}
function Pin($path) {
    [ordered]@{path=$path;bytes=(Get-Item -LiteralPath $path).Length;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$relativePaths=@('worker/ocr/schemas/v1/expected-snapshot.schema.json','worker/verification/adapter.py',
    'tests/ocr/test_expected_position_gaps.py','worker/ocr/schemas/__init__.py','worker/ocr/validation.py',
    'worker/verification/assignment.py','worker/verification/levenshtein.py','worker/verification/normalization.py',
    'worker/ocr/errors.py','worker/ocr/schemas/v1/verification-adapter-output.schema.json',
    'worker/ocr/schemas/v1/verification-config.schema.json','worker/ocr/schemas/v1/canonical-regions.schema.json',
    'docs/architecture/phase-3-ocr-contract.md','AGENTS.md','pyproject.toml','.venv/pyvenv.cfg')
$paths=@($relativePaths|ForEach-Object{$taskRoot+'/'+$_})+@($supervisor,($area+'/run01.ps1'))
$before=@()
for($index=0;$index -lt $paths.Count;$index++) {
    $pin=Pin $paths[$index]
    $snapshot=$area+'/input-'+$index.ToString('00')+'.snapshot'
    [IO.File]::Copy($paths[$index],$snapshot,$false)
    $copy=Pin $snapshot
    if($copy.sha256 -cne $pin.sha256 -or $copy.bytes -ne $pin.bytes){throw 'Snapshot mismatch before test launch'}
    $pin.snapshot=$snapshot;$before+=$pin
}
if($before[16].sha256 -cne 'bf866d245f5fb775da610e4fbf37083c30b73bed61fbbbbaf4dfa023e148bb33'){throw 'Accepted process supervisor changed; no launch'}
$executable=$taskRoot+'/.venv/Scripts/python.exe'
$junitArgument='--junitxml='+$area+'/pytest-01.xml'
$arguments=@('-B','-m','pytest','-q','-rs','-p','no:cacheprovider','--noconftest','--maxfail=1','tests/ocr/test_expected_position_gaps.py',$junitArgument)
Write-NewJson ($area+'/invocation01.json') ([ordered]@{
    purpose='OCR-001 nonnegative expected-position gaps contract correction';attempt=1;cycle_maximum=2
    executable=$executable;executable_sha256='UNKNOWN_NOT_READ';arguments=$arguments;cwd=$taskRoot
    environment=[ordered]@{PYTEST_DISABLE_PLUGIN_AUTOLOAD='1';PYTHONDONTWRITEBYTECODE='1';PYTEST_ADDOPTS='';PYTEST_PLUGINS=''}
    environment_observation='Saved project pyvenv.cfg3.12.10/include-system-site-packages=false, Python metadata present274424bytes; no runtime import/version/native probe'
    prior_blockage='No unresolved startup/permission failure known for this exact project pytest path; last source/pure project pytest18 PASS2026-10-30. Native/model/cache/Frontend EPERM lanes remain separate and are not retried.'
    scope='Only new public verify_execute pure suite; no old suite/model/DB/HTTP/native OCR; plugin/cache/conftest/bytecode disabled'
    inputs=$before;initial_owned_wait_ms=20000;later_owned_poll_ms=1000
})
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1';$env:PYTHONDONTWRITEBYTECODE='1';$env:PYTEST_ADDOPTS='';$env:PYTEST_PLUGINS=''
$stdout=$area+'/stdout-01.txt';$stderr=$area+'/stderr-01.txt'
. $supervisor
$persist=${function:Write-NewJson}.GetNewClosure()
$ports=[pscustomobject]@{
    Launch={Start-Process -FilePath $executable -ArgumentList $arguments -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr}.GetNewClosure()
    Pin={param($process)[pscustomobject]@{Process=$process;Pid=$process.Id;Handle=$process.Handle.ToInt64()}}.GetNewClosure()
    Wait={param($process,$ms)$process.WaitForExit($ms)}.GetNewClosure()
    Observe={param($process)$process.Refresh();[pscustomobject]@{HasExited=$process.HasExited;ExitCode=$process.ExitCode}}.GetNewClosure()
    Pause={param($ms)[Threading.Thread]::Sleep($ms)}.GetNewClosure()
    Dispose={param($process)$process.Dispose();$true}.GetNewClosure()
    Attempt={param($snapshot)& $persist ($area+'/attempt01.json') $snapshot}.GetNewClosure()
    LaunchError={param($snapshot)& $persist ($area+'/launch-error01.json') $snapshot}.GetNewClosure()
    Terminal={param($snapshot)& $persist ($area+'/owner-terminal01.json') $snapshot}.GetNewClosure()
}
$guard=Invoke-OwnedSupervisor $ports 20000 1000
$after=@($paths|ForEach-Object{Pin $_});$stable=$true
for($index=0;$index -lt $before.Count;$index++) {
    if($before[$index].sha256 -cne $after[$index].sha256 -or $before[$index].bytes -ne $after[$index].bytes){$stable=$false}
}
$xmlPin=Pin ($area+'/pytest-01.xml');$stdoutPin=Pin $stdout;$stderrPin=Pin $stderr
$xml=[xml][IO.File]::ReadAllText($area+'/pytest-01.xml');$suite=$xml.testsuites.testsuite
$pass=((Test-OwnedSupervisorEligible $guard) -and $stable -and [int]$suite.tests -gt 0 -and
       [int]$suite.failures -eq 0 -and [int]$suite.errors -eq 0 -and [int]$suite.skipped -eq 0)
Write-NewJson ($area+'/verification01.json') ([ordered]@{
    attempt=1;pass=$pass;inputs_stable=$stable;tests=[int]$suite.tests;failures=[int]$suite.failures;errors=[int]$suite.errors;skipped=[int]$suite.skipped;xml_seconds=$suite.time
    before=$before;after=$after;xml=$xmlPin;stdout=$stdoutPin;stderr=$stderrPin;owned=(Get-OwnedSupervisorSnapshot $guard)
    output='Actual redirected sizes/hashes only, not a hard output cap';native='NOT_RUN';DB_HTTP='NOT_RUN';old_suites='NOT_RUN'
})
[ordered]@{pass=$pass;inputs_stable=$stable;tests=[int]$suite.tests;failures=[int]$suite.failures;errors=[int]$suite.errors;skipped=[int]$suite.skipped;exit_code=$guard.ExitCode;owned_lifetime=$guard.Lifetime}|ConvertTo-Json
Get-Content -LiteralPath $stdout
Get-Content -LiteralPath $stderr
if(-not $pass){throw 'Focused expected-position cycle failed; preserve first attempt before any correction'}
