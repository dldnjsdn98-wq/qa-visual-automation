# Pure source/config/counterexample verification ONLY. Never load the runtime runner/helpers.
$ErrorActionPreference='Stop'
$source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01'
$pure='';$parseCount=0
foreach($name in @('policy.ps1','owned-process.ps1','local-files.ps1','credentials.ps1','start.ps1','read-port5434.ps1')){
    $tokens=$null;$errors=$null
    $ast=[Management.Automation.Language.Parser]::ParseFile(($source+'/'+$name),[ref]$tokens,[ref]$errors)
    if(@($errors).Count -ne 0){throw ('PARSE_FAILED:'+ $name)};$parseCount++
    if($name -ceq 'policy.ps1'){
        $statements=@($ast.EndBlock.Statements)
        $wanted=@('Get-IsolatedDbConstants','Get-IsolatedDbCommand','Test-IsolatedDbTransport','Get-IsolatedDbDecision','Set-IsolatedBackendValues')
        if($statements.Count -ne $wanted.Count){throw 'PURE_SOURCE_SHAPE'}
        for($i=0;$i -lt $wanted.Count;$i++){
            if($statements[$i] -isnot [Management.Automation.Language.FunctionDefinitionAst] -or $statements[$i].Name -cne $wanted[$i]){throw 'PURE_FUNCTION_MISMATCH'}
            $pure+=$statements[$i].Extent.Text+"`n"
        }
    }
}
$config=Get-Content -Raw -LiteralPath ($source+'/compose.json') | ConvertFrom-Json -AsHashtable
$runner=Get-Content -Raw -LiteralPath ($source+'/start.ps1')
$files=Get-Content -Raw -LiteralPath ($source+'/local-files.ps1')
$credentials=Get-Content -Raw -LiteralPath ($source+'/credentials.ps1')
$process=Get-Content -Raw -LiteralPath ($source+'/owned-process.ps1')
# Functions must share a scope with the suite, without executing policy top-level statements.
& ([scriptblock]::Create($pure + @'
$results=[Collections.Generic.List[object]]::new();$c=Get-IsolatedDbConstants
$nonce='a'*32;$network='b'*64;$container='c'*64;$secret='SECRET_SENTINEL_dont_echo';$url='https://private.invalid/secret'
function Reply([int]$Exit=0,[string]$Out='', [string]$Err=''){
    [ordered]@{record=[ordered]@{attempted=1;started=$true;native_exit=$Exit;parent_exit_confirmed=$true;streams_drained=$true
        timed_out=$false;output_limit=$false;cancel_requests=0;cleanup_failed=$false;failed=$false
        stdout_chars_capped=$Out.Length;stderr_chars_capped=$Err.Length;elapsed_ms=1;descendant_termination='UNKNOWN'};stdout=$Out;stderr=$Err}
}
function Check($Name,$Step,$Reply,$Ok=$false,$Pending=$false){
    $before=$Reply | ConvertTo-Json -Depth 5 -Compress
    $d=Get-IsolatedDbDecision -Step $Step -Reply $Reply -Nonce $nonce -NetworkId $network -ContainerId $container
    if($d.ok -ne $Ok -or $d.pending -ne $Pending){throw ('COUNTEREXAMPLE_FAILED:'+ $Name)}
    $json=$d | ConvertTo-Json -Compress
    if($json.Contains($secret) -or $json.Contains($url) -or $json.Contains('stderr') -or $json.Length -gt 240){throw ('DECISION_ECHO:'+ $Name)}
    if(-not [string]::Equals($before,($Reply | ConvertTo-Json -Depth 5 -Compress),[StringComparison]::Ordinal)){throw ('MUTATED_INPUT:'+ $Name)}
    $results.Add([ordered]@{case=$Name;ok=$d.ok;pending=$d.pending;code=$d.code;result='PASS'})
}
$volume=$c.volume+'|local|local|'+$nonce+'|null'
$net=$network+'|'+$c.network+'|bridge|local|'+$nonce+'|false'
$parts=@($container,('/'+$c.container),$c.image,$c.image,$nonce,$c.project,$c.service,'created',
    ('volume:'+$c.volume+':/var/lib/postgresql/data:true;'),$network,($c.network+':'+$network+';'),
    '5432/tcp:127.0.0.1:5434;','','no','false','["NONE"]')
Check 'image_exact' 'image_guard' (Reply 0 $c.image) $true
Check 'image_changed' 'image_guard' (Reply 0 ('sha256:'+('d'*64)))
Check 'container_absent' 'container_guard' (Reply 1 '' ('Error response from daemon: No such container: '+$c.container)) $true
Check 'volume_absent' 'volume_guard' (Reply 1 '' ('Error response from daemon: get '+$c.volume+': no such volume')) $true
Check 'network_absent' 'network_guard' (Reply 1 '' ('Error response from daemon: network '+$c.network+' not found')) $true
foreach($step in @('container_guard','volume_guard','network_guard')){
    Check ($step+'_present_conflict') $step (Reply 0 $secret)
    Check ($step+'_generic_failure') $step (Reply 1 '' ($secret+' '+$url))
}
Check 'wrong_scope_not_found' 'volume_guard' (Reply 1 '' 'Error response from daemon: get other: no such volume')
Check 'port_exact_absent' 'port_guard' (Reply 0 '{"outcome":"ABSENT","rows":[]}') $true
Check 'port_present' 'port_guard' (Reply 0 '{"outcome":"PRESENT","rows":[{}]}')
Check 'port_provider_unknown' 'port_guard' (Reply 3 '{"outcome":"UNKNOWN","rows":[]}')
Check 'config_quiet_ok' 'config_quiet' (Reply) $true
Check 'config_must_not_render' 'config_quiet' (Reply 0 $secret)
Check 'volume_create_return_not_ownership' 'volume_create' (Reply 0 $c.volume) $true
Check 'volume_owned' 'volume_owned' (Reply 0 $volume) $true
Check 'volume_recheck' 'volume_recheck' (Reply 0 $volume) $true
foreach($text in @($volume.Replace($nonce,('e'*32)),$volume.Replace('|local|local|','|nfs|local|'),$volume.Replace('|null','|{"device":"remote"}'))){Check ('volume_collision_'+$results.Count) 'volume_owned' (Reply 0 $text)}
Check 'network_create' 'network_create' (Reply 0 $network) $true
Check 'network_owned' 'network_owned' (Reply 0 $net) $true
Check 'network_replaced' 'network_recheck' (Reply 0 $net.Replace($network,('f'*64)))
Check 'network_wrong_owner' 'network_owned' (Reply 0 $net.Replace($nonce,('e'*32)))
Check 'compose_create_requires_inspect' 'container_create' (Reply 0 '' ('progress '+$secret)) $true
Check 'compose_create_failed' 'container_create' (Reply 1 '' $secret)
Check 'container_created_identity' 'container_owned' (Reply 0 ($parts -join '|')) $true
foreach($change in @(@(1,'/other'),@(2,('sha256:'+('e'*64))),@(4,('e'*32)),@(5,'other-project'),@(6,'other-service'),
    @(7,'running'),@(8,'bind:storage/local:/var/lib/postgresql/data:true;'),@(9,('e'*64)),
    @(10,($c.network+':'+('e'*64)+';')),@(11,'5432/tcp:0.0.0.0:5434;'),@(13,'always'),@(14,'true'),@(15,'["CMD","leak"]'))){
    $altered=$parts.Clone();$altered[$change[0]]=$change[1]
    Check ('container_reuse_or_config_'+$change[0]) 'container_owned' (Reply 0 ($altered -join '|'))
}
$running=$parts.Clone();$running[7]='running';$running[12]='5432/tcp:127.0.0.1:5434;'
Check 'container_running_actual_binding' 'container_running' (Reply 0 ($running -join '|')) $true
foreach($text in @('5432/tcp:0.0.0.0:5434;','5432/tcp:127.0.0.1:5433;',('5432/tcp:127.0.0.1:5434;'+[char]0xFEFF))){
    $altered=$running.Clone();$altered[12]=$text;Check ('actual_port_mismatch_'+$results.Count) 'container_running' (Reply 0 ($altered -join '|'))
}
$altered=$running.Clone();$altered[0]='d'*64;Check 'container_id_replaced' 'container_running' (Reply 0 ($altered -join '|'))
Check 'start_by_owned_id' 'container_start' (Reply 0 $container) $true
Check 'start_unconfirmed' 'container_start' (Reply 1 '' $secret)
Check 'health_ready' 'health_first' (Reply) $true
Check 'health_pending_first' 'health_first' (Reply 1) $false $true
Check 'health_pending_second_not_success' 'health_second' (Reply 2) $false $true
Check 'health_engine_error' 'health_first' (Reply 1 '' $secret)
Check 'sql_one' 'sql_select1' (Reply 0 '1') $true
Check 'sql_wrong' 'sql_select1' (Reply 0 '0')
Check 'sql_error_private' 'sql_select1' (Reply 1 '' ($secret+$url))
foreach($key in @('started','parent_exit_confirmed','streams_drained')){
    $r=Reply 0 $volume;$r.record[$key]=$false;Check ('transport_'+$key) 'volume_owned' $r
}
foreach($key in @('timed_out','output_limit','cleanup_failed','failed')){
    $r=Reply 0 $volume;$r.record[$key]=$true;Check ('transport_'+$key) 'volume_owned' $r
}
foreach($entry in @(@('cancel_requests',1),@('attempted',0),@('native_exit',$null),@('native_exit','0'),@('stdout_chars_capped',4097),@('stderr_chars_capped',1))){
    $r=Reply 0 $volume;$r.record[$entry[0]]=$entry[1];Check ('transport_metadata_'+$results.Count) 'volume_owned' $r
}
$r=Reply 0 ('x'*4097);Check 'oversize_output' 'volume_create' $r
Check 'null_reply' 'volume_owned' $null
# All command arguments are fixed allowlists/validated IDs, never password values or cleanup actions.
$nativeSteps=@('image_guard','container_guard','volume_guard','network_guard','port_guard','config_quiet',
    'volume_create','volume_owned','network_create','network_owned','container_create','container_owned','volume_recheck',
    'network_recheck','container_start','container_running','health_first','health_second','sql_select1')
foreach($step in $nativeSteps){
    $cmd=Get-IsolatedDbCommand $step $nonce $network $container
    if($null -eq $cmd -or ($cmd.arguments -join '|').Contains($secret) -or
        @($cmd.arguments | Where-Object {$_ -cin @('down','rm','remove','pull','build','--force-recreate','--remove-orphans','--renew-anon-volumes')}).Count -gt 0){throw ('COMMAND_UNSAFE:'+ $step)}
    # --pull never is a policy flag, not the pull subcommand.
    $results.Add([ordered]@{case=('command_'+$step);result='PASS'})
}
$create=Get-IsolatedDbCommand 'container_create' $nonce $network $container
if(($create.arguments -join '|') -cnotmatch 'create\|--no-build\|--pull\|never\|--no-recreate\|isolated-postgres\z'){throw 'CREATE_FLAGS_MISSING'}
if($null -ne (Get-IsolatedDbCommand 'container_start' $nonce '' '') -or $null -ne (Get-IsolatedDbCommand 'container_create' $nonce '' '') -or
    $null -ne (Get-IsolatedDbCommand 'down' $nonce $network $container)){throw 'UNBOUND_COMMAND_ACCEPTED'}
$envMap=[Collections.Generic.Dictionary[string,string]]::new();$dummy='S'*43
$outputs=@(Set-IsolatedBackendValues $envMap $dummy)
if($outputs.Count -ne 0 -or $envMap.Count -ne 6 -or $envMap['POSTGRES_PASSWORD'] -cne $dummy -or
    $envMap['DATABASE_HOST'] -cne '127.0.0.1' -or $envMap['DATABASE_PORT'] -cne '5434'){throw 'BACKEND_TRANSFER_FAILED'}
$results.Add([ordered]@{case='backend_child_only_values_no_output';result='PASS'})
# Configuration is standalone and semantically narrow before secret interpolation.
$cfg=Get-Content -Raw -LiteralPath ($source+'/compose.json') | ConvertFrom-Json -AsHashtable
$svc=$cfg.services['isolated-postgres']
if($cfg.services.Count -ne 1 -or $svc.image -cne $c.image -or $svc.container_name -cne $c.container -or
    $svc.pull_policy -cne 'never' -or $svc.restart -cne 'no' -or -not $svc.healthcheck.disable -or
    ($svc.ports -join ',') -cne '127.0.0.1:5434:5432' -or
    ($svc.volumes -join ',') -cne 'isolated_pgdata:/var/lib/postgresql/data' -or
    ($svc.networks -join ',') -cne 'isolated_db' -or $svc.ContainsKey('depends_on') -or $svc.ContainsKey('build') -or
    $cfg.volumes.isolated_pgdata.external -ne $true -or $cfg.networks.isolated_db.external -ne $true -or
    $cfg.volumes.isolated_pgdata.name -cne $c.volume -or
    $cfg.networks.isolated_db.name -cne '${QA_ISOLATED_NETWORK_ID:?Owned immutable network ID required}' -or
    $svc.environment.Count -ne 4 -or $svc.environment.POSTGRES_DB -cne 'qa_visual_proto_isolated' -or
    $svc.environment.POSTGRES_USER -cne 'qa_visual' -or
    $svc.environment.POSTGRES_PASSWORD -cne '${QA_ISOLATED_DB_PASSWORD:?Local encrypted credential required}' -or
    $svc.labels['qa.visual.run'] -cne '${QA_ISOLATED_RUN:?Exclusive run required}' -or
    $svc.environment.POSTGRES_INITDB_ARGS -cne '--auth-host=scram-sha-256'){throw 'CONFIG_SCOPE_FAILED'}
$results.Add([ordered]@{case='standalone_config_pinned_image_external_owned_resources_no_auto_health';result='PASS'})
if($Files -cnotmatch '\[IO.FileMode\]::CreateNew' -or $Credentials -match 'Write-Output|\.Start\(' -or
    ($Runner+$Files+$Credentials+$Process) -match 'Remove-Item|Set-Acl|Clear-Content|docker-compose.yml' -or
    $Runner -cnotmatch '15000' -or $Process -cnotmatch '30000' -or
    $Process -cnotmatch "Environment\['PGPASSWORD'\]" -or
    @(Get-Content -LiteralPath 'C:/Dev/qa-visual-automation/.gitignore' | Where-Object {$_ -ceq '.env.*'}).Count -ne 1){throw 'RUNTIME_STATIC_BOUNDARY_FAILED'}
$results.Add([ordered]@{case='runtime_parser_only_exclusive_ciphertext_no_acl_delete_or_secret_output';result='PASS'})
if($Runner -cnotmatch "slot.status='ATTEMPTED'" -or $Runner -cnotmatch 'probeFailed=\$true' -or
    $Runner -cnotmatch 'attempted=1;completed=\$probeCompleted;failed=\$probeFailed'){throw 'HOST_PROBE_EXCEPTION_RECORDING_MISSING'}
$results.Add([ordered]@{case='managed_host_probe_exception_keeps_attempt_and_completion_evidence_static_only';result='PASS'})
# Partial outcome model: any unconfirmed mutation stops, preserving all earlier observed resources.
foreach($failAt in @(0,1,2,3)){
    $reached=0;$preserved=[Collections.Generic.List[string]]::new()
    $mutationSteps=@('volume_create','network_create','container_create','container_start')
    for($i=0;$i -lt 4;$i++){
        $reached++;$reply=if($i -eq $failAt){Reply 1 '' $secret}else{switch($mutationSteps[$i]){'volume_create'{Reply 0 $c.volume};'network_create'{Reply 0 $network};'container_create'{Reply};'container_start'{Reply 0 $container}}}
        $d=Get-IsolatedDbDecision $mutationSteps[$i] $reply $nonce $network $container
        if(-not $d.ok){break};$preserved.Add($mutationSteps[$i])
    }
    if($reached -ne ($failAt+1) -or $preserved.Count -ne $failAt){throw 'PARTIAL_PRESERVATION_MODEL_FAILED'}
    $results.Add([ordered]@{case=('partial_failure_'+$failAt);attempted=$reached;prior_confirmed_preserved=$preserved.Count;result='PASS'})
}
[ordered]@{scope='PURE_DB_START_POLICY_CONFIG_ONLY';revision='host-probe-evidence-r1';cycle=1;count=$results.Count;cases=$results.ToArray();
    runtime_processes=0;docker_queries=0;mutations=0;secret_generation=0;dpapi_operations=0;tcp_attempts=0} | ConvertTo-Json -Depth 6 -Compress
'@))
