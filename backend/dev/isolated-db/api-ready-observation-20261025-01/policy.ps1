# Pure parser only; no process, credential, file or network operations.
function Get-DiagBoolKeys {
@('config_confirmed','engine_target_confirmed','repository_head_confirmed','socket_bound','lifespan_started','startup_confirmed','identity_confirmed','readonly_confirmed','password_used','head_confirmed','response_received','status_ok','body_ok','request_id_ok','client_closed','lifespan_stopped','server_returned','transports_closed','listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed','storage_absent_before','storage_absent_after','startup_timed_out','request_timed_out','shutdown_timed_out','forced_cancel','cleanup_failed','failure')
}
function Get-DiagCountKeys {
@('request_attempts','accepted_ready_calls','http_scopes_seen','rejected_scopes','connect_attempts','physical_connections','identity_queries','sa_statements')
}
function Get-DiagEnums {
@{
db_phase=@('NOT_ENTERED','GATE','DBAPI_CALL','HANDLE','AUTH','IDENTITY','HANDOFF','MANAGED','SQL')
db_failure=@('NONE','TARGET_REJECTED','GATE_INACTIVE','GATE_DUPLICATE','DBAPI_RAISED','AUTH_REJECTED','AUTH_RAISED','IDENTITY_REJECTED','IDENTITY_RAISED','HANDOFF_RAISED','SQL_RAISED','CLOSE_RAISED','OBSERVATION_UNKNOWN')
db_close=@('NOT_ATTEMPTED','NO_HANDLE_UNKNOWN','DEFERRED_BUSY','IN_PROGRESS','CLOSED_OBSERVED','RETURNED_OPEN','RAISED','OBSERVATION_ERROR')
db_completion=@('NO_CALLBACK_ENTERED','UNKNOWN','OWNED_HANDLE_CLOSED')
}
}
function Resolve-DiagReply {
param([AllowNull()][AllowEmptyString()][string]$Text,[string]$Cycle)
$unknown=[ordered]@{accepted=$false;lifecycle_complete=$false;health_observation='UNKNOWN';child=$null}
$doc=$null
try {
 if($Cycle -cnotmatch '\A[0-9a-f]{32}\z' -or [string]::IsNullOrEmpty($Text) -or [Text.Encoding]::UTF8.GetByteCount($Text) -gt 4096){return $unknown}
 $opts=[Text.Json.JsonDocumentOptions]::new();$opts.MaxDepth=2
 $doc=[Text.Json.JsonDocument]::Parse($Text,$opts);$j=$doc.RootElement
 if($j.ValueKind -ne [Text.Json.JsonValueKind]::Object){return $unknown}
 $bools=@(Get-DiagBoolKeys);$counts=@(Get-DiagCountKeys);$enums=Get-DiagEnums
 $strings=@('cycle','db_run','mode','stage','target','endpoint','expected_head')
 $keys=@('protocol_version')+$strings+$bools+$counts+@($enums.Keys)+@('dbapi_calls','close_attempts')
 $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
 foreach($p in $j.EnumerateObject()){if($p.Name -cnotin $keys -or -not $seen.Add($p.Name)){return $unknown}}
 if($seen.Count -ne 53 -or $j.GetProperty('protocol_version').GetRawText() -cne '2'){return $unknown}
 $r=[ordered]@{protocol_version=2}
 foreach($k in $strings){$v=$j.GetProperty($k);if($v.ValueKind -ne [Text.Json.JsonValueKind]::String){return $unknown};$r[$k]=$v.GetString()}
 if($r.cycle -cne $Cycle -or $r.db_run -cne 'c85d2ff4075a401a99823b6cd657459e' -or $r.mode -cne 'REAL' -or $r.target -cne 'ISOLATED_5434' -or $r.endpoint -cne 'LOOPBACK_READY_8003' -or $r.expected_head -cne '0004_phase3_ocr_verification' -or $r.stage -cnotin @('ENV','RUNTIME','BIND','SETTINGS','IMPORT','STARTUP','REQUEST','SHUTDOWN','COMPLETE')){return $unknown}
 foreach($k in $bools){$v=$j.GetProperty($k);if($v.ValueKind -notin @([Text.Json.JsonValueKind]::True,[Text.Json.JsonValueKind]::False)){return $unknown};$r[$k]=$v.GetBoolean()}
 foreach($k in ($counts+@('dbapi_calls','close_attempts'))){$v=$j.GetProperty($k);if($v.ValueKind -ne [Text.Json.JsonValueKind]::Number -or $v.GetRawText() -cnotmatch '\A(?:0|[1-9][0-9]?)\z'){return $unknown};$n=$v.GetInt32();if($n -gt 64 -or ($k -in @('dbapi_calls','close_attempts') -and $n -gt 1)){return $unknown};$r[$k]=$n}
 foreach($k in $enums.Keys){$v=$j.GetProperty($k);if($v.ValueKind -ne [Text.Json.JsonValueKind]::String -or $v.GetString() -cnotin $enums[$k]){return $unknown};$r[$k]=$v.GetString()}
 $calls=$r.dbapi_calls;$physical=$r.physical_connections;$closes=$r.close_attempts
 if($physical -gt $calls -or $calls -gt $r.connect_attempts -or $r.connect_attempts -gt 2){return $unknown}
 if($r.db_phase -cin @('NOT_ENTERED','GATE') -and $calls){return $unknown}
 if($r.db_phase -ceq 'DBAPI_CALL' -and $calls -ne 1){return $unknown}
 if($r.db_phase -cin @('HANDLE','AUTH','IDENTITY','HANDOFF','MANAGED','SQL') -and $physical -ne 1){return $unknown}
 if($r.identity_queries -gt 1 -or ($r.identity_queries -and ($physical -ne 1 -or -not $r.password_used)) -or ($r.sa_statements -and (-not $r.identity_confirmed -or $physical -ne 1))){return $unknown}
 if($closes -and $physical -ne 1){return $unknown}
 if($r.db_close -cin @('IN_PROGRESS','RETURNED_OPEN','RAISED','OBSERVATION_ERROR') -and $closes -ne 1){return $unknown}
 if($r.db_close -ceq 'CLOSED_OBSERVED'){if($physical -ne 1 -or -not $r.connection_closed -or $r.db_completion -cne 'OWNED_HANDLE_CLOSED'){return $unknown}}elseif($r.connection_closed){return $unknown}
 if($r.db_completion -ceq 'OWNED_HANDLE_CLOSED' -and $r.db_close -cne 'CLOSED_OBSERVED'){return $unknown}
 if($r.db_completion -ceq 'NO_CALLBACK_ENTERED' -and ($calls -or $physical)){return $unknown}
 if($r.db_close -ceq 'NO_HANDLE_UNKNOWN' -and ($calls -ne 1 -or $physical)){return $unknown}
 if($r.db_failure -cne 'NONE' -and -not $r.failure){return $unknown}
 $response=$r.response_received -and $r.status_ok -and $r.body_ok -and $r.request_id_ok
 $health=if($response){'PASS'}elseif($r.request_timed_out){'UNKNOWN'}elseif($r.response_received){'FAIL'}else{'NOT_ATTEMPTED'}
 $lifecycle=$r.db_completion -ceq 'OWNED_HANDLE_CLOSED'
 foreach($k in $bools[14..22]){if(-not $r[$k]){$lifecycle=$false}}
 foreach($k in @('shutdown_timed_out','forced_cancel','cleanup_failed')){if($r[$k]){$lifecycle=$false}}
 $ok=$r.stage -ceq 'COMPLETE'
 for($i=0;$i -lt $bools.Count;$i++){if($r[$bools[$i]] -ne ($i -lt 25)){$ok=$false}}
 $expected=@(1,1,1,0,1,1,1)
 for($i=0;$i -lt 7;$i++){if($r[$counts[$i]] -ne $expected[$i]){$ok=$false}}
 if($r.sa_statements -lt 2 -or $r.sa_statements -gt 32 -or $r.dbapi_calls -ne 1 -or $r.db_failure -cne 'NONE' -or $r.db_close -cne 'CLOSED_OBSERVED' -or $r.db_completion -cne 'OWNED_HANDLE_CLOSED'){$ok=$false}
 return [ordered]@{accepted=[bool]$ok;lifecycle_complete=[bool]$lifecycle;health_observation=$health;child=$r}
}catch {return $unknown}finally {if($null -ne $doc){$doc.Dispose()}}
}
function Test-DiagPreviousSafe {
param([object]$Previous)
try {
 return ($Previous.wrapper_exit -ne 0 -and $Previous.process.parent_exit_confirmed -eq $true -and $Previous.process.streams_drained -eq $true -and $null -ne $Previous.child -and -not ($Previous.child.connect_attempts -gt 0 -and $Previous.child.connection_closed -ne $true))
}catch {return $false}
}
function Resolve-DiagTransportReply {
param([object]$Reply,[string]$Cycle)
$unknown=Resolve-DiagReply -Text '' -Cycle $Cycle
try {
 $p=$Reply.record
 if($p.attempted -isnot [int] -or $p.attempted -ne 1 -or $p.started -isnot [bool] -or -not $p.started -or $p.parent_exit_confirmed -isnot [bool] -or -not $p.parent_exit_confirmed -or $p.streams_drained -isnot [bool] -or -not $p.streams_drained){return $unknown}
 foreach($k in @('failed','timed_out','output_limit','cleanup_failed')){if($p[$k] -isnot [bool] -or $p[$k]){return $unknown}}
 if($p.native_exit -isnot [int] -or $p.native_exit -notin @(0,2) -or $Reply.stderr -isnot [string] -or $Reply.stderr.Length -ne 0){return $unknown}
 $result=Resolve-DiagReply -Text $Reply.stdout -Cycle $Cycle
 $expected=if($result.accepted){0}else{2}
 if($null -eq $result.child -or $p.native_exit -ne $expected){return $unknown}
 return $result
}catch {return $unknown}
}
