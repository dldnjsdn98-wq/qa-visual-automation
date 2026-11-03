[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
# PREPARATION ONLY. Requires independent08 packet review + PM exact activation.
# Exact one-library observation only; no previous runner/main/build invocation.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaOwn='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'exact-ucrt-read-plan.json'
$qaResultPath=Join-Path $qaOwn 'exact-ucrt-read-result-1.json'
$qaTarget=[IO.Path]::GetFullPath('C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/ucrt/x64/libucrt.lib')
$qaRole='RELEASE_SDK_UCRT';$qaExpectedLength=43370172L
$qaClock=[Diagnostics.Stopwatch]::StartNew()
$qaLocks=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$qaOwned=[Collections.Generic.List[object]]::new()
$qaAllowed=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
for($cur=$qaTarget;$cur;$cur=[IO.Path]::GetDirectoryName($cur)){[void]$qaAllowed.Add($cur)}
$qaReleaseLibraries=@();$qaSizeBoundFailure=$null
$qaNamedPending=$false;$qaOpenPending=$false;$qaUnknown=$false
$qaOutput=$null;$qaResult=$null;$qaExit=1;$qaHashCompleted=0;$qaObservedSHA=$null
function Get-Item([string]$LiteralPath,[switch]$Force) {
    $full=[IO.Path]::GetFullPath($LiteralPath)
    if(-not $qaAllowed.Contains($full)){throw 'OUTSIDE_EXACT_UCRT_ANCESTORS_OR_FILE'}
    Microsoft.PowerShell.Management\Get-Item -LiteralPath $full -Force
}
function Workspace-Name([string]$Name) {
    if($Name -notin @('exact-ucrt-read-plan.json','read-exact-ucrt-identity.ps1','minimal-abi-size-policy-source.ps1','exact-ucrt-read-result-1.json')){throw 'CONTROL_OR_RESULT_NAME_NOT_ALLOWED'}
    $full=[IO.Path]::GetFullPath((Join-Path $qaOwn $Name))
    $parts=[Collections.Generic.List[string]]::new()
    for($cur=[IO.Path]::GetDirectoryName($full);$cur;$cur=[IO.Path]::GetDirectoryName($cur)){$parts.Add($cur)}
    for($i=$parts.Count-1;$i -ge 0;$i--){if(([IO.File]::GetAttributes($parts[$i]) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'WORKSPACE_REPARSE'}}
    if([IO.File]::Exists($full) -and ([IO.File]::GetAttributes($full) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'WORKSPACE_FILE_REPARSE'}
    return $full
}
function Track-Stream($Stream,[string]$Label,[string]$Path) {
    $record=[ordered]@{stream=$Stream;label=$Label;path=$Path;handle=$null;dispose_attempted=$false;closed=$false;error=$null}
    $qaOwned.Add($record)
    $record.handle=$Stream.SafeFileHandle
    return $record
}
function Close-Owned($Record) {
    if(-not $Record.dispose_attempted){$Record.dispose_attempted=$true;try{$Record.stream.Dispose()}catch{$Record.error='DISPOSE_EXCEPTION'}}
    try{$Record.closed=($null -ne $Record.handle -and $Record.handle.IsClosed -and -not $Record.stream.CanRead -and -not $Record.stream.CanWrite)}catch{$Record.closed=$false}
    return $Record.closed
}
function Read-Control([string]$Name,[string]$Sha,[long]$Length) {
    if($Name -ceq 'exact-ucrt-read-result-1.json'){throw 'RESULT_NOT_AN_INPUT'}
    $path=Workspace-Name $Name
    $s=[IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    [void](Track-Stream $s ('control-'+$Name) $path)
    if($s.Length -le 0 -or $s.Length -gt 32768 -or ($Length -ge 0 -and $s.Length -ne $Length)){throw 'CONTROL_LENGTH'}
    $hash=[Security.Cryptography.SHA256]::Create()
    try{$actual=[Convert]::ToHexString($hash.ComputeHash($s)).ToLowerInvariant()}finally{$hash.Dispose();$s.Position=0}
    if($actual -cne $Sha){throw 'CONTROL_PIN'}
    $reader=[IO.StreamReader]::new($s,[Text.UTF8Encoding]::new($false,$true),$false,4096,$true)
    try{return $reader.ReadToEnd()}finally{$reader.Dispose()}
}
function Hash-Text([string]$Text) {
    $sha=[Security.Cryptography.SHA256]::Create()
    try{return [Convert]::ToHexString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($Text))).ToLowerInvariant()}finally{$sha.Dispose()}
}
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or -not [string]::Equals([IO.Path]::GetFullPath($PSScriptRoot),[IO.Path]::GetFullPath($qaOwn),[StringComparison]::OrdinalIgnoreCase)){throw 'FIXED_PS7_LOCATION'}
    [void](Workspace-Name 'exact-ucrt-read-result-1.json')
    if([IO.File]::Exists($qaResultPath) -or [IO.Directory]::Exists($qaResultPath)){throw 'EXISTING_RESULT_CONSUMED_OR_UNKNOWN_NO_RETRY'}
    $planText=Read-Control 'exact-ucrt-read-plan.json' $PlanSha256 -1
    $plan=$planText|ConvertFrom-Json
    if($plan.purpose -cne 'EXACT_ONE_UCRT_LENGTH_ROLE_BYTEIDENTITY_OBSERVATION' -or $plan.maximum_invocations -ne 1 -or $plan.pins.Count -ne 2){throw 'EXACT_READ_ONLY_PLAN_REQUIRED'}
    $sourceText=$null
    foreach($pin in $plan.pins){$text=Read-Control $pin.name $pin.sha256 $pin.length;if($pin.name -ceq 'minimal-abi-size-policy-source.ps1'){$sourceText=$text}}
    if($null -eq $sourceText -or -not $sourceText.StartsWith("throw 'SOURCE_ONLY_SIZE_POLICY_PREPARATION_CYCLE_2_OF_2_EXHAUSTED_NO_EXECUTION'")){throw 'SOURCE_GUARD_CHANGED'}
    $tokens=$null;$errors=$null;$ast=[Management.Automation.Language.Parser]::ParseInput($sourceText,[ref]$tokens,[ref]$errors)
    if($errors.Count){throw 'SOURCE_AST_SYNTAX'}
    foreach($name in @('Budget','Local-ToolRoot','Safe-Path','Digest','Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File','Confirm-Stability')){
        $nodes=@($ast.FindAll({param($n)$n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$true))
        if($nodes.Count -ne 1){throw 'FUNCTION_AST_NOT_UNIQUE'}
        . ([ScriptBlock]::Create($nodes[0].Extent.Text))
    }
    # Do not call the six-library constructor or invent an MSVC root. Select
    # ONLY its pinned UCRT hashtable expression, which uses pure Path.Combine.
    $constructors=@($ast.FindAll({param($n)$n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq 'Release-LibraryRoles'},$true))
    if($constructors.Count -ne 1){throw 'ROLE_SOURCE_FUNCTION_NOT_UNIQUE'}
    $rows=@($constructors[0].FindAll({param($n)$n -is [Management.Automation.Language.HashtableAst] -and $n.Extent.Text.Contains("role='RELEASE_SDK_UCRT'")},$true))
    if($rows.Count -ne 1 -or (Hash-Text $rows[0].Extent.Text) -cne $plan.ucrt_policy_row_text_sha256){throw 'EXACT_ROLE_ROW_PIN'}
    $sdkRoot=Local-ToolRoot 'C:\Program Files (x86)\Windows Kits\10' 'SDK'
    $rule=& ([ScriptBlock]::Create($rows[0].Extent.Text))
    $rule.path=[IO.Path]::GetFullPath($rule.path)
    if($rule.role -cne $qaRole -or -not [string]::Equals($rule.path,$qaTarget,[StringComparison]::OrdinalIgnoreCase) -or $rule.fixed_cap -ne $qaExpectedLength -or $rule.expected_length -ne $qaExpectedLength){throw 'EXACT_ROLE_PATH_LENGTH_ONLY'}
    $qaReleaseLibraries=@($rule)
    $policy=Resolve-FileSizePolicy $qaTarget $qaRole 33554432 $false
    # Reserve a new result before any SDK ancestor or target-file admission.
    $out=[IO.File]::Open($qaResultPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaOutput=Track-Stream $out 'result' $qaResultPath
    [void](Safe-Path $qaTarget)
    if((Get-Item -LiteralPath $qaTarget -Force).PSIsContainer){throw 'REGULAR_TARGET_FILE_REQUIRED'}
    $qaOpenPending=$true
    $s=[IO.File]::Open($qaTarget,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    $targetOwner=Track-Stream $s 'exact-ucrt-read' $qaTarget
    $qaOpenPending=$false
    $length=[long]$s.Length
    Assert-HeldFilePolicy $null $policy $length
    $digest=Digest $s;$qaObservedSHA=$digest;$qaHashCompleted=1
    $row=[ordered]@{path=$qaTarget;length=$length;sha256=$digest;stream=$s;role=$policy.role;fixed_cap=$policy.fixed_cap;expected_length=$policy.expected_length;applied_cap=$policy.maximum_inclusive}
    $qaLocks.Add($qaTarget,$row)
    # Exact existing cached policy check; no new stream/hash/unique registration.
    $again=Hold-File $qaTarget -Role $qaRole
    if($qaLocks.Count -ne 1 -or -not [object]::ReferenceEquals($row,$again) -or -not [object]::ReferenceEquals($s,$again.stream)){throw 'EXACT_CACHED_OWNER_BINDING'}
    $qaNamedPending=$true;Confirm-Stability;$qaNamedPending=$false;$qaHashCompleted=3
    if($qaClock.Elapsed.TotalMilliseconds -gt 60000){throw 'SOFT_EXACT_READ_BUDGET'}
    $qaResult=[ordered]@{status='EXACT_UCRT_BYTES_RECORDED_AWAIT_FINAL_CALLER_EXIT0';purpose=$plan.purpose;target=$qaTarget;role=$qaRole;measured_length=$length;expected_length=$qaExpectedLength;sha256=$digest;completed_hash_passes=3;hash_read_upper_bytes=130110516L;held_and_named_stability='NORMAL_RETURN';cache_unique_count=1;authenticity_abi_compile_authority='NOT_ESTABLISHED';plan_sha256=$PlanSha256;owned_pid=$PID;original_native_cycle='2_OF_2_EXHAUSTED_NO_ATTEMPT3'}
    $qaExit=0
}catch{
    $status=if($null -ne $qaSizeBoundFailure -and $qaSizeBoundFailure.measured_length -ne $qaExpectedLength){'HOLD_EXACT_UCRT_LENGTH_MISMATCH'}else{'EXACT_UCRT_READ_FAILURE_STOP'}
    $qaResult=[ordered]@{status=$status;reason=$_.Exception.Message;size_bound_context=$qaSizeBoundFailure;initial_sha256_if_observed=$qaObservedSHA;confirmed_hash_passes_at_entry_boundaries=$qaHashCompleted;maximum_hash_passes=3;failed_confirm_subpass_count='NOT_SEPARATELY_INSTRUMENTED';target_open_unconfirmed=$qaOpenPending;source_named_operation_unconfirmed=$qaNamedPending;owned_pid=$PID;plan_sha256=$PlanSha256;original_native_cycle='2_OF_2_EXHAUSTED_NO_ATTEMPT3'}
    [Console]::Error.WriteLine('EXACT_UCRT_READ_STOP: '+$_.Exception.Message)
}finally{
    $cleanupError=$false
    foreach($owner in $qaOwned){if(-not [object]::ReferenceEquals($owner,$qaOutput)){if(-not (Close-Owned $owner)){$qaUnknown=$true};if($null -ne $owner.error){$cleanupError=$true;$qaExit=1}}}
    if($qaOpenPending -or $qaNamedPending){$qaUnknown=$true}
    if($null -ne $qaResult){
        $qaResult['elapsed_ms']=$qaClock.Elapsed.TotalMilliseconds
        $qaResult['known_non_result_handles_released']=(@($qaOwned|Where-Object{-not [object]::ReferenceEquals($_,$qaOutput) -and -not $_.closed}).Count -eq 0)
        $qaResult['ownership_attested_before_result']=(-not $qaUnknown)
        $qaResult['known_dispose_error']=$cleanupError
        $qaResult['known_owner_states_before_result_close']=@($qaOwned|Where-Object{-not [object]::ReferenceEquals($_,$qaOutput)}|ForEach-Object{[ordered]@{label=$_.label;path=$_.path;dispose_attempted=$_.dispose_attempted;handle_closed_confirmed=$_.closed;error=$_.error}})
        $qaResult['result_finalization']='ACTUAL_CALLER_EXIT0_AND_FINAL_STDOUT_REQUIRED_JSON_ALONE_NOT_PASS'
        if($qaUnknown){$qaResult.status='UNKNOWN_EXACT_READ_OWNER_KEEP_CALLER_NO_OVERLAP';$qaExit=1}elseif($cleanupError){$qaResult.status='EXACT_READ_CLEANUP_FAILED'}
    }
    if($null -ne $qaOutput -and $null -ne $qaResult){
        try{
            $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($qaResult|ConvertTo-Json -Depth 8)+[Environment]::NewLine)
            if($bytes.Length -gt 8192){throw 'RESULT_SIZE_BOUND'}
            $qaOutput.stream.Write($bytes,0,$bytes.Length);$qaOutput.stream.Flush($true)
        }catch{$qaExit=1;[Console]::Error.WriteLine('EXACT_READ_RESULT_WRITE_FAILED_PRESERVE_PARTIAL')}
        if(-not (Close-Owned $qaOutput)){$qaUnknown=$true;$qaExit=1}
        if($null -ne $qaOutput.error){$qaExit=1;[Console]::Error.WriteLine('EXACT_READ_RESULT_DISPOSE_ERROR')}
    }
    # Known references remain rooted in this actual caller. An exceptional
    # source named-open may hide a temporary handle; do not attest its cleanup.
    while($qaUnknown){
        try{[Console]::Error.WriteLine('UNKNOWN_EXACT_READ_CALLER_ALIVE pid='+$PID+' open='+$qaOpenPending+' named='+$qaNamedPending)}catch{}
        $pending=$qaOpenPending -or $qaNamedPending
        foreach($owner in $qaOwned){if(-not (Close-Owned $owner)){$pending=$true}}
        if(-not $pending){$qaUnknown=$false;$qaExit=1;try{[Console]::Error.WriteLine('OWNER_LATER_RESOLVED_READ_STILL_FAILED_NO_RETRY')}catch{};break}
        [Threading.Thread]::Sleep(30000)
    }
}
if($qaExit -eq 0){[Console]::WriteLine('EXACT_UCRT_READ_COMPLETED length=43370172 hashPasses=3')}
exit $qaExit
