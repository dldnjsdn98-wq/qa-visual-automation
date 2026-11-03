[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
# Prepared entry only. Requires independent08 review + PM exact activation.
# This invokes synthetic cases, NEVER the guarded runner/file top levels.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaOwn='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'size-policy-pure-cases-plan.json'
$qaResultPath=Join-Path $qaOwn 'size-policy-pure-cases-result-1.json'
$qaInputs=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$qaClock=[Diagnostics.Stopwatch]::StartNew()
$qaWritable=$false;$qaExit=1;$qaResult=$null;$qaOutput=$null
function Check-WorkspaceName([string]$Path) {
    $full=[IO.Path]::GetFullPath($Path)
    if(-not [string]::Equals([IO.Path]::GetDirectoryName($full),[IO.Path]::GetFullPath($qaOwn),[StringComparison]::OrdinalIgnoreCase)){throw 'FIXED_WORKSPACE_NAMES_ONLY'}
    # Only the known workspace ancestry, not SDK/VS/registry/process discovery.
    $parts=[Collections.Generic.List[string]]::new()
    for($cur=[IO.Path]::GetDirectoryName($full);$cur;$cur=[IO.Path]::GetDirectoryName($cur)){$parts.Add($cur)}
    for($i=$parts.Count-1;$i -ge 0;$i--){if(([IO.File]::GetAttributes($parts[$i]) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'WORKSPACE_REPARSE_STOP'}}
    if([IO.File]::Exists($full) -and ([IO.File]::GetAttributes($full) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'INPUT_REPARSE_STOP'}
    return $full
}
function Read-FixedText([string]$Name,[string]$Sha,[long]$Length) {
    if($Name -notin @('size-policy-pure-cases-plan.json','run-size-policy-pure-cases.ps1','minimal-abi-size-policy-source.ps1','minimal-abi-size-policy-cases.ps1','minimal-abi-size-policy-preparation.json')){throw 'INPUT_NAME_NOT_ALLOWED'}
    $path=Check-WorkspaceName (Join-Path $qaOwn $Name)
    $s=[IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
    try{
        if($s.Length -le 0 -or $s.Length -gt 1048576 -or ($Length -ge 0 -and $s.Length -ne $Length)){throw 'FIXED_TEXT_LENGTH'}
        $hash=[Security.Cryptography.SHA256]::Create()
        try{$actual=[Convert]::ToHexString($hash.ComputeHash($s)).ToLowerInvariant()}finally{$hash.Dispose();$s.Position=0}
        if($actual -cne $Sha){throw 'FIXED_TEXT_PIN'}
        $reader=[IO.StreamReader]::new($s,[Text.UTF8Encoding]::new($false,$true),$false,4096,$true)
        try{$text=$reader.ReadToEnd()}finally{$reader.Dispose()}
        $qaInputs.Add($Name,[ordered]@{path=$path;stream=$s;length=$s.Length;sha256=$actual})
        return $text
    }catch{$s.Dispose();throw}
}
function Get-FixedDefinition($Ast,[string]$Name) {
    if($Name -cnotin @('Invoke-PreparedSizePolicyCases','Local-ToolRoot','Release-LibraryRoles','Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File')){throw 'FUNCTION_AST_NAME_NOT_ALLOWED'}
    $nodes=@($Ast.FindAll({param($node) $node -is [Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq $Name},$true))
    if($nodes.Count -ne 1){throw 'FIXED_FUNCTION_NOT_UNIQUE'}
    return $nodes[0].Extent.Text
}
function Invoke-GeneralCachedDrift($SourceAst) {
    # Same allowed target-function subset. Numeric cached metadata only.
    foreach($name in @('Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File')){. ([ScriptBlock]::Create((Get-FixedDefinition $SourceAst $name)))}
    function Safe-Path([string]$Path){return [IO.Path]::GetFullPath($Path)}
    function Get-Item {throw 'UNEXPECTED_TARGET_FILE_IO_IN_GENERAL_DRIFT_CASE'}
    $qaReleaseLibraries=@()
    $qaLocks=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
    $path=[IO.Path]::GetFullPath('C:\Synthetic\cached-drift.bin')
    $stream=[pscustomobject]@{Length=3L}
    $row=[ordered]@{path=$path;length=4L;sha256='SYNTHETIC_NOT_IDENTITY';stream=$stream;role='GENERAL';fixed_cap=33554432L;expected_length=$null;applied_cap=8L}
    $qaLocks.Add($path,$row);$caught=$null
    try{[void](Hold-File $path 8)}catch{$caught=$_.Exception.Message}
    if($caught -cne 'CACHED_HELD_FILE_LENGTH_DRIFT' -or $qaLocks.Count -ne 1 -or -not [object]::ReferenceEquals($stream,$row.stream) -or $row.applied_cap -ne 8){throw 'GENERAL_CACHED_DRIFT_CASE_FAILED'}
    return 'general-cached-length-drift'
}
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or -not [string]::Equals([IO.Path]::GetFullPath($PSScriptRoot),[IO.Path]::GetFullPath($qaOwn),[StringComparison]::OrdinalIgnoreCase)){throw 'FIXED_PS7_LOCATION'}
    [void](Check-WorkspaceName $qaResultPath)
    if([IO.File]::Exists($qaResultPath) -or [IO.Directory]::Exists($qaResultPath)){throw 'RESULT_EXISTS_NO_RETRY_OR_OVERWRITE'}
    $planText=Read-FixedText 'size-policy-pure-cases-plan.json' $PlanSha256 -1
    $plan=$planText|ConvertFrom-Json
    if($plan.purpose -cne 'PURE_SYNTHETIC_ROLE_PATH_CAP_CACHE_BEHAVIOR' -or $plan.maximum_invocations -ne 1){throw 'PURE_CASE_PLAN_ONLY'}
    $texts=@{}
    if($plan.pins.Count -ne 4){throw 'FIXED_FOUR_PINS_REQUIRED'}
    foreach($pin in $plan.pins){$texts[$pin.name]=Read-FixedText $pin.name $pin.sha256 $pin.length}
    if($qaInputs.Count -ne 5){throw 'FIXED_INPUT_SET_REQUIRED'}
    # Reserve once BEFORE case invocation. Even an empty interrupted result is
    # consumed/UNKNOWN, never permission to repeat. Only this new stream is written.
    $qaOutput=[IO.File]::Open($qaResultPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    $qaWritable=$true
    $sourceText=$texts['minimal-abi-size-policy-source.ps1'];$casesText=$texts['minimal-abi-size-policy-cases.ps1']
    if(-not $sourceText.StartsWith("throw 'SOURCE_ONLY_SIZE_POLICY_PREPARATION_CYCLE_2_OF_2_EXHAUSTED_NO_EXECUTION'") -or
       -not $casesText.StartsWith("throw 'PREPARED_CASE_SOURCE_ONLY_NOT_AUTHORIZED_FOR_EXECUTION'")){throw 'ORIGINAL_GUARDS_CHANGED'}
    $tokens=$null;$errors=$null
    $caseAst=[Management.Automation.Language.Parser]::ParseInput($casesText,[ref]$tokens,[ref]$errors)
    if($errors.Count){throw 'CASE_AST_SYNTAX'}
    $sourceAst=[Management.Automation.Language.Parser]::ParseInput($sourceText,[ref]$tokens,[ref]$errors)
    if($errors.Count){throw 'SOURCE_AST_SYNTAX'}
    foreach($name in @('Local-ToolRoot','Release-LibraryRoles','Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File')){[void](Get-FixedDefinition $sourceAst $name)}
    # Eval is limited to ONE pinned case function definition and its own fixed
    # five source-function definitions. No file top-level is dot-sourced/evaluated.
    . ([ScriptBlock]::Create((Get-FixedDefinition $caseAst 'Invoke-PreparedSizePolicyCases')))
    $sourcePin=@($plan.pins|Where-Object name -ceq 'minimal-abi-size-policy-source.ps1')[0]
    $observed=@(Invoke-PreparedSizePolicyCases -SourcePath $qaInputs['minimal-abi-size-policy-source.ps1'].path -SourceSha256 $sourcePin.sha256)
    if($observed.Count -ne 1 -or $observed[0].scope -cne 'PURE_ROLE_SIZE_AND_SYNTHETIC_CACHED_OWNERSHIP_ONLY' -or $observed[0].target_host_io -ne $false){throw 'CASE_OUTPUT_SHAPE'}
    $names=@($observed[0].case_names)+@(Invoke-GeneralCachedDrift $sourceAst)
    if(($names|ConvertTo-Json -Compress) -cne ($plan.expected_case_names|ConvertTo-Json -Compress)){throw 'CASE_NAMES_OR_COUNT_MISMATCH'}
    if($qaClock.Elapsed.TotalMilliseconds -gt 60000){throw 'SOFT_TEST_OBSERVATION_BUDGET_EXPIRED'}
    $qaResult=[ordered]@{status='PURE_SYNTHETIC_ROLE_PATH_CAP_CACHE_CASES_PASS_ONLY';purpose=$plan.purpose;case_count=$names.Count;case_names=$names;plan_sha256=$PlanSha256;owned_pid=$PID;fresh_open_hash_registration='NOT_EXERCISED';held_name_stability='NOT_EXERCISED';host_preflight_compiler_native='NOT_RUN';original_compile_cycle='2_OF_2_CONSUMED_NO_ATTEMPT3';elapsed_ms=$qaClock.Elapsed.TotalMilliseconds}
    $qaExit=0
}catch{
    $qaResult=[ordered]@{status='PURE_CASE_FAILURE_STOP_NO_RETRY';reason=$_.Exception.Message;plan_sha256=$PlanSha256;owned_pid=$PID;original_compile_cycle='2_OF_2_CONSUMED_NO_ATTEMPT3';elapsed_ms=$qaClock.Elapsed.TotalMilliseconds}
    [Console]::Error.WriteLine('PURE_CASE_STOP: '+$_.Exception.Message)
}finally{
    # This entry creates no child process, background pump or native handle owner.
    # Outer executor must record actual caller completion; no exit is presumed.
    if($qaWritable -and $null -ne $qaResult){
        try{
            $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($qaResult|ConvertTo-Json -Depth 7)+[Environment]::NewLine)
            if($bytes.Length -gt 16384){throw 'PURE_RESULT_SIZE'}
            $qaOutput.Write($bytes,0,$bytes.Length);$qaOutput.Flush($true)
        }catch{$qaExit=1;[Console]::Error.WriteLine('PURE_RESULT_WRITE_FAILED_NO_RETRY')}
    }
    if($null -ne $qaOutput){$qaOutput.Dispose()}
    foreach($inputRow in $qaInputs.Values){$inputRow.stream.Dispose()}
}
if($qaExit -eq 0){[Console]::WriteLine('PURE_SYNTHETIC_CASES_COMPLETED count='+$qaResult.case_count)}
exit $qaExit
