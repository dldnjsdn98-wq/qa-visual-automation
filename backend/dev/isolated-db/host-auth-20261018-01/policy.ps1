# Pure parent policy. No process, environment read, file access, driver import or decryption.
function Set-HostAuthChildControls {
    param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$CheckRun)
    if($CheckRun -cnotmatch '\A[0-9a-f]{32}\z'){throw 'CHECK_RUN_INVALID'}
    $systemKeys=@('SystemRoot','WINDIR','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMDATA')
    foreach($key in @($Environment.get_Keys())){
        $keep=$false
        foreach($allowed in $systemKeys){if([string]::Equals($key,$allowed,[StringComparison]::OrdinalIgnoreCase)){$keep=$true;break}}
        if(-not $keep){$null=$Environment.Remove($key)}
    }
    $Environment['PSYCOPG_IMPL']='binary';$Environment['QA_HOST_AUTH_CHECK']=$CheckRun
    $Environment['QA_HOST_AUTH_DB_RUN']='c85d2ff4075a401a99823b6cd657459e'
}

function Test-HostAuthChildTarget {
    param([Collections.Generic.IDictionary[string,string]]$Environment)
    $fixed=@{POSTGRES_DB='qa_visual_proto_isolated';POSTGRES_USER='qa_visual';DATABASE_HOST='127.0.0.1';DATABASE_PORT='5434';STORAGE_ROOT='C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014';PSYCOPG_IMPL='binary';QA_HOST_AUTH_DB_RUN='c85d2ff4075a401a99823b6cd657459e'}
    foreach($k in $fixed.get_Keys()){if(-not $Environment.ContainsKey($k) -or -not [string]::Equals($Environment[$k],$fixed[$k],[StringComparison]::Ordinal)){return $false}}
    if(-not $Environment.ContainsKey('POSTGRES_PASSWORD') -or -not $Environment.ContainsKey('QA_HOST_AUTH_CHECK')){return $false}
    if($Environment['POSTGRES_PASSWORD'] -cnotmatch '\A[A-Za-z0-9_-]{43}\z' -or $Environment['QA_HOST_AUTH_CHECK'] -cnotmatch '\A[0-9a-f]{32}\z'){return $false}
    foreach($k in $Environment.get_Keys()){if($k.StartsWith('PG',[StringComparison]::OrdinalIgnoreCase)){return $false}}
    return $true
}

function Resolve-HostAuthReply {
    param([object]$Reply,[string]$CheckRun)
    $safe=[ordered]@{accepted=$false;status='STOP_UNKNOWN';child=$null}
    if($CheckRun -cnotmatch '\A[0-9a-f]{32}\z' -or $null -eq $Reply){return $safe}
    $r=$Reply.record
    if($r -isnot [Collections.Specialized.OrderedDictionary] -or $Reply.stdout -isnot [string] -or $Reply.stderr -isnot [string]){return $safe}
    foreach($k in @('started','parent_exit_confirmed','streams_drained','timed_out','output_limit','cleanup_failed','failed')){if($r[$k] -isnot [bool]){return $safe}}
    foreach($k in @('attempted','native_exit','cancel_requests','stdout_chars_capped','stderr_chars_capped')){if($r[$k] -isnot [int]){return $safe}}
    if($r.attempted -ne 1 -or -not $r.started -or -not $r.parent_exit_confirmed -or -not $r.streams_drained -or
        $r.failed -or $r.timed_out -or $r.output_limit -or $r.cleanup_failed -or $r.cancel_requests -ne 0 -or
        $r.native_exit -notin @(0,2) -or $Reply.stdout.Length -gt 4096 -or $Reply.stderr.Length -ne 0 -or
        $r.stdout_chars_capped -ne $Reply.stdout.Length -or $r.stderr_chars_capped -ne 0){return $safe}
    $doc=$null
    try{
        $options=[System.Text.Json.JsonDocumentOptions]::new();$options.MaxDepth=4
        $doc=[System.Text.Json.JsonDocument]::Parse([string]$Reply.stdout,$options)
        $j=$doc.RootElement
        if($j.ValueKind -ne [System.Text.Json.JsonValueKind]::Object){return $safe}
        $keys=@('schema_version','check_run','db_run','status','connect_attempts','query_attempts','connection_closed','readonly_confirmed','identity_confirmed','password_used','close_failed','driver','target')
        $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        foreach($p in $j.EnumerateObject()){
            $known=$false;foreach($k in $keys){if([string]::Equals($p.Name,$k,[StringComparison]::Ordinal)){$known=$true;break}}
            if(-not $known -or -not $seen.Add($p.Name)){return $safe}
        }
        if($seen.Count -ne 13){return $safe}
        foreach($k in @('schema_version','connect_attempts','query_attempts')){if($j.GetProperty($k).ValueKind -ne [System.Text.Json.JsonValueKind]::Number -or $j.GetProperty($k).GetRawText() -cnotmatch '\A[01]\z'){return $safe}}
        if($j.GetProperty('schema_version').GetInt32() -ne 1){return $safe}
        foreach($k in @('check_run','db_run','status','driver','target')){if($j.GetProperty($k).ValueKind -ne [System.Text.Json.JsonValueKind]::String){return $safe}}
        foreach($k in @('connection_closed','readonly_confirmed','identity_confirmed','password_used','close_failed')){if($j.GetProperty($k).ValueKind -notin @([System.Text.Json.JsonValueKind]::True,[System.Text.Json.JsonValueKind]::False)){return $safe}}
        if(-not [string]::Equals($j.GetProperty('check_run').GetString(),$CheckRun,[StringComparison]::Ordinal) -or
            -not [string]::Equals($j.GetProperty('db_run').GetString(),'c85d2ff4075a401a99823b6cd657459e',[StringComparison]::Ordinal) -or
            -not [string]::Equals($j.GetProperty('driver').GetString(),'postgresql+psycopg',[StringComparison]::Ordinal) -or
            -not [string]::Equals($j.GetProperty('target').GetString(),'ISOLATED_5434',[StringComparison]::Ordinal)){return $safe}
        $status=$j.GetProperty('status').GetString()
        if($status -cnotmatch '\A(?:HOST_AUTH_SELECT1_CONFIRMED|ENV_TARGET_REJECTED|RUNTIME_MISMATCH|IMPORT_UNAVAILABLE|SETTINGS_REJECTED|CONNECT_FAILED|QUERY_FAILED|IDENTITY_REJECTED|PASSWORD_NOT_USED|CLOSE_UNCONFIRMED|INTERNAL_ERROR)\z'){return $safe}
        $child=[ordered]@{status=$status;connect_attempts=$j.GetProperty('connect_attempts').GetInt32();query_attempts=$j.GetProperty('query_attempts').GetInt32();connection_closed=$j.GetProperty('connection_closed').GetBoolean();readonly_confirmed=$j.GetProperty('readonly_confirmed').GetBoolean();identity_confirmed=$j.GetProperty('identity_confirmed').GetBoolean();password_used=$j.GetProperty('password_used').GetBoolean();close_failed=$j.GetProperty('close_failed').GetBoolean()}
        if($child.query_attempts -gt $child.connect_attempts -or ($child.connection_closed -and $child.connect_attempts -eq 0) -or ($child.close_failed -and $child.connection_closed)){return $safe}
        if($status -ceq 'HOST_AUTH_SELECT1_CONFIRMED'){
            if($r.native_exit -ne 0 -or $child.connect_attempts -ne 1 -or $child.query_attempts -ne 1 -or
                -not $child.connection_closed -or -not $child.readonly_confirmed -or -not $child.identity_confirmed -or
                -not $child.password_used -or $child.close_failed){return $safe}
            $safe.accepted=$true;$safe.status='HOST_AUTH_SELECT1_CONFIRMED'
        }else{
            if($r.native_exit -ne 2){return $safe};$safe.status='STOP_CHILD_REPORTED_FAILURE'
        }
        $safe.child=$child
    }catch{$safe.accepted=$false;$safe.status='STOP_UNKNOWN';$safe.child=$null}
    finally{if($null -ne $doc){$doc.Dispose()}}
    return $safe
}
