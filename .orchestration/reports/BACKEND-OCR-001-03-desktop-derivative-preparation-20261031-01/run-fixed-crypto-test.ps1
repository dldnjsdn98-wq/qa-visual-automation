[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Initial', 'SecondPytest')][string]$Mode,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$ManifestSha256,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$')][string]$ActivationId,
    [Parameter(Mandatory)][string]$ReviewEvidencePath,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$ReviewSha256,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$')][string]$CallerCorrelationTag
)
# PREPARATION ONLY until explicit PM activation after independent review.
# Initial is the exact success-gated interpreter/download/audit/install/metadata/pytest chain.
# SecondPytest requires separate explicit PM reactivation; this script does not authenticate approvals.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'PowerShell7 required; no alternate runtime fallback' }
$qaRoot = [IO.Path]::GetFullPath('C:/Dev/qa-visual-automation')
$qaPrep = [IO.Path]::GetFullPath((Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01'))
$qaPy = Join-Path $qaRoot '.venv/Scripts/python.exe'
$qaManifestPath = Join-Path $qaPrep 'execution-manifest.json'
$qaRun = Join-Path $qaPrep 'run-evidence'
$qaWheels = Join-Path $qaPrep 'wheelhouse'
$qaTarget = Join-Path $qaPrep 'crypto-target'
$qaTmp = Join-Path $qaPrep 'pip-tmp'
$qaUnusedCache = Join-Path $qaPrep 'unused-pycache'
$qaAuditPath = Join-Path $qaPrep 'wheel-metadata-audit.json'
$qaSnapshotPath = Join-Path $qaRun 'target-snapshot.json'
$qaSnapshotHash = $null
$qaEncoding = [Text.UTF8Encoding]::new($false)
$qaLease = $null
$qaActivationWritten = $false
$qaUnknownChild = $false
$qaExit = 1
$qaStart = [DateTimeOffset]::UtcNow.ToString('o')
$qaEnvKeys = @('PYTHONNOUSERSITE','PYTHONDONTWRITEBYTECODE','PYTHONPYCACHEPREFIX','PYTEST_DISABLE_PLUGIN_AUTOLOAD','PYTEST_ADDOPTS','PYTEST_PLUGINS','PYTHONHOME','PYTHONOPTIMIZE','PYTHONINSPECT','PYTHONPATH','TMP','TEMP')
$qaParentEnv = @{}
foreach ($qaKey in $qaEnvKeys) { $qaParentEnv[$qaKey] = [Environment]::GetEnvironmentVariable($qaKey, 'Process') }

function Assert-SafePath([string]$Path) {
    $qaFull = [IO.Path]::GetFullPath($Path)
    if ($qaFull -ne $qaRoot -and -not $qaFull.StartsWith($qaRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Path outside project' }
    $qaCursor = $qaFull
    while ($true) {
        if (Test-Path -LiteralPath $qaCursor) {
            $qaItem = Get-Item -LiteralPath $qaCursor -Force
            if (($qaItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw ('Reparse/link path rejected: ' + $qaCursor) }
        }
        if ($qaCursor -eq $qaRoot) { break }
        $qaCursor = [IO.Path]::GetDirectoryName($qaCursor)
        if ([string]::IsNullOrEmpty($qaCursor)) { throw 'Path ancestry unresolved' }
    }
}
function Assert-OutputPath([string]$Path) {
    Assert-SafePath $Path
    $qaFull = [IO.Path]::GetFullPath($Path)
    if (-not $qaFull.StartsWith($qaPrep + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Output outside owned preparation directory' }
}
function Get-Sha([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Assert-Pin([string]$Path, [string]$Hash, $Length = $null) {
    Assert-SafePath $Path
    $qaItem = Get-Item -LiteralPath $Path -Force
    if ($qaItem.PSIsContainer -or ($null -ne $Length -and $qaItem.Length -ne [long]$Length) -or (Get-Sha $Path) -cne $Hash) { throw ('Pin drift: ' + $Path) }
}
function Write-NewJson([string]$Path, $Value) {
    Assert-OutputPath $Path
    $qaBytes = $qaEncoding.GetBytes(($Value | ConvertTo-Json -Depth 40) + [Environment]::NewLine)
    $qaFile = [IO.File]::Open($Path, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    try { $qaFile.Write($qaBytes, 0, $qaBytes.Length); $qaFile.Flush($true) } finally { $qaFile.Dispose() }
}
function New-OwnedDirectory([string]$Path) {
    Assert-OutputPath $Path
    [void][IO.Directory]::CreateDirectory($Path)
    Assert-OutputPath $Path
}
function Assert-FixedInputs {
    Assert-Pin $qaManifestPath $ManifestSha256
    foreach ($qaPin in $qaManifest.artifacts) { Assert-Pin (Join-Path $qaRoot $qaPin.path) $qaPin.sha256 $qaPin.length }
    foreach ($qaPin in @($qaBinding.source_pins) + @($qaBinding.extra_pins)) { Assert-Pin (Join-Path $qaRoot $qaPin.path) $qaPin.sha256 $qaPin.length }
    foreach ($qaDist in @($qaBase.base_pytest) + @($qaBase.pip)) {
        Assert-Pin $qaDist.metadata_path $qaDist.metadata_sha256
        Assert-Pin $qaDist.record_path $qaDist.record_sha256
    }
    Assert-Pin $ReviewEvidencePath $ReviewSha256
    foreach ($qaPath in @($qaRun,$qaWheels,$qaTarget,$qaTmp,$qaAuditPath,$qaUnusedCache)) { Assert-SafePath $qaPath }
    if (Test-Path -LiteralPath $qaUnusedCache) { throw 'Unexpected bytecode cache; preserve and stop' }
    if ($null -ne $qaSnapshotHash) { Assert-TargetSnapshot }
}
function Get-TargetPins {
    Assert-SafePath $qaTarget
    $qaItems = @(Get-ChildItem -LiteralPath $qaTarget -Force -Recurse)
    foreach ($qaItem in $qaItems) {
        Assert-SafePath $qaItem.FullName
        if (-not $qaItem.PSIsContainer) {
            [ordered]@{path=[IO.Path]::GetRelativePath($qaTarget,$qaItem.FullName);length=$qaItem.Length;sha256=(Get-Sha $qaItem.FullName)}
        }
    }
}
function Assert-TargetSnapshot {
    Assert-Pin $qaSnapshotPath $qaSnapshotHash
    $qaSnapshot = Get-Content -LiteralPath $qaSnapshotPath -Raw | ConvertFrom-Json
    $qaCurrent = @(Get-TargetPins)
    if ($qaCurrent.Count -ne $qaSnapshot.files.Count) { throw 'Installed target file set changed' }
    $qaCurrentNames = @($qaCurrent | ForEach-Object { $_['path'] } | Sort-Object)
    $qaSavedNames = @($qaSnapshot.files.path | Sort-Object)
    if (@(Compare-Object $qaCurrentNames $qaSavedNames).Count -ne 0) { throw 'Installed target filename set changed' }
    foreach ($qaPin in $qaSnapshot.files) { Assert-Pin (Join-Path $qaTarget $qaPin.path) $qaPin.sha256 $qaPin.length }
}
function Assert-InstalledRecords {
    # Verify only the explicitly reused pytest/base/pip RECORD closure, not the whole environment.
    $qaVenv = [IO.Path]::GetFullPath((Join-Path $qaRoot '.venv')) + [IO.Path]::DirectorySeparatorChar
    foreach ($qaDist in @($qaBase.base_pytest) + @($qaBase.pip)) {
        $qaSite = [IO.Path]::GetDirectoryName([IO.Path]::GetDirectoryName($qaDist.record_path))
        $qaRows = @(Get-Content -LiteralPath $qaDist.record_path | ConvertFrom-Csv -Header path,hash,length)
        foreach ($qaRow in $qaRows) {
            $qaMember = [IO.Path]::GetFullPath((Join-Path $qaSite $qaRow.path))
            if (-not $qaMember.StartsWith($qaVenv, [StringComparison]::OrdinalIgnoreCase)) { throw 'RECORD path outside selected venv' }
            Assert-SafePath $qaMember
            if ([string]::IsNullOrEmpty($qaRow.hash)) {
                if ($qaMember -ne [IO.Path]::GetFullPath($qaDist.record_path) -and -not $qaMember.EndsWith('.pyc', [StringComparison]::OrdinalIgnoreCase)) { throw 'Unhashed executable/source RECORD entry' }
                continue
            }
            if (-not $qaRow.hash.StartsWith('sha256=')) { throw 'Unsupported RECORD hash algorithm' }
            $qaEncoded = $qaRow.hash.Substring(7).Replace('-', '+').Replace('_', '/')
            $qaEncoded = $qaEncoded.PadRight($qaEncoded.Length + ((4 - $qaEncoded.Length % 4) % 4), '=')
            $qaHex = [BitConverter]::ToString([Convert]::FromBase64String($qaEncoded)).Replace('-', '').ToLowerInvariant()
            Assert-Pin $qaMember $qaHex ([long]$qaRow.length)
        }
    }
}
function Assert-Wheels {
    Assert-SafePath $qaWheels
    $qaNames = @(Get-ChildItem -LiteralPath $qaWheels -Force | Select-Object -ExpandProperty Name | Sort-Object)
    $qaExpected = @($qaCandidate.packages.filename | Sort-Object)
    if (@(Compare-Object $qaNames $qaExpected).Count -ne 0) { throw 'Wheelhouse filename set mismatch' }
    foreach ($qaPkg in $qaCandidate.packages) { Assert-Pin (Join-Path $qaWheels $qaPkg.filename) $qaPkg.sha256 $qaPkg.length }
}
function Read-Terminal([string]$Name) {
    $qaPath = Join-Path $qaRun ($Name + '/terminal.json')
    Assert-SafePath $qaPath
    $qaResult = Get-Content -LiteralPath $qaPath -Raw | ConvertFrom-Json
    if ($qaResult.status -ne 'EXITED' -or $qaResult.manifest_sha256 -cne $ManifestSha256 -or $null -eq $qaResult.exit_code) { throw 'Prior child terminal not confirmed for this fixed submission' }
    foreach ($qaStream in @($qaResult.stdout,$qaResult.stderr)) { Assert-Pin $qaStream.path $qaStream.sha256 $qaStream.length }
    return $qaResult
}
function Invoke-FixedStage([string]$Name, [string[]]$Arguments, [bool]$Overlay) {
    Assert-FixedInputs
    $qaDir = Join-Path $qaRun $Name
    if (Test-Path -LiteralPath $qaDir) { throw ('Stage budget already consumed or termination unknown: ' + $Name) }
    New-OwnedDirectory $qaDir
    $qaStdoutPath = Join-Path $qaDir 'stdout.bin'
    $qaStderrPath = Join-Path $qaDir 'stderr.bin'
    $qaOverrides = [ordered]@{
        PYTHONNOUSERSITE='1'; PYTHONDONTWRITEBYTECODE='1'; PYTHONPYCACHEPREFIX=$qaUnusedCache
        PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'; PYTEST_ADDOPTS=''; PYTEST_PLUGINS=''
        PYTHONHOME=$null; PYTHONOPTIMIZE=$null; PYTHONINSPECT=$null
        PYTHONPATH=$(if ($Overlay) { $qaTarget + ';' + $qaRoot } else { $null })
        TMP=$qaTmp; TEMP=$qaTmp
    }
    Write-NewJson (Join-Path $qaDir 'intent.json') ([ordered]@{
        status='INTENT_BUDGET_CONSUMED'; stage=$Name; task='BACKEND-OCR-001'; owner='03'
        purpose='Fixed current Fresh crypto fixture validation; no native/product qualification'
        attempt=$(if ($Name -eq 'pytest-2') { 2 } else { 1 })
        maximum_attempts=$(if ($Name.StartsWith('pytest-')) { 2 } else { 1 })
        activation_id=$ActivationId; mode=$Mode; manifest_sha256=$ManifestSha256
        review_path=$ReviewEvidencePath; review_sha256=$ReviewSha256
        caller_correlation_tag=$CallerCorrelationTag; wrapper_pid=$PID
        executable=$qaPy; arguments=@($Arguments); cwd=$qaRoot; environment_overrides=$qaOverrides
        started_at=[DateTimeOffset]::UtcNow.ToString('o')
        tool_session='Record actual exec tool session externally against caller_correlation_tag; this tag is not an actual tool session id'
    })
    $qaProc = [Diagnostics.Process]::new()
    $qaInfo = [Diagnostics.ProcessStartInfo]::new()
    $qaInfo.FileName = $qaPy
    $qaInfo.WorkingDirectory = $qaRoot
    $qaInfo.UseShellExecute = $false
    $qaInfo.CreateNoWindow = $true
    $qaInfo.RedirectStandardOutput = $true
    $qaInfo.RedirectStandardError = $true
    $qaInfo.RedirectStandardInput = $true
    foreach ($qaArgument in $Arguments) { $qaInfo.ArgumentList.Add($qaArgument) }
    foreach ($qaKey in $qaOverrides.Keys) {
        if ($null -eq $qaOverrides[$qaKey]) { [void]$qaInfo.Environment.Remove($qaKey) }
        else { $qaInfo.Environment[$qaKey] = [string]$qaOverrides[$qaKey] }
    }
    $qaProc.StartInfo = $qaInfo
    $qaOut = $null; $qaErr = $null; $qaChildStarted = $false; $qaChildExited = $false
    try {
        $qaOut = [IO.File]::Open($qaStdoutPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        $qaErr = [IO.File]::Open($qaStderrPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
        if (-not $qaProc.Start()) { throw 'Child process did not start; no retry' }
        $qaChildStarted = $true
        $qaProc.StandardInput.Close()
        $qaOutTask = $qaProc.StandardOutput.BaseStream.CopyToAsync($qaOut)
        $qaErrTask = $qaProc.StandardError.BaseStream.CopyToAsync($qaErr)
        Write-NewJson (Join-Path $qaDir 'process.json') ([ordered]@{child_pid=$qaProc.Id; wrapper_pid=$PID; started_at=[DateTimeOffset]::UtcNow.ToString('o')})
        [Console]::WriteLine('STAGE_STARTED ' + $Name + ' child_pid=' + $qaProc.Id)
        # No timeout, retry, process kill, or alternate host. Caller must retain/wait on its exact tool session.
        $qaProc.WaitForExit()
        $qaChildExited = $true
        $qaOutTask.GetAwaiter().GetResult()
        $qaErrTask.GetAwaiter().GetResult()
        $qaOut.Flush($true); $qaErr.Flush($true)
        $qaCode = $qaProc.ExitCode
        $qaChildPid = $qaProc.Id
    } finally {
        if ($qaChildStarted -and -not $qaChildExited) { $script:qaUnknownChild = $true }
        if ($null -ne $qaOut) { $qaOut.Dispose() }
        if ($null -ne $qaErr) { $qaErr.Dispose() }
        $qaProc.Dispose()
    }
    $qaTerminal = [ordered]@{
        status='EXITED'; stage=$Name; manifest_sha256=$ManifestSha256; activation_id=$ActivationId
        child_pid=$qaChildPid; exit_code=$qaCode; completed_at=[DateTimeOffset]::UtcNow.ToString('o')
        stdout=[ordered]@{path=$qaStdoutPath;length=(Get-Item -LiteralPath $qaStdoutPath).Length;sha256=(Get-Sha $qaStdoutPath)}
        stderr=[ordered]@{path=$qaStderrPath;length=(Get-Item -LiteralPath $qaStderrPath).Length;sha256=(Get-Sha $qaStderrPath)}
    }
    if (Test-Path -LiteralPath $qaAuditPath) { $qaTerminal['audit_sha256'] = Get-Sha $qaAuditPath }
    Write-NewJson (Join-Path $qaDir 'terminal.json') $qaTerminal
    [Console]::WriteLine('STAGE_EXITED ' + $Name + ' exit=' + $qaCode)
    if ($qaCode -ne 0) { throw ('Stage failed; preserve evidence and stop: ' + $Name + ' exit=' + $qaCode) }
    Assert-FixedInputs
}

try {
    Assert-SafePath $qaPrep
    if ([IO.Path]::GetFullPath($PSScriptRoot) -ne $qaPrep) { throw 'Wrapper is not in its fixed report directory' }
    Assert-Pin $qaManifestPath $ManifestSha256
    $qaManifest = Get-Content -LiteralPath $qaManifestPath -Raw | ConvertFrom-Json
    if ($qaManifest.kind -ne 'FIXED_CRYPTO_EXECUTION_PREPARATION_NOT_AUTHORITY') { throw 'Wrong manifest kind' }
    $qaSelf = @($qaManifest.artifacts | Where-Object { [IO.Path]::GetFullPath((Join-Path $qaRoot $_.path)) -eq [IO.Path]::GetFullPath($PSCommandPath) })
    if ($qaSelf.Count -ne 1) { throw 'Wrapper missing or duplicated in final manifest' }
    $qaReviewFull = [IO.Path]::GetFullPath($ReviewEvidencePath)
    $qaReviewRoot = [IO.Path]::GetFullPath((Join-Path $qaRoot '.orchestration/handoffs')) + [IO.Path]::DirectorySeparatorChar
    if (-not $qaReviewFull.StartsWith($qaReviewRoot, [StringComparison]::OrdinalIgnoreCase)) { throw 'Review must be exact project handoff evidence' }
    $ReviewEvidencePath = $qaReviewFull
    $qaBinding = Get-Content -LiteralPath (Join-Path $qaPrep 'source-binding.json') -Raw | ConvertFrom-Json
    $qaBase = Get-Content -LiteralPath (Join-Path $qaPrep 'base-pytest-metadata.json') -Raw | ConvertFrom-Json
    $qaCandidate = Get-Content -LiteralPath (Join-Path $qaPrep 'candidate-verification-lock.json') -Raw | ConvertFrom-Json
    $qaPlan = Get-Content -LiteralPath (Join-Path $qaPrep 'dependency-plan.json') -Raw | ConvertFrom-Json
    Assert-FixedInputs
    Assert-InstalledRecords
    if ($qaCandidate.packages.Count -ne 7) { throw 'Expected seven pinned packages' }
    New-OwnedDirectory $qaRun
    $qaLeasePath = Join-Path $qaRun 'execution-lease.lock'
    Assert-OutputPath $qaLeasePath
    $qaLease = [IO.File]::Open($qaLeasePath, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    $qaActivationName = $(if ($Mode -eq 'Initial') { 'activation-first' } else { 'activation-second' })
    $qaOverallPath = Join-Path $qaRun ($qaActivationName + '-terminal.json')
    if ($Mode -eq 'Initial') {
        foreach ($qaPath in @($qaWheels,$qaTarget,$qaTmp,$qaAuditPath,(Join-Path $qaRun 'activation-first.json'),(Join-Path $qaRun 'activation-second.json'))) {
            if (Test-Path -LiteralPath $qaPath) { throw 'Initial path already exists; no overwrite/reset/reuse' }
        }
    } else {
        $qaPriorPath = Join-Path $qaRun 'activation-first-terminal.json'
        $qaPrior = Get-Content -LiteralPath $qaPriorPath -Raw | ConvertFrom-Json
        if ($qaPrior.status -ne 'FAILED_STOP' -or $qaPrior.manifest_sha256 -cne $ManifestSha256 -or $qaPrior.activation_id -eq $ActivationId) { throw 'Second pytest requires distinct exact activation and known first failure for this manifest' }
        foreach ($qaName in @('interpreter-1','download-1','wheel-audit-1','offline-install-1','overlay-metadata-1')) {
            if ((Read-Terminal $qaName).exit_code -ne 0) { throw 'Prior dependency stage did not succeed' }
        }
        $qaFirstTest = Read-Terminal 'pytest-1'
        if ($qaFirstTest.exit_code -eq 0) { throw 'First sufficient PASS ends cycle; second test forbidden' }
        if (Test-Path -LiteralPath (Join-Path $qaRun 'activation-second.json')) { throw 'Second slot consumed or unknown' }
        if ($null -eq $qaPrior.target_snapshot_sha256) { throw 'Prior installed target binding absent' }
        $qaSnapshotHash = [string]$qaPrior.target_snapshot_sha256
        Assert-TargetSnapshot
        Assert-Wheels
        $qaAuditTerminal = Read-Terminal 'wheel-audit-1'
        Assert-Pin $qaAuditPath $qaAuditTerminal.audit_sha256
    }
    Write-NewJson (Join-Path $qaRun ($qaActivationName + '.json')) ([ordered]@{
        task='BACKEND-OCR-001'; mode=$Mode; activation_id=$ActivationId; manifest_sha256=$ManifestSha256
        review_path=$ReviewEvidencePath;review_sha256=$ReviewSha256;caller_correlation_tag=$CallerCorrelationTag
        wrapper_pid=$PID; started_at=$qaStart;authority='External explicit PM activation required; supplied identifiers alone are not proof'
    })
    $qaActivationWritten = $true
    $qaTestArgs = @('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_desktop_bootstrap_entry.py','--tb=short')
    if ($Mode -eq 'Initial') {
        New-OwnedDirectory $qaTmp
        $qaInterpreterCode = 'import json,os,struct,sys; ok=(sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,10) and sys.platform=="win32" and struct.calcsize("P")==8 and sys.flags.optimize==0 and os.path.normcase(os.path.abspath(sys.executable))==os.path.normcase(os.path.abspath(sys.argv[1]))); print(json.dumps({"executable":sys.executable,"version":sys.version,"pointer_bits":struct.calcsize("P")*8,"optimize":sys.flags.optimize})); sys.exit(0 if ok else 1)'
        Invoke-FixedStage 'interpreter-1' @('-B','-c',$qaInterpreterCode,$qaPy) $false
        New-OwnedDirectory $qaWheels
        $qaReq = Join-Path $qaPrep 'crypto-requirements.txt'
        $qaDownload = @('-B','-m','pip','--isolated','--disable-pip-version-check','--no-input','--no-cache-dir','download','--index-url','https://pypi.org/simple','--require-hashes','--only-binary=:all:','--no-deps','--platform','win_amd64','--implementation','cp','--python-version','3.12','--abi','cp312','--abi','abi3','--dest',$qaWheels,'-r',$qaReq)
        Invoke-FixedStage 'download-1' $qaDownload $false
        Assert-Wheels
        Invoke-FixedStage 'wheel-audit-1' @('-B','-c',[string]$qaPlan.future_scripts.wheel_audit,$qaPrep) $false
        $qaAuditTerminal = Read-Terminal 'wheel-audit-1'
        Assert-Pin $qaAuditPath $qaAuditTerminal.audit_sha256
        $qaAudit = Get-Content -LiteralPath $qaAuditPath -Raw | ConvertFrom-Json
        if ($qaAudit.status -ne 'AUDIT_PASS_NOT_INSTALL_AUTHORITY' -or $qaAudit.packages.Count -ne 7) { throw 'Wheel audit gate not passed' }
        Assert-Wheels
        if (Test-Path -LiteralPath $qaTarget) { throw 'Target must remain absent before offline install' }
        $qaInstall = @('-B','-m','pip','--isolated','--disable-pip-version-check','--no-input','--no-cache-dir','install','--no-index','--find-links',$qaWheels,'--require-hashes','--only-binary=:all:','--no-deps','--no-compile','--ignore-installed','--target',$qaTarget,'-r',$qaReq)
        Invoke-FixedStage 'offline-install-1' $qaInstall $false
        Write-NewJson $qaSnapshotPath ([ordered]@{manifest_sha256=$ManifestSha256;files=@(Get-TargetPins)})
        $qaSnapshotHash = Get-Sha $qaSnapshotPath
        Invoke-FixedStage 'overlay-metadata-1' @('-B','-c',[string]$qaPlan.future_scripts.overlay_metadata,$qaPrep) $true
        Invoke-FixedStage 'pytest-1' $qaTestArgs $true
    } else {
        Invoke-FixedStage 'pytest-2' $qaTestArgs $true
    }
    Assert-FixedInputs
    Write-NewJson $qaOverallPath ([ordered]@{
        status='COMPLETED_EXIT0_NOT_PRODUCT_ACCEPTANCE'; mode=$Mode;activation_id=$ActivationId
        manifest_sha256=$ManifestSha256; completed_at=[DateTimeOffset]::UtcNow.ToString('o')
        target_snapshot_sha256=$qaSnapshotHash
        test='tests/backend/test_desktop_bootstrap_entry.py';result='Read raw pytest counts; skipped tests are not PASS'; native='NOT_RUN'; product_readiness='HOLD'
        files=@(Get-ChildItem -LiteralPath $qaRun -File -Recurse | ForEach-Object { $_.FullName })
        environment='Child-only environment overrides disposed; parent process variables never changed'
    })
    $qaExit = 0
} catch {
    [Console]::Error.WriteLine('STOP: ' + $_.Exception.Message)
    if ($qaActivationWritten) {
        Write-NewJson $qaOverallPath ([ordered]@{
            status=$(if ($qaUnknownChild) { 'UNKNOWN_CHILD' } else { 'FAILED_STOP' })
            mode=$Mode;activation_id=$ActivationId;manifest_sha256=$ManifestSha256
            target_snapshot_sha256=$qaSnapshotHash
            completed_at=[DateTimeOffset]::UtcNow.ToString('o');error=$_.Exception.Message
            action='Preserve partial evidence; no retry/cleanup/budget reset. Unknown child requires original tool session terminal evidence.'
        })
    }
} finally {
    if ($null -ne $qaLease) { $qaLease.Dispose() }
    # No process-global environment is modified. Disposed ProcessStartInfo owns all overrides.
    foreach ($qaKey in $qaEnvKeys) {
        if ([Environment]::GetEnvironmentVariable($qaKey, 'Process') -cne $qaParentEnv[$qaKey]) {
            [Environment]::SetEnvironmentVariable($qaKey, $qaParentEnv[$qaKey], 'Process')
        }
    }
}
exit $qaExit

