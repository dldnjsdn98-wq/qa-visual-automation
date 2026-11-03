# Pure functions only. No file, process, credential or network operation.
function Set-ReadyPublicationFailure {
param([Collections.IDictionary]$Result)
$Result['status']='STOP_PUBLICATION_UNCERTAIN';$Result['wrapper_exit']=4
}
function Get-ReadyBoolKeys {
@('config_confirmed','engine_target_confirmed','repository_head_confirmed','socket_bound','lifespan_started','startup_confirmed','identity_confirmed','readonly_confirmed','password_used','head_confirmed','response_received','status_ok','body_ok','request_id_ok','client_closed','lifespan_stopped','server_returned','transports_closed','listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed','storage_absent_before','storage_absent_after','startup_timed_out','request_timed_out','shutdown_timed_out','forced_cancel','cleanup_failed','failure')
}
function Get-ReadyCountKeys {@('request_attempts','accepted_ready_calls','http_scopes_seen','rejected_scopes','connect_attempts','physical_connections','identity_queries','sa_statements')}
function Complete-ReadyEnvironment {
param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$Cycle)
if($Cycle -cnotmatch '\A[0-9a-f]{32}\z'){throw 'READY_CYCLE'}
$password=$Environment['POSTGRES_PASSWORD']
if($password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'READY_CREDENTIAL_SHAPE'}
$system=@('SystemRoot','WINDIR','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMDATA')
foreach($k in @($Environment.get_Keys())){if($k -notin $system){$null=$Environment.Remove($k)}}
$fixed=@{POSTGRES_DB='qa_visual_proto_isolated';POSTGRES_USER='qa_visual';POSTGRES_PASSWORD=$password;DATABASE_HOST='127.0.0.1';DATABASE_PORT='5434';STORAGE_ROOT='C:/Dev/qa-visual-automation/storage/prototype-api-ready-20261023-01';PSYCOPG_IMPL='binary';QA_READY_CYCLE=$Cycle;QA_READY_DB_RUN='c85d2ff4075a401a99823b6cd657459e';QA_READY_MODE='REAL'}
foreach($k in $fixed.Keys){$Environment[$k]=$fixed[$k]};$password=$null
}
function Test-ReadyEnvironment {
param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$Cycle)
try{
$copy=[Collections.Generic.Dictionary[string,string]]::new([StringComparer]::OrdinalIgnoreCase)
foreach($k in $Environment.Keys){$copy[$k]=$Environment[$k]}
$null=Complete-ReadyEnvironment $copy $Cycle
if($copy.Count -ne $Environment.Count){return $false}
foreach($k in $copy.Keys){if(-not $Environment.ContainsKey($k) -or $copy[$k] -cne $Environment[$k]){return $false}}
return $true
}catch{return $false}
}
function Invoke-ReadyOrderedPreparation {
param([scriptblock]$PublicCheck,[scriptblock]$Secret,[scriptblock]$Prepare,[scriptblock]$Start)
$ok=@(& $PublicCheck)
if($ok.Count -ne 1 -or $ok[0] -isnot [bool] -or -not $ok[0]){throw 'PUBLIC_READY_CHECK'}
$null=& $Secret
$ok=@(& $Prepare)
if($ok.Count -ne 1 -or $ok[0] -isnot [bool] -or -not $ok[0]){throw 'PRIVATE_READY_CHECK'}
return & $Start
}
function Resolve-ReadyReply {
param([object]$Reply,[string]$Cycle)
$safe=[ordered]@{accepted=$false;status='STOP_TRANSPORT_OR_PROTOCOL_UNKNOWN';health_observation='UNKNOWN';lifecycle_complete=$false;child=$null}
if($Cycle -cnotmatch '\A[0-9a-f]{32}\z' -or -not (Test-IsolatedDbTransport $Reply) -or $Reply.stderr.Length -ne 0 -or $Reply.record.native_exit -notin @(0,2)){return $safe}
$doc=$null
try{
$options=[Text.Json.JsonDocumentOptions]::new();$options.MaxDepth=2
$doc=[Text.Json.JsonDocument]::Parse([string]$Reply.stdout,$options);$j=$doc.RootElement
if($j.ValueKind -ne [Text.Json.JsonValueKind]::Object){return $safe}
$strings=@('cycle','db_run','mode','stage','target','endpoint','expected_head');$bools=@(Get-ReadyBoolKeys);$counts=@(Get-ReadyCountKeys)
$keys=@('protocol_version')+$strings+$bools+$counts;$seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
foreach($p in $j.EnumerateObject()){if($p.Name -cnotin $keys -or -not $seen.Add($p.Name)){return $safe}}
if($seen.Count -ne $keys.Count -or $j.GetProperty('protocol_version').GetRawText() -cne '1'){return $safe}
foreach($k in $strings){if($j.GetProperty($k).ValueKind -ne [Text.Json.JsonValueKind]::String){return $safe}}
if($j.GetProperty('cycle').GetString() -cne $Cycle -or $j.GetProperty('db_run').GetString() -cne 'c85d2ff4075a401a99823b6cd657459e' -or $j.GetProperty('mode').GetString() -cne 'REAL' -or $j.GetProperty('target').GetString() -cne 'ISOLATED_5434' -or $j.GetProperty('endpoint').GetString() -cne 'LOOPBACK_READY_8003' -or $j.GetProperty('expected_head').GetString() -cne '0004_phase3_ocr_verification' -or $j.GetProperty('stage').GetString() -cnotin @('ENV','RUNTIME','BIND','SETTINGS','IMPORT','STARTUP','REQUEST','SHUTDOWN','COMPLETE')){return $safe}
$c=[ordered]@{stage=$j.GetProperty('stage').GetString()}
foreach($k in $bools){$p=$j.GetProperty($k);if($p.ValueKind -notin @([Text.Json.JsonValueKind]::True,[Text.Json.JsonValueKind]::False)){return $safe};$c[$k]=$p.GetBoolean()}
foreach($k in $counts){$p=$j.GetProperty($k);if($p.ValueKind -ne [Text.Json.JsonValueKind]::Number -or $p.GetRawText() -cnotmatch '\A(?:0|[1-9][0-9]?)\z' -or $p.GetInt32() -gt 64){return $safe};$c[$k]=$p.GetInt32()}
$safe.child=$c
$response=$c.response_received -and $c.status_ok -and $c.body_ok -and $c.request_id_ok
$safe.health_observation=if($response){'PASS'}elseif($c.request_timed_out){'UNKNOWN'}elseif($c.response_received){'FAIL'}else{'NOT_ATTEMPTED'}
$safe.lifecycle_complete=$true
foreach($k in @('client_closed','lifespan_stopped','server_returned','transports_closed','listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed')){if(-not $c[$k]){$safe.lifecycle_complete=$false}}
foreach($k in @('shutdown_timed_out','forced_cancel','cleanup_failed')){if($c[$k]){$safe.lifecycle_complete=$false}}
$ok=$c.stage -ceq 'COMPLETE'
for($i=0;$i -lt $bools.Count;$i++){if($c[$bools[$i]] -ne ($i -lt 25)){$ok=$false}}
$expected=@(1,1,1,0,1,1,1)
for($i=0;$i -lt 7;$i++){if($c[$counts[$i]] -ne $expected[$i]){$ok=$false}}
if($c.sa_statements -lt 2 -or $c.sa_statements -gt 32){$ok=$false}
if(($ok -and $Reply.record.native_exit -ne 0) -or (-not $ok -and $Reply.record.native_exit -ne 2)){$safe.status='STOP_EXIT_INCONSISTENT';$safe.lifecycle_complete=$false;return $safe}
$safe.accepted=$ok;$safe.status=if($ok){'AUTHENTICATED_READY_AND_SHUTDOWN_CONFIRMED'}else{'STOP_READY_PARTIAL'}
}catch{$safe.status='STOP_PROTOCOL_UNKNOWN';$safe.child=$null;$safe.health_observation='UNKNOWN';$safe.lifecycle_complete=$false}
finally{if($null -ne $doc){$doc.Dispose()}}
return $safe
}
