$ErrorActionPreference = 'Stop'
$taskRoot = 'C:/Dev/qa-visual-automation'
$evidenceRoot = $taskRoot + '/.orchestration/reports/OCR-001-05-preparation-control-reader-20261030-01'
$utf8 = [Text.UTF8Encoding]::new($false)
function Write-NewJson($path, $value) {
    $bytes = $utf8.GetBytes(($value | ConvertTo-Json -Depth 30))
    $stream = [IO.File]::Open($path, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose() }
}
function Pin($path) {
    $file = Get-Item -LiteralPath $path
    [ordered]@{path=$path; bytes=$file.Length; sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$inputPaths = @(
    $taskRoot + '/worker/ocr/preparation_control_reader.py'
    $taskRoot + '/tests/ocr/test_preparation_control_reader.py'
    $taskRoot + '/worker/ocr/preparation_native_entry.py'
    $taskRoot + '/.orchestration/handoffs/PM-ocr-control-reader-implementation-20261030-01.md'
    $taskRoot + '/AGENTS.md'
    $taskRoot + '/pyproject.toml'
    $taskRoot + '/docs/prompts/05_ocr_verification.md'
    $evidenceRoot + '/run01.ps1'
)
$before = @()
$index = 0
foreach ($path in $inputPaths) {
    $pin = Pin $path
    $snapshot = $evidenceRoot + '/input-' + $index.ToString('00') + '.snapshot'
    [IO.File]::Copy($path, $snapshot, $false)
    $snapshotPin = Pin $snapshot
    if ($pin.sha256 -ne $snapshotPin.sha256 -or $pin.bytes -ne $snapshotPin.bytes) { throw 'Input changed during snapshot' }
    $pin.snapshot = $snapshot
    $before += $pin
    $index++
}
if ($before[2].sha256 -ne 'f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e') { throw 'Accepted validator changed; no launch' }
$executable = $taskRoot + '/.venv/Scripts/python.exe'
$junitArgument = '--junitxml=' + $evidenceRoot + '/pytest-01.xml'
$arguments = @('-B','-m','pytest','-q','-rs','-p','no:cacheprovider','--noconftest','--maxfail=1',
    'tests/ocr/test_preparation_control_reader.py', $junitArgument)
$environment = [ordered]@{PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'; PYTHONDONTWRITEBYTECODE='1'; PYTEST_ADDOPTS=''; PYTEST_PLUGINS=''}
Write-NewJson ($evidenceRoot + '/invocation01.json') ([ordered]@{
    purpose='OCR-001/05 new bounded control-reader pure injected-port suite'; cycle='control-reader-20261030-01'; attempt=1; maximum_attempts=2
    activation=$inputPaths[3]; root=$taskRoot; executable=$executable; arguments=$arguments; environment=$environment
    interpreter_sha256='UNKNOWN_NOT_READ'; inputs=$before; scope='Only two named source loads and virtual control IO; no live packet, content payload or native execution'
    timeout_ms=20000; termination_policy='Retain returned process/handle on uncertainty; no retry, adoption or kill'
})
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_ADDOPTS = ''
$env:PYTEST_PLUGINS = ''
$stdout = $evidenceRoot + '/stdout-01.txt'
$stderr = $evidenceRoot + '/stderr-01.txt'
$start = [DateTime]::UtcNow.ToString('o')
$owned = $null
try {
    $owned = Start-Process -FilePath $executable -ArgumentList $arguments -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    $ownedHandle = $owned.Handle
    $ownedPid = $owned.Id
    $exited = $owned.WaitForExit(20000)
    if ($exited) { $owned.WaitForExit(); $owned.Refresh() }
    $exitCode = if ($exited) { $owned.ExitCode } else { $null }
    $attempt = [ordered]@{attempt=1; started_utc=$start; observed_utc=[DateTime]::UtcNow.ToString('o'); pid=$ownedPid
        handle=$ownedHandle.ToInt64(); returned_process=$true; exit_observed=$exited; exit_code=$exitCode; error=$null
        termination= $(if ($exited) {'EXIT_OBSERVED'} else {'UNKNOWN'}); stdout=$stdout; stderr=$stderr}
    Write-NewJson ($evidenceRoot + '/attempt01.json') $attempt
} catch {
    Write-NewJson ($evidenceRoot + '/launch-error01.json') ([ordered]@{started_utc=$start; observed_utc=[DateTime]::UtcNow.ToString('o'); error=$_.ToString(); returned_process=($null -ne $owned); retry=$false})
    if ($null -ne $owned) { while ($true) { [void](Read-Host 'Uncertain process retained; no overlapping invocation') } }
    throw
}
if (-not $exited) { while ($true) { [void](Read-Host 'Owned process retained; termination UNKNOWN; no retry') } }
$after = @($inputPaths | ForEach-Object { Pin $_ })
$stable = $true
for ($i=0; $i -lt $before.Count; $i++) {
    if ($before[$i].sha256 -ne $after[$i].sha256 -or $before[$i].bytes -ne $after[$i].bytes) { $stable = $false }
}
$artifacts = @($stdout, $stderr, ($evidenceRoot + '/pytest-01.xml')) | ForEach-Object { Pin $_ }
$xml = [xml][IO.File]::ReadAllText($evidenceRoot + '/pytest-01.xml')
$suite = $xml.testsuites.testsuite
$result = [ordered]@{attempt=1; inputs_stable=$stable; before=$before; after=$after; artifacts=@($artifacts)
    termination=$attempt; xml_tests=[int]$suite.tests; xml_failures=[int]$suite.failures; xml_errors=[int]$suite.errors
    xml_skipped=[int]$suite.skipped; xml_seconds=$suite.time
    pass=($exitCode -eq 0 -and $stable -and [int]$suite.tests -gt 0 -and [int]$suite.failures -eq 0 -and [int]$suite.errors -eq 0 -and [int]$suite.skipped -eq 0)
    output_capture='Actual redirected file sizes/hashes only; no hard cap claimed'; native='NOT_RUN'; real_packet='NOT_READ'
}
Write-NewJson ($evidenceRoot + '/verification01.json') $result
$result | Select-Object attempt,inputs_stable,xml_tests,xml_failures,xml_errors,xml_skipped,xml_seconds,pass | ConvertTo-Json
Get-Content -LiteralPath $stdout
Get-Content -LiteralPath $stderr
