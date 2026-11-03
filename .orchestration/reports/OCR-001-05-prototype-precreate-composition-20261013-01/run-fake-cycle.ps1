$ErrorActionPreference = 'Stop'
$taskRoot = 'C:/Dev/qa-visual-automation'
$taskEvidence = "$taskRoot/.orchestration/reports/OCR-001-05-prototype-precreate-composition-20261013-01"
$taskAttemptFile = "$taskEvidence/attempt01.json"
if ((Get-Location).Path.Replace('\','/') -ne $taskRoot) { throw 'Wrong fixed root' }
if ((Test-Path -LiteralPath $taskAttemptFile) -or (Test-Path -LiteralPath "$taskEvidence/attempt01-start.json")) {
    throw 'Attempt already recorded; no repeated invocation'
}
$taskInputPaths = @('worker/ocr/preparation_composition.py', 'tests/ocr/test_preparation_composition.py')
$taskPins = foreach ($taskPath in $taskInputPaths) {
    $taskItem = Get-Item -LiteralPath "$taskRoot/$taskPath"
    $taskAncestor = $taskItem
    while ($null -ne $taskAncestor) {
        if ($taskAncestor.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse input: $taskPath" }
        if ($taskAncestor.PSIsContainer) { $taskAncestor = $taskAncestor.Parent } else { $taskAncestor = $taskAncestor.Directory }
    }
    [pscustomobject]@{path=$taskPath;bytes=$taskItem.Length;sha256=(Get-FileHash -LiteralPath $taskItem.FullName -Algorithm SHA256).Hash.ToLower()}
}
$taskPins | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$taskEvidence/run-inputs-before.json" -Encoding utf8
Copy-Item -LiteralPath "$taskRoot/worker/ocr/preparation_composition.py" -Destination "$taskEvidence/composition-source-attempt01.py"
Copy-Item -LiteralPath "$taskRoot/tests/ocr/test_preparation_composition.py" -Destination "$taskEvidence/test-source-attempt01.py"
$taskRunner = "$taskRoot/.venv/Scripts/python.exe"
$taskRunnerPin = Get-Content -Raw -LiteralPath "$taskEvidence/runner-pin-before.json" | ConvertFrom-Json
$taskRunnerItem = Get-Item -LiteralPath $taskRunner
if ($taskRunnerItem.Length -ne $taskRunnerPin.bytes -or (Get-FileHash -LiteralPath $taskRunner -Algorithm SHA256).Hash.ToLower() -cne $taskRunnerPin.sha256) { throw 'Fixed test runner changed; do not execute' }
$taskFixedBefore = @(Get-Content -Raw -LiteralPath "$taskEvidence/fixed-inputs-before.json" | ConvertFrom-Json)
foreach ($taskPin in $taskFixedBefore) {
    $taskItem = Get-Item -LiteralPath "$taskRoot/$($taskPin.path)"
    if ($taskItem.Length -ne $taskPin.bytes -or (Get-FileHash -LiteralPath $taskItem.FullName -Algorithm SHA256).Hash.ToLower() -cne $taskPin.sha256) { throw "Fixed input changed: $($taskPin.path)" }
}
$taskFixedBefore | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$taskEvidence/fixed-inputs-preflight.json" -Encoding utf8
$taskArguments = @('-B','-m','pytest','-q','-rs','-p','no:cacheprovider','--noconftest',
    'tests/ocr/test_preparation_composition.py',
    '--junitxml=.orchestration/reports/OCR-001-05-prototype-precreate-composition-20261013-01/pytest-01.xml')
$taskEnvironment = @{PYTEST_DISABLE_PLUGIN_AUTOLOAD='1';PYTHONDONTWRITEBYTECODE='1';PYTEST_ADDOPTS='';PYTEST_PLUGINS=''}
$taskPriorEnvironment = @{}
$taskAttempt = [ordered]@{revision='prototype-precreate-composition-20261013-01';purpose='NEW_SYNTHETIC_PRECREATE_COMPOSITION';
    attempt=1;maximum=2;root=$taskRoot;runner=$taskRunner;arguments=$taskArguments;environment=$taskEnvironment;
    started_utc=[DateTime]::UtcNow.ToString('o');ended_utc=$null;runner_pid=$null;
    started=$false;completion='NOT_STARTED';exit_code=$null;error=$null;
    real_probe_processes=0;real_job_api_calls=0;inputs=$taskPins}
$taskAttempt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$taskEvidence/attempt01-start.json" -Encoding utf8
$taskWrapperExit = 3
try {
    foreach ($taskName in $taskEnvironment.Keys) {
        $taskPriorItem = Get-Item -LiteralPath "Env:$taskName" -ErrorAction SilentlyContinue
        $taskPriorEnvironment[$taskName] = if ($null -eq $taskPriorItem) { $null } else { $taskPriorItem.Value }
        Set-Item -LiteralPath "Env:$taskName" -Value $taskEnvironment[$taskName]
    }
    # ONLY the exact owned pytest runner; no process discovery or probe launch.
    $taskProcess = Start-Process -FilePath $taskRunner -ArgumentList $taskArguments -WorkingDirectory $taskRoot `
        -WindowStyle Hidden -PassThru -RedirectStandardOutput "$taskEvidence/pytest-01.stdout.log" `
        -RedirectStandardError "$taskEvidence/pytest-01.stderr.log"
    $taskAttempt.started = $true
    $taskAttempt.runner_pid = $taskProcess.Id
    # Retain this returned process's handle; never search for a PID afterwards.
    $taskOwnedRunnerHandle = $taskProcess.Handle
    $taskAttempt.owned_runner_handle_obtained = ($taskOwnedRunnerHandle -ne [IntPtr]::Zero)
    Wait-Process -InputObject $taskProcess -Timeout 20 -ErrorAction Stop
    if ($taskProcess.HasExited) {
        $taskAttempt.exit_code = $taskProcess.ExitCode
        if ($taskAttempt.exit_code -is [int]) {
            $taskAttempt.completion = 'EXIT_OBSERVED'
            $taskWrapperExit = $taskAttempt.exit_code
        } else { $taskAttempt.completion = 'EXIT_CODE_UNKNOWN' }
    } else {
        $taskAttempt.completion = 'COMPLETION_UNKNOWN_KEEP_RUNNER_NO_RETRY'
    }
} catch {
    $taskAttempt.error = $_.ToString()
    $taskAttempt.completion = 'FAILED_OR_UNKNOWN_STOP_NO_RETRY'
} finally {
    $taskAttempt.ended_utc = [DateTime]::UtcNow.ToString('o')
    foreach ($taskName in $taskPriorEnvironment.Keys) {
        Set-Item -LiteralPath "Env:$taskName" -Value $taskPriorEnvironment[$taskName]
    }
    $taskAttempt | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $taskAttemptFile -Encoding utf8
}
$taskAfterPins = foreach ($taskPath in $taskInputPaths) {
    $taskItem = Get-Item -LiteralPath "$taskRoot/$taskPath"
    [pscustomobject]@{path=$taskPath;bytes=$taskItem.Length;sha256=(Get-FileHash -LiteralPath $taskItem.FullName -Algorithm SHA256).Hash.ToLower()}
}
$taskAfterPins | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$taskEvidence/run-inputs-after.json" -Encoding utf8
Get-Content -Raw -LiteralPath $taskAttemptFile
if (Test-Path -LiteralPath "$taskEvidence/pytest-01.stdout.log") { Get-Content -Raw -LiteralPath "$taskEvidence/pytest-01.stdout.log" }
if (Test-Path -LiteralPath "$taskEvidence/pytest-01.stderr.log") { Get-Content -Raw -LiteralPath "$taskEvidence/pytest-01.stderr.log" }
exit $taskWrapperExit


