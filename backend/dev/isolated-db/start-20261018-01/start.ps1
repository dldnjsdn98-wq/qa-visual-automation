# PREPARATION ONLY until independent08 exact review and PM activation. Never self-retry.
$ErrorActionPreference='Stop'
$root='C:/Dev/qa-visual-automation'
$source=$root+'/backend/dev/isolated-db/start-20261018-01'
$evidence=$root+'/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01'
$docker='C:/Program Files/Docker/Docker/resources/bin/docker.exe'
$pwsh='C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$steps=@('image_guard','container_guard','volume_guard','network_guard','port_guard','config_quiet',
    'volume_create','volume_owned','network_create','network_owned','container_create','container_owned',
    'volume_recheck','network_recheck','container_start','container_running','health_first','health_second','sql_select1','host_tcp')
$result=[ordered]@{stage='new-isolated-db-start';status='STOP_NO_START';claim_created=$false;run=$null
    volume_verified=$false;network_verified=$false;container_verified=$false;container_id=$null;network_id=$null
    mutation_attempted=$false;backend_host_authenticated='NOT_TESTED';steps=@(foreach($id in $steps){[ordered]@{step=$id;reserved=$false;status='NOT_RUN';process=$null;decision=$null}})}
$password=$null;$nonce=$null;$networkId='';$containerId='';$guardClock=$null;$wrapperExit=4

function Invoke-StartStep {
    param([string]$Step)
    $slot=@($result.steps | Where-Object {$_.step -ceq $Step})[0]
    $command=Get-IsolatedDbCommand -Step $Step -Nonce $nonce -NetworkId $networkId -ContainerId $containerId
    if($null -eq $command){throw 'COMMAND_NOT_BOUND'}
    Write-IsolatedNewUtf8 -Path ($evidence+'/step-'+$Step+'.claim') -Text ($nonce+'|'+$Step+'|RESERVED_NOT_PROOF_OF_CHILD')
    $slot.reserved=$true
    $exe=if($command.exe -ceq 'docker'){$docker}else{$pwsh}
    $reply=Invoke-IsolatedOwnedProcess -Exe $exe -Arguments $command.arguments -Mode $command.credential_mode -Password $password -Nonce $nonce -NetworkId $networkId
    $slot.process=$reply.record
    if($Step -cin @('volume_create','network_create','container_create','container_start') -and $reply.record.attempted -eq 1){$result.mutation_attempted=$true}
    $decision=Get-IsolatedDbDecision -Step $Step -Reply $reply -Nonce $nonce -NetworkId $networkId -ContainerId $containerId
    $slot.decision=$decision;$slot.status=if($decision.ok){'CONFIRMED'}elseif($decision.pending){'NOT_READY'}else{'UNKNOWN_STOP'}
    $reply=$null
    Write-IsolatedNewUtf8 -Path ($evidence+'/step-'+$Step+'-result.json') -Text ($slot | ConvertTo-Json -Depth 6 -Compress)
    if(-not $decision.ok -and -not ($Step -ceq 'health_first' -and $decision.pending)){throw 'STEP_STOP_PRESERVE'}
    return $decision
}

try {
    if($PSVersionTable.PSVersion.Major -lt 7 -or [Environment]::ProcessPath.Replace('\','/') -ine $pwsh -or $PSScriptRoot.Replace('\','/').TrimEnd('/') -ine $source){throw 'FIXED_EXISTING_RUNTIME_REQUIRED'}
    $pins=[ordered]@{
        $docker='60028870931ea6e91955bfeaee358ec6c6920f6162c17a3d828c3c82ab3c3599'
        $pwsh='362a356ce7f0940ec74f73a8fc2c990a2cc24a38a11c90bbd8eca947110ad139'
        ($root+'/.gitignore')='c95c807dacfc425b9890d2f887df66afe23c813adb6f2592d8c59ae44a4fc18c'
        ($source+'/policy.ps1')='62adaa717f43ab431658421b2dc2728f54179a24855d619e560ee35c07c77175'
        ($source+'/owned-process.ps1')='036a090479397cb54081f49b756e04524caf973f6881c7b4a1804088cc4df64b'
        ($source+'/local-files.ps1')='35673d11c9032c732b403a617bce6da77517a198112c9b49da62c243631aad44'
        ($source+'/credentials.ps1')='91f0591542f591be5fb9daf8d63db4cb16b4bbd870f78fcb6322bae3457e00d4'
        ($source+'/compose.json')='ba2ed6adfdf71a07b1793d280fc3eaac238da3208e69d346c2cbc23dbfc7e4dd'
        ($source+'/compose-inputs.env.example')='5e36bfde39a9afe536435aff788872e314c86d9d8144bef1b82599366304b262'
        ($source+'/read-port5434.ps1')='b59e940830d98cffcfed2bdddb946c429601936e53f39f867d28c04f26123b9a'
    }
    # Explicit ancestors only; no host inventory or runtime fallback.
    foreach($pin in $pins.GetEnumerator()){
        $walk=$pin.Key
        while(-not [string]::IsNullOrEmpty($walk)){
            if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'PIN_REPARSE_STOP'}
            $walk=[IO.Path]::GetDirectoryName($walk)
        }
        if((Get-FileHash -LiteralPath $pin.Key -Algorithm SHA256).Hash.ToLowerInvariant() -cne $pin.Value){throw 'PIN_CHANGED_STOP'}
    }
    . ($source+'/policy.ps1');. ($source+'/local-files.ps1');. ($source+'/owned-process.ps1')
    Assert-IsolatedPlainPath ($source+'/.env.credentials.dpapi');Assert-IsolatedPlainPath ($evidence+'/start.claim')
    foreach($p in @(($source+'/.env.credentials.dpapi'),($evidence+'/start.claim'),($evidence+'/start-result.json'))){if(Test-Path -LiteralPath $p){throw 'EXISTING_CYCLE_PRESERVE'}}
    foreach($step in $steps){foreach($suffix in @('.claim','-result.json')){if(Test-Path -LiteralPath ($evidence+'/step-'+$step+$suffix)){throw 'EXISTING_STEP_PRESERVE'}}}
    $nonce=[guid]::NewGuid().ToString('N');$result.run=$nonce
    # Set consumed immediately after exclusive open, before fallible write/flush/disposal.
    $s=[IO.File]::Open(($evidence+'/start.claim'),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $result.claim_created=$true
    try{$b=[Text.UTF8Encoding]::new($false).GetBytes($nonce+'|ONE_NEW_DB_CYCLE_NO_RESET');$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
    $guardClock=[Diagnostics.Stopwatch]::StartNew()
    foreach($step in @('image_guard','container_guard','volume_guard','network_guard','port_guard')){$null=Invoke-StartStep $step}
    $random=[Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
    try{$password=[Convert]::ToBase64String($random).TrimEnd('=').Replace('+','-').Replace('/','_')}finally{[Array]::Clear($random,0,$random.Length)}
    Save-IsolatedLocalPassword -Nonce $nonce -Password $password
    $null=Invoke-StartStep 'config_quiet'
    if($guardClock.ElapsedMilliseconds -gt 15000){throw 'GUARD_SNAPSHOT_EXPIRED'};$guardClock.Stop()
    $null=Invoke-StartStep 'volume_create';$null=Invoke-StartStep 'volume_owned';$result.volume_verified=$true
    $networkId=(Invoke-StartStep 'network_create').resource_id;$result.network_id=$networkId
    $null=Invoke-StartStep 'network_owned';$result.network_verified=$true
    $null=Invoke-StartStep 'container_create'
    $containerId=(Invoke-StartStep 'container_owned').resource_id;$result.container_id=$containerId;$result.container_verified=$true
    $null=Invoke-StartStep 'volume_recheck';$null=Invoke-StartStep 'network_recheck'
    $null=Invoke-StartStep 'container_start';$null=Invoke-StartStep 'container_running'
    # No Docker automatic healthcheck: at most two explicit quiet readiness probes.
    Start-Sleep -Milliseconds 5000
    $ready=Invoke-StartStep 'health_first'
    if($ready.pending){Start-Sleep -Milliseconds 15000;$null=Invoke-StartStep 'health_second'}
    else {@($result.steps | Where-Object {$_.step -ceq 'health_second'})[0].status='SKIPPED_ALREADY_READY'}
    $null=Invoke-StartStep 'sql_select1'
    $slot=@($result.steps | Where-Object {$_.step -ceq 'host_tcp'})[0]
    Write-IsolatedNewUtf8 -Path ($evidence+'/step-host_tcp.claim') -Text ($nonce+'|host_tcp|ONE_MANAGED_ATTEMPT')
    $slot.reserved=$true;$slot.status='ATTEMPTED';$client=$null;$task=$null
    $connected=$false;$disposed=$false;$probeFailed=$false;$probeCompleted=$false
    try{
        $client=[Net.Sockets.TcpClient]::new();$task=$client.ConnectAsync('127.0.0.1',5434)
        if($task.Wait(3000)){$task.GetAwaiter().GetResult();$probeCompleted=$true;$connected=$client.Connected}
    } catch {$probeFailed=$true;if($null -ne $task){$probeCompleted=$task.IsCompleted}}
    finally{if($null -ne $client){try{$client.Dispose();$disposed=$true}catch{$disposed=$false}}}
    $slot.decision=[ordered]@{attempted=1;completed=$probeCompleted;failed=$probeFailed;connected=$connected;disposed=$disposed;authenticated='NOT_TESTED';pending_completion='UNKNOWN_IF_INCOMPLETE'}
    $slot.status=if($connected -and $disposed){'CONFIRMED_TCP_ONLY'}else{'UNKNOWN_STOP'}
    Write-IsolatedNewUtf8 -Path ($evidence+'/step-host_tcp-result.json') -Text ($slot | ConvertTo-Json -Depth 5 -Compress)
    if(-not $connected -or -not $disposed){throw 'HOST_TCP_UNKNOWN'}
    $result.status='STARTED_SELECT1_AND_HOST_TCP_CONFIRMED';$wrapperExit=0
} catch {$result.status='STOP_PRESERVE_NO_RETRY';$wrapperExit=2}
finally {$password=$null;if($null -ne $guardClock){$guardClock.Stop()}}
$json=$result | ConvertTo-Json -Depth 9 -Compress
if($result.claim_created){
    try{Write-IsolatedNewUtf8 -Path ($evidence+'/start-result.json') -Text $json}
    catch{$result.status='STOP_RECEIPT_UNCERTAIN_PRESERVE';$wrapperExit=4;$json=$result | ConvertTo-Json -Depth 9 -Compress}
}
Write-Output $json;Write-Output ('exit_code='+$wrapperExit)
exit $wrapperExit
