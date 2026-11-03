[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaRoot='C:/Dev/qa-visual-automation'
$qaOwn=Join-Path $qaRoot '.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'isolated-observation-plan.json'
$qaRun=Join-Path $qaOwn 'static-observation-isolated-execution-1'
$qaEncoding=[Text.UTF8Encoding]::new($false)
function New-Json($Path,$Value){
    $bytes=$qaEncoding.GetBytes(($Value|ConvertTo-Json -Depth 20)+[Environment]::NewLine)
    $file=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
}
function Confirm-Pins{
    if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){throw 'PLAN_DRIFT'}
    foreach($pin in $qaPlan.pins){$path=Join-Path $qaRoot $pin.path;if((Get-Item -LiteralPath $path).Length -ne $pin.length -or (Get-FileHash -LiteralPath $path).Hash.ToLowerInvariant() -cne $pin.sha256){throw ('PIN_DRIFT '+$pin.path)}}
}
if($PSVersionTable.PSVersion.Major -lt 7 -or [IO.Path]::GetFullPath($PSScriptRoot) -ne [IO.Path]::GetFullPath($qaOwn)){throw 'FIXED_PS7_LOCATION'}
$qaCursor=[IO.Path]::GetFullPath($qaOwn)
while($qaCursor){if(((Get-Item -LiteralPath $qaCursor -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)-ne 0){throw 'REPARSE'};$qaCursor=[IO.Path]::GetDirectoryName($qaCursor)}
if((Get-FileHash -LiteralPath $qaPlanPath).Hash.ToLowerInvariant() -cne $PlanSha256){throw 'PLAN_DRIFT'}
$qaPlan=Get-Content -LiteralPath $qaPlanPath -Raw|ConvertFrom-Json
Confirm-Pins
if(Test-Path -LiteralPath $qaRun){throw 'EXECUTION_CONSUMED_OR_UNKNOWN_NO_RETRY'}
[void][IO.Directory]::CreateDirectory($qaRun)
$qaInfo=[Diagnostics.ProcessStartInfo]::new();$qaInfo.FileName=$qaPlan.executable;$qaInfo.WorkingDirectory=$qaRoot;$qaInfo.UseShellExecute=$false;$qaInfo.CreateNoWindow=$true
$qaInfo.RedirectStandardOutput=$true;$qaInfo.RedirectStandardError=$true;$qaInfo.RedirectStandardInput=$true
foreach($arg in $qaPlan.arguments){$qaInfo.ArgumentList.Add($arg)}
New-Json (Join-Path $qaRun 'intent.json') ([ordered]@{plan_sha256=$PlanSha256;wrapper_pid=$PID;executable=$qaInfo.FileName;argv=$qaPlan.arguments;attempt=1;maximum_attempts=1;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
$qaProc=$null;$qaOut=$null;$qaErr=$null;$qaStarted=$false;$qaExited=$false;$qaExit=1
try{
    $qaOut=[IO.File]::Open((Join-Path $qaRun 'stdout.bin'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaErr=[IO.File]::Open((Join-Path $qaRun 'stderr.bin'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaProc=[Diagnostics.Process]::new();$qaProc.StartInfo=$qaInfo
    if(-not $qaProc.Start()){throw 'CHILD_START_FAILED_NO_RETRY'};$qaStarted=$true;$qaProc.StandardInput.Close()
    $qaOutTask=$qaProc.StandardOutput.BaseStream.CopyToAsync($qaOut);$qaErrTask=$qaProc.StandardError.BaseStream.CopyToAsync($qaErr)
    New-Json (Join-Path $qaRun 'process.json') ([ordered]@{child_pid=$qaProc.Id;wrapper_pid=$PID;started_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    [Console]::WriteLine('ISOLATED_STATIC_OBSERVATION_CHILD_STARTED pid='+$qaProc.Id)
    $qaProc.WaitForExit();$qaExited=$true
    [void]$qaOutTask.GetAwaiter().GetResult();[void]$qaErrTask.GetAwaiter().GetResult()
    $qaOut.Flush($true);$qaErr.Flush($true);$qaOut.Dispose();$qaOut=$null;$qaErr.Dispose();$qaErr=$null
    New-Json (Join-Path $qaRun 'terminal.json') ([ordered]@{status='EXITED';exit_code=$qaProc.ExitCode;child_pid=$qaProc.Id;wrapper_pid=$PID;plan_sha256=$PlanSha256;stdout_sha256=(Get-FileHash (Join-Path $qaRun 'stdout.bin')).Hash.ToLowerInvariant();stderr_sha256=(Get-FileHash (Join-Path $qaRun 'stderr.bin')).Hash.ToLowerInvariant();io_drained=$true;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    if($qaProc.ExitCode -ne 0){throw 'CHILD_NONZERO_STOP_NO_RETRY'}
    Confirm-Pins
    New-Json (Join-Path $qaRun 'post-check.json') ([ordered]@{status='ALL_FIXED_INPUT_PINS_UNCHANGED';plan_sha256=$PlanSha256;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
    $qaExit=0
}catch{
    [Console]::Error.WriteLine('STOP_NO_RETRY: '+$_.Exception.Message)
    New-Json (Join-Path $qaRun 'stop.json') ([ordered]@{status=$(if($qaStarted -and -not $qaExited){'UNKNOWN_CHILD'}else{'FAILED_STOP'});error=$_.Exception.Message;completed_utc=[DateTimeOffset]::UtcNow.ToString('o')})
}finally{if($null -ne $qaOut){$qaOut.Dispose()};if($null -ne $qaErr){$qaErr.Dispose()};if($null -ne $qaProc){$qaProc.Dispose()}}
exit $qaExit
