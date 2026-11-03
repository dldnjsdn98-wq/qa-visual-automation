# Pure policy. No file/environment reads, driver import, decrypt or processes.
function Get-ApplyGuardKeys {
    @('identity_ok','server_profile_ok','encoding_ok','search_path_ok','write_mode_ok','timeouts_ok','default_namespaces_ok','public_owner_ok','plpgsql_ok','core_functions_ok','create_privileges_ok','version_present','relations_present','routines_present','types_present','namespace_extras_present','unexpected_schemas_present','extensions_ambiguous','languages_ambiguous','global_objects_present','normal_oid_objects_present','normal_dependencies_present')
}
function Get-ApplyVerifyKeys {
    @('revision_ok','tables_ok','relation_kinds_ok','functions_ok','triggers_ok','key_fks_ok','constraints_ok','namespaces_ok','target_profile_ok')
}
function Get-ApplyBoolKeys {
    @('graph_confirmed','password_used','identity_confirmed','transaction_started','advisory_lock','guard_confirmed','upgrade_completed','verification_passed','commit_confirmed','rollback_confirmed','connection_closed','close_failed','contract_violation')
}
function Get-ApplyCountKeys { @('connect_attempts','execute_attempts','upgrade_attempts','commit_attempts','rollback_attempts') }
function Set-ApplyPublicationFailure {
    param([Collections.IDictionary]$Result)
    # Never reset database_outcome or terminal commit evidence after publication failure.
    $Result['status']='STOP_RECEIPT_UNCERTAIN';$Result['wrapper_exit']=4
}
function Test-ApplyMap {
    param([object]$Map,[string[]]$Keys)
    if($Map -isnot [Collections.IDictionary] -or $Map.Count -ne $Keys.Count){return $false}
    foreach($k in $Map.Keys){if($k -cnotin $Keys -or $Map[$k] -isnot [bool]){return $false}}
    return $true
}
function Test-ApplyGuard {
    param([object]$Map)
    $keys=@(Get-ApplyGuardKeys);if(-not (Test-ApplyMap $Map $keys)){return $false}
    for($i=0;$i -lt $keys.Count;$i++){if($Map[$keys[$i]] -ne ($i -lt 11)){return $false}}
    return $true
}
function Test-ApplyVerification {
    param([object]$Map)
    $keys=@(Get-ApplyVerifyKeys);if(-not (Test-ApplyMap $Map $keys)){return $false}
    foreach($k in $keys){if(-not $Map[$k]){return $false}};return $true
}
function Get-ApplyDecision {
    param([object]$Child)
    $d=[ordered]@{accepted=$false;status='STOP_OUTCOME_UNKNOWN';database_outcome='UNKNOWN'}
    if($Child -isnot [Collections.IDictionary]){return $d}
    foreach($k in (Get-ApplyBoolKeys)){if(-not $Child.Contains($k) -or $Child[$k] -isnot [bool]){return $d}}
    foreach($k in (Get-ApplyCountKeys)){
        if(-not $Child.Contains($k) -or $Child[$k] -isnot [int] -or $Child[$k] -lt 0 -or $Child[$k] -gt $(if($k -ceq 'execute_attempts'){512}else{1})){return $d}
    }
    # Preserve known commit separately from every subsequent acceptance failure.
    if($Child.commit_confirmed){$d.database_outcome='COMMITTED'}
    elseif($Child.commit_attempts -eq 1){$d.status='STOP_COMMIT_UNKNOWN';return $d}
    elseif($Child.rollback_confirmed){$d.database_outcome='ROLLED_BACK'}
    elseif($Child.upgrade_attempts -eq 0){$d.database_outcome='NO_APPLY_DDL_ISSUED'}
    $guard=Test-ApplyGuard $Child.guard;$verify=Test-ApplyVerification $Child.verification
    $invalid=$Child.contract_violation -or
        ($Child.transaction_started -and $Child.connect_attempts -ne 1) -or
        ($Child.execute_attempts -gt 0 -and $Child.connect_attempts -ne 1) -or
        ($Child.commit_confirmed -and $Child.commit_attempts -ne 1) -or
        ($Child.rollback_confirmed -and ($Child.rollback_attempts -ne 1 -or -not $Child.transaction_started)) -or
        ($Child.upgrade_attempts -eq 1 -and (-not $Child.guard_confirmed -or -not $guard)) -or
        ($Child.guard_confirmed -and (-not $Child.graph_confirmed -or -not $Child.password_used -or -not $Child.identity_confirmed -or
            -not $Child.transaction_started -or -not $Child.advisory_lock -or -not $guard)) -or
        ($Child.upgrade_completed -and $Child.upgrade_attempts -ne 1) -or
        ($Child.verification_passed -and (-not $Child.upgrade_completed -or -not $verify)) -or
        ($Child.commit_attempts -eq 1 -and (-not $Child.verification_passed -or -not $Child.upgrade_completed)) -or
        ($Child.commit_confirmed -and $Child.rollback_attempts -ne 0)
    if($invalid){$d.status='STOP_CONTRACT_VIOLATION';if($d.database_outcome -cne 'COMMITTED'){$d.database_outcome='UNKNOWN'};return $d}
    if($Child.commit_confirmed){
        if(-not $guard -or -not $verify -or -not $Child.verification_passed -or $Child.connect_attempts -ne 1 -or $Child.execute_attempts -lt 3){$d.status='STOP_COMMITTED_NOT_VERIFIED';return $d}
        if(-not $Child.connection_closed -or $Child.close_failed){$d.status='STOP_CLOSE_UNCERTAIN';return $d}
        $d.accepted=$true;$d.status='COMMIT_CONFIRMED_PRECOMMIT_SCHEMA_VERIFIED';return $d
    }
    if($Child.rollback_confirmed){$d.status='STOP_PRECOMMIT_ROLLED_BACK'}
    elseif($Child.upgrade_attempts -eq 0){$d.status='STOP_BEFORE_APPLY_DDL'}
    else{$d.status='STOP_TRANSACTION_UNKNOWN'}
    if($Child.connect_attempts -eq 1 -and (-not $Child.connection_closed -or $Child.close_failed)){$d.status='STOP_CLOSE_UNCERTAIN'}
    return $d
}
function Set-ApplyChildControls {
    param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$ApplyRun)
    if($ApplyRun -cnotmatch '\A[0-9a-f]{32}\z'){throw 'APPLY_NONCE_INVALID'}
    $keep=@('SystemRoot','WINDIR','PATH','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA','PROGRAMDATA')
    foreach($key in @($Environment.get_Keys())){if($key -notin $keep){$null=$Environment.Remove($key)}}
    $Environment['PSYCOPG_IMPL']='binary';$Environment['QA_APPLY_CHECK']=$ApplyRun;$Environment['QA_APPLY_DB_RUN']='c85d2ff4075a401a99823b6cd657459e'
}
function Test-ApplyGraph {
    param([object[]]$Rows)
    $ids=@('0001_bootstrap','0002_phase1_domain','0003_phase2_upload_receipts','0004_phase3_ocr_verification')
    $files=@('0001_bootstrap.py','0002_phase1_domain_phase1_domain.py','0003_phase2_upload_receipts.py','0004_phase3_ocr_verification.py')
    if($Rows.Count -ne 4){return $false}
    for($i=0;$i -lt 4;$i++){
        $row=$Rows[$i];$parent=if($i -eq 0){$null}else{$ids[$i-1]}
        if($row.revision -isnot [string] -or $row.revision -cne $ids[$i] -or $row.file -cne $files[$i] -or
            $row.down_revision -cne $parent -or $row.branch_labels -or $row.depends_on){return $false}
    };return $true
}
function Test-ApplyRevisionEntries {
    param([object[]]$Entries)
    $expected=@('0001_bootstrap.py','0002_phase1_domain_phase1_domain.py','0003_phase2_upload_receipts.py','0004_phase3_ocr_verification.py')
    $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    foreach($e in $Entries){
        if($e.name -isnot [string] -or $e.is_directory -isnot [bool] -or $e.is_reparse -isnot [bool] -or $e.is_reparse -or -not $seen.Add($e.name)){return $false}
        if($e.is_directory){if($e.name -cne '__pycache__'){return $false}}
        elseif($e.name -cnotin $expected){return $false}
    }
    foreach($name in $expected){if(-not $seen.Contains($name)){return $false}}
    return $true
}
function Test-ApplyChildTarget {
    param([Collections.Generic.IDictionary[string,string]]$Environment)
    $fixed=@{POSTGRES_DB='qa_visual_proto_isolated';POSTGRES_USER='qa_visual';DATABASE_HOST='127.0.0.1';DATABASE_PORT='5434';STORAGE_ROOT='C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014';PSYCOPG_IMPL='binary';QA_APPLY_DB_RUN='c85d2ff4075a401a99823b6cd657459e'}
    foreach($k in $fixed.Keys){if(-not $Environment.ContainsKey($k) -or $Environment[$k] -cne $fixed[$k]){return $false}}
    if(-not $Environment.ContainsKey('POSTGRES_PASSWORD') -or -not $Environment.ContainsKey('QA_APPLY_CHECK')){return $false}
    if($Environment['POSTGRES_PASSWORD'] -cnotmatch '\A[A-Za-z0-9_-]{43}\z' -or $Environment['QA_APPLY_CHECK'] -cnotmatch '\A[0-9a-f]{32}\z'){return $false}
    foreach($k in $Environment.Keys){if($k.StartsWith('PG',[StringComparison]::OrdinalIgnoreCase)){return $false}};return $true
}
function Resolve-ApplyReply {
    param([object]$Reply,[string]$ApplyRun)
    $d=[ordered]@{accepted=$false;status='STOP_OUTCOME_UNKNOWN';database_outcome='UNKNOWN';child=$null}
    if($ApplyRun -cnotmatch '\A[0-9a-f]{32}\z' -or -not (Test-IsolatedDbTransport $Reply) -or $Reply.stderr.Length -ne 0 -or $Reply.record.native_exit -notin @(0,2)){return $d}
    $doc=$null
    try{
        $opts=[System.Text.Json.JsonDocumentOptions]::new();$opts.MaxDepth=4
        $doc=[System.Text.Json.JsonDocument]::Parse([string]$Reply.stdout,$opts);$j=$doc.RootElement
        if($j.ValueKind -ne [System.Text.Json.JsonValueKind]::Object){return $d}
        $strKeys=@('apply_run','db_run','target','revision','stage');$counts=@(Get-ApplyCountKeys);$bools=@(Get-ApplyBoolKeys)
        $keys=@('protocol_version','guard','verification')+$strKeys+$counts+$bools
        $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        foreach($p in $j.EnumerateObject()){if($p.Name -cnotin $keys -or -not $seen.Add($p.Name)){return $d}}
        if($seen.Count -ne $keys.Count){return $d}
        if($j.GetProperty('protocol_version').GetRawText() -cne '1'){return $d}
        foreach($k in $strKeys){if($j.GetProperty($k).ValueKind -ne [System.Text.Json.JsonValueKind]::String){return $d}}
        if($j.GetProperty('apply_run').GetString() -cne $ApplyRun -or $j.GetProperty('db_run').GetString() -cne 'c85d2ff4075a401a99823b6cd657459e' -or
            $j.GetProperty('target').GetString() -cne 'ISOLATED_5434' -or $j.GetProperty('revision').GetString() -cne '0004_phase3_ocr_verification' -or
            $j.GetProperty('stage').GetString() -cnotin @('ENV','RUNTIME','IMPORT','SETTINGS','GRAPH','CONNECT','GUARD','UPGRADE','VERIFY','COMMIT','COMPLETE')){return $d}
        $child=[ordered]@{stage=$j.GetProperty('stage').GetString()}
        foreach($k in $counts){
            $p=$j.GetProperty($k)
            if($p.ValueKind -ne [System.Text.Json.JsonValueKind]::Number -or $p.GetRawText() -cnotmatch '\A(?:0|[1-9][0-9]{0,2})\z'){return $d}
            $child[$k]=$p.GetInt32()
        }
        foreach($k in $bools){
            $p=$j.GetProperty($k);if($p.ValueKind -notin @([System.Text.Json.JsonValueKind]::True,[System.Text.Json.JsonValueKind]::False)){return $d}
            $child[$k]=$p.GetBoolean()
        }
        foreach($mapKey in @('guard','verification')){
            $p=$j.GetProperty($mapKey);$child[$mapKey]=$null
            if($p.ValueKind -eq [System.Text.Json.JsonValueKind]::Null){continue}
            if($p.ValueKind -ne [System.Text.Json.JsonValueKind]::Object){return $d}
            $expected=if($mapKey -ceq 'guard'){@(Get-ApplyGuardKeys)}else{@(Get-ApplyVerifyKeys)}
            $map=[ordered]@{};$names=[Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
            foreach($v in $p.EnumerateObject()){
                if($v.Name -cnotin $expected -or -not $names.Add($v.Name) -or $v.Value.ValueKind -notin @([System.Text.Json.JsonValueKind]::True,[System.Text.Json.JsonValueKind]::False)){return $d}
                $map[$v.Name]=$v.Value.GetBoolean()
            }
            if($names.Count -ne $expected.Count){return $d};$child[$mapKey]=$map
        }
        $decision=Get-ApplyDecision $child
        $d.accepted=$decision.accepted;$d.status=$decision.status;$d.database_outcome=$decision.database_outcome;$d.child=$child
        if(($d.accepted -and $Reply.record.native_exit -ne 0) -or (-not $d.accepted -and $Reply.record.native_exit -ne 2)){$d.accepted=$false;$d.status='STOP_EXIT_INCONSISTENT'}
    }catch{$d.accepted=$false;$d.status='STOP_OUTCOME_UNKNOWN';$d.database_outcome='UNKNOWN';$d.child=$null}
    finally{if($null -ne $doc){$doc.Dispose()}}
    return $d
}
