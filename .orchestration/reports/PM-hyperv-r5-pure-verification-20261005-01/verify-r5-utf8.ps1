# STATIC_ONLY_NOT_RUN / NOT_AUTHORIZED_FOR_EXECUTION.
# Pending parent source review and a separate exact human external run decision.
# PROPOSAL / NOT_RUN. Only a separately authorized human external PowerShell run.
# No app-launcher retry, fallback, install, native query or grant-store activation.
param([switch]$Run)
$ErrorActionPreference = 'Stop'
if (-not $Run) { throw 'NOT_ACTIVATED: requires separate exact-scope decision and -Run' }
$taskRoot = 'C:\Dev\qa-visual-automation'
$taskCandidatePath = '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/candidate.json'
$taskCandidateHash = '4ceba39e880fd8b6ed0f82af1f91788ad4b35c16110fd0a20c9723e82c82930f'
$taskIntegrityPath = '.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/publication-integrity-r5.json'
$taskIntegrityHash = 'b39e1ccdcf2a1d8a5fde8cd7e4f4cca8cc61e32424f2174cf5538d5e5df9a2ad'
$taskTarget = '.orchestration/reports/PREP-HYPERV-READINESS-001-03/test_readiness_policy.py'
$taskCandidateId = 'PREP-HYPERV-READINESS-001/03/r5-01'
$taskRuntimePins = @(
    @{path='pyproject.toml';sha256='55aff766409ac914d161f7c42ddfda7e8a8f8d80213791af6b23fe595423ce57';bytes=1064},
    @{path='.venv/pyvenv.cfg';sha256='105b80924da90a9db4628d1ee6a6e7cf3518243aca2c39d2301db9aa6a93d1ca';bytes=319},
    @{path='.venv/Scripts/python.exe';sha256='0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14';bytes=274424},
    @{path='.venv/Lib/site-packages/__editable__.qa_visual_automation-0.1.0.pth';sha256='d106c5f16042a3ec9246a797d1c2e7d635bc0dac0891945636a17394dd84cb56';bytes=111},
    @{path='.venv/Lib/site-packages/__editable___qa_visual_automation_0_1_0_finder.py';sha256='10f054d8d85c7c282fb0afb5323cafa3939037621b16ad74c3439d26498b79b4';bytes=4151}
)
$taskReceipt = [ordered]@{
    schema_version=1; candidate_id=$taskCandidateId; status='NOT_STARTED';
    channel='HUMAN_EXTERNAL_POWERSHELL'; cwd=$taskRoot;
    candidate_path=$taskCandidatePath; candidate_sha256=$taskCandidateHash; candidate_bytes=19345;
    integrity_path=$taskIntegrityPath; integrity_sha256=$taskIntegrityHash; integrity_bytes=10439;
    invocation_path='.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/invocation-r5.json';
    case_map_path='.orchestration/reports/PREP-HYPERV-READINESS-001-03-r5-01/test-case-map-r5.json';
    preparation_status='STATIC_ONLY_NOT_RUN'; preparation_authority='NOT_AUTHORIZED_FOR_EXECUTION';
    execution_attempts=0;
    process_started=$false; exit_code=$null; start_utc=$null; end_utc=$null;
    suite_counts=$null; management_reads=0; grant='UNCONSUMED';
    finding_closure='NOT_GRANTED'; owner_tests_previously='NOT_RUN';
    stdout_complete=$false; stderr_complete=$false; error=$null
}

function Assert-NoLink([string]$taskPath) {
    $taskFull = [System.IO.Path]::GetFullPath($taskPath)
    $taskPart = $taskFull
    while ($taskPart) {
        $taskItem = Get-Item -LiteralPath $taskPart -Force
        if (($taskItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Link/reparse input rejected' }
        $taskPart = [System.IO.Path]::GetDirectoryName($taskPart)
    }
}
function Resolve-Input([string]$taskRelative) {
    if ($taskRelative -match '[\\:\x00-\x1f]' -or $taskRelative.Split('/') -contains '..') { throw 'Unsafe relative input' }
    $taskFull = [System.IO.Path]::GetFullPath((Join-Path $taskRoot $taskRelative))
    if (-not $taskFull.StartsWith($taskRoot+'\',[System.StringComparison]::OrdinalIgnoreCase)) { throw 'Input outside root' }
    Assert-NoLink $taskFull
    return $taskFull
}
function Verify-Pins($taskPins) {
    foreach ($taskPin in $taskPins) {
        try {
        $taskFull = Resolve-Input $taskPin.path
        $taskItem = Get-Item -LiteralPath $taskFull
        if ($taskItem.PSIsContainer -or $taskItem.Length -gt 1048576 -or $taskItem.Length -ne $taskPin.bytes) { throw ('Size mismatch: '+$taskPin.path) }
        $taskDigest = (Get-FileHash -LiteralPath $taskFull -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($taskDigest -ne $taskPin.sha256) { throw ('Hash mismatch: '+$taskPin.path) }
        [pscustomobject]@{path=$taskPin.path;sha256=$taskDigest;bytes=$taskItem.Length;match=$true}
        } catch {
            [pscustomobject]@{path=$taskPin.path;sha256=$null;bytes=$null;match=$false;error=$_.Exception.Message}
        }
    }
}
function Save-Text([string]$taskPath,[string]$taskValue) {
    $taskUtf8 = New-Object System.Text.UTF8Encoding($false,$true)
    Save-Bytes $taskPath ($taskUtf8.GetBytes($taskValue))
}
function Save-Bytes([string]$taskPath,[byte[]]$taskBytes) {
    Assert-NoLink ([System.IO.Path]::GetDirectoryName($taskPath))
    if ((Test-Path -LiteralPath $taskPath) -or (Test-Path -LiteralPath ($taskPath+'.part'))) { throw 'Publication target exists; no overwrite/retry' }
    [System.IO.File]::WriteAllBytes($taskPath+'.part',$taskBytes)
    Move-Item -LiteralPath ($taskPath+'.part') -Destination $taskPath
}
function Save-CappedBytes([string]$taskPath,[byte[]]$taskBytes) {
    $taskComplete = $taskBytes.Length -le 262144
    if (-not $taskComplete) { $taskBytes = $taskBytes[0..262143] }
    Save-Bytes $taskPath $taskBytes
    return $taskComplete
}

$taskProofDir = $null
$taskProcess = $null
try {
    Assert-NoLink $taskRoot
    $taskBase = Join-Path $taskRoot '.orchestration\reports\PM-hyperv-r5-pure-verification-20261005-01'
    Assert-NoLink $taskBase
    $taskProofDir = Join-Path $taskBase ('run-'+[DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')+'-'+[Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $taskProofDir | Out-Null
    $taskCandidateFull = Resolve-Input $taskCandidatePath
    $taskIntegrityFull = Resolve-Input $taskIntegrityPath
    if ((Get-FileHash -LiteralPath $taskCandidateFull).Hash.ToLowerInvariant() -ne $taskCandidateHash -or
        (Get-FileHash -LiteralPath $taskIntegrityFull).Hash.ToLowerInvariant() -ne $taskIntegrityHash -or
        (Get-Item -LiteralPath $taskCandidateFull).Length -ne 19345 -or
        (Get-Item -LiteralPath $taskIntegrityFull).Length -ne 10439) { throw 'Frozen candidate/integrity changed; no Python launch' }
    $taskCandidateUtf8 = New-Object System.Text.UTF8Encoding($false,$true)
    $taskCandidate = $taskCandidateUtf8.GetString([System.IO.File]::ReadAllBytes($taskCandidateFull)) | ConvertFrom-Json
    if ($taskCandidate.candidate_id -ne $taskCandidateId) { throw 'Candidate identity mismatch' }
    $taskPins = @($taskCandidate.authority_pins)+@($taskCandidate.contract_pins)+@($taskCandidate.source_test_adapter_pins)+@($taskCandidate.before_snapshot_pins)+@($taskCandidate.metadata_note_pins)+@($taskCandidate.historical_preserved_pins)
    if ($taskPins.Count -ne 45 -or @($taskPins.path | Sort-Object -Unique).Count -ne 45 -or @($taskCandidate.contract_pins).Count -ne 2) { throw 'Candidate input inventory mismatch' }
    $taskReceipt.before_pins = @(Verify-Pins $taskPins)
    $taskReceipt.before_runtime_pins = @(Verify-Pins $taskRuntimePins)
    $taskStartupFiles = @(Get-ChildItem -LiteralPath (Join-Path $taskRoot '.venv\Lib\site-packages') -Filter '*.pth' -File | Select-Object -ExpandProperty Name)
    if ($taskStartupFiles.Count -ne 1 -or $taskStartupFiles[0] -ne '__editable__.qa_visual_automation-0.1.0.pth') { throw 'Startup input inventory changed; no Python launch' }
    if (@($taskReceipt.before_pins+$taskReceipt.before_runtime_pins | Where-Object {-not $_.match}).Count -gt 0) { throw 'Pre-execution binding failed; no Python launch' }
    foreach ($taskAbsentPath in @('.orchestration/reports/PREP-HYPERV-READINESS-001-03/conftest.py','.orchestration/reports/PREP-HYPERV-READINESS-001-03/__init__.py','sitecustomize.py','usercustomize.py','.venv/Lib/site-packages/sitecustomize.py','.venv/Lib/site-packages/usercustomize.py')) {
        if (Test-Path -LiteralPath (Join-Path $taskRoot $taskAbsentPath)) { throw ('New startup/fixture input requires PM disposition: '+$taskAbsentPath) }
    }
    $taskPython = Join-Path $taskRoot '.venv\Scripts\python.exe'
    Assert-NoLink $taskPython
    $taskReceipt.launcher_sha256 = (Get-FileHash -LiteralPath $taskPython).Hash.ToLowerInvariant()
    $taskReceipt.venv_config_sha256 = (Get-FileHash -LiteralPath (Resolve-Input '.venv/pyvenv.cfg')).Hash.ToLowerInvariant()
    $taskReceipt.powershell_version = $PSVersionTable.PSVersion.ToString()
    $taskReceipt.actual_python_version = $null # No separate start/version probe.
    $taskReceipt.actual_pytest_version = $null
    $taskReceipt.runner_sha256 = (Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant()
    $taskXmlPath = Join-Path $taskProofDir 'pytest.xml'
    $taskArgv = @('-m','pytest',$taskTarget,'-q','--tb=line','-p','no:cacheprovider',('--junitxml='+$taskXmlPath),('--confcutdir='+($taskRoot+'\.orchestration\reports\PREP-HYPERV-READINESS-001-03')),'-c',($taskRoot+'\pyproject.toml'))
    $taskReceipt.executable = '.venv/Scripts/python.exe'
    $taskReceipt.argv = $taskArgv
    $taskReceipt.frozen_base_command = '.venv/Scripts/python.exe -m pytest '+$taskTarget+' -q'
    $taskReceipt.extra_flags = 'line traceback;cache disabled;JUnit receipt;fixed config and conftest boundary;no test selection changes'
    $taskStartInfo = New-Object System.Diagnostics.ProcessStartInfo
    $taskStartInfo.FileName = $taskPython
    $taskStartInfo.WorkingDirectory = $taskRoot
    $taskStartInfo.UseShellExecute = $false
    $taskStartInfo.CreateNoWindow = $true
    $taskStartInfo.RedirectStandardOutput = $true
    $taskStartInfo.RedirectStandardError = $true
    if (@($taskArgv | Where-Object {$_ -match '[\s"]'}).Count -gt 0) { throw 'Unexpected argv quoting requirement; no launch' }
    $taskStartInfo.Arguments = $taskArgv -join ' '
    $taskReceipt.actual_argument_string = $taskStartInfo.Arguments
    # Child only. Do not modify the human shell/global environment or installation.
    foreach ($taskKey in @($taskStartInfo.EnvironmentVariables.Keys)) {
        if ($taskKey -match '^(PYTHON|PYTEST_)') { $taskStartInfo.EnvironmentVariables.Remove($taskKey) }
    }
    $taskStartInfo.EnvironmentVariables['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    $taskStartInfo.EnvironmentVariables['PYTHONDONTWRITEBYTECODE']='1'
    $taskStartInfo.EnvironmentVariables['PYTHONNOUSERSITE']='1'
    $taskStartInfo.EnvironmentVariables['PYTHONSAFEPATH']='1'
    $taskStartInfo.EnvironmentVariables['PYTHONUTF8']='1'
    $taskStartInfo.EnvironmentVariables['PYTHONIOENCODING']='utf-8'
    $taskReceipt.child_environment_controls = 'remove inherited PYTHON*/PYTEST_*;set plugin-autoload-disable/bytecode-disable/user-site-disable/safe-path/UTF8/UTF8-IO;no parent/global changes'
    $taskProcess = New-Object System.Diagnostics.Process
    $taskProcess.StartInfo = $taskStartInfo
    $taskReceipt.start_utc = [DateTime]::UtcNow.ToString('o')
    $taskReceipt.execution_attempts = 1 # Reserved before the sole start, including failed start.
    if (-not $taskProcess.Start()) { throw 'Project Python process did not start; no retry' }
    $taskReceipt.process_started = $true
    $taskOutBytes = New-Object System.IO.MemoryStream
    $taskErrBytes = New-Object System.IO.MemoryStream
    $taskStdout = $taskProcess.StandardOutput.BaseStream.CopyToAsync($taskOutBytes)
    $taskStderr = $taskProcess.StandardError.BaseStream.CopyToAsync($taskErrBytes)
    $taskReceipt.owned_process_timeout_seconds = 60
    $taskReceipt.owned_stop_request = 'NOT_SENT'
    if (-not $taskProcess.WaitForExit(60000)) {
        $taskReceipt.owned_stop_request = 'ONE_OWNED_PYTHON_KILL_REQUEST'
        $taskProcess.Kill() # Only this newly created pure-test process; never PID discovery/tree/VM.
        if (-not $taskProcess.WaitForExit(1000)) { throw 'Owned process stop unconfirmed; no retry/poll/fallback' }
        $taskReceipt.timeout = $true
    }
    $taskReceipt.exit_code = $taskProcess.ExitCode
    $taskReceipt.end_utc = [DateTime]::UtcNow.ToString('o')
    if (-not [System.Threading.Tasks.Task]::WaitAll([System.Threading.Tasks.Task[]]@($taskStdout,$taskStderr),1000)) { throw 'Raw stream completion unknown; no retry' }
    $taskReceipt.stdout_source_bytes = $taskOutBytes.Length
    $taskReceipt.stderr_source_bytes = $taskErrBytes.Length
    $taskReceipt.stdout_complete = Save-CappedBytes (Join-Path $taskProofDir 'stdout.txt') ($taskOutBytes.ToArray())
    $taskReceipt.stderr_complete = Save-CappedBytes (Join-Path $taskProofDir 'stderr.txt') ($taskErrBytes.ToArray())
    $taskReceipt.raw_scope = 'Exact emitted byte streams when complete;otherwise exact bounded prefixes;transient buffering not hard memory certified'
    $taskReceipt.after_pins = @(Verify-Pins $taskPins)
    $taskReceipt.after_runtime_pins = @(Verify-Pins $taskRuntimePins)
    $taskStartupAfter = @(Get-ChildItem -LiteralPath (Join-Path $taskRoot '.venv\Lib\site-packages') -Filter '*.pth' -File | Select-Object -ExpandProperty Name)
    if ($taskStartupAfter.Count -ne 1 -or $taskStartupAfter[0] -ne '__editable__.qa_visual_automation-0.1.0.pth') { throw 'Startup inventory changed after suite; no acceptance' }
    if (@($taskReceipt.after_pins+$taskReceipt.after_runtime_pins | Where-Object {-not $_.match}).Count -gt 0 -or
        (Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant() -ne $taskReceipt.runner_sha256) { throw 'Post-execution drift or unverifiable input; no acceptance' }
    if ((Get-FileHash -LiteralPath $taskCandidateFull).Hash.ToLowerInvariant() -ne $taskCandidateHash -or
        (Get-FileHash -LiteralPath $taskIntegrityFull).Hash.ToLowerInvariant() -ne $taskIntegrityHash -or
        (Get-Item -LiteralPath $taskCandidateFull).Length -ne 19345 -or
        (Get-Item -LiteralPath $taskIntegrityFull).Length -ne 10439) { throw 'Candidate/integrity drift after suite' }
    if (Test-Path -LiteralPath $taskXmlPath -PathType Leaf) {
        $taskXmlBytes = (Get-Item -LiteralPath $taskXmlPath).Length
        if ($taskXmlBytes -gt 393216) { throw 'JUnit evidence exceeds publication allocation; retain file and report failed gate, no retry/delete' }
        $taskXmlSettings = New-Object System.Xml.XmlReaderSettings
        $taskXmlSettings.DtdProcessing = [System.Xml.DtdProcessing]::Prohibit
        $taskXmlSettings.XmlResolver = $null
        $taskXmlReader = [System.Xml.XmlReader]::Create($taskXmlPath,$taskXmlSettings)
        try {
            $taskXml = New-Object System.Xml.XmlDocument
            $taskXml.XmlResolver = $null
            $taskXml.Load($taskXmlReader)
        } finally { $taskXmlReader.Close() }
        $taskSuites = @($taskXml.SelectNodes('//testsuite'))
        if ($taskSuites.Count -eq 0) { throw 'No actual suite in JUnit evidence' }
        foreach ($taskSuite in $taskSuites) {
            foreach ($taskAttribute in @('tests','failures','errors','skipped')) {
                if ($taskSuite.GetAttribute($taskAttribute) -notmatch '^\d+$') { throw 'Invalid suite counters' }
            }
        }
        $taskReceipt.suite_counts = @($taskSuites | ForEach-Object { [pscustomobject]@{name=$_.GetAttribute('name');tests=$_.GetAttribute('tests');failures=$_.GetAttribute('failures');errors=$_.GetAttribute('errors');skipped=$_.GetAttribute('skipped');time=$_.GetAttribute('time')} })
        $taskReceipt.node_outcomes_source = 'Hashed raw pytest.xml testcase names and child failure/error/skipped records;not inferred from source inventory'
    }
    $taskReceipt.status = 'EXECUTED_RESULT_PENDING_PM_INTAKE_AND_INDEPENDENT_REVIEW'
    if ($taskReceipt.exit_code -ne 0 -or $taskReceipt.timeout) { $taskReceipt.status='TEST_FAILED_OR_TIMED_OUT_NO_ACCEPTANCE' }
    if (-not $taskReceipt.stdout_complete -or -not $taskReceipt.stderr_complete -or $null -eq $taskReceipt.suite_counts) { $taskReceipt.status='EVIDENCE_INCOMPLETE_NO_ACCEPTANCE' }
} catch {
    $taskReceipt.status = 'FAILED_OR_INCOMPLETE_NO_RETRY_NO_ACCEPTANCE'
    $taskReceipt.error = $_.Exception.Message
    $taskReceipt.end_utc = [DateTime]::UtcNow.ToString('o')
    if ($null -eq $taskProofDir) { throw } # No process was admitted and no output destination exists.
} finally {
    if ($null -ne $taskProcess) { $taskProcess.Dispose() }
    if ($null -ne $taskProofDir) {
        $taskReceipt.evidence_pins = @(foreach ($taskName in @('stdout.txt','stderr.txt','pytest.xml')) {
            $taskEvidencePath = Join-Path $taskProofDir $taskName
            if (Test-Path -LiteralPath $taskEvidencePath -PathType Leaf) {
                Assert-NoLink $taskEvidencePath
                [pscustomobject]@{name=$taskName;sha256=(Get-FileHash -LiteralPath $taskEvidencePath).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $taskEvidencePath).Length}
            }
        })
        $taskReceipt.evidence_bytes_before_receipt = ($taskReceipt.evidence_pins | Measure-Object -Property bytes -Sum).Sum
        $taskReceiptJson = $taskReceipt | ConvertTo-Json -Depth 12
        $taskReceiptEncoder = New-Object System.Text.UTF8Encoding($false,$true)
        $taskReceiptSize = $taskReceiptEncoder.GetByteCount($taskReceiptJson)
        if ($taskReceiptSize -gt 65536 -or $taskReceipt.evidence_bytes_before_receipt+$taskReceiptSize -gt 1048576) {
            $taskReceipt.status='PUBLICATION_LIMIT_FAILED_NO_ACCEPTANCE'
            $taskReceiptJson = $taskReceipt | ConvertTo-Json -Depth 12
        }
        Save-Text (Join-Path $taskProofDir 'receipt.json') $taskReceiptJson
        Write-Output ('Receipt: '+(Join-Path $taskProofDir 'receipt.json'))
        Write-Output ('Status: '+$taskReceipt.status+'; process exit: '+$taskReceipt.exit_code)
    }
}
