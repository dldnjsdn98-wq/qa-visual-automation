param([string]$PinsSha256)
$ErrorActionPreference='Stop'
. 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/validation-common.ps1'
$r=[ordered]@{scope='NEW_OBSERVATION_PURE_PYTHON';status='STOP';wrapper_invocations=1;python_attempts=0;python_started=$false;native_exit=$null;exit_confirmed=$false;streams_drained=$false;timed_out=$false;kill_attempts=0;output_limit=$false;stdout='';stderr='';error=$null;start_utc=[DateTimeOffset]::UtcNow.ToString('o')}
$p=$null;$streams=@();$claimed=$false;$clock=[Diagnostics.Stopwatch]::StartNew()
try{
$pins=Assert-DiagValidationPins $PinsSha256
Write-DiagNewEvidence 'python-01.claim' ([ordered]@{scope=$r.scope;pins_sha256=$PinsSha256;maximum_this_dispatch=1;before_start_utc=$r.start_utc});$claimed=$true
$info=[Diagnostics.ProcessStartInfo]::new();$info.FileName=$script:DiagRoot+'/.venv/Scripts/python.exe';$info.WorkingDirectory=$script:DiagRoot;$info.UseShellExecute=$false;$info.CreateNoWindow=$true;$info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true
foreach($arg in @('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_prototype_ready_observation_delta.py','--tb=short')){$info.ArgumentList.Add($arg)}
$info.Environment.Clear();$environmentValues=Get-DiagCleanEnvironment 'python';foreach($key in $environmentValues.Keys){$info.Environment[$key]=$environmentValues[$key]}
$p=[Diagnostics.Process]::new();$p.StartInfo=$info;$r.python_attempts=1
if(-not $p.Start()){throw 'DIAG_START'};$r.python_started=$true
foreach($reader in @($p.StandardOutput,$p.StandardError)){$buffer=[char[]]::new(512);$streams+=@{reader=$reader;buffer=$buffer;task=$reader.ReadAsync($buffer,0,512);eof=$false;text='';count=0}}
while($true){
 foreach($stream in $streams){if(-not $stream.eof -and $stream.task.IsCompleted){$n=$stream.task.GetAwaiter().GetResult();if($n -eq 0){$stream.eof=$true}else{$stream.count=[Math]::Min(16385,$stream.count+$n);if($stream.count -le 16384){$stream.text += [string]::new($stream.buffer,0,$n)};$stream.task=$stream.reader.ReadAsync($stream.buffer,0,512)}}}
 $r.exit_confirmed=$p.HasExited;$r.streams_drained=$streams[0].eof -and $streams[1].eof
 if($r.exit_confirmed -and $r.streams_drained){break}
 if($streams[0].count -gt 16384 -or $streams[1].count -gt 16384){$r.output_limit=$true;break}
 if($clock.ElapsedMilliseconds -ge 30000){$r.timed_out=$true;break}
 [Threading.Thread]::Sleep(10)
}
}catch{$r.error='VALIDATION_UNKNOWN'}finally{
 if($r.python_started){
  try{if(-not $p.HasExited){$r.kill_attempts=1;$p.Kill()};$r.exit_confirmed=$p.WaitForExit(3000);if($r.exit_confirmed){$r.native_exit=$p.ExitCode}}catch{$r.error='TERMINATION_UNKNOWN';$r.exit_confirmed=$false}
 }
 if($streams.Count -eq 2){$r.stdout=$streams[0].text;$r.stderr=$streams[1].text}
 if($null -ne $p){$p.Dispose()};$clock.Stop()
}
if($r.python_attempts -eq 1 -and $r.native_exit -eq 0 -and $r.exit_confirmed -and $r.streams_drained -and -not $r.timed_out -and -not $r.output_limit -and $r.kill_attempts -eq 0 -and $null -eq $r.error -and $r.stderr.Length -eq 0){$r.status='PASS'}
$r.elapsed_ms=$clock.ElapsedMilliseconds;$r.end_utc=[DateTimeOffset]::UtcNow.ToString('o')
if($claimed){Write-DiagNewEvidence 'python-01.result.json' $r}
$r|ConvertTo-Json -Depth 12 -Compress
if($r.status -eq 'PASS'){exit 0}else{exit 2}
