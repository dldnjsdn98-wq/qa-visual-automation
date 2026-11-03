[CmdletBinding()]
param([Parameter(Mandatory)][ValidatePattern('^[a-f0-9]{64}$')][string]$PlanSha256)
# PREPARATION ONLY until independent08 review + PM exact one-shot activation.
# No prior runner/main/cases, compiler, SDK, registry or native image invocation.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$qaOwn='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-native-build-supply-20261031-01'
$qaPlanPath=Join-Path $qaOwn 'size-policy-file-integration-plan.json'
$qaDir=Join-Path $qaOwn 'size-policy-file-integration-1'
$qaResultPath=Join-Path $qaDir 'result.json'
$qaClock=[Diagnostics.Stopwatch]::StartNew()
$qaLocks=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::OrdinalIgnoreCase)
$qaReleaseLibraries=@();$qaSizeBoundFailure=$null
$qaOwned=[Collections.Generic.List[object]]::new()
$qaAllowed=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$qaSubjectPending=$false;$qaUnknown=$false;$qaCreated=$false;$qaOutput=$null
$qaResult=$null;$qaExit=1
foreach($name in @('abc.bin','nist56.bin')){[void]$qaAllowed.Add([IO.Path]::GetFullPath((Join-Path $qaDir $name)))}
for($cur=[IO.Path]::GetFullPath($qaDir);$cur;$cur=[IO.Path]::GetDirectoryName($cur)){[void]$qaAllowed.Add($cur)}
function Get-Item([string]$LiteralPath,[switch]$Force) {
    $full=[IO.Path]::GetFullPath($LiteralPath)
    if(-not $qaAllowed.Contains($full)){throw 'OUTSIDE_FIXED_FIXTURE_METADATA_BOUNDARY'}
    Microsoft.PowerShell.Management\Get-Item -LiteralPath $full -Force
}
function Workspace-Path([string]$Path) {
    $full=[IO.Path]::GetFullPath($Path)
    if(-not $full.StartsWith([IO.Path]::GetFullPath($qaOwn)+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){throw 'WORKSPACE_BOUNDARY'}
    $parts=[Collections.Generic.List[string]]::new()
    for($cur=[IO.Path]::GetDirectoryName($full);$cur;$cur=[IO.Path]::GetDirectoryName($cur)){$parts.Add($cur)}
    for($i=$parts.Count-1;$i -ge 0;$i--){if(([IO.File]::GetAttributes($parts[$i]) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'WORKSPACE_ANCESTOR_REPARSE'}}
    if([IO.File]::Exists($full) -and ([IO.File]::GetAttributes($full) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'WORKSPACE_FILE_REPARSE'}
    return $full
}
function Track-Stream($Stream,[string]$Label,[string]$Path) {
    $record=[ordered]@{stream=$Stream;label=$Label;path=$Path;handle=$null;dispose_attempted=$false;closed=$false;error=$null}
    $qaOwned.Add($record)
    # Add the returned stream reference BEFORE attempting to obtain its handle.
    $record.handle=$Stream.SafeFileHandle
    return $record
}
function Close-Owned($Record) {
    if(-not $Record.dispose_attempted){
        $Record.dispose_attempted=$true
        try{$Record.stream.Dispose()}catch{$Record.error='DISPOSE_EXCEPTION'}
    }
    try{$Record.closed=($null -ne $Record.handle -and $Record.handle.IsClosed -and -not $Record.stream.CanRead -and -not $Record.stream.CanWrite)}catch{$Record.closed=$false}
    return $Record.closed
}
function Open-Tracked([string]$Path,[IO.FileMode]$Mode,[IO.FileAccess]$Access,[IO.FileShare]$Share,[string]$Label) {
    $full=[IO.Path]::GetFullPath($Path)
    $controls=@('size-policy-file-integration-plan.json','run-size-policy-file-integration.ps1','minimal-abi-size-policy-source.ps1')|ForEach-Object{[IO.Path]::GetFullPath((Join-Path $qaOwn $_))}
    $abcPath=[IO.Path]::GetFullPath((Join-Path $qaDir 'abc.bin'));$nistPath=[IO.Path]::GetFullPath((Join-Path $qaDir 'nist56.bin'))
    $fixture=$full -in @($abcPath,$nistPath)
    $readOK=$Access -eq [IO.FileAccess]::Read -and $Mode -eq [IO.FileMode]::Open -and $Share -eq [IO.FileShare]::Read -and ($fixture -or $full -in $controls)
    $writeOK=$Access -eq [IO.FileAccess]::Write -and $Share -eq [IO.FileShare]::None -and $fixture -and ($Mode -eq [IO.FileMode]::CreateNew -or ($Mode -eq [IO.FileMode]::Open -and $full -eq $abcPath))
    $resultOK=$Access -eq [IO.FileAccess]::Write -and $Share -eq [IO.FileShare]::Read -and $Mode -eq [IO.FileMode]::CreateNew -and $full -eq [IO.Path]::GetFullPath($qaResultPath)
    if(-not ($readOK -or $writeOK -or $resultOK)){throw 'EXACT_FILE_OPERATION_NOT_ALLOWED'}
    [void](Workspace-Path $full)
    $stream=[IO.File]::Open($full,$Mode,$Access,$Share)
    return Track-Stream $stream $Label $full
}
function Read-Control([string]$Name,[string]$Sha,[long]$Length) {
    if($Name -notin @('size-policy-file-integration-plan.json','run-size-policy-file-integration.ps1','minimal-abi-size-policy-source.ps1')){throw 'CONTROL_NAME_NOT_ALLOWED'}
    $row=Open-Tracked (Join-Path $qaOwn $Name) Open Read Read ('control-'+$Name)
    $s=$row.stream
    if($s.Length -le 0 -or $s.Length -gt 32768 -or ($Length -ge 0 -and $s.Length -ne $Length)){throw 'CONTROL_LENGTH'}
    $hash=[Security.Cryptography.SHA256]::Create()
    try{$actual=[Convert]::ToHexString($hash.ComputeHash($s)).ToLowerInvariant()}finally{$hash.Dispose();$s.Position=0}
    if($actual -cne $Sha){throw 'CONTROL_PIN'}
    $reader=[IO.StreamReader]::new($s,[Text.UTF8Encoding]::new($false,$true),$false,4096,$true)
    try{return $reader.ReadToEnd()}finally{$reader.Dispose()}
}
function Write-Fixture([string]$Name,[byte[]]$Bytes,[bool]$Fresh) {
    if($Name -notin @('abc.bin','nist56.bin') -or $Bytes.Length -gt 56){throw 'FIXED_SMALL_FIXTURE_ONLY'}
    $mode=if($Fresh){[IO.FileMode]::CreateNew}else{[IO.FileMode]::Open}
    $row=Open-Tracked (Join-Path $qaDir $Name) $mode Write None ('write-'+$Name)
    if(-not $Fresh -and $row.stream.Length -gt 56){throw 'OWN_FIXTURE_LENGTH_DRIFT_STOP'}
    # Only the test's already-created abc file is rewritten after all read
    # owners have confirmed release. No deletion, replacement or weaker sharing.
    if(-not $Fresh -and $Name -cne 'abc.bin'){throw 'REWRITE_TARGET_NOT_ALLOWED'}
    $row.stream.Position=0;$row.stream.Write($Bytes,0,$Bytes.Length);$row.stream.SetLength($Bytes.Length);$row.stream.Flush($true)
    if(-not (Close-Owned $row)){throw 'WRITER_RELEASE_UNCONFIRMED'}
    if($null -ne $row.error){throw 'WRITER_DISPOSE_ERROR'}
}
function Expect-Closed($Record) {
    if(-not (Close-Owned $Record)){throw 'OWNED_RELEASE_UNCONFIRMED'}
    if($null -ne $Record.error){throw 'OWNED_DISPOSE_ERROR'}
}
function Expect-HeldDrift([string]$CaseName) {
    $script:qaSubjectPending=$true;$caught=$null
    try{Confirm-Stability;$script:qaSubjectPending=$false}catch{$caught=$_.Exception.Message}
    # These two fixed negative cases fail in the held length/hash predicate,
    # before Confirm-Stability's internal named stream is opened.
    if($caught -cne 'HELD_FILE_DRIFT'){throw ('UNEXPECTED_DRIFT_RESULT '+$CaseName)}
    $script:qaSubjectPending=$false
}
try{
    if($PSVersionTable.PSVersion.Major -lt 7 -or -not [string]::Equals([IO.Path]::GetFullPath($PSScriptRoot),[IO.Path]::GetFullPath($qaOwn),[StringComparison]::OrdinalIgnoreCase)){throw 'FIXED_PS7_LOCATION'}
    if([IO.Directory]::Exists($qaDir) -or [IO.File]::Exists($qaDir)){throw 'EXISTING_TEST_DIRECTORY_NO_RETRY'}
    $planText=Read-Control 'size-policy-file-integration-plan.json' $PlanSha256 -1
    $plan=$planText|ConvertFrom-Json
    if($plan.purpose -cne 'SMALL_OWN_WORKSPACE_FRESH_OPEN_HASH_CACHE_STABILITY' -or $plan.pins.Count -ne 2 -or $plan.maximum_invocations -ne 1){throw 'FIXED_SMALL_IO_PLAN_ONLY'}
    $controlBytes=[Text.Encoding]::UTF8.GetByteCount($planText)
    foreach($pin in $plan.pins){$controlBytes+=$pin.length}
    if($controlBytes+60 -gt 65536){throw 'ALL_UNIQUE_CONTROL_PLUS_FIXTURE_INPUT_LIMIT'}
    $sourceText=$null
    foreach($pin in $plan.pins){$text=Read-Control $pin.name $pin.sha256 $pin.length;if($pin.name -ceq 'minimal-abi-size-policy-source.ps1'){$sourceText=$text}}
    if($null -eq $sourceText -or -not $sourceText.StartsWith("throw 'SOURCE_ONLY_SIZE_POLICY_PREPARATION_CYCLE_2_OF_2_EXHAUSTED_NO_EXECUTION'")){throw 'SOURCE_GUARD_CHANGED'}
    $tokens=$null;$errors=$null;$ast=[Management.Automation.Language.Parser]::ParseInput($sourceText,[ref]$tokens,[ref]$errors)
    if($errors.Count){throw 'SOURCE_AST_SYNTAX'}
    foreach($name in @('Budget','Safe-Path','Digest','Resolve-FileSizePolicy','Assert-HeldFilePolicy','Hold-File','Confirm-Stability')){
        $nodes=@($ast.FindAll({param($node) $node -is [Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq $name},$true))
        if($nodes.Count -ne 1){throw 'FIXED_FUNCTION_AST_NOT_UNIQUE'}
        . ([ScriptBlock]::Create($nodes[0].Extent.Text))
    }
    # No original source top-level, release-role constructor or compiler main.
    # Single writer + prior absence check; not an atomic hostile-namespace seal.
    if([IO.Directory]::Exists($qaDir) -or [IO.File]::Exists($qaDir)){throw 'TEST_DIRECTORY_BECAME_EXISTING_STOP'}
    [void][IO.Directory]::CreateDirectory($qaDir);$qaCreated=$true
    $qaOutput=Open-Tracked $qaResultPath CreateNew Write Read 'result'
    $abc=[Text.Encoding]::ASCII.GetBytes('abc')
    $nist=[Text.Encoding]::ASCII.GetBytes('abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq')
    if($abc.Length -ne 3 -or $nist.Length -ne 56){throw 'KNOWN_VECTOR_LENGTH'}
    Write-Fixture 'abc.bin' $abc $true
    Write-Fixture 'nist56.bin' $nist $true
    $abcPath=[IO.Path]::GetFullPath((Join-Path $qaDir 'abc.bin'));$nistPath=[IO.Path]::GetFullPath((Join-Path $qaDir 'nist56.bin'))
    $qaSubjectPending=$true
    $a=Hold-File $abcPath 8;$qaSubjectPending=$false
    $aOwner=Track-Stream $a.stream 'held-abc-original' $abcPath
    $qaSubjectPending=$true
    $b=Hold-File $nistPath 64;$qaSubjectPending=$false
    $bOwner=Track-Stream $b.stream 'held-nist-original' $nistPath
    if($a.length -ne 3 -or $a.sha256 -cne 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad' -or $b.length -ne 56 -or $b.sha256 -cne '248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1'){throw 'INDEPENDENT_KNOWN_SHA_VECTOR_MISMATCH'}
    $again=Hold-File $abcPath 4
    if($qaLocks.Count -ne 2 -or -not [object]::ReferenceEquals($a,$again) -or -not [object]::ReferenceEquals($a.stream,$again.stream) -or $a.sha256 -cne $again.sha256 -or $a.applied_cap -ne 4){throw 'ACTUAL_CACHE_UNIQUE_OWNER_REUSE'}
    $qaSubjectPending=$true;Confirm-Stability;$qaSubjectPending=$false
    Expect-Closed $aOwner;Expect-Closed $bOwner
    $qaLocks.Clear()
    # Explicit custody gap: original read handles are now closed. Rewrite OWN
    # file bytes, reacquire a new read-share handle, retain known old baseline.
    Write-Fixture 'abc.bin' ([Text.Encoding]::ASCII.GetBytes('abd')) $false
    $cOwner=Open-Tracked $abcPath Open Read Read 'reacquired-hash-drift'
    $a.stream=$cOwner.stream;$qaLocks.Add($abcPath,$a)
    Expect-HeldDrift 'same-length-abd-versus-abc-baseline'
    Expect-Closed $cOwner;$qaLocks.Clear()
    Write-Fixture 'abc.bin' ([Text.Encoding]::ASCII.GetBytes('abcd')) $false
    $dOwner=Open-Tracked $abcPath Open Read Read 'reacquired-length-drift'
    $a.stream=$dOwner.stream;$qaLocks.Add($abcPath,$a)
    Expect-HeldDrift 'length4-versus-baseline3'
    Expect-Closed $dOwner;$qaLocks.Clear()
    if($qaClock.Elapsed.TotalMilliseconds -gt 60000){throw 'SOFT_FILE_TEST_OBSERVATION_BUDGET'}
    $qaResult=[ordered]@{status='SMALL_WORKSPACE_FILE_IO_CASES_COMPLETED_PENDING_RELEASE';purpose=$plan.purpose;case_names=@('fresh-open-digest-two-known-vectors','actual-cache-single-registration-same-stream-hash','actual-held-and-named-stability','original-read-handles-normal-release','reacquired-same-length-hash-drift','reacquired-length-drift');fixture_initial_bytes=59;fixture_final_bytes=60;fixture_total_written_bytes=66;unique_control_plus_fixture_bytes=$controlBytes+60;custody_gap_negatives=$true;continuous_held_mutation='NOT_TESTED';named_replacement_or_mutation='NOT_TESTED';sdk_host_compile_native='NOT_RUN';plan_sha256=$PlanSha256;owned_pid=$PID;original_compile_cycle='2_OF_2_EXHAUSTED_NO_ATTEMPT3'}
    $qaExit=0
}catch{
    $qaResult=[ordered]@{status='SMALL_WORKSPACE_IO_FAILURE';reason=$_.Exception.Message;source_internal_operation_unconfirmed=$qaSubjectPending;owned_pid=$PID;plan_sha256=$PlanSha256;original_compile_cycle='2_OF_2_EXHAUSTED_NO_ATTEMPT3'}
    [Console]::Error.WriteLine('SMALL_WORKSPACE_IO_STOP: '+$_.Exception.Message)
}finally{
    # If an exceptional return left a registered row, retain that available
    # stream too. This does not attest an unreturned internal temporary stream.
    foreach($held in $qaLocks.Values){
        if(@($qaOwned|Where-Object{[object]::ReferenceEquals($_.stream,$held.stream)}).Count -eq 0){
            try{[void](Track-Stream $held.stream 'registered-row-exception-cleanup' $held.path)}catch{$qaUnknown=$true}
        }
    }
    $qaCleanupFailed=$false
    foreach($row in $qaOwned){
        if(-not [object]::ReferenceEquals($row,$qaOutput)){
            if(-not (Close-Owned $row)){$qaUnknown=$true}
            if($null -ne $row.error){$qaCleanupFailed=$true;$qaExit=1}
        }
    }
    if($qaSubjectPending){$qaUnknown=$true}
    if($null -ne $qaResult){
        $qaResult['elapsed_ms']=$qaClock.Elapsed.TotalMilliseconds
        $qaResult['known_non_result_handles_released']=(-not $qaUnknown)
        $qaResult['known_dispose_error']=$qaCleanupFailed
        $qaResult['test_directory_created']=$qaCreated
        $qaResult['known_owner_states_before_result_close']=@($qaOwned|Where-Object{-not [object]::ReferenceEquals($_,$qaOutput)}|ForEach-Object{[ordered]@{label=$_.label;path=$_.path;dispose_attempted=$_.dispose_attempted;handle_closed_confirmed=$_.closed;error=$_.error}})
        $qaResult['final_result_handle_release']='REQUIRES_OUTER_CALLER_EXIT0_NO_PASS_FROM_JSON_ALONE'
        if($qaUnknown){$qaResult.status='UNKNOWN_IO_OWNERSHIP_KEEP_CALLER_NO_OVERLAP';$qaExit=1}
        elseif($qaCleanupFailed){$qaResult.status='SMALL_WORKSPACE_IO_CLEANUP_FAILED'}
        elseif($qaExit -eq 0){$qaResult.status='SMALL_WORKSPACE_CASES_RECORDED_AWAIT_FINAL_CALLER_EXIT0'}
    }
    if($null -ne $qaOutput -and $null -ne $qaResult){
        try{
            $bytes=[Text.UTF8Encoding]::new($false).GetBytes(($qaResult|ConvertTo-Json -Depth 8)+[Environment]::NewLine)
            if($bytes.Length -gt 16384){throw 'RESULT_SIZE'}
            $qaOutput.stream.Write($bytes,0,$bytes.Length);$qaOutput.stream.Flush($true)
        }catch{$qaExit=1;[Console]::Error.WriteLine('RESULT_IO_FAILED_PRESERVE_PARTIAL')}
        if(-not (Close-Owned $qaOutput)){$qaUnknown=$true;$qaExit=1}
        if($null -ne $qaOutput.error){$qaExit=1;[Console]::Error.WriteLine('RESULT_DISPOSE_ERROR_NO_PASS')}
    }
    # Registered/returned streams and SafeHandles remain rooted here. Exact
    # source-internal pre-return stream/named-open failure cannot be attested
    # externally: its source catch/finally attempts Dispose, but this owner must
    # not invent a reference or claim successful cleanup. Keep caller UNKNOWN.
    while($qaUnknown){
        try{[Console]::Error.WriteLine('UNKNOWN_IO_OWNERSHIP_CALLER_ALIVE pid='+$PID+' source_internal_unconfirmed='+$qaSubjectPending)}catch{}
        $pending=$qaSubjectPending
        foreach($row in $qaOwned){if(-not (Close-Owned $row)){$pending=$true}}
        if(-not $pending){$qaUnknown=$false;$qaExit=1;try{[Console]::Error.WriteLine('OWNERSHIP_LATER_RESOLVED_TEST_STILL_FAILED_NO_RETRY')}catch{};break}
        [Threading.Thread]::Sleep(30000)
    }
}
if($qaExit -eq 0){[Console]::WriteLine('SMALL_WORKSPACE_IO_CASES_COMPLETED count=6')}
exit $qaExit
