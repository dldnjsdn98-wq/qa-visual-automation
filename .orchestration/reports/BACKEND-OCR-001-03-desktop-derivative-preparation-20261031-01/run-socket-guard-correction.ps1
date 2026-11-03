[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$BindingSha256,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$')][string]$ActivationId,
    [Parameter(Mandatory)][string]$ReviewEvidencePath,
    [Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$ReviewSha256,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$')][string]$CallerCorrelationTag
)
# Correction preparation only. Not the old same-source SecondPytest grant.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$qaExit = 1; $qaLease = $null; $qaActivated = $false; $qaUnknownChild = $false
$qaRoot = [IO.Path]::GetFullPath('C:/Dev/qa-visual-automation')
$qaPrep = [IO.Path]::GetFullPath((Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01'))
$qaBindingPath = Join-Path $qaPrep 'socket-guard-correction-binding.json'
$qaPriorRun = Join-Path $qaPrep 'run-evidence'
$qaRun = $qaPriorRun
$qaPy = Join-Path $qaRoot '.venv/Scripts/python.exe'
$qaTmp = Join-Path $qaPrep 'pip-tmp'
$qaTarget = Join-Path $qaPrep 'crypto-target'
$qaWheels = Join-Path $qaPrep 'wheelhouse'
$qaUnusedCache = Join-Path $qaPrep 'unused-pycache'
$qaAuditPath = Join-Path $qaPrep 'wheel-metadata-audit.json'
$qaSnapshotPath = Join-Path $qaPriorRun 'target-snapshot.json'
$qaEncoding = [Text.UTF8Encoding]::new($false)
$ManifestSha256 = 'f9b894276da1e50eef6e0c6e0dd708344dfc1b1a61aafb7051373cdb9a5b856d'
$qaManifestPath = Join-Path $qaPrep 'execution-manifest.json'
$Mode = 'ChangedFixtureCorrection'
try {
    if ($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne $qaPrep) { throw 'Wrong fixed PowerShell/report location' }
    if ((Get-FileHash -LiteralPath $qaBindingPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $BindingSha256) { throw 'Correction binding drift' }
    $qaCorrection = Get-Content -LiteralPath $qaBindingPath -Raw | ConvertFrom-Json
    if ($qaCorrection.kind -ne 'CHANGED_FIXTURE_CORRECTION_ONE_REMAINING_EXECUTION') { throw 'Wrong correction scope' }
    # Import only immutable, reviewed top-level function declarations.
    # No initializer, Initial/SecondPytest main body, or untrusted command string is run.
    $qaOldWrapper = Join-Path $qaPrep 'run-fixed-crypto-test.ps1'
    if ((Get-FileHash -LiteralPath $qaOldWrapper -Algorithm SHA256).Hash.ToLowerInvariant() -cne 'd53806d0fe8c6c1c53ebd1d360e991623c36e73320c2ce82b93d15c77a3f1740') { throw 'Reviewed capture functions drift' }
    $qaTokens = $null; $qaErrors = $null
    $qaAst = [Management.Automation.Language.Parser]::ParseFile($qaOldWrapper,[ref]$qaTokens,[ref]$qaErrors)
    $qaFunctions = @($qaAst.EndBlock.Statements | Where-Object { $_ -is [Management.Automation.Language.FunctionDefinitionAst] })
    $qaExpected = @('Assert-SafePath','Assert-OutputPath','Get-Sha','Assert-Pin','Write-NewJson','New-OwnedDirectory','Assert-FixedInputs','Get-TargetPins','Assert-TargetSnapshot','Assert-InstalledRecords','Assert-Wheels','Read-Terminal','Invoke-FixedStage')
    if ($qaErrors.Count -or $qaFunctions.Count -ne 13 -or @(Compare-Object @($qaFunctions.Name | Sort-Object) @($qaExpected | Sort-Object)).Count) { throw 'Reviewed function declaration set mismatch' }
    foreach ($qaFunction in $qaFunctions) { . ([scriptblock]::Create($qaFunction.Extent.Text)) }
    Assert-Pin $qaBindingPath $BindingSha256
    foreach ($qaPin in $qaCorrection.artifacts) { Assert-Pin (Join-Path $qaRoot $qaPin.path) $qaPin.sha256 $qaPin.length }
    $qaSelf = @($qaCorrection.artifacts | Where-Object { [IO.Path]::GetFullPath((Join-Path $qaRoot $_.path)) -eq [IO.Path]::GetFullPath($PSCommandPath) })
    if ($qaSelf.Count -ne 1) { throw 'Correction entry missing from binding' }
    $qaReviewRoot = [IO.Path]::GetFullPath((Join-Path $qaRoot '.orchestration/handoffs')) + [IO.Path]::DirectorySeparatorChar
    $ReviewEvidencePath = [IO.Path]::GetFullPath($ReviewEvidencePath)
    if (-not $ReviewEvidencePath.StartsWith($qaReviewRoot,[StringComparison]::OrdinalIgnoreCase)) { throw 'Review outside project handoffs' }
    $qaManifest = Get-Content -LiteralPath $qaManifestPath -Raw | ConvertFrom-Json
    $qaBinding = Get-Content -LiteralPath (Join-Path $qaPrep 'source-binding.json') -Raw | ConvertFrom-Json
    $qaBase = Get-Content -LiteralPath (Join-Path $qaPrep 'base-pytest-metadata.json') -Raw | ConvertFrom-Json
    # Explicit derivative ONLY: old file/manifest/pins remain immutable.
    $qaReplacement = @($qaBinding.source_pins | Where-Object { $_.path -eq 'tests/backend/test_desktop_bootstrap_entry.py' })
    if ($qaReplacement.Count -ne 1 -or $qaReplacement[0].sha256 -cne $qaCorrection.original_test_sha256) { throw 'Unexpected original test binding' }
    $qaReplacement[0].sha256 = $qaCorrection.corrected_test.sha256
    $qaReplacement[0].length = $qaCorrection.corrected_test.length
    $qaSnapshotHash = [string]$qaCorrection.target_snapshot_sha256
    Assert-FixedInputs
    Assert-InstalledRecords
    $qaLeasePath = Join-Path $qaPriorRun 'execution-lease.lock'
    Assert-SafePath $qaLeasePath
    $qaLease = [IO.File]::Open($qaLeasePath,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $qaFirst = Get-Content -LiteralPath (Join-Path $qaPriorRun 'activation-first-terminal.json') -Raw | ConvertFrom-Json
    if ($qaFirst.status -ne 'FAILED_STOP' -or $qaFirst.manifest_sha256 -cne $ManifestSha256 -or $qaFirst.target_snapshot_sha256 -cne $qaSnapshotHash) { throw 'First attempt is not the known confirmed failed source' }
    foreach ($qaName in @('interpreter-1','download-1','wheel-audit-1','offline-install-1','overlay-metadata-1')) { if ((Read-Terminal $qaName).exit_code -ne 0) { throw 'Prior dependency stage not successful' } }
    if ((Read-Terminal 'pytest-1').exit_code -ne 1) { throw 'Prior fixed test failure missing' }
    if (Test-Path -LiteralPath (Join-Path $qaPriorRun 'activation-second.json')) { throw 'Historical slot2 already consumed or unknown' }
    Assert-Pin $qaAuditPath $qaCorrection.audit_sha256
    $qaRun = Join-Path $qaPrep 'socket-guard-correction-evidence'
    Assert-OutputPath $qaRun
    if (Test-Path -LiteralPath $qaRun) { throw 'Correction already consumed/unknown; no retry or reset' }
    New-OwnedDirectory $qaRun
    $qaOverallPath = Join-Path $qaRun 'correction-terminal.json'
    Write-NewJson (Join-Path $qaRun 'correction-activation.json') ([ordered]@{
        mode=$Mode;activation_id=$ActivationId;binding_sha256=$BindingSha256;original_manifest_sha256=$ManifestSha256
        original_test_sha256=$qaCorrection.original_test_sha256;corrected_test=$qaCorrection.corrected_test
        first_actual_session=84176;total_problem_execution=2;maximum_total_problem_executions=2
        review_path=$ReviewEvidencePath;review_sha256=$ReviewSha256;caller_correlation_tag=$CallerCorrelationTag
        authority='Separate exact PM correction activation required after08 review; not old SecondPytest'
        started_at=[DateTimeOffset]::UtcNow.ToString('o')
    })
    $qaActivated = $true
    Assert-Pin $qaBindingPath $BindingSha256
    Invoke-FixedStage 'pytest-2' @('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_desktop_bootstrap_entry.py','--tb=short') $true
    Assert-Pin $qaBindingPath $BindingSha256
    Write-NewJson $qaOverallPath ([ordered]@{status='CORRECTION_EXIT0_READ_ACTUAL_COUNTS';binding_sha256=$BindingSha256;activation_id=$ActivationId;total_problem_executions=2;completed_at=[DateTimeOffset]::UtcNow.ToString('o');native='NOT_RUN';readiness='HOLD';environment='Only reviewed child environment overrides; parent process never changed'})
    $qaExit = 0
} catch {
    [Console]::Error.WriteLine('STOP: ' + $_.Exception.Message)
    if ($qaActivated) { Write-NewJson $qaOverallPath ([ordered]@{status=$(if($qaUnknownChild){'UNKNOWN_CHILD'}else{'FAILED_STOP'});binding_sha256=$BindingSha256;activation_id=$ActivationId;total_problem_executions=2;error=$_.Exception.Message;completed_at=[DateTimeOffset]::UtcNow.ToString('o');next='STOP no further execution or reset'}) }
} finally {
    if ($null -ne $qaLease) { $qaLease.Dispose() }
}
exit $qaExit

