# In-process synthetic tests only. No external child, provider, module, or query.
$ErrorActionPreference = 'Stop'
$tokens = $null; $parseErrors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'classify-observed-error.ps1'), [ref]$tokens, [ref]$parseErrors)
if (@($parseErrors).Count -ne 0) { throw 'CLASSIFIER_PARSE_FAILED' }
$definitions = @($ast.EndBlock.Statements)
if ($definitions.Count -ne 1 -or
    $definitions[0] -isnot [Management.Automation.Language.FunctionDefinitionAst] -or
    $definitions[0].Name -cne 'ConvertFrom-ReadinessObservedError') { throw 'NON_FUNCTION_SOURCE' }
# Extract only the single pure function, leaving tests/runtime separate.
& ([scriptblock]::Create($definitions[0].Extent.Text + @'
$cases = [Collections.Generic.List[object]]::new()
$pipePrefix = 'error during connect: Get "http://%2F%2F.%2Fpipe%2Fdocker_engine/v1.51/info": open //./pipe/docker_engine: '
$denied = $pipePrefix + 'Access is denied.'
$missing = $pipePrefix + 'The system cannot find the file specified.'
$connect = 'Cannot connect to the Docker daemon at npipe:////./pipe/docker_engine. Is the docker daemon running?'
$sentinels = @('SECRET_SENTINEL_q93','https://private.invalid:9443','Bearer_token_q93','C:\private\user_q93')
function Add-Case($Name, $Changes, $Category = 'UNKNOWN', $Code = 'UNRECOGNIZED_MESSAGE') {
    $inputMap = @{
        started=$true; completed=$true; parent_exit_confirmed=$true; streams_drained=$true
        timed_out=$false; output_limit=$false; truncated=$false; cleanup_failed=$false
        cancel_requests=0; native_exit=1; stdout=''; stderr=$denied
    }
    foreach ($key in $Changes.Keys) { $inputMap[$key] = $Changes[$key] }
    $cases.Add(@{name=$Name; input=$inputMap; category=$Category; code=$Code})
}
Add-Case 'exact_access_denied' @{} 'LOCAL_PIPE_ACCESS_DENIED_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
Add-Case 'exact_pipe_missing' @{stderr=$missing} 'LOCAL_PIPE_NOT_FOUND_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
Add-Case 'exact_daemon_connect' @{stderr=$connect} 'LOCAL_DAEMON_CONNECT_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
Add-Case 'one_crlf_and_empty_format_line' @{stderr=($denied+"`r`n");stdout="`r`n"} 'LOCAL_PIPE_ACCESS_DENIED_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
Add-Case 'one_lf_and_empty_format_line' @{stderr=($missing+"`n");stdout="`n"} 'LOCAL_PIPE_NOT_FOUND_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
Add-Case 'bounded_version' @{stderr=$denied.Replace('v1.51','v999.999')} 'LOCAL_PIPE_ACCESS_DENIED_MESSAGE' 'OBSERVED_MESSAGE_ONLY'
foreach ($entry in @(
    @('success_exit',0), @('other_nonzero',2), @('negative_exit',-1)
)) { Add-Case $entry[0] @{native_exit=$entry[1]} 'UNKNOWN' 'UNSUPPORTED_EXIT' }
foreach ($key in @('started','completed','parent_exit_confirmed','streams_drained')) {
    Add-Case ('unconfirmed_'+$key) @{$key=$false} 'UNKNOWN' 'INCOMPLETE_TRANSPORT'
}
foreach ($key in @('timed_out','cleanup_failed')) {
    Add-Case $key @{$key=$true} 'UNKNOWN' 'INCOMPLETE_TRANSPORT'
}
Add-Case 'cancel_requested' @{cancel_requests=1} 'UNKNOWN' 'INCOMPLETE_TRANSPORT'
foreach ($key in @('truncated','output_limit')) {
    Add-Case $key @{$key=$true} 'UNKNOWN' 'OUTPUT_TRUNCATED_OR_OVERSIZE'
}
Add-Case 'stderr_oversize' @{stderr=('x'*4097)} 'UNKNOWN' 'OUTPUT_TRUNCATED_OR_OVERSIZE'
Add-Case 'stdout_oversize' @{stdout=('x'*4097)} 'UNKNOWN' 'OUTPUT_TRUNCATED_OR_OVERSIZE'
Add-Case 'at_bound_unrecognized' @{stderr=('x'*4096)}
Add-Case 'below_bound_unrecognized' @{stderr=('x'*4095)}
Add-Case 'utf16_bound_unrecognized' @{stderr=('가'*4096)}
Add-Case 'utf16_over_bound' @{stderr=('가'*4097)} 'UNKNOWN' 'OUTPUT_TRUNCATED_OR_OVERSIZE'
foreach ($text in @(' ',"`t","`r","`n`n",[string][char]0xFEFF,[string][char]0x200B,'success',($sentinels -join '|'))) {
    Add-Case ('mixed_stdout_'+$cases.Count) @{stdout=$text} 'UNKNOWN' 'MIXED_STDOUT'
}
foreach ($text in @(
    '', 'Access is denied.', 'The system cannot find the file specified.',
    ('prefix '+$denied), ($denied+' suffix'), ($denied+"`n"+$missing),
    ($denied+"`r`n`r`n"), ($denied+"`r"), ($denied+[char]0),
    ([string][char]0xFEFF+$denied), ($denied+[char]0x1B+'[31m'),
    ($denied.Replace('Access is denied.',('Access'+[char]0xA0+'is denied.'))),
    ('{"error":"'+$denied+'"}'),
    ($denied.Replace('Access','access')), ($denied.Replace('Get','POST')),
    ($denied.Replace('docker_engine','dockerDesktopLinuxEngine')),
    ($denied.Replace('http://%2F%2F.%2Fpipe%2Fdocker_engine','https://private.invalid:9443')),
    ($denied.Replace('%2F','%2f')), ($denied.Replace('v1.51','v1234.51')),
    ($denied.Replace('v1.51','v1x51')), ($denied.Replace('v1.51','v1.51.0')),
    ($denied.Replace('/info','/info?secret=SECRET_SENTINEL_q93')),
    ($denied.Replace('/info','/images/json')),
    ($denied.Replace('Access is denied.','Zugriff verweigert.')),
    ($denied.Replace('Access is denied.','액세스가 거부되었습니다.')),
    ($connect.Replace('npipe:////./pipe/docker_engine','tcp://127.0.0.1:2375')),
    ($connect+[char]0x200B), ($connect+[char]0xFEFF),
    ('Error response from daemon: No such image: postgres:17-alpine'),
    ($sentinels -join '|'), ($denied+($sentinels -join '|'))
)) { Add-Case ('unknown_message_'+$cases.Count) @{stderr=$text} }
foreach ($key in @('started','completed','parent_exit_confirmed','streams_drained',
    'timed_out','output_limit','truncated','cleanup_failed')) {
    Add-Case ('bool_string_'+$key) @{$key='false'} 'UNKNOWN' 'INVALID_INPUT'
}
foreach ($entry in @(
    @('native_string',@{native_exit='1'}), @('native_bool',@{native_exit=$true}),
    @('native_long',@{native_exit=[long]1}), @('native_double',@{native_exit=1.0}),
    @('native_null',@{native_exit=$null}), @('boolean_number',@{completed=1}),
    @('cancel_string',@{cancel_requests='0'}), @('cancel_negative',@{cancel_requests=-1}),
    @('stdout_null',@{stdout=$null}), @('stderr_null',@{stderr=$null}),
    @('stdout_array',@{stdout=@('')}), @('stderr_number',@{stderr=1}),
    @('stderr_builder',@{stderr=[Text.StringBuilder]::new($denied)}),
    @('extra_field',@{secret=$sentinels[0]})
)) { Add-Case $entry[0] $entry[1] 'UNKNOWN' 'INVALID_INPUT' }
$valid = $cases[0].input
$noField = $valid.Clone(); $noField.Remove('truncated')
$caseKey = $valid.Clone(); $caseKey.Remove('stderr'); $caseKey['STDERR'] = $denied
$hiddenKey = $valid.Clone(); $hiddenKey.Remove('stderr'); $hiddenKey['stderr'+[char]0x200B] = $denied
$ordinal = [hashtable]::new([StringComparer]::Ordinal)
foreach ($key in $valid.Keys) { $ordinal[$key]=$valid[$key] }; $ordinal['STDERR']=$denied
$ordered = [ordered]@{}; foreach ($key in $valid.Keys) { $ordered[$key]=$valid[$key] }
foreach ($entry in @(
    @('missing_field',$noField), @('wrong_key_case',$caseKey), @('hidden_key',$hiddenKey),
    @('duplicate_semantic_key',$ordinal),
    @('null_input',$null), @('scalar_input',$sentinels[0]),
    @('pscustomobject_input',[pscustomobject]$valid), @('array_input',@($valid))
)) { $cases.Add(@{name=$entry[0];input=$entry[1];category='UNKNOWN';code='INVALID_INPUT'}) }
$cases.Add(@{name='ordered_plain_map';input=$ordered;category='LOCAL_PIPE_ACCESS_DENIED_MESSAGE';code='OBSERVED_MESSAGE_ONLY'})
# REC-01: ordinary reserved data keys must not forge intrinsic schema metadata.
# Include method-name data keys too, proving the chosen accessors remain callable.
$recKeys = @('started','completed','parent_exit_confirmed','streams_drained',
    'timed_out','output_limit','truncated','cleanup_failed','cancel_requests',
    'native_exit','stdout','stderr')
$recScenarios = @(
    @{name='baseline';extra=@()},
    @{name='count_only';extra=@('Count')},
    @{name='keys_only';extra=@('Keys')},
    @{name='count_keys_combined';extra=@('Count','Keys')},
    @{name='accessor_count_key';extra=@('get_Count')},
    @{name='accessor_keys_key';extra=@('get_Keys')},
    @{name='count_keys_accessors';extra=@('Count','Keys','get_Count','get_Keys')},
    @{name='intrinsic_names';extra=@('PSObject','psbase')}
)
foreach ($kind in @('hashtable','ordered')) {
    foreach ($scenario in $recScenarios) {
        $map = if ($kind -ceq 'hashtable') { @{} } else { [ordered]@{} }
        foreach ($key in $recKeys) { $map[$key]=$valid[$key] }
        $map['stderr']=$connect
        foreach ($key in $scenario.extra) {
            if ($key -ceq 'Count') { $map[$key]=12 }
            elseif ($key -ceq 'Keys') { $map[$key]=$recKeys }
            else { $map[$key]=$sentinels[0] }
        }
        $category='UNKNOWN'; $code='INVALID_INPUT'
        if ($scenario.extra.Count -eq 0) {
            $category='LOCAL_DAEMON_CONNECT_MESSAGE'; $code='OBSERVED_MESSAGE_ONLY'
        }
        $cases.Add(@{name=('REC01_'+$kind+'_'+$scenario.name);input=$map;
            category=$category;code=$code;expected_entries=(12+$scenario.extra.Count)})
    }
}
$results = @(foreach ($case in $cases) {
    if ($case.ContainsKey('expected_entries') -and
        $case.input.get_Count() -ne $case.expected_entries) { throw ('REGRESSION_SETUP_FAILED:'+ $case.name) }
    $before = ConvertTo-Json -InputObject $case.input -Depth 4 -Compress
    $actual = @(ConvertFrom-ReadinessObservedError -Observation $case.input)
    $after = ConvertTo-Json -InputObject $case.input -Depth 4 -Compress
    if ($before -cne $after) { throw ('INPUT_MUTATED:'+ $case.name) }
    if ($actual.Count -ne 1) { throw ('OUTPUT_COUNT_FAILED:'+ $case.name) }
    $r = $actual[0]
    if ($r.Count -ne 5 -or ($r.Keys -join ',') -cne 'schema_version,status,observed_error,root_cause,code' -or
        $r.schema_version -cne 1 -or $r.status -cne 'UNKNOWN_STOP' -or $r.root_cause -cne 'UNKNOWN' -or
        $r.observed_error -cne $case.category -or $r.code -cne $case.code) {
        throw ('CLASSIFICATION_FAILED:'+ $case.name)
    }
    $json = $r | ConvertTo-Json -Compress
    if ($json.Length -gt 256 -or $json.Contains('http') -or $json.Contains('npipe:') -or
        $json.Contains('docker_engine') -or $json.Contains('Access is denied.')) {
        throw ('OUTPUT_BOUND_OR_ECHO_FAILED:'+ $case.name)
    }
    foreach ($sentinel in $sentinels) {
        if ($json.Contains($sentinel)) { throw ('PRIVACY_FAILED:'+ $case.name) }
    }
    $record = [ordered]@{case=$case.name;observed_error=$r.observed_error;code=$r.code;result='PASS'}
    if ($case.ContainsKey('expected_entries')) { $record['intrinsic_entries']=$case.input.get_Count() }
    $record
})
[ordered]@{scope='PURE_SYNTHETIC_ONLY';revision='REC01-r1';cycle=1;count=$results.Count;cases=$results;
    external_processes=0;actual_requests=0;root_cause='UNKNOWN'} | ConvertTo-Json -Depth 5 -Compress
'@))
