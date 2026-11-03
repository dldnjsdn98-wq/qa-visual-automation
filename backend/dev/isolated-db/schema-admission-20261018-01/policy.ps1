# Pure functions only: no file/environment reads, decryption, imports or process start.
function Get-SchemaAdmissionFlags {
    [ordered]@{
        required=@('identity_ok','server_profile_ok','encoding_ok','search_path_ok','readonly_ok','timeouts_ok','default_namespaces_ok','public_owner_ok','plpgsql_ok','core_functions_ok','create_privileges_ok')
        presence=@('version_present','relations_present','routines_present','types_present','namespace_extras_present','unexpected_schemas_present','extensions_ambiguous','languages_ambiguous','global_objects_present','normal_oid_objects_present','normal_dependencies_present')
    }
}

function Get-SchemaAdmissionDecision {
    param([object]$Evidence)
    $d=[ordered]@{accepted=$false;status='STOP_INCOMPLETE_EVIDENCE'}
    if($Evidence -isnot [Collections.IDictionary]){return $d}
    $flags=Get-SchemaAdmissionFlags;$all=@($flags.required)+@($flags.presence)
    if($Evidence.Count -ne $all.Count){return $d}
    foreach($k in $all){if(-not $Evidence.Contains($k) -or $Evidence[$k] -isnot [bool]){return $d}}
    # Identity/baseline uncertainty has priority over apparent absence.
    foreach($k in $flags.required){if(-not $Evidence[$k]){$d.status='STOP_PREREQUISITE_OR_IDENTITY';return $d}}
    foreach($k in $flags.presence){if($Evidence[$k]){$d.status='STOP_PRESENT_OR_AMBIGUOUS';return $d}}
    $d.accepted=$true;$d.status='NO_APPLICATION_SCHEMA_OBJECTS_OBSERVED';return $d
}

function Set-SchemaAdmissionControls {
    param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$CheckRun)
    if($CheckRun -cnotmatch '\A[0-9a-f]{32}\z'){throw 'CHECK_RUN_INVALID'}
    $keep=@('SystemRoot','WINDIR','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMDATA')
    foreach($key in @($Environment.get_Keys())){
        if($key -notin $keep){$null=$Environment.Remove($key)}
    }
    $Environment['PSYCOPG_IMPL']='binary';$Environment['QA_SCHEMA_CHECK']=$CheckRun
    $Environment['QA_SCHEMA_DB_RUN']='c85d2ff4075a401a99823b6cd657459e'
}

function Test-SchemaAdmissionTarget {
    param([Collections.Generic.IDictionary[string,string]]$Environment)
    $fixed=@{POSTGRES_DB='qa_visual_proto_isolated';POSTGRES_USER='qa_visual';DATABASE_HOST='127.0.0.1';DATABASE_PORT='5434';STORAGE_ROOT='C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014';PSYCOPG_IMPL='binary';QA_SCHEMA_DB_RUN='c85d2ff4075a401a99823b6cd657459e'}
    foreach($k in $fixed.get_Keys()){if(-not $Environment.ContainsKey($k) -or $Environment[$k] -cne $fixed[$k]){return $false}}
    if(-not $Environment.ContainsKey('POSTGRES_PASSWORD') -or -not $Environment.ContainsKey('QA_SCHEMA_CHECK')){return $false}
    if($Environment['POSTGRES_PASSWORD'] -cnotmatch '\A[A-Za-z0-9_-]{43}\z' -or $Environment['QA_SCHEMA_CHECK'] -cnotmatch '\A[0-9a-f]{32}\z'){return $false}
    foreach($k in $Environment.get_Keys()){if($k.StartsWith('PG',[StringComparison]::OrdinalIgnoreCase)){return $false}}
    return $true
}

function Resolve-SchemaAdmissionReply {
    param([object]$Reply,[string]$CheckRun)
    $safe=[ordered]@{accepted=$false;status='STOP_UNKNOWN';child=$null}
    if($CheckRun -cnotmatch '\A[0-9a-f]{32}\z' -or $null -eq $Reply){return $safe}
    # Existing reviewed pure transport validator, supplied by pinned start policy.
    if(-not (Test-IsolatedDbTransport $Reply) -or $Reply.stderr.Length -ne 0 -or $Reply.record.native_exit -notin @(0,2)){return $safe}
    $doc=$null
    try{
        $options=[System.Text.Json.JsonDocumentOptions]::new();$options.MaxDepth=4
        $doc=[System.Text.Json.JsonDocument]::Parse([string]$Reply.stdout,$options);$j=$doc.RootElement
        if($j.ValueKind -ne [System.Text.Json.JsonValueKind]::Object){return $safe}
        $keys=@('schema_version','check_run','db_run','status','connect_attempts','query_attempts','connection_closed','readonly_confirmed','identity_confirmed','password_used','close_failed','driver','target','evidence')
        $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        foreach($p in $j.EnumerateObject()){
            if($p.Name -cnotin $keys -or -not $seen.Add($p.Name)){return $safe}
        }
        if($seen.Count -ne $keys.Count){return $safe}
        foreach($k in @('schema_version','connect_attempts','query_attempts')){
            if($j.GetProperty($k).ValueKind -ne [System.Text.Json.JsonValueKind]::Number -or $j.GetProperty($k).GetRawText() -cnotmatch '\A[01]\z'){return $safe}
        }
        if($j.GetProperty('schema_version').GetInt32() -ne 1){return $safe}
        foreach($k in @('check_run','db_run','status','driver','target')){if($j.GetProperty($k).ValueKind -ne [System.Text.Json.JsonValueKind]::String){return $safe}}
        foreach($k in @('connection_closed','readonly_confirmed','identity_confirmed','password_used','close_failed')){if($j.GetProperty($k).ValueKind -notin @([System.Text.Json.JsonValueKind]::True,[System.Text.Json.JsonValueKind]::False)){return $safe}}
        if($j.GetProperty('check_run').GetString() -cne $CheckRun -or
            $j.GetProperty('db_run').GetString() -cne 'c85d2ff4075a401a99823b6cd657459e' -or
            $j.GetProperty('driver').GetString() -cne 'postgresql+psycopg' -or
            $j.GetProperty('target').GetString() -cne 'ISOLATED_5434'){return $safe}
        $status=$j.GetProperty('status').GetString()
        if($status -cnotmatch '\A(?:CATALOG_OBSERVED|ENV_TARGET_REJECTED|RUNTIME_MISMATCH|IMPORT_UNAVAILABLE|SETTINGS_REJECTED|CONNECT_FAILED|QUERY_FAILED|IDENTITY_REJECTED|PASSWORD_NOT_USED|CLOSE_UNCONFIRMED|INTERNAL_ERROR)\z'){return $safe}
        $child=[ordered]@{status=$status;connect_attempts=$j.GetProperty('connect_attempts').GetInt32();query_attempts=$j.GetProperty('query_attempts').GetInt32();connection_closed=$j.GetProperty('connection_closed').GetBoolean();readonly_confirmed=$j.GetProperty('readonly_confirmed').GetBoolean();identity_confirmed=$j.GetProperty('identity_confirmed').GetBoolean();password_used=$j.GetProperty('password_used').GetBoolean();close_failed=$j.GetProperty('close_failed').GetBoolean();evidence=$null}
        if($child.query_attempts -gt $child.connect_attempts -or ($child.connection_closed -and $child.connect_attempts -eq 0) -or ($child.close_failed -and $child.connection_closed)){return $safe}
        $ev=$j.GetProperty('evidence')
        if($ev.ValueKind -eq [System.Text.Json.JsonValueKind]::Object){
            $flags=Get-SchemaAdmissionFlags;$flagKeys=@($flags.required)+@($flags.presence)
            $evidence=[ordered]@{};$evSeen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
            foreach($p in $ev.EnumerateObject()){
                if($p.Name -cnotin $flagKeys -or -not $evSeen.Add($p.Name) -or $p.Value.ValueKind -notin @([System.Text.Json.JsonValueKind]::True,[System.Text.Json.JsonValueKind]::False)){return $safe}
                $evidence[$p.Name]=$p.Value.GetBoolean()
            }
            if($evSeen.Count -ne $flagKeys.Count){return $safe}
            $child.evidence=$evidence
        }elseif($ev.ValueKind -ne [System.Text.Json.JsonValueKind]::Null){return $safe}
        if($status -ceq 'CATALOG_OBSERVED'){
            if($Reply.record.native_exit -ne 0 -or $child.connect_attempts -ne 1 -or $child.query_attempts -ne 1 -or
                -not $child.connection_closed -or -not $child.readonly_confirmed -or -not $child.identity_confirmed -or
                -not $child.password_used -or $child.close_failed){return $safe}
            $decision=Get-SchemaAdmissionDecision $child.evidence
            $safe.accepted=$decision.accepted;$safe.status=$decision.status
        }else{
            if($Reply.record.native_exit -ne 2){return $safe};$safe.status='STOP_CHILD_REPORTED_FAILURE'
        }
        $safe.child=$child
    }catch{$safe.accepted=$false;$safe.status='STOP_UNKNOWN';$safe.child=$null}
    finally{if($null -ne $doc){$doc.Dispose()}}
    return $safe
}
