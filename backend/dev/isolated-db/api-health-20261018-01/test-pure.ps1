# Existing PS7 only; synthetic data and source reads, never app/driver/service imports.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation';$source=$root+'/backend/dev/isolated-db/api-health-20261018-01'
. ($root+'/backend/dev/isolated-db/start-20261018-01/policy.ps1')
. ($source+'/policy.ps1')
$script:passed=0
function Assert-Pure {param([bool]$Ok,[string]$Label) if(-not $Ok){throw ('HEALTH_PURE_FAILED_'+$Label)};$script:passed++}
function New-Child {
    $c=[ordered]@{protocol_version=1;health_run=('a'*32);db_run='c85d2ff4075a401a99823b6cd657459e';target='ISOLATED_5434';endpoint='LOOPBACK_HEALTH_8003';credential_mode='NONSECRET_SENTINEL';stage='COMPLETE';request_attempts=1;accepted_health_calls=1;http_scopes_seen=1;rejected_scopes=0;db_connect_attempts=0}
    $bools=@(Get-HealthBoolKeys);for($i=0;$i -lt $bools.Count;$i++){$c[$bools[$i]]=($i -lt 18)};return $c
}
function New-Reply {param([string]$Text,[int]$Exit=0)
    [ordered]@{record=[ordered]@{attempted=1;started=$true;native_exit=$Exit;parent_exit_confirmed=$true;streams_drained=$true;failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;cancel_requests=0;stdout_chars_capped=$Text.Length;stderr_chars_capped=0;elapsed_ms=10;descendant_termination='UNKNOWN'};stdout=$Text;stderr=''}
}
function Resolve-Child {param([object]$Child,[int]$Exit=0) Resolve-HealthReply (New-Reply ($Child|ConvertTo-Json -Compress) $Exit) ('a'*32)}
$c=New-Child;$d=Get-HealthDecision $c
Assert-Pure ($d.accepted -and $d.health_observation -ceq 'PASS' -and $d.lifecycle_complete) 'SYNTHETIC_SUCCESS'
Assert-Pure (Resolve-Child $c).accepted 'PROTOCOL_SUCCESS'
foreach($k in (Get-HealthBoolKeys)){
    $c=New-Child;$c[$k]=-not $c[$k]
    Assert-Pure (-not (Get-HealthDecision $c).accepted) ('EACH_LIFECYCLE_FLAG_'+$k)
    foreach($bad in @($null,0,'true')){$c=New-Child;$c[$k]=$bad;Assert-Pure (-not (Resolve-Child $c).accepted) ('BOOLTYPE_'+$k)}
    $c=New-Child;$c.Remove($k);Assert-Pure (-not (Resolve-Child $c).accepted) ('MISSING_'+$k)
}
foreach($k in (Get-HealthCountKeys)){
    foreach($bad in @(-1,3,1.0,'1',$null)){$c=New-Child;$c[$k]=$bad;Assert-Pure (-not (Resolve-Child $c).accepted) ('COUNT_'+$k)}
}
foreach($k in @('lifespan_stopped','server_returned','transports_closed','listener_closed','loop_idle','client_closed')){
    $c=New-Child;$c[$k]=$false;$d=Get-HealthDecision $c
    Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'PASS' -and -not $d.lifecycle_complete) ('HEALTH_PASS_NOT_SHUTDOWN_'+$k)
}
$c=New-Child;$c.body_ok=$false;$c.failure=$true;$d=Get-HealthDecision $c
Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'FAIL' -and $d.lifecycle_complete) 'BAD_BODY_CLEAN_SHUTDOWN'
$c=New-Child;$c.status_ok=$false;$c.failure=$true
Assert-Pure (-not (Get-HealthDecision $c).accepted -and $c.request_attempts -eq 1) 'REDIRECT_NO_RETRY'
$c=New-Child;$c.request_timed_out=$true;$c.response_received=$false;$c.status_ok=$false;$c.body_ok=$false;$c.request_id_ok=$false;$c.failure=$true;$d=Get-HealthDecision $c
Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'UNKNOWN' -and $c.request_attempts -eq 1) 'REQUEST_TIMEOUT_UNKNOWN'
$c=New-Child;$c.request_attempts=0;$c.accepted_health_calls=0;$c.http_scopes_seen=0;$c.failure=$true
# A pre-request stop has no lifespan/startup/HTTP response observations.
foreach($k in @('socket_bound','lifespan_started','startup_confirmed','response_received','status_ok','body_ok','request_id_ok')){$c[$k]=$false}
Assert-Pure ((Get-HealthDecision $c).health_observation -ceq 'NOT_ATTEMPTED') 'OCCUPIED_PORT_NO_REQUEST'
$c.socket_bound=$true;$c.startup_timed_out=$true;$d=Get-HealthDecision $c
Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'NOT_ATTEMPTED') 'STARTUP_TIMEOUT_NO_HTTP'
foreach($k in @('db_connect_attempts','rejected_scopes')){
    $c=New-Child;$c[$k]=1;$d=Get-HealthDecision $c
    Assert-Pure (-not $d.accepted -and $d.status -ceq 'STOP_CONTRACT_VIOLATION' -and $d.health_observation -ceq 'PASS') ('NO_CONCEALED_CONTRACT_'+$k)
}
foreach($k in @('request_attempts','accepted_health_calls','http_scopes_seen')){$c=New-Child;$c[$k]=2;Assert-Pure (-not (Get-HealthDecision $c).accepted) ('DUPLICATE_REQUEST_'+$k)}
$c=New-Child;$c.shutdown_timed_out=$true;$c.server_returned=$false;$c.forced_cancel=$true;$d=Get-HealthDecision $c
Assert-Pure (-not $d.accepted -and -not $d.lifecycle_complete -and $d.health_observation -ceq 'PASS') 'FORCED_NOT_GRACEFUL'
$publication=[ordered]@{status='PASS';health_observation='PASS';lifecycle_complete=$true;wrapper_exit=0}
$null=Set-HealthPublicationFailure $publication
Assert-Pure ($publication.status -ceq 'STOP_RECEIPT_UNCERTAIN' -and $publication.wrapper_exit -eq 4 -and $publication.health_observation -ceq 'PASS' -and $publication.lifecycle_complete) 'PUBLICATION_SEPARATE'
$valid=(New-Child|ConvertTo-Json -Compress)
foreach($text in @(
    ('prefix'+$valid),($valid+$valid),($valid.Substring(0,$valid.Length-1)),('x'*4097),
    ($valid.Replace('"stage":"COMPLETE"','"stage":"COMPLETE","stage":"COMPLETE"')),
    ($valid.Replace('"config_confirmed":true','"config_confirmed":true,"secret":"SYNTHETIC_SECRET_CANARY"')),
    ($valid.Replace('"health_run":"'+('a'*32)+'"','"health_run":"SYNTHETIC_SECRET_CANARY"')),
    ($valid.Replace('"target":"ISOLATED_5434"','"target":"OLD_5433"')),
    ($valid.Replace('"endpoint":"LOOPBACK_HEALTH_8003"','"endpoint":"ALL_INTERFACE"')),
    ($valid.Replace('"credential_mode":"NONSECRET_SENTINEL"','"credential_mode":"DPAPI"'))
)){
    $d=Resolve-HealthReply (New-Reply $text) ('a'*32)
    Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'UNKNOWN') 'UNTRUSTED_OUTPUT'
    Assert-Pure (($d|ConvertTo-Json -Depth 6 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'NO_LEAK'
}
foreach($k in @('timed_out','output_limit','failed','cleanup_failed')){
    $r=New-Reply $valid;$r.record[$k]=$true;$d=Resolve-HealthReply $r ('a'*32)
    Assert-Pure (-not $d.accepted -and $d.health_observation -ceq 'UNKNOWN') ('TRANSPORT_'+$k)
}
foreach($k in @('started','parent_exit_confirmed','streams_drained')){$r=New-Reply $valid;$r.record[$k]=$false;Assert-Pure (-not (Resolve-HealthReply $r ('a'*32)).accepted) ('PROCESS_'+$k)}
$r=New-Reply $valid;$r.record.cancel_requests=1;Assert-Pure (-not (Resolve-HealthReply $r ('a'*32)).accepted) 'PARENT_KILL_NOT_SUCCESS'
$r=New-Reply $valid;$r.stderr='SYNTHETIC_SECRET_CANARY';$r.record.stderr_chars_capped=$r.stderr.Length;$d=Resolve-HealthReply $r ('a'*32)
Assert-Pure (-not $d.accepted -and ($d|ConvertTo-Json -Depth 6 -Compress) -cnotmatch 'SYNTHETIC_SECRET_CANARY') 'STDERR_NOT_ECHOED'
Assert-Pure (-not (Resolve-Child (New-Child) 2).accepted) 'NATIVE_EXIT_MISMATCH'

$envMap=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach($k in @('POSTGRES_PASSWORD','DATABASE_URL','PGSERVICE','HTTP_PROXY','PYTHONPATH','UVICORN_WORKERS','QA_OCR_ADMISSION')){$envMap[$k]='SYNTHETIC_SECRET_CANARY'}
$null=Set-HealthChildEnvironment $envMap ('a'*32)
Assert-Pure (Test-HealthChildEnvironment $envMap ('a'*32)) 'FIXED_ENV'
Assert-Pure (-not ($envMap.Values -contains 'SYNTHETIC_SECRET_CANARY')) 'NO_AMBIENT_SECRET'
foreach($k in @('POSTGRES_PASSWORD','DATABASE_HOST','DATABASE_PORT','POSTGRES_DB','POSTGRES_USER','STORAGE_ROOT','PSYCOPG_IMPL','QA_API_HEALTH_DB_RUN','QA_API_HEALTH_RUN')){
    $saved=$envMap[$k];$envMap[$k]=if($k -ceq 'DATABASE_PORT'){'5433'}elseif($k -ceq 'STORAGE_ROOT'){'storage/local'}else{'bad'}
    Assert-Pure (-not (Test-HealthChildEnvironment $envMap ('a'*32))) ('TARGET_'+$k);$envMap[$k]=$saved
}
foreach($k in @('PGSERVICE','PYTHONPATH','UVICORN_WORKERS','DATABASE_URL')){$envMap[$k]='bad';Assert-Pure (-not (Test-HealthChildEnvironment $envMap ('a'*32))) ('EXTRA_ENV_'+$k);$null=$envMap.Remove($k)};$envMap.Clear()
foreach($leaf in @('check.ps1','policy.ps1','test-pure.ps1')){$tokens=$null;$errors=$null;$null=[Management.Automation.Language.Parser]::ParseFile(($source+'/'+$leaf),[ref]$tokens,[ref]$errors);Assert-Pure ($errors.Count -eq 0) ('PS_PARSE_'+$leaf)}
$py=[IO.File]::ReadAllText($source+'/health.py');$entry=[IO.File]::ReadAllText($source+'/check.ps1')
$app=[IO.File]::ReadAllText($root+'/backend/app/main.py');$cfg=[IO.File]::ReadAllText($root+'/backend/app/config.py');$db=[IO.File]::ReadAllText($root+'/backend/app/db.py')
$health=[regex]::Match($app,'(?ms)^def health\(\).*?(?=^@app\.get)').Value
Assert-Pure ($health.Contains('return HealthResponse(status="ok")') -and $health -notmatch '\.connect\(|get_storage\(') 'EXISTING_LIVENESS_CONTRACT_TEXT'
Assert-Pure ($cfg.Contains('return Settings()') -and $db.Contains('get_settings().database_url')) 'EXISTING_CACHE_ENGINE_GRAPH_TEXT'
Assert-Pure ($py.IndexOf("event.listen(Engine,'do_connect',block_database)") -lt $py.IndexOf("importlib.import_module('backend.app.config')")) 'FUSE_BEFORE_CONFIG_TEXT'
Assert-Pure ($py.IndexOf("event.listen(Engine,'do_connect',block_database)") -lt $py.IndexOf("importlib.import_module('backend.app.db')") -and $py.IndexOf("importlib.import_module('backend.app.db')") -lt $py.IndexOf("importlib.import_module('backend.app.main')")) 'FUSE_BEFORE_ENGINE_APP_TEXT'
Assert-Pure ($py.Contains("'backend.app.db' in sys.modules") -and $py.Contains('cfg.get_settings.cache_info().currsize != 0')) 'NO_PREEXISTING_SETTINGS_ENGINE_TEXT'
Assert-Pure ($py.IndexOf("cfg.Settings.model_config['env_file'] = None") -lt $py.IndexOf('settings = cfg.get_settings()') -and $py.Contains("cfg.Settings.model_config['secrets_dir'] = None")) 'NO_DOTENV_SECRETS_FALLBACK_TEXT'
Assert-Pure ($py -notmatch 'cfg\.get_settings\s*=' -and $py.Contains('module.engine is not db.engine') -and $py.Contains('not same_url(db.engine.url)')) 'ORIGINAL_CACHE_ENGINE_REUSED_TEXT'
Assert-Pure ($py.IndexOf('socket.SO_EXCLUSIVEADDRUSE') -lt $py.IndexOf("sock.bind(('127.0.0.1',8003))") -and $py.Contains('server.serve(sockets=[sock])')) 'OWNED_PREBOUND_SOCKET_TEXT'
Assert-Pure (([regex]::Matches($py,'asyncio\.open_connection\(')).Count -eq 1 -and $py.Contains('GET /health HTTP/1.1') -and -not $py.Contains('/ready')) 'ONE_HEALTH_NO_READY_TEXT'
Assert-Pure ($py.Contains("reload=False, workers=1, factory=False") -and $py.Contains("lifespan='on'") -and $py.Contains("proxy_headers=False")) 'SINGLE_SERVER_EXPLICIT_LIFESPAN_TEXT'
Assert-Pure ($py.Contains('await asyncio.wait_for(asyncio.shield(task), 4)') -and $py.Contains("r['lifespan_stopped'] = True") -and $py.Contains('server.server_state.connections')) 'SHUTDOWN_PROOF_TEXT'
# The literal .dpapi exclusion is a boundary guard, not credential access.
Assert-Pure ($py -notmatch '\bsubprocess\b|\.mkdir\(|\.unlink\(|psycopg\.connect\(' -and $entry -notmatch 'credentials\.ps1|Set-IsolatedBackendEnvironment|Read-IsolatedPassword|Convert(To|From)-SecureString|ProtectedData|CryptUnprotectData' -and $entry.Contains("'.dpapi'")) 'NO_CREDENTIAL_DB_STORAGE_ACTION_TEXT'
Assert-Pure ($entry.Contains('Invoke-HostAuthChild -StartInfo $psi') -and $entry.IndexOf('[IO.FileMode]::CreateNew') -lt $entry.IndexOf('$reply=Invoke-HostAuthChild')) 'REUSE_RUNNER_CLAIM_FIRST_TEXT'
Assert-Pure ($entry.Contains("database_readiness='NOT_TESTED'") -and $entry.Contains('Set-HealthPublicationFailure')) 'SCOPE_PUBLICATION_TEXT'
Write-Output ([ordered]@{scope='PS_PURE_AND_STATIC_ONLY';passed=$script:passed;failed=0;app_import='NOT_RUN';python_native_driver='NOT_RUN';port_http_db='NOT_RUN';credentials='NOT_ACCESSED';service_start_stop='NOT_RUN'}|ConvertTo-Json -Compress)
