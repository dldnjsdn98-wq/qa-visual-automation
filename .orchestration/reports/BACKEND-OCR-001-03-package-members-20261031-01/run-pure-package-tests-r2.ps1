[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaRoot=[IO.Path]::GetFullPath('C:/Dev/qa-visual-automation')
$qaPrep=[IO.Path]::GetFullPath((Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-package-members-20261031-01'))
$qaPrior=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01'
$qaPlanPath=Join-Path $qaPrep 'test-plan-r2.json'
$qaEncoding=[Text.UTF8Encoding]::new($false)
$qaTarget=Join-Path $qaPrior 'crypto-target'
$qaSnapshotPath=Join-Path $qaPrior 'run-evidence/target-snapshot.json'
$qaSnapshotHash='4869b2a558a1c7f2990e679a20e86562d00144714c44046dc81498667eae0b3d'
$qaLease=$null; $qaOut=$null; $qaErr=$null; $qaProc=$null; $qaStarted=$false; $qaExited=$false; $qaRecorded=$false; $qaExit=1
try {
    if($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne $qaPrep){throw 'FIXED_POWERSHELL_OR_LOCATION'}
    if((Get-FileHash -LiteralPath $qaPlanPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $PlanSha256){throw 'PLAN_DRIFT'}
    $qaPlan=Get-Content -LiteralPath $qaPlanPath -Raw | ConvertFrom-Json
    $qaLibrary=Join-Path $qaPrior 'run-fixed-crypto-test.ps1'
    if((Get-FileHash -LiteralPath $qaLibrary -Algorithm SHA256).Hash.ToLowerInvariant() -cne 'd53806d0fe8c6c1c53ebd1d360e991623c36e73320c2ce82b93d15c77a3f1740'){throw 'REVIEWED_IO_GUARDS_DRIFT'}
    $qaTokens=$null; $qaErrors=$null
    $qaAst=[Management.Automation.Language.Parser]::ParseFile($qaLibrary,[ref]$qaTokens,[ref]$qaErrors)
    $qaFunctions=@($qaAst.EndBlock.Statements | Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst]})
    if($qaErrors.Count -or $qaFunctions.Count -ne 13){throw 'GUARD_DECLARATIONS'}
    foreach($qaFunction in $qaFunctions){ . ([scriptblock]::Create($qaFunction.Extent.Text)) }
    $qaBase=Get-Content -LiteralPath (Join-Path $qaPrior 'base-pytest-metadata.json') -Raw | ConvertFrom-Json
    function Confirm-Inputs {
        Assert-Pin $qaPlanPath $PlanSha256
        foreach($qaPin in $qaPlan.artifacts){Assert-Pin (Join-Path $qaRoot $qaPin.path) $qaPin.sha256 $qaPin.length}
        foreach($qaPin in $qaPlan.source_pins){Assert-Pin (Join-Path $qaRoot $qaPin.path) $qaPin.sha256 $qaPin.length}
        foreach($qaDist in @($qaBase.base_pytest)+@($qaBase.pip)){Assert-Pin $qaDist.metadata_path $qaDist.metadata_sha256; Assert-Pin $qaDist.record_path $qaDist.record_sha256}
        Assert-TargetSnapshot
        if(Test-Path -LiteralPath (Join-Path $qaPrep 'unused-pycache')){throw 'UNEXPECTED_BYTECODE'}
    }
    Confirm-Inputs
    Assert-InstalledRecords
    $qaLeasePath=Join-Path $qaPrior 'run-evidence/execution-lease.lock'
    Assert-SafePath $qaLeasePath
    $qaLease=[IO.File]::Open($qaLeasePath,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $qaFirst=Get-Content -LiteralPath (Join-Path $qaPrep 'execution-1/terminal.json') -Raw | ConvertFrom-Json
    if($qaFirst.status -ne 'EXITED' -or $qaFirst.exit_code -ne 1){throw 'PRIOR_FAILURE_TERMINAL_REQUIRED'}
    $qaRun=Join-Path $qaPrep 'execution-2'
    if(Test-Path -LiteralPath $qaRun){throw 'ATTEMPT1_ALREADY_CONSUMED_OR_UNKNOWN'}
    New-OwnedDirectory $qaRun
    $qaTerminalPath=Join-Path $qaRun 'terminal.json'
    $qaTmp=Join-Path $qaRun 'tmp'; New-OwnedDirectory $qaTmp
    $qaArgs=@('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_desktop_builder_binding.py','--tb=short')
    $qaEnv=[ordered]@{PYTHONNOUSERSITE='1';PYTHONDONTWRITEBYTECODE='1';PYTHONPYCACHEPREFIX=(Join-Path $qaPrep 'unused-pycache');PYTEST_DISABLE_PLUGIN_AUTOLOAD='1';PYTEST_ADDOPTS='';PYTEST_PLUGINS='';PYTHONHOME=$null;PYTHONOPTIMIZE=$null;PYTHONINSPECT=$null;PYTHONPATH=($qaTarget+';'+$qaRoot);TMP=$qaTmp;TEMP=$qaTmp}
    $qaPy=Join-Path $qaRoot '.venv/Scripts/python.exe'
    Write-NewJson (Join-Path $qaRun 'intent.json') ([ordered]@{task='BACKEND-OCR-001';scope='Pure package-member intake and mapping only';authority='PM existing package-members delegation 2026-10-31';plan_sha256=$PlanSha256;attempt=2;cycle_maximum=2;automatic_retry=$false;executable=$qaPy;arguments=$qaArgs;cwd=$qaRoot;environment=$qaEnv;wrapper_pid=$PID;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    $qaRecorded=$true
    $qaStdout=Join-Path $qaRun 'stdout.bin'; $qaStderr=Join-Path $qaRun 'stderr.bin'
    $qaOut=[IO.File]::Open($qaStdout,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaErr=[IO.File]::Open($qaStderr,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaInfo=[Diagnostics.ProcessStartInfo]::new()
    $qaInfo.FileName=$qaPy; $qaInfo.WorkingDirectory=$qaRoot; $qaInfo.UseShellExecute=$false; $qaInfo.CreateNoWindow=$true
    $qaInfo.RedirectStandardOutput=$true; $qaInfo.RedirectStandardError=$true; $qaInfo.RedirectStandardInput=$true
    foreach($qaArg in $qaArgs){$qaInfo.ArgumentList.Add($qaArg)}
    foreach($qaKey in $qaEnv.Keys){if($null -eq $qaEnv[$qaKey]){[void]$qaInfo.Environment.Remove($qaKey)}else{$qaInfo.Environment[$qaKey]=[string]$qaEnv[$qaKey]}}
    $qaProc=[Diagnostics.Process]::new(); $qaProc.StartInfo=$qaInfo
    if(-not $qaProc.Start()){throw 'CHILD_START_FAILED_NO_RETRY'}
    $qaStarted=$true; $qaProc.StandardInput.Close()
    $qaOutTask=$qaProc.StandardOutput.BaseStream.CopyToAsync($qaOut); $qaErrTask=$qaProc.StandardError.BaseStream.CopyToAsync($qaErr)
    Write-NewJson (Join-Path $qaRun 'process.json') ([ordered]@{child_pid=$qaProc.Id;wrapper_pid=$PID;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    [Console]::WriteLine('PURE_BUILDER_TEST_STARTED child_pid='+$qaProc.Id)
    $qaProc.WaitForExit(); $qaExited=$true
    [void]$qaOutTask.GetAwaiter().GetResult(); [void]$qaErrTask.GetAwaiter().GetResult()
    $qaOut.Flush($true); $qaErr.Flush($true); $qaOut.Dispose(); $qaOut=$null; $qaErr.Dispose(); $qaErr=$null
    $qaCode=$qaProc.ExitCode
    Write-NewJson $qaTerminalPath ([ordered]@{status='EXITED';exit_code=$qaCode;plan_sha256=$PlanSha256;child_pid=$qaProc.Id;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');stdout=[ordered]@{path=$qaStdout;length=(Get-Item -LiteralPath $qaStdout).Length;sha256=(Get-Sha $qaStdout)};stderr=[ordered]@{path=$qaStderr;length=(Get-Item -LiteralPath $qaStderr).Length;sha256=(Get-Sha $qaStderr)}})
    if($qaCode -ne 0){throw ('PYTEST_FAILED_STOP exit='+$qaCode)}
    Confirm-Inputs
    Write-NewJson (Join-Path $qaRun 'post-check.json') ([ordered]@{status='INPUT_AND_TARGET_PINS_UNCHANGED';plan_sha256=$PlanSha256;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');build='NOT_RUN';native='NOT_RUN';environment='Child-only overrides; parent process unchanged'})
    $qaExit=0
} catch {
    [Console]::Error.WriteLine('STOP: '+$_.Exception.Message)
    if($qaRecorded){Write-NewJson (Join-Path $qaRun 'stop.json') ([ordered]@{status=$(if($qaStarted -and -not $qaExited){'UNKNOWN_CHILD'}else{'FAILED_STOP'});error=$_.Exception.Message;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');next='No duplicate, reset, fallback or automatic retry'})}
} finally {
    if($null -ne $qaOut){$qaOut.Dispose()}; if($null -ne $qaErr){$qaErr.Dispose()}; if($null -ne $qaProc){$qaProc.Dispose()}; if($null -ne $qaLease){$qaLease.Dispose()}
}
exit $qaExit

