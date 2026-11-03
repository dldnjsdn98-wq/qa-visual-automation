$ErrorActionPreference = 'Stop'
$taskRoot = 'C:/Dev/qa-visual-automation'
$taskEvidence = "$taskRoot/.orchestration/reports/OCR-001-05-prototype-precreate-composition-20261013-01"
function Get-TaskPin($taskPath) {
    $taskItem = Get-Item -LiteralPath $taskPath
    $taskAncestor = $taskItem
    while ($null -ne $taskAncestor) {
        if ($taskAncestor.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse: $taskPath" }
        if ($taskAncestor.PSIsContainer) { $taskAncestor = $taskAncestor.Parent } else { $taskAncestor = $taskAncestor.Directory }
    }
    return [pscustomobject]@{path=$taskPath;bytes=$taskItem.Length;sha256=(Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLower();ancestry_nonreparse=$true}
}
$taskAttempt = Get-Content -Raw -LiteralPath "$taskEvidence/attempt01.json" | ConvertFrom-Json
$taskStart = Get-Content -Raw -LiteralPath "$taskEvidence/attempt01-start.json" | ConvertFrom-Json
if ($taskAttempt.attempt -ne 1 -or $taskAttempt.maximum -ne 2 -or $taskAttempt.started -ne $true -or $taskAttempt.completion -cne 'EXIT_OBSERVED' -or $taskAttempt.exit_code -ne 0 -or $null -ne $taskAttempt.error -or $taskAttempt.owned_runner_handle_obtained -ne $true) { throw 'Attempt completion not successful' }
if ($taskStart.started_utc -cne $taskAttempt.started_utc -or $taskStart.purpose -cne $taskAttempt.purpose) { throw 'Start/final mismatch' }
if ((Test-Path -LiteralPath "$taskEvidence/attempt02.json") -or (Test-Path -LiteralPath "$taskEvidence/attempt02-start.json")) { throw 'Unexpected second attempt record' }
[xml]$taskXml = Get-Content -Raw -LiteralPath "$taskEvidence/pytest-01.xml"
$taskSuites = @($taskXml.SelectNodes('//testsuite'))
$taskCases = @($taskXml.SelectNodes('//testcase'))
if ($taskSuites.Count -ne 1 -or [int]$taskSuites[0].tests -ne $taskCases.Count -or $taskCases.Count -le 0 -or [int]$taskSuites[0].errors -ne 0 -or [int]$taskSuites[0].failures -ne 0 -or [int]$taskSuites[0].skipped -ne 0 -or $taskXml.SelectNodes('//testcase/failure | //testcase/error | //testcase/skipped').Count -ne 0) { throw 'Unexpected XML outcomes' }
$taskGroups = @($taskCases | Group-Object -Property { $_.name.Split('[')[0] } | ForEach-Object { [pscustomobject]@{test_function=$_.Name;executed=$_.Count;pass=$_.Count} })
$taskTestText = Get-Content -Raw -LiteralPath "$taskRoot/tests/ocr/test_preparation_composition.py"
$taskDefinitions = @([regex]::Matches($taskTestText, '(?m)^def (test_[a-zA-Z0-9_]+)\(') | ForEach-Object { $_.Groups[1].Value })
if ($taskDefinitions.Count -ne $taskGroups.Count -or @($taskGroups | Where-Object { $_.test_function -notin $taskDefinitions }).Count -ne 0) { throw 'Test source/XML groups mismatch' }
$taskStdout = Get-Content -Raw -LiteralPath "$taskEvidence/pytest-01.stdout.log"
$taskStderr = Get-Content -Raw -LiteralPath "$taskEvidence/pytest-01.stderr.log"
$taskLogMatch = [regex]::Match($taskStdout, '(\d+) passed in ([0-9.]+)s')
if (-not $taskLogMatch.Success -or [int]$taskLogMatch.Groups[1].Value -ne $taskCases.Count -or $taskStderr.Length -ne 0) { throw 'Log/XML mismatch' }
$taskBefore = @(Get-Content -Raw -LiteralPath "$taskEvidence/run-inputs-before.json" | ConvertFrom-Json)
$taskAfter = @(Get-Content -Raw -LiteralPath "$taskEvidence/run-inputs-after.json" | ConvertFrom-Json)
$taskSnapshotNames = @('composition-source-attempt01.py', 'test-source-attempt01.py')
$taskInputChecks = for ($taskIndex = 0; $taskIndex -lt 2; $taskIndex++) {
    $taskExpected = $taskBefore[$taskIndex]
    $taskLive = Get-TaskPin "$taskRoot/$($taskExpected.path)"
    $taskSnapshot = Get-TaskPin "$taskEvidence/$($taskSnapshotNames[$taskIndex])"
    foreach ($taskCompare in @($taskLive, $taskSnapshot, $taskAfter[$taskIndex], $taskAttempt.inputs[$taskIndex])) {
        if ($taskCompare.bytes -ne $taskExpected.bytes -or $taskCompare.sha256 -cne $taskExpected.sha256) { throw "Source/test mismatch: $($taskExpected.path)" }
    }
    [pscustomobject]@{path=$taskExpected.path;bytes=$taskExpected.bytes;sha256=$taskExpected.sha256;before_after_live_snapshot_match=$true}
}
$taskFixedBefore = @(Get-Content -Raw -LiteralPath "$taskEvidence/fixed-inputs-before.json" | ConvertFrom-Json)
$taskFixedChecks = foreach ($taskExpected in $taskFixedBefore) {
    $taskLive = Get-TaskPin "$taskRoot/$($taskExpected.path)"
    if ($taskLive.bytes -ne $taskExpected.bytes -or $taskLive.sha256 -cne $taskExpected.sha256) { throw "Fixed input changed: $($taskExpected.path)" }
    [pscustomobject]@{path=$taskExpected.path;bytes=$taskLive.bytes;sha256=$taskLive.sha256;unchanged=$true;ancestry_nonreparse=$true}
}
if ($taskFixedChecks.Count -ne 17) { throw 'Fixed input count changed' }
$taskFixedChecks | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$taskEvidence/fixed-inputs-after.json" -Encoding utf8
$taskAgents = Get-TaskPin "$taskEvidence/AGENTS-before.md"
if ($taskAgents.bytes -ne $taskFixedBefore[0].bytes -or $taskAgents.sha256 -cne $taskFixedBefore[0].sha256) { throw 'AGENTS snapshot mismatch' }
$taskRunnerBefore = Get-Content -Raw -LiteralPath "$taskEvidence/runner-pin-before.json" | ConvertFrom-Json
$taskRunnerAfter = Get-TaskPin $taskRunnerBefore.path
if ($taskRunnerBefore.bytes -ne $taskRunnerAfter.bytes -or $taskRunnerBefore.sha256 -cne $taskRunnerAfter.sha256) { throw 'Runner changed' }
$taskRunnerAfter | ConvertTo-Json | Set-Content -LiteralPath "$taskEvidence/runner-pin-after.json" -Encoding utf8
$taskSupport = Get-Content -Raw -LiteralPath "$taskEvidence/support-final.json" | ConvertFrom-Json
$taskSupportSnapshot = Get-TaskPin "$taskEvidence/test-source-support-final.py"
if ($taskSupport.bytes -ne $taskSupportSnapshot.bytes -or $taskSupport.sha256 -cne $taskSupportSnapshot.sha256 -or $taskSupport.sha256 -cne $taskBefore[1].sha256) { throw 'Support/final test mismatch' }
$taskVerified = [ordered]@{status='PASS_ARTIFACT_CHECKS_ONLY';checked_utc=[DateTime]::UtcNow.ToString('o');test_invocations=1;maximum=2;additional_execution=$false;completion=$taskAttempt.completion;exit_code=$taskAttempt.exit_code;runner_pid=$taskAttempt.runner_pid;tests=$taskCases.Count;passed=$taskCases.Count;failures=0;errors=0;skipped=0;pytest_seconds=$taskLogMatch.Groups[2].Value;test_groups=$taskGroups;inputs=$taskInputChecks;fixed_inputs_count=17;fixed_inputs_unchanged=$true;runner_unchanged=$true;agents_snapshot_matches=$true;support_snapshot_matches=$true;stderr_empty=$true;real_probe_processes=0;real_job_api_calls=0;live_authorized=$false;current_runtime='UNKNOWN';current_quiescence='UNKNOWN';current_child_termination='UNKNOWN';native='NOT_RUN';fullQ0='NO_GO';product_12AC='NOT_RUN'}
$taskVerified | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$taskEvidence/verification.json" -Encoding utf8
Get-Content -Raw -LiteralPath "$taskEvidence/verification.json"
