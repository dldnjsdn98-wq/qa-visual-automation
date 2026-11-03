[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaRoot=[IO.Path]::GetFullPath('C:/Dev/qa-visual-automation')
$qaOwn=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-native-supply-binding-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'test-plan.json'
$qaRun=Join-Path $qaOwn 'execution-1'

$qaEncoding=[Text.UTF8Encoding]::new($false)
function New-Json($Path,$Value){
    $bytes=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 20)+[Environment]::NewLine)
    $file=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
}
function Confirm-Pins{
    if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){throw 'PLAN_DRIFT'}
    foreach($pin in $qaPlan.pins){$path=Join-Path $qaRoot $pin.path;if((Get-Item -LiteralPath $path).Length -ne $pin.length -or (Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -cne $pin.sha256){throw ('PIN_DRIFT '+$pin.path)}}
    foreach($qaDist in @($qaBase.base_pytest)+@($qaBase.pip)){Assert-Pin $qaDist.metadata_path $qaDist.metadata_sha256;Assert-Pin $qaDist.record_path $qaDist.record_sha256}
    Assert-TargetSnapshot
}
if($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaOwn)){throw 'FIXED_PS7_LOCATION'}
$qaCursor=[IO.Path]::GetFullPath($qaOwn)
while($qaCursor){if(((Get-Item -LiteralPath $qaCursor -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)-ne 0){throw 'REPARSE'};$qaCursor=[IO.Path]::GetDirectoryName($qaCursor)}
if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){throw 'PLAN_DRIFT'}
$qaPlan=Get-Content -LiteralPath $qaPlanPath -Raw|ConvertFrom-Json
$qaPrep=$qaOwn
$qaPrior=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-desktop-derivative-preparation-20261031-01'
$qaTarget=Join-Path $qaPrior 'crypto-target'
$qaSnapshotPath=Join-Path $qaPrior 'run-evidence/target-snapshot.json'
$qaSnapshotHash='4869b2a558a1c7f2990e679a20e86562d00144714c44046dc81498667eae0b3d'
$qaLibrary=Join-Path $qaPrior 'run-fixed-crypto-test.ps1'
if((Get-FileHash -LiteralPath $qaLibrary).Hash.ToLowerInvariant() -cne 'd53806d0fe8c6c1c53ebd1d360e991623c36e73320c2ce82b93d15c77a3f1740'){throw 'REVIEWED_GUARDS_DRIFT'}
$qaTokens=$null;$qaErrors=$null
$qaAst=[Management.Automation.Language.Parser]::ParseFile($qaLibrary,[ref]$qaTokens,[ref]$qaErrors)
$qaFunctions=@($qaAst.EndBlock.Statements|Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst]})
if($qaErrors.Count -or $qaFunctions.Count -ne 13){throw 'GUARD_DECLARATIONS'}
foreach($qaFunction in $qaFunctions){. ([scriptblock]::Create($qaFunction.Extent.Text))}
$qaBase=Get-Content -LiteralPath (Join-Path $qaPrior 'base-pytest-metadata.json') -Raw|ConvertFrom-Json
Confirm-Pins
Assert-InstalledRecords
$qaLeasePath=Join-Path $qaPrior 'run-evidence/execution-lease.lock'
Assert-SafePath $qaLeasePath
$qaLease=[IO.File]::Open($qaLeasePath,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
if(Test-Path -LiteralPath $qaRun){throw 'EXECUTION_CONSUMED_OR_UNKNOWN_NO_RETRY'}
if((Test-Path -LiteralPath (Join-Path $qaOwn 'unused-pycache'))){throw 'OUTPUT_OR_CACHE_EXISTS_STOP'}
[void][IO.Directory]::CreateDirectory($qaRun)
$qaTmp=Join-Path $qaRun 'tmp';[void][IO.Directory]::CreateDirectory($qaTmp)
$qaSelf=[Diagnostics.Process]::GetCurrentProcess()
$qaWrapperIdentity=[ordered]@{pid=$PID;start_utc=$qaSelf.StartTime.ToUniversalTime().ToString('o');invocation=[Guid]::NewGuid().ToString('D')}
$qaInfo=[Diagnostics.ProcessStartInfo]::new();$qaInfo.FileName=$qaPlan.executable;$qaInfo.WorkingDirectory=$qaRoot;$qaInfo.UseShellExecute=$false;$qaInfo.CreateNoWindow=$true
$qaInfo.RedirectStandardOutput=$true;$qaInfo.RedirectStandardError=$true;$qaInfo.RedirectStandardInput=$true
foreach($arg in $qaPlan.arguments){$qaInfo.ArgumentList.Add($arg)}
$qaEnv=[ordered]@{PYTHONNOUSERSITE='1';PYTHONDONTWRITEBYTECODE='1';PYTHONPYCACHEPREFIX=(Join-Path $qaOwn 'unused-pycache');PYTEST_DISABLE_PLUGIN_AUTOLOAD='1';PYTEST_ADDOPTS='';PYTEST_PLUGINS='';PYTHONHOME=$null;PYTHONOPTIMIZE=$null;PYTHONINSPECT=$null;PYTHONPATH=($qaTarget+';'+$qaRoot);TMP=$qaTmp;TEMP=$qaTmp}
foreach($qaKey in $qaEnv.Keys){if($null -eq $qaEnv[$qaKey]){[void]$qaInfo.Environment.Remove($qaKey)}else{$qaInfo.Environment[$qaKey]=[string]$qaEnv[$qaKey]}}
New-Json (Join-Path $qaRun 'intent.json') ([ordered]@{plan_sha256=$PlanSha256;wrapper=$qaWrapperIdentity;executable=$qaInfo.FileName;argv=$qaPlan.arguments;child_wait_ms=60000;common_drain_ms=10000;termination_confirm_ms=5000;attempt=1;maximum_attempts=1;cycle_maximum=2;environment=$qaEnv})
$qaProc=$null;$qaHandle=$null;$qaOut=$null;$qaErr=$null;$qaOutTask=$null;$qaErrTask=$null;$qaPhaseTask=$null
$qaStarted=$false;$qaExited=$false;$qaTimedOut=$false;$qaIoClean=$false;$qaDisposed=$false;$qaKillRequested=$false;$qaIdentitySafe=$false
$qaChildIdentity=$null;$qaError=$null;$qaCleanupError=$null;$qaKillError=$null;$qaChildCode=$null;$qaExit=1
try{
    $qaOut=[IO.FileStream]::new((Join-Path $qaRun 'stdout.bin'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,65536,[IO.FileOptions]::Asynchronous)
    $qaErr=[IO.FileStream]::new((Join-Path $qaRun 'stderr.bin'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,65536,[IO.FileOptions]::Asynchronous)
    $qaProc=[Diagnostics.Process]::new();$qaProc.StartInfo=$qaInfo
    if(-not $qaProc.Start()){throw 'CHILD_START_FAILED_NO_RETRY'};$qaStarted=$true
    $qaChildClock=[Diagnostics.Stopwatch]::StartNew()
    $qaChildIdentity=[ordered]@{pid=$qaProc.Id;start_utc=$null;retained_handle=$null}
    $qaHandle=$qaProc.SafeHandle
    $qaChildIdentity.start_utc=$qaProc.StartTime.ToUniversalTime().ToString('o')
    $qaChildIdentity.retained_handle=$qaHandle.DangerousGetHandle().ToInt64().ToString('x')
    $qaIdentitySafe=-not $qaHandle.IsClosed -and -not $qaHandle.IsInvalid
    $qaProc.StandardInput.Close()
    $qaOutTask=$qaProc.StandardOutput.BaseStream.CopyToAsync($qaOut);$qaErrTask=$qaProc.StandardError.BaseStream.CopyToAsync($qaErr)
    New-Json (Join-Path $qaRun 'process.json') ([ordered]@{child=$qaChildIdentity;wrapper=$qaWrapperIdentity;identity_safe=$qaIdentitySafe})
    [Console]::WriteLine('NATIVE_SUPPLY_TEST_CHILD_STARTED pid='+$qaChildIdentity.pid)
    $qaLeft=[int][Math]::Max(0,[Math]::Floor(60000-$qaChildClock.Elapsed.TotalMilliseconds))
    $qaExited=$qaProc.WaitForExit($qaLeft)
    if(-not $qaExited -or $qaChildClock.Elapsed.TotalMilliseconds -gt 60000){$qaTimedOut=$true;$qaError='CHILD_DEADLINE_EXPIRED'}
}catch{$qaError=$_.Exception.Message}

# Only the same Process object and retained handle obtained from this Start are
# eligible for one request. No PID reacquisition, process-name lookup or tree kill.
if($qaStarted -and -not $qaExited){
    $qaTerminationClock=[Diagnostics.Stopwatch]::StartNew()
    try{
        if(-not $qaIdentitySafe -or $null -eq $qaHandle -or $qaHandle.IsClosed -or $qaHandle.IsInvalid -or
           -not [object]::ReferenceEquals($qaHandle,$qaProc.SafeHandle) -or $qaProc.Id -ne $qaChildIdentity.pid -or
           $qaProc.StartTime.ToUniversalTime().ToString('o') -cne $qaChildIdentity.start_utc){throw 'OWNED_CHILD_IDENTITY_UNSAFE_NO_KILL'}
        if(-not $qaProc.HasExited){$qaKillRequested=$true;$qaProc.Kill()}
        $qaLeft=[int][Math]::Max(0,[Math]::Floor(5000-$qaTerminationClock.Elapsed.TotalMilliseconds))
        $qaExited=$qaProc.WaitForExit($qaLeft)
        if(-not $qaExited -or $qaTerminationClock.Elapsed.TotalMilliseconds -gt 5000){$qaKillError='TERMINATION_DEADLINE_UNCONFIRMED'}
    }catch{$qaKillError=$_.Exception.Message}
}

# COPY, FLUSH and async DISPOSE share one monotonic ten-second deadline. A task's
# result is inspected only after completion; pending cleanup is never sync-waited.
$qaDrainClock=[Diagnostics.Stopwatch]::StartNew()
try{
    if($null -eq $qaOutTask -or $null -eq $qaErrTask){throw 'COPY_TASKS_NOT_ESTABLISHED'}
    foreach($qaPhase in @('COPY','FLUSH','DISPOSE')){
        switch($qaPhase){
            'COPY' {$qaPhaseTask=[Threading.Tasks.Task]::WhenAll([Threading.Tasks.Task[]]@($qaOutTask,$qaErrTask))}
            'FLUSH' {$qaPhaseTask=[Threading.Tasks.Task]::WhenAll([Threading.Tasks.Task[]]@($qaOut.FlushAsync(),$qaErr.FlushAsync()))}
            'DISPOSE' {$qaPhaseTask=[Threading.Tasks.Task]::WhenAll([Threading.Tasks.Task[]]@($qaOut.DisposeAsync().AsTask(),$qaErr.DisposeAsync().AsTask()))}
        }
        $qaLeft=[int][Math]::Max(0,[Math]::Floor(10000-$qaDrainClock.Elapsed.TotalMilliseconds))
        if($qaLeft -eq 0){$qaTimedOut=$true;throw ('COMMON_DRAIN_DEADLINE_'+$qaPhase)}
        if(-not $qaPhaseTask.IsCompleted -and -not $qaPhaseTask.Wait($qaLeft)){$qaTimedOut=$true;throw ('COMMON_DRAIN_DEADLINE_'+$qaPhase)}
        if(-not $qaPhaseTask.IsCompleted){throw 'TASK_COMPLETION_UNCONFIRMED'}
        [void]$qaPhaseTask.GetAwaiter().GetResult()
        if($qaDrainClock.Elapsed.TotalMilliseconds -gt 10000){$qaTimedOut=$true;throw ('COMMON_DRAIN_DEADLINE_'+$qaPhase)}
        if($qaPhase -eq 'DISPOSE'){$qaDisposed=$true}
    }
    $qaIoClean=$true
}catch{$qaCleanupError=$_.Exception.Message}
if($qaExited){try{$qaChildCode=$qaProc.ExitCode}catch{$qaExited=$false;$qaError='EXIT_CODE_UNCONFIRMED'}}
$qaIoDrained=$qaIoClean -and -not $qaTimedOut
$qaUncertain=$qaStarted -and (-not $qaExited -or -not $qaIoDrained -or $null -ne $qaCleanupError -or $null -ne $qaKillError -or $qaTimedOut)
$qaStatus=if($qaUncertain){'UNKNOWN_STOP_NO_OVERLAP'}elseif(-not $qaStarted){'FAILED_BEFORE_CHILD'}elseif($null -ne $qaError){'FAILED_STOP'}else{'EXITED'}
$qaEvidence=[ordered]@{status=$qaStatus;child=$qaChildIdentity;wrapper=$qaWrapperIdentity;plan_sha256=$PlanSha256;exit_code=$qaChildCode;child_exit_confirmed=$qaExited;io_drained=$qaIoDrained;copy_out_completed=($null -ne $qaOutTask -and $qaOutTask.IsCompleted);copy_err_completed=($null -ne $qaErrTask -and $qaErrTask.IsCompleted);async_dispose_completed=$qaDisposed;timed_out=$qaTimedOut;termination_requests=[int]$qaKillRequested;error=$qaError;termination_error=$qaKillError;cleanup_error=$qaCleanupError;completed_utc=[DateTimeOffset]::UtcNow.ToString('o');no_retry=$true;no_overlap=$true}
if(-not $qaIoDrained){
    $qaEvidence.partial_paths=@((Join-Path $qaRun 'stdout.bin'),(Join-Path $qaRun 'stderr.bin'))
    $qaEvidence.partial_files='May be buffered/changing; not final hashes or complete capture'
}
# Do not dispose Process/pipe readers or pending FileStreams in a finally block.
# Keep references rooted through script exit; Dispose/GC is not exit evidence.
$global:qaBoundedCaptureHold=@($qaLease,$qaSelf,$qaProc,$qaHandle,$qaOut,$qaErr,$qaOutTask,$qaErrTask,$qaPhaseTask)
try{
    if($qaIoDrained){
        $qaEvidence.stdout_sha256=(Get-FileHash (Join-Path $qaRun 'stdout.bin')).Hash.ToLowerInvariant()
        $qaEvidence.stderr_sha256=(Get-FileHash (Join-Path $qaRun 'stderr.bin')).Hash.ToLowerInvariant()
    }
    New-Json (Join-Path $qaRun 'terminal.json') $qaEvidence
    if($qaStatus -ne 'EXITED' -or $qaChildCode -ne 0 -or -not $qaIoDrained){throw 'NON_SUCCESS_STOP_NO_RETRY'}
    Confirm-Pins
    New-Json (Join-Path $qaRun 'post-check.json') ([ordered]@{status='ALL_FIXED_INPUT_PINS_UNCHANGED';plan_sha256=$PlanSha256;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    $qaExit=0
}catch{
    [Console]::Error.WriteLine('STOP_NO_RETRY: '+$_.Exception.Message)
    $qaStopStatus=if($qaUncertain){'UNKNOWN_STOP_NO_OVERLAP'}elseif($qaStatus -ne 'EXITED'){$qaStatus}elseif($qaChildCode -ne 0){'FAILED_CHILD_EXIT'}else{'UNKNOWN_EVIDENCE_OR_POSTPIN_STOP'}
    try{New-Json (Join-Path $qaRun 'stop.json') ([ordered]@{status=$qaStopStatus;reason=$_.Exception.Message;child=$qaChildIdentity;wrapper=$qaWrapperIdentity;no_overlap=$true;next='PM escalation only; preserve run/output/partial streams; no fallback/reset'})}catch{[Console]::Error.WriteLine('EVIDENCE_WRITE_FAILED_KEEP_UNKNOWN_NO_OVERLAP')}
}
exit $qaExit
