$ErrorActionPreference = 'Stop'
$taskRoot = 'C:/Dev/qa-visual-automation'
$evidenceRoot = $taskRoot + '/.orchestration/reports/OCR-001-05-control-collection-20261030-01'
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
    $taskRoot + '/worker/ocr/preparation_control_collection.py'
    $taskRoot + '/tests/ocr/test_preparation_control_collection.py'
    $taskRoot + '/worker/ocr/preparation_native_entry.py'
    $taskRoot + '/worker/ocr/preparation_windows_binding.py'
    $taskRoot + '/worker/ocr/preparation_control_reader.py'
    $taskRoot + '/worker/ocr/preparation_control_os_provider.py'
    $taskRoot + '/tests/ocr/test_preparation_control_os_provider.py'
    $taskRoot + '/.orchestration/handoffs/PM-control-collection-implementation-20261030-01.md'
    $taskRoot + '/.orchestration/handoffs/REVIEW-OCR-001-08-preparation-control-reader-20261030-01.md'
    $taskRoot + '/.orchestration/handoffs/REVIEW-OCR-001-08-control-os-provider-20261030-01.md'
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
    if ($pin.sha256 -ne $snapshotPin.sha256 -or $pin.bytes -ne $snapshotPin.bytes) { throw 'Input changed during snapshot; no launch' }
    $pin.snapshot = $snapshot
    $before += $pin
    $index++
}
if ($before[2].sha256 -ne 'f6b842381ade66e2140560f6e7358fc69ee24ad1fe5e333d5e899f4a23ef986e' -or
    $before[3].sha256 -ne '9338f17a131131448faa6971c980d3dc6195fdc891dd4a0d9c6b05a91b7ba3be' -or
    $before[4].sha256 -ne '4f73f7b92e76e91be82d9f89a3a58d6c31ca5e66f273f0e63f51be90a459c3d3' -or
    $before[5].sha256 -ne '8f017ad596acbb77080594b386ff1cc0549290ce8e03e69a9e98b6e793ba1ea8' -or
    $before[6].sha256 -ne 'bf54a1eb809037cf90e41d7fe3a018c877dd2072235068fdb556635b31491064') { throw 'Accepted dependency changed; no launch' }
$executable = $taskRoot + '/.venv/Scripts/python.exe'
$junitArgument = '--junitxml=' + $evidenceRoot + '/pytest-01.xml'
$arguments = @('-B','-m','pytest','-q','-rs','-p','no:cacheprovider','--noconftest','--maxfail=1',
    'tests/ocr/test_preparation_control_collection.py', $junitArgument)
$environment = [ordered]@{PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'; PYTHONDONTWRITEBYTECODE='1'; PYTEST_ADDOPTS=''; PYTEST_PLUGINS=''}
Write-NewJson ($evidenceRoot + '/invocation01.json') ([ordered]@{
    purpose='OCR-001/05 new composed control preparation fake FFI/kernel suite'; cycle='control-collection-20261030-01'; attempt=1; maximum_attempts=2
    activation=$inputPaths[7]; root=$taskRoot; executable=$executable; arguments=$arguments; environment=$environment
    interpreter_sha256='UNKNOWN_NOT_READ'; inputs=$before
    scope='Five named production sources plus pinned utility-only AST from old test source; new composed fake FFI/kernel flow; no old tests/fixtures/imports compiled or executed; no real ctypes/DLL/control packet/payload read'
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
    output_capture='Actual redirected file sizes/hashes only; no hard cap claimed'; actual_os_calls='NOT_RUN'; real_packet='NOT_READ'; old43_60_70='NOT_RUN'
}
Write-NewJson ($evidenceRoot + '/verification01.json') $result
[pscustomobject]$result | Select-Object attempt,inputs_stable,xml_tests,xml_failures,xml_errors,xml_skipped,xml_seconds,pass | ConvertTo-Json
Get-Content -LiteralPath $stdout
Get-Content -LiteralPath $stderr
