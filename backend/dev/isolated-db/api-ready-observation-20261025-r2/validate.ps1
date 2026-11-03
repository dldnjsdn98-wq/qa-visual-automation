param([ValidateSet('Python','PS')][string]$Component,[string]$PinsSha256)
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/api-ready-observation-20261025-r2'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-ready-observation-20261025-r2'
$executor='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
# Reuse definitions for the same approved clean environment only. No prior A/B entry is invoked.
. ($root+'/backend/dev/isolated-db/api-ready-observation-20261025-01/validation-common.ps1')
function Write-R2New {
param([string]$Name,[object]$Value)
if($Name -cnotmatch '\A(?:python|ps)-01\.(?:claim|result\.json)\z'){throw 'R2_EVIDENCE_NAME'}
$p=$evidence+'/'+$Name;$s=[IO.File]::Open($p,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try{$b=[Text.UTF8Encoding]::new($false).GetBytes(($Value|ConvertTo-Json -Depth 12 -Compress));$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
}
function Same-R2Json {
param([Text.Json.JsonElement]$A,[Text.Json.JsonElement]$B)
if($A.ValueKind -ne $B.ValueKind){return $false}
if($A.ValueKind -eq [Text.Json.JsonValueKind]::Object){
 $left=@($A.EnumerateObject());$right=@($B.EnumerateObject());if($left.Count -ne $right.Count){return $false}
 foreach($p in $left){$other=[Text.Json.JsonElement]::new();if(-not $B.TryGetProperty($p.Name,[ref]$other) -or -not (Same-R2Json $p.Value $other)){return $false}};return $true
}
if($A.ValueKind -eq [Text.Json.JsonValueKind]::String){return $A.GetString() -ceq $B.GetString()}
return $A.GetRawText() -ceq $B.GetRawText()
}
function Assert-R2Outcome {
param([object]$Actual,[object]$Expected)
$a=$null;$b=$null
try{$a=[Text.Json.JsonDocument]::Parse(($Actual|ConvertTo-Json -Depth 8 -Compress));$b=[Text.Json.JsonDocument]::Parse(($Expected|ConvertTo-Json -Depth 8 -Compress));if(-not (Same-R2Json $a.RootElement $b.RootElement)){throw 'R2_COMPLETE_OUTCOME_MISMATCH'}}finally{if($null -ne $a){$a.Dispose()};if($null -ne $b){$b.Dispose()}}
}
function New-R2Transport {
param([object]$Case)
$record=$null
if($null -ne $Case.record){
 $record=[ordered]@{}
 foreach($p in $Case.record.PSObject.Properties){$d=$p.Value;$v=switch -CaseSensitive ($d.kind){'int'{[int]$d.value};'long'{[long]$d.value};'double'{[double]$d.value};'string'{[string]$d.value};'bool'{[bool]$d.value};'null'{$null};default{throw 'R2_DESCRIPTOR'}};$record[$p.Name]=$v}
}
return @{record=$record;stdout=$Case.text;stderr=$Case.stderr}
}
$name=if($Component -eq 'Python'){'python'}else{'ps'}
$r=[ordered]@{scope='R2_NEW_TRANSPORT_WIRE_FAKE_ONLY';component=$Component;status='STOP';harness_invocations=1;python_starts=0;additional_PS_children=0;wire_cases=0;transport_cases=0;complete_public_outcomes_compared=0;predecessor_rejected=$false;monitor=$null;stdout='';stderr='';error=$null;start_utc=[DateTimeOffset]::UtcNow.ToString('o')}
$claimed=$false
try {
 if([Environment]::ProcessPath.Replace('\','/') -ine $executor -or (Get-Location).Path.Replace('\','/') -ine $root -or $PSScriptRoot.Replace('\','/') -ine $source -or $PinsSha256 -cnotmatch '\A[0-9a-f]{64}\z'){throw 'R2_CONTEXT'}
 $pinPath=$source+'/public-pins.json'
 if((Get-FileHash -LiteralPath $pinPath).Hash.ToLowerInvariant() -cne $PinsSha256){throw 'R2_PIN_MANIFEST'}
 $pins=Get-Content -LiteralPath $pinPath -Raw|ConvertFrom-Json
 foreach($pin in $pins.files){Assert-DiagPublicFile $pin.path;if((Get-Item -LiteralPath $pin.path).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $pin.path).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'R2_INPUT_DRIFT'}}
 $kind=if($Component -eq 'Python'){'python'}else{'powershell'};$clean=Get-DiagCleanEnvironment $kind
 if((Get-DiagEnvironmentHash $clean) -cne $pins.environment_hashes.$kind){throw 'R2_ENVIRONMENT_DRIFT'}
 Write-R2New ($name+'-01.claim') ([ordered]@{scope=$r.scope;component=$Component;pins_sha256=$PinsSha256;maximum_this_dispatch=1;before_test_start=$r.start_utc});$claimed=$true
 if($Component -eq 'Python'){
  . ($root+'/backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1')
  $info=[Diagnostics.ProcessStartInfo]::new();$info.FileName=$root+'/.venv/Scripts/python.exe';$info.WorkingDirectory=$root;$info.UseShellExecute=$false;$info.CreateNoWindow=$true;$info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true
  foreach($arg in @('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_prototype_ready_transport_wire_delta.py','--tb=short')){$info.ArgumentList.Add($arg)}
  $info.Environment.Clear();foreach($key in $clean.Keys){$info.Environment[$key]=$clean[$key]}
  $reply=Invoke-HostAuthChild -StartInfo $info
  $r.monitor=$reply.record;$r.python_starts=$reply.record.attempted;$r.stdout=$reply.stdout;$r.stderr=$reply.stderr
  if($reply.record.attempted -eq 1 -and $reply.record.started -and $reply.record.parent_exit_confirmed -and $reply.record.streams_drained -and $reply.record.native_exit -eq 0 -and -not $reply.record.failed -and -not $reply.record.timed_out -and -not $reply.record.output_limit -and -not $reply.record.cleanup_failed -and $reply.record.cancel_requests -eq 0 -and $reply.stderr.Length -eq 0){$r.status='PASS'}
 }else{
  . ($source+'/policy.ps1')
  $data=Get-Content -LiteralPath ($source+'/cases.json') -Raw|ConvertFrom-Json
  if($data.wire_cases.Count -ne 49 -or $data.transport_cases.Count -ne 71){throw 'R2_CASE_COUNT'}
  foreach($case in $data.wire_cases){Assert-R2Outcome (Resolve-DiagReply $case.text $data.cycle) $case.expected;$r.wire_cases++;$r.complete_public_outcomes_compared++}
  foreach($case in $data.transport_cases){$reply=New-R2Transport $case;if((Test-DiagTransport $reply) -ne $case.guard){throw 'R2_TRANSPORT_GUARD_MISMATCH'};Assert-R2Outcome (Resolve-DiagTransportReply $reply $data.cycle) $case.expected;$r.transport_cases++;$r.complete_public_outcomes_compared++}
  $previous=@{wrapper_exit=2;process=@{parent_exit_confirmed=$true;streams_drained=$true};child=@{connect_attempts=1;connection_closed=$false;physical_connections=0}}
  if(Test-DiagPreviousSafe $previous){throw 'R2_OLD_PREDECESSOR'};$previous.child=$null;if(Test-DiagPreviousSafe $previous){throw 'R2_NULL_PREDECESSOR'};$r.predecessor_rejected=$true
  $r.status='PASS'
 }
}catch {$r.error='R2_VALIDATION_UNKNOWN'}
$r.end_utc=[DateTimeOffset]::UtcNow.ToString('o')
if($claimed){Write-R2New ($name+'-01.result.json') $r}
$r|ConvertTo-Json -Depth 12 -Compress
if($r.status -eq 'PASS'){exit 0}else{exit 2}
