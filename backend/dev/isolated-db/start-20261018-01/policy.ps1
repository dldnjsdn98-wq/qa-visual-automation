# Pure policy/argument construction only; no I/O, process, crypto or environment reads.
function Get-IsolatedDbConstants {
    [ordered]@{
        root='C:/Dev/qa-visual-automation'
        source='C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01'
        evidence='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01'
        project='qa-visual-proto-isolated-20261014';service='isolated-postgres'
        container='qa-visual-proto-isolated-20261014-isolated-postgres-1'
        volume='qa-visual-proto-isolated-20261014_isolated_pgdata'
        network='qa-visual-proto-isolated-20261014_isolated_db'
        image='sha256:18cfe3ef5e6815560c98237d6216d1e5119702fb0f3894c8785dd58b8bbe5d73'
    }
}

function Get-IsolatedDbCommand {
    param([string]$Step,[string]$Nonce,[string]$NetworkId='', [string]$ContainerId='')
    if ($Nonce -cnotmatch '\A[0-9a-f]{32}\z') { return $null }
    $c=Get-IsolatedDbConstants
    $volumeFormat='{{.Name}}|{{.Driver}}|{{.Scope}}|{{index .Labels "qa.visual.run"}}|{{json .Options}}'
    $networkFormat='{{.Id}}|{{.Name}}|{{.Driver}}|{{.Scope}}|{{index .Labels "qa.visual.run"}}|{{.Internal}}'
    # Only selected fields; NEVER inspect Config.Env or the full container object.
    $containerFormat='{{.Id}}|{{.Name}}|{{.Image}}|{{.Config.Image}}|{{index .Config.Labels "qa.visual.run"}}|{{index .Config.Labels "com.docker.compose.project"}}|{{index .Config.Labels "com.docker.compose.service"}}|{{.State.Status}}|{{range .Mounts}}{{.Type}}:{{.Name}}:{{.Destination}}:{{.RW}};{{end}}|{{.HostConfig.NetworkMode}}|{{range $k,$v := .NetworkSettings.Networks}}{{$k}}:{{$v.NetworkID}};{{end}}|{{range $k,$v := .HostConfig.PortBindings}}{{range $v}}{{$k}}:{{.HostIp}}:{{.HostPort}};{{end}}{{end}}|{{range $k,$v := .NetworkSettings.Ports}}{{range $v}}{{$k}}:{{.HostIp}}:{{.HostPort}};{{end}}{{end}}|{{.HostConfig.RestartPolicy.Name}}|{{.HostConfig.Privileged}}|{{json .Config.Healthcheck.Test}}'
    $prefix=@('compose','--project-directory',$c.source,'--env-file',($c.source+'/compose-inputs.env.example'),'--project-name',$c.project,'--file',($c.source+'/compose.json'))
    $args=$null;$mode='none';$exe='docker'
    switch -CaseSensitive ($Step) {
        'image_guard' {$args=@('image','inspect','postgres:17-alpine','--format','{{.Id}}')}
        'container_guard' {$args=@('container','inspect',$c.container,'--format','{{.Id}}')}
        'volume_guard' {$args=@('volume','inspect',$c.volume,'--format','{{.Name}}')}
        'network_guard' {$args=@('network','inspect',$c.network,'--format','{{.Name}}')}
        'port_guard' {$exe='pwsh';$args=@('-NoLogo','-NoProfile','-NonInteractive','-File',($c.source+'/read-port5434.ps1'))}
        'config_quiet' {$mode='compose';$args=$prefix+@('config','--quiet')}
        'volume_create' {$args=@('volume','create','--driver','local','--label',('qa.visual.run='+$Nonce),$c.volume)}
        'volume_owned' {$args=@('volume','inspect',$c.volume,'--format',$volumeFormat)}
        'volume_recheck' {$args=@('volume','inspect',$c.volume,'--format',$volumeFormat)}
        'network_create' {$args=@('network','create','--driver','bridge','--label',('qa.visual.run='+$Nonce),$c.network)}
        'network_owned' {if($NetworkId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('network','inspect',$NetworkId,'--format',$networkFormat)}
        'network_recheck' {if($NetworkId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('network','inspect',$NetworkId,'--format',$networkFormat)}
        'container_create' {if($NetworkId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$mode='compose';$args=$prefix+@('create','--no-build','--pull','never','--no-recreate',$c.service)}
        'container_owned' {$args=@('container','inspect',$c.container,'--format',$containerFormat)}
        'container_start' {if($ContainerId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('container','start',$ContainerId)}
        'container_running' {if($ContainerId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('container','inspect',$ContainerId,'--format',$containerFormat)}
        'health_first' {if($ContainerId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('exec',$ContainerId,'pg_isready','-h','127.0.0.1','-p','5432','-U','qa_visual','-d','qa_visual_proto_isolated','-q')}
        'health_second' {if($ContainerId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$args=@('exec',$ContainerId,'pg_isready','-h','127.0.0.1','-p','5432','-U','qa_visual','-d','qa_visual_proto_isolated','-q')}
        'sql_select1' {if($ContainerId -cnotmatch '\A[0-9a-f]{64}\z'){return $null};$mode='sql';$args=@('exec','--env','PGPASSWORD',$ContainerId,'psql','-h','127.0.0.1','-p','5432','-U','qa_visual','-d','qa_visual_proto_isolated','--no-password','--tuples-only','--no-align','--command','SELECT 1')}
        default {return $null}
    }
    [ordered]@{exe=$exe;arguments=[string[]]$args;credential_mode=$mode}
}

function Test-IsolatedDbTransport {
    param([object]$Reply)
    if ($null -eq $Reply -or $Reply.record -isnot [Collections.Specialized.OrderedDictionary] -or
        $Reply.stdout -isnot [string] -or $Reply.stderr -isnot [string]) { return $false }
    $r=$Reply.record
    foreach($k in @('started','parent_exit_confirmed','streams_drained','timed_out','output_limit','cleanup_failed','failed')) {
        if($r[$k] -isnot [bool]){return $false}
    }
    foreach($k in @('attempted','native_exit','cancel_requests','stdout_chars_capped','stderr_chars_capped')) {
        if($r[$k] -isnot [int]){return $false}
    }
    return $r.attempted -eq 1 -and $r.started -and $r.parent_exit_confirmed -and $r.streams_drained -and
        -not $r.failed -and -not $r.timed_out -and -not $r.output_limit -and -not $r.cleanup_failed -and
        $r.cancel_requests -eq 0 -and $Reply.stdout.Length -le 4096 -and $Reply.stderr.Length -le 4096 -and
        $r.stdout_chars_capped -eq $Reply.stdout.Length -and $r.stderr_chars_capped -eq $Reply.stderr.Length
}

function Get-IsolatedDbDecision {
    param([string]$Step,[object]$Reply,[string]$Nonce,[string]$NetworkId='', [string]$ContainerId='')
    $d=[ordered]@{ok=$false;code='UNKNOWN_STOP';resource_id=$null;pending=$false}
    if (-not (Test-IsolatedDbTransport $Reply) -or $Nonce -cnotmatch '\A[0-9a-f]{32}\z') {return $d}
    $c=Get-IsolatedDbConstants
    $out=$Reply.stdout.TrimEnd([char[]]@(13,10));$err=$Reply.stderr.TrimEnd([char[]]@(13,10));$exit=$Reply.record.native_exit
    if($Step -cin @('container_guard','volume_guard','network_guard')) {
        if($exit -eq 0){$d.code='CONFLICT_PRESERVED';return $d}
        $expected=switch -CaseSensitive ($Step) {
            'container_guard' { 'Error response from daemon: No such container: '+$c.container }
            'volume_guard' { 'Error response from daemon: get '+$c.volume+': no such volume' }
            'network_guard' { 'Error response from daemon: network '+$c.network+' not found' }
        }
        if($exit -eq 1 -and $out.Length -eq 0 -and [string]::Equals($err,$expected,[StringComparison]::Ordinal)){$d.ok=$true;$d.code='EXACT_ABSENT'}
        return $d
    }
    if($Step -cin @('health_first','health_second') -and $exit -cin @(1,2) -and $out.Length -eq 0 -and $err.Length -eq 0){$d.pending=$true;$d.code='NOT_READY';return $d}
    if($exit -ne 0){return $d}
    # Compose create may emit normal progress on stderr. Never retain it; inspect full identity next.
    if($Step -ceq 'container_create'){$d.ok=$true;$d.code='CREATE_RETURNED_REQUIRES_IDENTITY';return $d}
    if($err.Length -ne 0){return $d}
    switch -CaseSensitive ($Step) {
        'image_guard' {$d.ok=[string]::Equals($out,$c.image,[StringComparison]::Ordinal)}
        'port_guard' {$d.ok=[string]::Equals($out,'{"outcome":"ABSENT","rows":[]}',[StringComparison]::Ordinal)}
        'config_quiet' {$d.ok=$out.Length -eq 0}
        'volume_create' {$d.ok=[string]::Equals($out,$c.volume,[StringComparison]::Ordinal)}
        'network_create' {if($out -cmatch '\A[0-9a-f]{64}\z'){$d.ok=$true;$d.resource_id=$out}}
        {$_ -cin @('volume_owned','volume_recheck')} {
            $parts=$out.Split('|');$want=$c.volume+'|local|local|'+$Nonce+'|'
            $d.ok=[string]::Equals($out,($want+'null'),[StringComparison]::Ordinal) -or [string]::Equals($out,($want+'{}'),[StringComparison]::Ordinal)
        }
        {$_ -cin @('network_owned','network_recheck')} {
            $want=$NetworkId+'|'+$c.network+'|bridge|local|'+$Nonce+'|false'
            $d.ok=$NetworkId -cmatch '\A[0-9a-f]{64}\z' -and [string]::Equals($out,$want,[StringComparison]::Ordinal)
        }
        {$_ -cin @('container_owned','container_running')} {
            $p=$out.Split('|');if($p.Count -ne 16 -or $p[0] -cnotmatch '\A[0-9a-f]{64}\z' -or $NetworkId -cnotmatch '\A[0-9a-f]{64}\z'){return $d}
            $running=$Step -ceq 'container_running';$state=if($running){'running'}else{'created'}
            $want=@($p[0],('/'+$c.container),$c.image,$c.image,$Nonce,$c.project,$c.service,$state,
                ('volume:'+$c.volume+':/var/lib/postgresql/data:true;'),$NetworkId,'NETWORK',
                '5432/tcp:127.0.0.1:5434;','PORTS','no','false','["NONE"]')
            for($i=0;$i -lt 16;$i++){if($i -notin @(10,12) -and -not [string]::Equals($p[$i],$want[$i],[StringComparison]::Ordinal)){return $d}}
            if($running -and -not [string]::Equals($p[0],$ContainerId,[StringComparison]::Ordinal)){return $d}
            $networkSummary=@(($c.network+':'+$NetworkId+';'),($NetworkId+':'+$NetworkId+';'))
            if(-not $running){$networkSummary+=@(($c.network+':;'),($NetworkId+':;'))}
            $networkMatch=$false;foreach($summary in $networkSummary){if([string]::Equals($p[10],$summary,[StringComparison]::Ordinal)){$networkMatch=$true}}
            if(-not $networkMatch -or ($running -and -not [string]::Equals($p[12],'5432/tcp:127.0.0.1:5434;',[StringComparison]::Ordinal)) -or (-not $running -and $p[12].Length -ne 0)){return $d}
            $d.ok=$true;$d.resource_id=$p[0]
        }
        'container_start' {$d.ok=$ContainerId -cmatch '\A[0-9a-f]{64}\z' -and [string]::Equals($out,$ContainerId,[StringComparison]::Ordinal)}
        {$_ -cin @('health_first','health_second')} {$d.ok=$out.Length -eq 0}
        'sql_select1' {$d.ok=[string]::Equals($out,'1',[StringComparison]::Ordinal)}
    }
    if($d.ok){$d.code='EXACT_STEP_CONFIRMED'}
    return $d
}

function Set-IsolatedBackendValues {
    param([Collections.Generic.IDictionary[string,string]]$Environment,[string]$Password)
    if($Password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'LOCAL_CREDENTIAL_INVALID'}
    $Environment['POSTGRES_DB']='qa_visual_proto_isolated';$Environment['POSTGRES_USER']='qa_visual'
    $Environment['POSTGRES_PASSWORD']=$Password;$Environment['DATABASE_HOST']='127.0.0.1';$Environment['DATABASE_PORT']='5434'
    $Environment['STORAGE_ROOT']='C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014'
    # No returned map, print, process start or ambient parent mutation.
}
