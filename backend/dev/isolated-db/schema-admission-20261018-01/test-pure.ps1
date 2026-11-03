# Run in the existing PS7 tool process only. No Python/driver/DPAPI/DB/owned child.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/schema-admission-20261018-01'
. ($root+'/backend/dev/isolated-db/start-20261018-01/policy.ps1')
. ($source+'/policy.ps1')
$script:passed=0
function Assert-Pure { param([bool]$Condition,[string]$Label)
    if(-not $Condition){throw ('PURE_FAILED_'+$Label)};$script:passed++
}
function New-PureEvidence {
    $flags=Get-SchemaAdmissionFlags;$e=[ordered]@{}
    foreach($k in $flags.required){$e[$k]=$true};foreach($k in $flags.presence){$e[$k]=$false}
    return $e
}
function New-PureProtocol {
    [ordered]@{schema_version=1;check_run=('a'*32);db_run='c85d2ff4075a401a99823b6cd657459e';status='CATALOG_OBSERVED';connect_attempts=1;query_attempts=1;connection_closed=$true;readonly_confirmed=$true;identity_confirmed=$true;password_used=$true;close_failed=$false;driver='postgresql+psycopg';target='ISOLATED_5434';evidence=(New-PureEvidence)}
}
function New-PureReply { param([string]$Text)
    [ordered]@{record=[ordered]@{attempted=1;started=$true;native_exit=0;parent_exit_confirmed=$true;streams_drained=$true;failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;cancel_requests=0;stdout_chars_capped=$Text.Length;stderr_chars_capped=0;elapsed_ms=10;descendant_termination='UNKNOWN'};stdout=$Text;stderr=''}
}
function Resolve-PureProtocol { param([object]$Protocol)
    Resolve-SchemaAdmissionReply -Reply (New-PureReply ($Protocol | ConvertTo-Json -Depth 8 -Compress)) -CheckRun ('a'*32)
}

# Synthetic complete scoped observation, not actual DB evidence or integrity attestation.
$e=New-PureEvidence
Assert-Pure (Get-SchemaAdmissionDecision $e).accepted 'SYNTHETIC_COMPLETE'
Assert-Pure ((Get-SchemaAdmissionDecision $e).status -ceq 'NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED') 'SCOPED_NOT_EMPTY_ATTESTATION'
$flags=Get-SchemaAdmissionFlags
foreach($k in $flags.required){
    $e=New-PureEvidence;$e[$k]=$false
    Assert-Pure (-not (Get-SchemaAdmissionDecision $e).accepted) ('REQUIRED_'+$k)
}
foreach($k in $flags.presence){
    $e=New-PureEvidence;$e[$k]=$true
    Assert-Pure ((Get-SchemaAdmissionDecision $e).status -ceq 'STOP_PRESENT_OR_AMBIGUOUS') ('PRESENCE_'+$k)
}
foreach($k in (@($flags.required)+@($flags.presence))){
    foreach($bad in @($null,0,1,'false','',@())){
        $e=New-PureEvidence;$e[$k]=$bad
        Assert-Pure (-not (Get-SchemaAdmissionDecision $e).accepted) ('TYPE_'+$k)
    }
    $e=New-PureEvidence;$e.Remove($k)
    Assert-Pure (-not (Get-SchemaAdmissionDecision $e).accepted) ('MISSING_'+$k)
}
$e=New-PureEvidence;$e['extra']=$false
Assert-Pure (-not (Get-SchemaAdmissionDecision $e).accepted) 'UNKNOWN_FLAG'
foreach($bad in @($null,'',1,@())){Assert-Pure (-not (Get-SchemaAdmissionDecision $bad).accepted) 'NONMAP'}

$p=New-PureProtocol
Assert-Pure (Resolve-PureProtocol $p).accepted 'PROTOCOL_SYNTHETIC_SUCCESS'
foreach($k in $flags.presence){
    $p=New-PureProtocol;$p.evidence[$k]=$true
    Assert-Pure (-not (Resolve-PureProtocol $p).accepted) ('PROTOCOL_PRESENT_'+$k)
}
foreach($k in @('connection_closed','readonly_confirmed','identity_confirmed','password_used')){
    $p=New-PureProtocol;$p[$k]=$false
    Assert-Pure (-not (Resolve-PureProtocol $p).accepted) ('PROTOCOL_FALSE_'+$k)
    $p[$k]=1
    Assert-Pure (-not (Resolve-PureProtocol $p).accepted) ('PROTOCOL_BOOLTYPE_'+$k)
}
foreach($k in @('connect_attempts','query_attempts')){
    foreach($bad in @(0,2,1.0,'1',$null)){
        $p=New-PureProtocol;$p[$k]=$bad
        # ConvertTo-Json can normalize 1.0 to 1.0, never rely on numeric coercion.
        Assert-Pure (-not (Resolve-PureProtocol $p).accepted) ('PROTOCOL_COUNT_'+$k)
    }
}
$p=New-PureProtocol;$p.close_failed=$true
Assert-Pure (-not (Resolve-PureProtocol $p).accepted) 'CLOSE_FAILED'
foreach($k in @('db_run','check_run','status','target','driver')){
    $p=New-PureProtocol;$p[$k]='SYNTHETIC_SECRET_CANARY'
    $resolved=Resolve-PureProtocol $p
    Assert-Pure (-not $resolved.accepted) ('PROTOCOL_BIND_'+$k)
    Assert-Pure (($resolved | ConvertTo-Json -Depth 8 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') ('NO_LEAK_'+$k)
}
foreach($k in @('schema_version','evidence','query_attempts')){
    $p=New-PureProtocol;$p.Remove($k)
    Assert-Pure (-not (Resolve-PureProtocol $p).accepted) ('PROTOCOL_MISSING_'+$k)
}
$valid=(New-PureProtocol | ConvertTo-Json -Depth 8 -Compress)
foreach($text in @(
    ('prefix '+$valid),($valid+$valid),($valid.Substring(0,$valid.Length-1)),
    ($valid.Replace('"status":"CATALOG_OBSERVED"','"status":"CATALOG_OBSERVED","status":"CATALOG_OBSERVED"')),
    ($valid.Replace('"version_present":false','"version_present":false,"version_present":false')),
    ($valid.Replace('"version_present":false','"version_present":null')),
    ($valid.Replace('"version_present":false','"version_present":0')),
    ($valid.Replace('"version_present":false','"version_present":false,"secret":"SYNTHETIC_SECRET_CANARY"')),
    ($valid.Replace('"schema_version":1','"schema_version":1.0')),
    ('{"secret":"SYNTHETIC_SECRET_CANARY"}'),('x'*4097)
)){
    $resolved=Resolve-SchemaAdmissionReply -Reply (New-PureReply $text) -CheckRun ('a'*32)
    Assert-Pure (-not $resolved.accepted) 'MALFORMED_OUTPUT'
    Assert-Pure (($resolved | ConvertTo-Json -Depth 8 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'MALFORMED_NO_LEAK'
}
foreach($k in @('timed_out','output_limit','cleanup_failed','failed')){
    $r=New-PureReply $valid;$r.record[$k]=$true
    Assert-Pure (-not (Resolve-SchemaAdmissionReply $r ('a'*32)).accepted) ('TRANSPORT_'+$k)
}
foreach($k in @('started','parent_exit_confirmed','streams_drained')){
    $r=New-PureReply $valid;$r.record[$k]=$false
    Assert-Pure (-not (Resolve-SchemaAdmissionReply $r ('a'*32)).accepted) ('TRANSPORT_'+$k)
}
foreach($k in @('attempted','native_exit','cancel_requests','stdout_chars_capped')){
    $r=New-PureReply $valid;$r.record[$k]=2
    Assert-Pure (-not (Resolve-SchemaAdmissionReply $r ('a'*32)).accepted) ('TRANSPORT_COUNT_'+$k)
}
$r=New-PureReply $valid;$r.stderr='SYNTHETIC_SECRET_CANARY';$r.record.stderr_chars_capped=$r.stderr.Length
$resolved=Resolve-SchemaAdmissionReply $r ('a'*32)
Assert-Pure (-not $resolved.accepted) 'STDERR_STOP'
Assert-Pure (($resolved | ConvertTo-Json -Depth 8 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'STDERR_NO_LEAK'
$p=New-PureProtocol;$p.status='QUERY_FAILED';$p.evidence=$null;$r=New-PureReply ($p | ConvertTo-Json -Depth 8 -Compress);$r.record.native_exit=2
Assert-Pure ((Resolve-SchemaAdmissionReply $r ('a'*32)).status -ceq 'STOP_CHILD_REPORTED_FAILURE') 'QUERY_ERROR_IS_UNKNOWN_NOT_EMPTY'

$envMap=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
$envMap['PGSERVICE']='SYNTHETIC_SECRET_CANARY';$envMap['DATABASE_URL']='SYNTHETIC_SECRET_CANARY';$envMap['PYTHONPATH']='bad';$envMap['PATH']='system'
$null=Set-SchemaAdmissionControls $envMap ('a'*32)
Assert-Pure (-not $envMap.ContainsKey('PGSERVICE') -and -not $envMap.ContainsKey('DATABASE_URL') -and -not $envMap.ContainsKey('PYTHONPATH')) 'STRIP_AMBIENT'
$null=Set-IsolatedBackendValues -Environment $envMap -Password ('A'*43)
Assert-Pure (Test-SchemaAdmissionTarget $envMap) 'FIXED_CHILD_TARGET'
foreach($k in @('DATABASE_PORT','DATABASE_HOST','POSTGRES_DB','POSTGRES_USER','STORAGE_ROOT','PSYCOPG_IMPL','QA_SCHEMA_DB_RUN','QA_SCHEMA_CHECK','POSTGRES_PASSWORD')){
    $save=$envMap[$k];$envMap[$k]=if($k -ceq 'DATABASE_PORT'){'5433'}else{'bad'}
    Assert-Pure (-not (Test-SchemaAdmissionTarget $envMap)) ('WRONG_TARGET_'+$k);$envMap[$k]=$save
}
$envMap['pgservice']='bad'
Assert-Pure (-not (Test-SchemaAdmissionTarget $envMap)) 'CASE_LIBPQ_FALLBACK_STOP'
$envMap.Clear()

# Parse PowerShell text without executing the wrapper or owned-child runner.
foreach($leaf in @('check.ps1','policy.ps1','test-pure.ps1')){
    $tokens=$null;$errors=$null
    $null=[Management.Automation.Language.Parser]::ParseFile(($source+'/'+$leaf),[ref]$tokens,[ref]$errors)
    Assert-Pure ($errors.Count -eq 0) ('PS_PARSE_'+$leaf)
}
$sql=[IO.File]::ReadAllText($source+'/catalog.sql')
$withoutComments=[regex]::Replace($sql,'(?m)--[^\r\n]*','')
Assert-Pure (([regex]::Matches($withoutComments,';')).Count -eq 1 -and $withoutComments.TrimEnd().EndsWith(';')) 'ONE_SQL_STATEMENT_TEXT'
Assert-Pure ($withoutComments -cnotmatch '(?i)\b(INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|TRUNCATE|CALL|DO|COPY)\b\s+(TABLE|FUNCTION|SCHEMA|INTO|FROM|DATABASE)') 'NO_DDL_DML_TEXT'
Assert-Pure ($sql -cnotmatch '(?i)information_schema\.' -and $sql -cnotmatch '(?i)relkind\s*=' -and $sql -cnotmatch '(?i)prokind\s*=') 'NO_VISIBILITY_KIND_FILTER_TEXT'
Assert-Pure ($sql -cnotmatch "deptype\s*<>\s*'e'" -and $sql -cnotmatch "LIKE 'pg_%'") 'NO_EXTENSION_PREFIX_EXEMPTION_TEXT'
$aliases=@([regex]::Matches($withoutComments,'(?m)\bAS\s+([a-z_]+)\s*[,;]') | ForEach-Object {$_.Groups[1].Value})
$expected=@($flags.required)+@($flags.presence)
Assert-Pure (($aliases -join '|') -ceq ($expected -join '|')) 'SQL_22_FLAGS_ORDER_TEXT'
foreach($catalog in @('pg_class','pg_proc','pg_type','pg_namespace','pg_operator','pg_opclass','pg_opfamily','pg_collation','pg_conversion','pg_ts_config','pg_ts_dict','pg_ts_parser','pg_ts_template','pg_constraint','pg_statistic_ext','pg_cast','pg_transform','pg_am','pg_language','pg_extension','pg_foreign_data_wrapper','pg_foreign_server','pg_user_mapping','pg_event_trigger','pg_default_acl','pg_largeobject_metadata','pg_publication','pg_subscription','pg_depend')){
    Assert-Pure ($sql.Contains('pg_catalog.'+$catalog)) ('CATALOG_COVERAGE_TEXT_'+$catalog)
}
$python=[IO.File]::ReadAllText($source+'/check_schema.py')
Assert-Pure (([regex]::Matches($python,'cursor\.execute\(')).Count -eq 1) 'ONE_DRIVER_QUERY_SITE_TEXT'
Assert-Pure (([regex]::Matches($python,'psycopg\.connect\(')).Count -eq 1) 'ONE_CONNECT_SITE_TEXT'
Assert-Pure ($python.Contains('type(value) is not bool') -and $python.Contains('tuple(col.name for col in cursor.description) != FLAGS')) 'TYPED_COLUMN_CARDINALITY_TEXT'
Assert-Pure ($python.Contains('passfile=os.devnull, autocommit=True') -and $python.Contains('hostaddr="127.0.0.1"')) 'FIXED_ROUTING_TEXT'
Assert-Pure ($python.Contains('_env_file=None, _secrets_dir=None') -and -not $python.Contains('import app.db')) 'NO_APP_IMPORT_ENV_FALLBACK_TEXT'
$wrapper=[IO.File]::ReadAllText($source+'/check.ps1')
Assert-Pure ($wrapper.IndexOf('[IO.FileMode]::CreateNew') -lt $wrapper.IndexOf('$null=Set-IsolatedBackendEnvironment')) 'CLAIM_BEFORE_DECRYPT_TEXT'
Assert-Pure ($wrapper.Contains('Resolve-SchemaAdmissionReply') -and $wrapper.Contains('Write-IsolatedNewUtf8')) 'SANITIZED_NEW_RECEIPT_TEXT'
Assert-Pure ($wrapper.Contains("baseline_verified=`$false;system_integrity='UNVERIFIED';ddl_authorized=`$false")) 'NO_INTEGRITY_DDL_PROMOTION_TEXT'
$runner=[IO.File]::ReadAllText($root+'/backend/dev/isolated-db/host-auth-20261018-01/owned-child.ps1')
Assert-Pure ($runner.Contains('-ge 20000') -and $runner.Contains('WaitForExit(3000)') -and $runner.Contains('$p.Kill()') -and -not $runner.Contains('$p.Kill($true)')) 'FINITE_OWNED_PARENT_ONLY_TEXT'

$summary=[ordered]@{scope='PS_IN_PROCESS_PURE_AND_STATIC_TEXT_ONLY';passed=$script:passed;failed=0;python_syntax='NOT_RUN';python_import='NOT_RUN';sql_syntax_catalog_compatibility='NOT_RUN';dpapi='NOT_RUN';owned_child='NOT_RUN';database='NOT_RUN';baseline_verified=$false}
Write-Output ($summary | ConvertTo-Json -Compress)
