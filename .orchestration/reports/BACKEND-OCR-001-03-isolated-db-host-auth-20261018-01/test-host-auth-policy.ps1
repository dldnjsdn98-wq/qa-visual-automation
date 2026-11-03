# Existing PS7 in-process ONLY: no Python, driver/Settings import, DPAPI, child or DB.
$ErrorActionPreference='Stop'
$base='C:/Dev/qa-visual-automation/backend/dev/isolated-db/host-auth-20261018-01'
$pure=''
foreach($file in @('policy.ps1','owned-child.ps1','check.ps1')){
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile(($base+'/'+$file),[ref]$tokens,[ref]$errors)
    if(@($errors).Count -ne 0){throw ('PS_PARSE_FAILED:'+ $file)}
    if($file -ceq 'policy.ps1'){
        $wanted=@('Set-HostAuthChildControls','Test-HostAuthChildTarget','Resolve-HostAuthReply');$s=@($ast.EndBlock.Statements)
        if($s.Count -ne 3){throw 'PURE_SHAPE_FAILED'}
        for($i=0;$i -lt 3;$i++){
            if($s[$i] -isnot [Management.Automation.Language.FunctionDefinitionAst] -or $s[$i].Name -cne $wanted[$i]){throw 'PURE_FUNCTION_FAILED'}
            $pure+=$s[$i].Extent.Text+"`n"
        }
    }
}
# Reuse only the accepted pure child-env setter, not its runtime/decryption helper or old suite.
$tokens=$null;$errors=$null
$old=[Management.Automation.Language.Parser]::ParseFile('C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/policy.ps1',[ref]$tokens,[ref]$errors)
if(@($errors).Count -ne 0){throw 'ACCEPTED_POLICY_PARSE_FAILED'}
$f=$old.Find({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq 'Set-IsolatedBackendValues'},$true)
$pure+=$f.Extent.Text+"`n"
$pythonSource=Get-Content -Raw -LiteralPath ($base+'/check_host_auth.py')
$entry=Get-Content -Raw -LiteralPath ($base+'/check.ps1')
$owned=Get-Content -Raw -LiteralPath ($base+'/owned-child.ps1')
& ([scriptblock]::Create($pure+@'
$run='a'*32;$dbRun='c85d2ff4075a401a99823b6cd657459e';$sentinel='SECRET_SENTINEL_HOST_AUTH';$endpoint='https://private.invalid/password'
$results=[Collections.Generic.List[object]]::new()
$success=[ordered]@{schema_version=1;check_run=$run;db_run=$dbRun;status='HOST_AUTH_SELECT1_CONFIRMED';connect_attempts=1;query_attempts=1;connection_closed=$true;readonly_confirmed=$true;identity_confirmed=$true;password_used=$true;close_failed=$false;driver='postgresql+psycopg';target='ISOLATED_5434'}
function Copy-Payload($Source){$r=[ordered]@{};foreach($key in $Source.get_Keys()){$r[$key]=$Source[$key]};return $r}
function New-Reply($Text,[int]$Exit=0,[string]$Err=''){
    [ordered]@{record=[ordered]@{attempted=1;started=$true;native_exit=$Exit;parent_exit_confirmed=$true;streams_drained=$true;failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;cancel_requests=0;stdout_chars_capped=$Text.Length;stderr_chars_capped=$Err.Length};stdout=$Text;stderr=$Err}
}
function Case($Name,$Reply,$Accepted=$false,$Status='STOP_UNKNOWN',$ExpectedRun=$run){
    $r=Resolve-HostAuthReply $Reply $ExpectedRun
    $json=$r | ConvertTo-Json -Depth 5 -Compress
    if($r.accepted -ne $Accepted -or $r.status -cne $Status -or $json.Contains($sentinel) -or $json.Contains($endpoint) -or
        $json.Contains('POSTGRES_PASSWORD') -or $json.Contains('5433') -or $json.Length -gt 650){throw ('SYNTHETIC_FAILED:'+ $Name)}
    $results.Add([ordered]@{case=$Name;accepted=$r.accepted;status=$r.status;result='PASS'})
}
$json=$success | ConvertTo-Json -Compress
Case 'success_complete' (New-Reply $json) $true 'HOST_AUTH_SELECT1_CONFIRMED'
foreach($field in @('connection_closed','readonly_confirmed','identity_confirmed','password_used')){
    $p=Copy-Payload $success;$p[$field]=$false;Case ('missing_assertion_'+$field) (New-Reply ($p | ConvertTo-Json -Compress))
}
foreach($entryValue in @(@('close_failed',$true),@('connect_attempts',0),@('query_attempts',0),@('schema_version',0),@('connect_attempts','1'),@('query_attempts',1.5),@('identity_confirmed','true'),@('schema_version',$null),@('driver',$sentinel),@('target','DEFAULT_5433'),@('db_run',('b'*32)),@('check_run',('b'*32)))){
    $p=Copy-Payload $success;$p[$entryValue[0]]=$entryValue[1];Case ('payload_reject_'+$results.Count) (New-Reply ($p | ConvertTo-Json -Compress))
}
$p=Copy-Payload $success;$p['secret']=$sentinel;Case 'extra_sensitive_field' (New-Reply ($p | ConvertTo-Json -Compress))
$p=Copy-Payload $success;$p.Remove('password_used');Case 'missing_key' (New-Reply ($p | ConvertTo-Json -Compress))
$p=Copy-Payload $success;$p.Remove('status');$p['STATUS']='HOST_AUTH_SELECT1_CONFIRMED';Case 'wrong_case_key' (New-Reply ($p | ConvertTo-Json -Compress))
Case 'duplicate_key' (New-Reply ($json.Substring(0,$json.Length-1)+',"status":"HOST_AUTH_SELECT1_CONFIRMED"}'))
Case 'sensitive_prefix' (New-Reply ($sentinel+$json))
Case 'OUT01_type_prefix_rejected' (New-Reply ('System.Threading.Tasks.VoidTaskResult'+"`n"+$json))
Case 'multiple_json_rejected' (New-Reply ($json+$json))
Case 'raw_failure_rejected' (New-Reply ($sentinel+$endpoint) 2)
Case 'success_exit2_contradiction' (New-Reply $json 2)
Case 'unknown_native_exit' (New-Reply $json 1)
Case 'success_with_stderr_private' (New-Reply $json 0 ($sentinel+$endpoint))
Case 'oversize_stdout' (New-Reply ('x'*4097))
Case 'invalid_expected_run_private' (New-Reply $json) $false 'STOP_UNKNOWN' $sentinel
foreach($status in @('ENV_TARGET_REJECTED','RUNTIME_MISMATCH','IMPORT_UNAVAILABLE','SETTINGS_REJECTED','CONNECT_FAILED','QUERY_FAILED','IDENTITY_REJECTED','PASSWORD_NOT_USED','CLOSE_UNCONFIRMED','INTERNAL_ERROR')){
    $p=Copy-Payload $success;$p.status=$status;$p.readonly_confirmed=$false;$p.identity_confirmed=$false;$p.password_used=$false
    if($status -ceq 'CONNECT_FAILED'){$p.query_attempts=0;$p.connection_closed=$false}
    if($status -ceq 'CLOSE_UNCONFIRMED'){$p.connection_closed=$false;$p.close_failed=$true}
    Case ('failure_'+$status) (New-Reply ($p | ConvertTo-Json -Compress) 2) $false 'STOP_CHILD_REPORTED_FAILURE'
}
$p=Copy-Payload $success;$p.status='CONNECT_FAILED';Case 'failure_exit0_contradiction' (New-Reply ($p | ConvertTo-Json -Compress))
foreach($key in @('started','parent_exit_confirmed','streams_drained')){
    $r=New-Reply $json;$r.record[$key]=$false;Case ('incomplete_'+$key) $r
}
foreach($key in @('failed','timed_out','output_limit','cleanup_failed')){
    $r=New-Reply $json;$r.record[$key]=$true;Case ('unsafe_'+$key) $r
}
foreach($v in @(@('attempted',0),@('cancel_requests',1),@('native_exit',$null),@('native_exit','0'),@('stdout_chars_capped',4097),@('stderr_chars_capped',1))){
    $r=New-Reply $json;$r.record[$v[0]]=$v[1];Case ('transport_reject_'+$results.Count) $r
}
Case 'null_reply' $null
# Child-local controls must remove inherited libpq/Python/routing hooks without touching any real environment.
function New-TestEnvironment {
    $e=[Collections.Generic.Dictionary[string,string]]::new()
    $e['PGHOSTADDR']='remote';$e['PGSERVICE']='private';$e['PGPASSWORD']=$sentinel;$e['PGOPTIONS']='unsafe'
    $e['pgsslmode']='prefer';$e['PYTHONPATH']=$endpoint;$e['PYTHONHOME']='other';$e['PSYCOPG_IMPL']='python'
    $e['DATABASE_URL']=$sentinel;$e['SQLALCHEMY_DATABASE_URI']=$endpoint;$e['QA_HOST_AUTH_CHECK']='stale';$e['SystemRoot']='FIXTURE';$e['OTHER_API_SECRET']=$sentinel
    return $e
}
$e=New-TestEnvironment;$out=@(Set-HostAuthChildControls $e $run)
$out+=@(Set-IsolatedBackendValues $e ('S'*43))
if($out.Count -ne 0 -or -not (Test-HostAuthChildTarget $e) -or $e['SystemRoot'] -cne 'FIXTURE' -or
    $e.ContainsKey('PYTHONPATH') -or $e.ContainsKey('DATABASE_URL') -or $e.ContainsKey('OTHER_API_SECRET')){throw 'CHILD_ENV_CONTROL_FAILED'}
$results.Add([ordered]@{case='reviewed_setter_and_new_controls_no_output';result='PASS'})
foreach($item in @(@('DATABASE_HOST','localhost'),@('DATABASE_HOST',$endpoint),@('DATABASE_PORT','5433'),@('POSTGRES_DB','other'),
    @('POSTGRES_USER','other'),@('POSTGRES_PASSWORD',''),@('STORAGE_ROOT','storage/local'),@('PSYCOPG_IMPL','python'),@('QA_HOST_AUTH_DB_RUN',('b'*32)),@('PGHOSTADDR','remote'))){
    $e=New-TestEnvironment;Set-HostAuthChildControls $e $run;Set-IsolatedBackendValues $e ('S'*43);$e[$item[0]]=$item[1]
    if(Test-HostAuthChildTarget $e){throw 'TARGET_OVERRIDE_ACCEPTED'};$results.Add([ordered]@{case=('environment_reject_'+$item[0]+'_'+$results.Count);result='PASS'})
}
$e=New-TestEnvironment;Set-HostAuthChildControls $e $run;Set-IsolatedBackendValues $e ('S'*43);$null=$e.Remove('DATABASE_PORT')
if(Test-HostAuthChildTarget $e){throw 'TARGET_DEFAULT_FALLBACK'}
$results.Add([ordered]@{case='missing_port_never_defaults_to_5433';result='PASS'})
# Static Python contract assertions are NOT Python syntax/import/runtime tests.
foreach($literal in @('_env_file=None','_secrets_dir=None','sys.flags.no_site','hostaddr="127.0.0.1"','connect_timeout=5','statement_timeout=5000','default_transaction_read_only=on','passfile=os.devnull','autocommit=True','conn.pgconn.used_password is not True','conn.info.port != 5434','conn.close()')){
    if(-not $pythonSource.Contains($literal)){throw 'PYTHON_CONTRACT_LITERAL_MISSING'}
}
if([regex]::Matches($pythonSource,'psycopg\.connect\(').Count -ne 1 -or [regex]::Matches($pythonSource,'cursor\.execute\(').Count -ne 1 -or
    $pythonSource -match 'import backend.app.db|create_engine\(|get_settings\(|str\(url\)|repr\(settings\)' -or
    [regex]::Matches($entry,'(?m)^Write-Output ').Count -ne 1 -or $entry.Contains('exit_code=') -or
    -not $entry.Contains("@('-I','-S','-B'") -or -not $owned.Contains('20000') -or -not $owned.Contains('WaitForExit(3000)')){throw 'SOURCE_BOUNDARY_FAILED'}
$results.Add([ordered]@{case='python_static_fixed_settings_one_readonly_select_and_no_app_import';result='PASS'})
$results.Add([ordered]@{case='new_parent_static_single_json_OUT01_no_exit_marker';result='PASS'})
[ordered]@{scope='PURE_HOST_AUTH_PARENT_POLICY_ONLY';cycle=1;count=$results.Count;cases=$results.ToArray();
    ps_parser_files=4;python_parser='NOT_RUN';python_imports=0;child_processes=0;dpapi_operations=0;db_connects=0;sql_queries=0} | ConvertTo-Json -Depth 6 -Compress
'@))
