# Pure in-process integration tests; parser reads runner/R5 but never executes either.
$ErrorActionPreference='Stop'
$pureSource=''
$expected=@{
    'classify.ps1'=@('ConvertFrom-FixedReadinessReply')
    'classify-observed-error.ps1'=@('ConvertFrom-ReadinessObservedError')
    'integrate-capture.ps1'=@('ConvertTo-ReadinessErrorObservation','Resolve-FixedReadinessCapture','New-FixedConnectionRecords')
}
foreach ($file in @('classify.ps1','classify-observed-error.ps1','integrate-capture.ps1','readiness.ps1','read-port5434.ps1','test-integration.ps1')) {
    $tokens=$null; $errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot $file),[ref]$tokens,[ref]$errors)
    if (@($errors).Count -ne 0) { throw ('STATIC_PARSE_FAILED:'+ $file) }
    if ($expected.ContainsKey($file)) {
        $statements=@($ast.EndBlock.Statements)
        if ($statements.Count -ne $expected[$file].Count) { throw ('PURE_SOURCE_SHAPE_FAILED:'+ $file) }
        for ($i=0; $i -lt $statements.Count; $i++) {
            if ($statements[$i] -isnot [Management.Automation.Language.FunctionDefinitionAst] -or
                $statements[$i].Name -cne $expected[$file][$i]) { throw ('PURE_FUNCTION_FAILED:'+ $file) }
            $pureSource += $statements[$i].Extent.Text+"`n"
        }
    }
    if ($file -ceq 'readiness.ps1') {
        $invoke=$ast.Find({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq 'Invoke-OneFixedRead'},$true)
        $tryBlocks=@($invoke.Body.EndBlock.Statements | Where-Object {$_ -is [Management.Automation.Language.TryStatementAst]})
        $resolve=@($invoke.FindAll({param($n) $n -is [Management.Automation.Language.CommandAst] -and $n.GetCommandName() -ceq 'Resolve-FixedReadinessCapture'},$true))
        if ($tryBlocks.Count -ne 1 -or $null -eq $tryBlocks[0].Finally -or $resolve.Count -ne 1 -or
            $resolve[0].Extent.StartOffset -le $tryBlocks[0].Finally.Extent.EndOffset) { throw 'FINALIZATION_ORDER_FAILED' }
    }
}
& ([scriptblock]::Create($pureSource + @'
$secret='SECRET_SENTINEL_integration_91'
$endpoint='https://private.invalid:9443/token'
$pipe='error during connect: Get "http://%2F%2F.%2Fpipe%2Fdocker_engine/v1.51/info": open //./pipe/docker_engine: '
$denied=$pipe+'Access is denied.'
$missing=$pipe+'The system cannot find the file specified.'
$connect='Cannot connect to the Docker daemon at npipe:////./pipe/docker_engine. Is the docker daemon running?'
function New-SyntheticCapture($Id='R1', [int]$Exit=0, [string]$Out='29.7.2|linux', [string]$Err='') {
    return @{
        request=$Id;attempted=1;started=$true;native_exit=$Exit;parent_exit_confirmed=$true;streams_drained=$true
        timed_out=$false;output_limit=$false;cancel_requests=0;cleanup_failed=$false
        stdout_chars_capped=$Out.Length;stderr_chars_capped=$Err.Length
        failed=$false;finalized=$true;stdout=$Out;stderr=$Err
    }
}
function Assert-SafeFinal($Final,$Name) {
    if ($Final.get_Count() -ne 4 -or $Final.completed -isnot [bool] -or $Final.may_continue -isnot [bool] -or
        $Final.error_annotation.get_Count() -ne 5 -or $Final.error_annotation.root_cause -cne 'UNKNOWN' -or
        $Final.error_annotation.status -cne 'UNKNOWN_STOP') { throw ('FINAL_SCHEMA_FAILED:'+ $Name) }
    $json=$Final | ConvertTo-Json -Depth 6 -Compress
    foreach ($forbidden in @($secret,$endpoint,'npipe:','%2Fpipe','Access is denied.','stdout','stderr')) {
        if ($json.Contains($forbidden)) { throw ('PRIVACY_FAILED:'+ $Name) }
    }
    if ($json.Length -gt 1600) { throw ('FINAL_BOUND_FAILED:'+ $Name) }
}
$results=[Collections.Generic.List[object]]::new()
$cases=[Collections.Generic.List[object]]::new()
function Add-CaptureCase($Name,$Capture,$Expected='R1',$Status='UNKNOWN_STOP',$Category='UNKNOWN',$Continue=$false,$Completed=$false) {
    $cases.Add(@{name=$Name;capture=$Capture;expected=$Expected;status=$Status;category=$Category;continue=$Continue;completed=$Completed})
}
Add-CaptureCase 'daemon_success' (New-SyntheticCapture) 'R1' 'PRESENT' 'UNKNOWN' $true $true
Add-CaptureCase 'image_success' (New-SyntheticCapture 'R2' 0 ('sha256:'+('a'*64)) '') 'R2' 'PRESENT' 'UNKNOWN' $true $true
Add-CaptureCase 'volume_success' (New-SyntheticCapture 'R3' 0 'qa-visual-proto-isolated-20261014_isolated_pgdata' '') 'R3' 'PRESENT' 'UNKNOWN' $true $true
Add-CaptureCase 'network_success' (New-SyntheticCapture 'R4' 0 'qa-visual-proto-isolated-20261014_isolated_db' '') 'R4' 'PRESENT' 'UNKNOWN' $true $true
Add-CaptureCase 'port_success' (New-SyntheticCapture 'R5' 0 '{"outcome":"PRESENT","rows":[{"LocalAddress":"127.0.0.1","LocalPort":5434,"State":"Listen"}]}' '') 'R5' 'PRESENT' 'UNKNOWN' $true $true
foreach ($item in @(
    @('R2','Error response from daemon: No such image: postgres:17-alpine'),
    @('R3','Error response from daemon: get qa-visual-proto-isolated-20261014_isolated_pgdata: no such volume'),
    @('R4','Error response from daemon: network qa-visual-proto-isolated-20261014_isolated_db not found')
)) { Add-CaptureCase ('absence_'+$item[0]) (New-SyntheticCapture $item[0] 1 '' $item[1]) $item[0] 'ABSENT' 'UNKNOWN' $true $true }
Add-CaptureCase 'port_absence' (New-SyntheticCapture 'R5' 0 '{"outcome":"ABSENT","rows":[]}' '') 'R5' 'ABSENT' 'UNKNOWN' $true $true
foreach ($item in @(@('denied',$denied,'LOCAL_PIPE_ACCESS_DENIED_MESSAGE'),@('missing',$missing,'LOCAL_PIPE_NOT_FOUND_MESSAGE'),@('connect',$connect,'LOCAL_DAEMON_CONNECT_MESSAGE'))) {
    Add-CaptureCase $item[0] (New-SyntheticCapture 'R1' 1 '' $item[1]) 'R1' 'UNKNOWN_STOP' $item[2] $false $true
}
Add-CaptureCase 'unrecognized_private_error' (New-SyntheticCapture 'R1' 1 '' ($secret+' '+$endpoint)) 'R1' 'UNKNOWN_STOP' 'UNKNOWN' $false $true
Add-CaptureCase 'success_with_error' (New-SyntheticCapture 'R1' 0 '29.7.2|linux' $denied) 'R1' 'UNKNOWN_STOP' 'UNKNOWN' $false $true
Add-CaptureCase 'absence_with_conflicting_error' (New-SyntheticCapture 'R2' 1 '' ('Error response from daemon: No such image: postgres:17-alpine'+"`n"+$denied)) 'R2' 'UNKNOWN_STOP' 'UNKNOWN' $false $true
Add-CaptureCase 'empty_success' (New-SyntheticCapture 'R1' 0 '' '') 'R1' 'UNKNOWN_STOP' 'UNKNOWN' $false $true
foreach ($key in @('finalized','started','parent_exit_confirmed','streams_drained')) {
    $c=New-SyntheticCapture 'R1' 1 '' $denied; $c[$key]=$false
    Add-CaptureCase ('incomplete_'+$key) $c
}
foreach ($key in @('failed','timed_out','cleanup_failed','output_limit')) {
    $c=New-SyntheticCapture 'R1' 1 '' $denied; $c[$key]=$true
    Add-CaptureCase ('unsafe_'+$key) $c
}
foreach ($item in @(@('attempted',0),@('cancel_requests',1),@('native_exit',$null),@('stdout_chars_capped',4097),@('stderr_chars_capped',4097))) {
    $c=New-SyntheticCapture 'R1' 1 '' $denied; $c[$item[0]]=$item[1]
    Add-CaptureCase ('gate_'+$item[0]) $c
}
foreach ($item in @(@('stdout_chars_capped',1),@('stderr_chars_capped',0),@('stdout_chars_capped',-1),@('stderr_chars_capped',4098))) {
    $c=New-SyntheticCapture 'R1' 1 '' $denied; $c[$item[0]]=$item[1]
    Add-CaptureCase ('count_mismatch_'+$cases.Count) $c
}
$c=New-SyntheticCapture 'R1' 1 '' ('x'*4096)
Add-CaptureCase 'exact_bound_unknown' $c 'R1' 'UNKNOWN_STOP' 'UNKNOWN' $false $true
$c=New-SyntheticCapture 'R1' 1 '' ('x'*4097)
Add-CaptureCase 'oversize_buffer' $c
foreach ($key in @('attempted','cancel_requests','stdout_chars_capped','stderr_chars_capped','native_exit')) {
    $c=New-SyntheticCapture; $c[$key]='1'; Add-CaptureCase ('string_integer_'+$key) $c
}
foreach ($key in @('started','parent_exit_confirmed','streams_drained','timed_out','output_limit','cleanup_failed','failed','finalized')) {
    $c=New-SyntheticCapture; $c[$key]='false'; Add-CaptureCase ('string_boolean_'+$key) $c
}
$c=New-SyntheticCapture; $c['attempted']=[long]1; Add-CaptureCase 'long_not_int32' $c
$c=New-SyntheticCapture; $c['stdout']=$null; Add-CaptureCase 'null_stdout' $c
$c=New-SyntheticCapture; $c['stderr']=@($denied); Add-CaptureCase 'array_stderr' $c
Add-CaptureCase 'request_mismatch' (New-SyntheticCapture 'R2')
$c=New-SyntheticCapture; $c['request']=$secret; Add-CaptureCase 'private_request' $c
Add-CaptureCase 'private_expected_request' (New-SyntheticCapture) $secret
Add-CaptureCase 'null_capture' $null
Add-CaptureCase 'pscustomobject_capture' ([pscustomobject](New-SyntheticCapture))
foreach ($kind in @('hashtable','ordered')) {
    foreach ($mode in @('baseline','combined_reserved','substitute_count','substitute_keys','extra_private','wrong_case')) {
        $source=New-SyntheticCapture
        $c=if ($kind -ceq 'hashtable') { @{} } else { [ordered]@{} }
        foreach ($key in $source.get_Keys()) { $c[$key]=$source[$key] }
        if ($mode -ceq 'combined_reserved') { $c['Count']=16; $c['Keys']=@($source.get_Keys()) }
        if ($mode -ceq 'substitute_count') { $c.Remove('finalized'); $c['Count']=16 }
        if ($mode -ceq 'substitute_keys') { $c.Remove('finalized'); $c['Keys']=@($source.get_Keys()) }
        if ($mode -ceq 'extra_private') { $c['unexpected']=$secret }
        if ($mode -ceq 'wrong_case') { $c.Remove('finalized'); $c['FINALIZED']=$true }
        if ($mode -ceq 'baseline') { Add-CaptureCase ($kind+'_'+$mode) $c 'R1' 'PRESENT' 'UNKNOWN' $true $true }
        else { Add-CaptureCase ($kind+'_'+$mode) $c }
    }
}
foreach ($case in $cases) {
    $before=ConvertTo-Json -InputObject $case.capture -Depth 5 -Compress
    $final=Resolve-FixedReadinessCapture -Capture $case.capture -ExpectedRequest $case.expected
    $after=ConvertTo-Json -InputObject $case.capture -Depth 5 -Compress
    if (-not [string]::Equals($before,$after,[StringComparison]::Ordinal) -or
        $final.classification.status -cne $case.status -or $final.may_continue -ne $case.continue -or
        $final.completed -ne $case.completed -or $final.error_annotation.observed_error -cne $case.category) { throw ('INTEGRATION_CASE_FAILED:'+ $case.name) }
    Assert-SafeFinal $final $case.name
    $results.Add([ordered]@{case=$case.name;status=$final.classification.status;completed=$final.completed;may_continue=$final.may_continue;observed_error=$final.error_annotation.observed_error;result='PASS'})
}
# Inspect exact typed mapping without serializing the internal raw strings.
$c=New-SyntheticCapture 'R1' 1 '' $denied
$mapped=ConvertTo-ReadinessErrorObservation $c 'R1'
$expectedInput=@{started=$true;completed=$true;parent_exit_confirmed=$true;streams_drained=$true;timed_out=$false;output_limit=$false;truncated=$false;cleanup_failed=$false;cancel_requests=0;native_exit=1;stdout='';stderr=$denied}
if ($mapped.input.get_Count() -ne 12 -or -not $mapped.eligible) { throw 'TYPED_MAP_SHAPE_FAILED' }
foreach ($key in $expectedInput.get_Keys()) {
    if ($mapped.input[$key].GetType() -ne $expectedInput[$key].GetType() -or
        $mapped.input[$key] -cne $expectedInput[$key]) { throw 'TYPED_MAP_VALUE_FAILED' }
}
$c['stdout_chars_capped']=1
$mapped=ConvertTo-ReadinessErrorObservation $c 'R1'
if ($mapped.eligible -or -not $mapped.input.truncated -or $mapped.input.completed) { throw 'TRUNCATION_MAP_FAILED' }
$results.Add([ordered]@{case='typed_map_and_derived_truncation';result='PASS'})
# Same pure records/seam and continuation flag used by the wrapper; no child substitute.
foreach ($stopAt in @(-1,0,1,4)) {
    $records=@(New-FixedConnectionRecords)
    $captures=@(
        (New-SyntheticCapture),
        (New-SyntheticCapture 'R2' 0 ('sha256:'+('b'*64)) ''),
        (New-SyntheticCapture 'R3' 0 'qa-visual-proto-isolated-20261014_isolated_pgdata' ''),
        (New-SyntheticCapture 'R4' 0 'qa-visual-proto-isolated-20261014_isolated_db' ''),
        (New-SyntheticCapture 'R5' 0 '{"outcome":"ABSENT","rows":[]}' '')
    )
    if ($stopAt -ge 0) { $captures[$stopAt]=New-SyntheticCapture $records[$stopAt].request 1 '' $denied }
    $attempted=0
    for ($i=0; $i -lt 5; $i++) {
        $records[$i].attempted=1; $attempted++
        $final=Resolve-FixedReadinessCapture $captures[$i] $records[$i].request
        $records[$i].classification=$final.classification; $records[$i].error_annotation=$final.error_annotation
        Assert-SafeFinal $final ('sequence_'+$stopAt)
        if (-not $final.may_continue) { break }
    }
    $wanted=if ($stopAt -lt 0) {5} else {$stopAt+1}
    if ($attempted -ne $wanted) { throw 'SEQUENCE_ATTEMPT_COUNT_FAILED' }
    for ($i=$wanted; $i -lt 5; $i++) {
        if ($records[$i].attempted -ne 0 -or $records[$i].classification.status -cne 'NOT_RUN' -or
            $null -ne $records[$i].error_annotation) { throw 'UNREACHED_MUTATED' }
    }
    $results.Add([ordered]@{case=('sequence_stop_'+$stopAt);attempted=$attempted;not_run=(5-$wanted);result='PASS'})
}
[ordered]@{scope='PURE_CAPTURE_INTEGRATION_ONLY';cycle=1;count=$results.Count;cases=@($results.ToArray());
    static_parse_files=6;finalization_order='PASS';external_processes=0;actual_requests=0} | ConvertTo-Json -Depth 6 -Compress
'@))
