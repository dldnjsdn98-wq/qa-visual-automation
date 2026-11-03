# Prepared only. No parser/import/pytest execution until separate exact PM fake activation.
param([string]$PinsSha256='',[string]$ActivationSha256='')
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/api-ready-observation-20261025-r2'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-api-ready-binding-20261030-01-r1'
$executor='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$activation=$root+'/.orchestration/handoffs/PM-binding-fake-activation-20261030-01-r1.json'
$candidate=$evidence+'/candidate-pins.json'
$r=[ordered]@{scope='BINDING_FOCUSED_FAKE_ONLY';status='STOP_NOT_ACTIVATED';ps_assertions=0;python_attempts=0;process=$null;stdout='';stderr='';error=$null;outer_shells=1;additional_PS_children=0;actual_runtime='NOT_RUN';start_utc=[DateTimeOffset]::UtcNow.ToString('o')}
$claimed=$false
function Assert-BindingPublic {
param([string]$Path)
if($Path.EndsWith('.dpapi',[StringComparison]::OrdinalIgnoreCase) -or [IO.Path]::GetFullPath($Path).Replace('\','/') -cne $Path -or (-not $Path.StartsWith($root+'/',[StringComparison]::OrdinalIgnoreCase) -and $Path -ine $executor)){throw 'BIND_PUBLIC_PATH'}
$walk=$Path
while(-not [string]::IsNullOrEmpty($walk)){$item=Get-Item -LiteralPath $walk -Force -ErrorAction Stop;if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'BIND_PUBLIC_REPARSE'};$next=[IO.Path]::GetDirectoryName($walk);if($next -eq $walk){break};$walk=$next}
if((Get-Item -LiteralPath $Path).PSIsContainer){throw 'BIND_FILE_REQUIRED'}
}
function Write-BindingNew {
param([string]$Name,[object]$Value)
if($Name -cnotin @('fake-01.claim','fake-01.result.json')){throw 'BIND_EVIDENCE_NAME'}
$s=[IO.File]::Open(($evidence+'/'+$Name),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try{$b=[Text.UTF8Encoding]::new($false).GetBytes(($Value|ConvertTo-Json -Depth 12 -Compress));$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
}
function Binding-Assert {
param([bool]$Condition)
if(-not $Condition){throw 'BIND_FAKE_ASSERTION'};$r.ps_assertions++
}
function Binding-SameJson {
param([Text.Json.JsonElement]$A,[Text.Json.JsonElement]$B)
if($A.ValueKind -ne $B.ValueKind){return $false}
if($A.ValueKind -eq [Text.Json.JsonValueKind]::Object){$left=@($A.EnumerateObject());$right=@($B.EnumerateObject());if($left.Count -ne $right.Count){return $false};foreach($p in $left){$other=[Text.Json.JsonElement]::new();if(-not $B.TryGetProperty($p.Name,[ref]$other) -or -not (Binding-SameJson $p.Value $other)){return $false}};return $true}
if($A.ValueKind -eq [Text.Json.JsonValueKind]::String){return $A.GetString() -ceq $B.GetString()}
return $A.GetRawText() -ceq $B.GetRawText()
}
function Binding-Outcome {
param([object]$Actual,[object]$Expected)
$a=$null;$b=$null
try{$a=[Text.Json.JsonDocument]::Parse(($Actual|ConvertTo-Json -Depth 8 -Compress));$b=[Text.Json.JsonDocument]::Parse(($Expected|ConvertTo-Json -Depth 8 -Compress));Binding-Assert (Binding-SameJson $a.RootElement $b.RootElement)}finally{if($null -ne $a){$a.Dispose()};if($null -ne $b){$b.Dispose()}}
}
function Binding-Reply {
param([string]$Text,[int]$Exit)
return @{record=[ordered]@{attempted=1;started=$true;parent_exit_confirmed=$true;streams_drained=$true;timed_out=$false;output_limit=$false;cleanup_failed=$false;failed=$false;native_exit=$Exit;cancel_requests=0;stdout_chars_capped=$Text.Length;stderr_chars_capped=0};stdout=$Text;stderr=''}
}
try {
if($PinsSha256 -cnotmatch '\A[0-9a-f]{64}\z' -or $ActivationSha256 -cnotmatch '\A[0-9a-f]{64}\z'){throw 'BIND_ACTIVATION_REQUIRED'}
if([Environment]::ProcessPath.Replace('\','/') -ine $executor -or (Get-Location).Path.Replace('\','/') -ine $root -or $PSScriptRoot.Replace('\','/') -ine $source){throw 'BIND_FIXED_CONTEXT'}
foreach($path in @($activation,$candidate)){Assert-BindingPublic $path}
if((Get-FileHash -LiteralPath $activation).Hash.ToLowerInvariant() -cne $ActivationSha256 -or (Get-FileHash -LiteralPath $candidate).Hash.ToLowerInvariant() -cne $PinsSha256){throw 'BIND_EXACT_PIN'}
$a=Get-Content -LiteralPath $activation -Raw|ConvertFrom-Json
if($a.scope -cne 'BINDING_FOCUSED_FAKE_ONE' -or $a.execution_authorized -isnot [bool] -or -not $a.execution_authorized -or $a.pins_sha256 -cne $PinsSha256 -or $a.maximum_this_dispatch -ne 1 -or $a.attempt -ne 1 -or $a.grant_id -cnotmatch '\A[0-9a-f]{32}\z'){throw 'BIND_EXACT_SCOPE'}
$pins=Get-Content -LiteralPath $candidate -Raw|ConvertFrom-Json
foreach($pin in $pins.files){Assert-BindingPublic $pin.path;if((Get-Item -LiteralPath $pin.path).Length -ne $pin.bytes -or (Get-FileHash -LiteralPath $pin.path).Hash.ToLowerInvariant() -cne $pin.sha256){throw 'BIND_INPUT_DRIFT'}}
. ($root+'/backend/dev/isolated-db/api-ready-observation-20261025-01/validation-common.ps1')
$clean=Get-DiagCleanEnvironment 'python'
if((Get-DiagEnvironmentHash $clean) -cne $pins.python_environment_sha256){throw 'BIND_ENVIRONMENT_DRIFT'}
Write-BindingNew 'fake-01.claim' ([ordered]@{scope=$r.scope;pins_sha256=$PinsSha256;activation_sha256=$ActivationSha256;grant_id=$a.grant_id;maximum_this_dispatch=1;before_test_start=$r.start_utc});$claimed=$true
. ($source+'/caller-binding.ps1')
$descriptor=Get-ReadyBindingDescriptor
Binding-Assert ($descriptor.protocol_version -eq 2 -and $descriptor.child_keys -eq 53 -and $descriptor.real_entry -eq $false -and $descriptor.root -ceq $root)
$data=Get-Content -LiteralPath ($source+'/cases.json') -Raw|ConvertFrom-Json
foreach($id in @('wire_full','wire_partial','wire_busy','wire_null_snapshot')){
    $case=@($data.wire_cases|Where-Object {$_.id -ceq $id})
    Binding-Assert ($case.Count -eq 1)
    $exit=if($case[0].expected.accepted){0}else{2}
    $reply=Binding-Reply $case[0].text $exit
    $result=Resolve-ReadyBindingCompletion $reply $data.cycle $exit $exit
    Binding-Outcome $result.outcome $case[0].expected
    Binding-Assert ($result.completion_accepted -eq $case[0].expected.accepted)
}
$full=@($data.wire_cases|Where-Object {$_.id -ceq 'wire_full'})[0]
$reply=Binding-Reply $full.text 0
$mismatch=Resolve-ReadyBindingCompletion $reply $data.cycle 1 2
Binding-Outcome $mismatch.outcome $full.expected
Binding-Assert (-not $mismatch.completion_verified -and -not $mismatch.completion_accepted -and $mismatch.actual_outer_exit -eq 1 -and $mismatch.wrapper_exit -eq 2 -and $mismatch.native_exit -eq 0)
foreach($exitValue in @([int]0,$null,$true,'0',[object]::new())){
    $calls=@{monitor=0;exit=0};$value=$exitValue;$fixedReply=$reply
    $monitorAdapter={ $calls.monitor++;return $fixedReply }.GetNewClosure()
    $exitAdapter={ param($invalid) $calls.exit++;return $value }.GetNewClosure()
    $result=Invoke-ReadyBindingFake -MonitorAdapter $monitorAdapter -ExitAdapter $exitAdapter -Cycle $data.cycle -WrapperExit 0
    Binding-Assert ($calls.monitor -eq 1 -and $calls.exit -eq 1)
    Binding-Assert ($result.completion_verified -eq ($exitValue -is [int]))
}
. ($root+'/backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1')
$info=[Diagnostics.ProcessStartInfo]::new();$info.FileName=$root+'/.venv/Scripts/python.exe';$info.WorkingDirectory=$root;$info.UseShellExecute=$false;$info.CreateNoWindow=$true;$info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true
foreach($arg in @('-B','-m','pytest','-q','-p','no:cacheprovider','--noconftest','tests/backend/test_prototype_ready_runtime_binding_delta.py','--tb=short')){$info.ArgumentList.Add($arg)}
$info.Environment.Clear();foreach($key in $clean.Keys){$info.Environment[$key]=$clean[$key]}
$reply=Invoke-HostAuthChild -StartInfo $info
$r.python_attempts=$reply.record.attempted;$r.process=$reply.record;$r.stdout=$reply.stdout;$r.stderr=$reply.stderr
if($reply.record.attempted -eq 1 -and $reply.record.started -and $reply.record.parent_exit_confirmed -and $reply.record.streams_drained -and $reply.record.native_exit -eq 0 -and -not $reply.record.failed -and -not $reply.record.timed_out -and -not $reply.record.output_limit -and -not $reply.record.cleanup_failed -and $reply.record.cancel_requests -eq 0 -and $reply.stderr.Length -eq 0){$r.status='PASS'}else{$r.status='STOP_FAKE_RESULT'}
}catch {$r.error='BINDING_FAKE_UNKNOWN'}
$r.end_utc=[DateTimeOffset]::UtcNow.ToString('o')
if($claimed){Write-BindingNew 'fake-01.result.json' $r}
$r|ConvertTo-Json -Depth 12 -Compress
if($r.status -ceq 'PASS'){exit 0}else{exit 2}
