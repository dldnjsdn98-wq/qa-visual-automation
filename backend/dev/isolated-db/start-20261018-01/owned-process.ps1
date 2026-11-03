# Runtime helper; parser-only during preparation. Raw reply is internal and never logged.
function Invoke-IsolatedOwnedProcess {
    param([string]$Exe,[string[]]$Arguments,[string]$Mode,[string]$Password,[string]$Nonce,[string]$NetworkId)
    $r=[ordered]@{attempted=0;started=$false;native_exit=$null;parent_exit_confirmed=$false;streams_drained=$false
        timed_out=$false;output_limit=$false;cancel_requests=0;cleanup_failed=$false;failed=$false
        stdout_chars_capped=0;stderr_chars_capped=0;elapsed_ms=0;descendant_termination='UNKNOWN'}
    $p=$null;$start=$null;$clock=[Diagnostics.Stopwatch]::new();$outText='';$errText=''
    $outBuffer=[char[]]::new(512);$errBuffer=[char[]]::new(512)
    try {
        $start=[Diagnostics.ProcessStartInfo]::new();$start.FileName=$Exe
        $start.WorkingDirectory='C:/Dev/qa-visual-automation';$start.UseShellExecute=$false;$start.CreateNoWindow=$true
        $start.RedirectStandardOutput=$true;$start.RedirectStandardError=$true
        foreach($arg in $Arguments){$start.ArgumentList.Add($arg)}
        foreach($key in @('DOCKER_TLS','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH')){
            if(-not [string]::IsNullOrEmpty($start.Environment[$key])){throw 'LOCAL_TLS_OVERRIDE_STOP'}
        }
        $null=$start.Environment.Remove('DOCKER_CONTEXT');$start.Environment['DOCKER_HOST']='npipe:////./pipe/docker_engine'
        foreach($key in @('COMPOSE_FILE','COMPOSE_PROJECT_NAME','COMPOSE_PROFILES','COMPOSE_ENV_FILES',
            'QA_ISOLATED_DB_PASSWORD','QA_ISOLATED_RUN','QA_ISOLATED_NETWORK_ID','PGPASSWORD','POSTGRES_PASSWORD')){$null=$start.Environment.Remove($key)}
        $start.Environment['COMPOSE_DISABLE_ENV_FILE']='1'
        if($Mode -ceq 'compose'){
            if($Password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'LOCAL_CREDENTIAL_REQUIRED'}
            $start.Environment['QA_ISOLATED_DB_PASSWORD']=$Password;$start.Environment['QA_ISOLATED_RUN']=$Nonce
            # config --quiet validates before network creation; a fixed synthetic ID is sufficient there.
            $start.Environment['QA_ISOLATED_NETWORK_ID']=if($NetworkId -cmatch '\A[0-9a-f]{64}\z'){$NetworkId}else{('0'*64)}
        } elseif($Mode -ceq 'sql'){
            if($Password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'LOCAL_CREDENTIAL_REQUIRED'}
            $start.Environment['PGPASSWORD']=$Password
        } elseif($Mode -cne 'none'){throw 'CREDENTIAL_MODE_INVALID'}
        $p=[Diagnostics.Process]::new();$p.StartInfo=$start;$r.attempted=1;$clock.Start()
        if(-not $p.Start()){throw 'START_NOT_CONFIRMED'};$r.started=$true
        foreach($key in @('QA_ISOLATED_DB_PASSWORD','PGPASSWORD')){$null=$start.Environment.Remove($key)}
        $outTask=$p.StandardOutput.ReadAsync($outBuffer,0,512);$errTask=$p.StandardError.ReadAsync($errBuffer,0,512)
        $outEof=$false;$errEof=$false
        while($true){
            if(-not $outEof -and $outTask.IsCompleted){
                $n=$outTask.GetAwaiter().GetResult();$r.stdout_chars_capped=[Math]::Min(4097,$r.stdout_chars_capped+$n)
                if($r.stdout_chars_capped -le 4096 -and $n -gt 0){$outText+=[string]::new($outBuffer,0,$n)}
                [Array]::Clear($outBuffer,0,512)
                if($n -eq 0){$outEof=$true}else{$outTask=$p.StandardOutput.ReadAsync($outBuffer,0,512)}
            }
            if(-not $errEof -and $errTask.IsCompleted){
                $n=$errTask.GetAwaiter().GetResult();$r.stderr_chars_capped=[Math]::Min(4097,$r.stderr_chars_capped+$n)
                if($r.stderr_chars_capped -le 4096 -and $n -gt 0){$errText+=[string]::new($errBuffer,0,$n)}
                [Array]::Clear($errBuffer,0,512)
                if($n -eq 0){$errEof=$true}else{$errTask=$p.StandardError.ReadAsync($errBuffer,0,512)}
            }
            $r.parent_exit_confirmed=$p.HasExited;$r.streams_drained=$outEof -and $errEof
            if($r.stdout_chars_capped -gt 4096 -or $r.stderr_chars_capped -gt 4096){$r.output_limit=$true;break}
            if($r.parent_exit_confirmed -and $r.streams_drained){break}
            if($clock.ElapsedMilliseconds -ge 30000){$r.timed_out=$true;break}
            [Threading.Thread]::Sleep(10)
        }
    } catch {$r.failed=$true}
    finally {
        if($null -ne $p -and $r.started){
            try {
                if(-not $p.HasExited){$r.cancel_requests=1;$p.Kill()}
                $r.parent_exit_confirmed=$p.WaitForExit(3000)
                if($r.parent_exit_confirmed){$r.native_exit=$p.ExitCode}
            } catch {$r.cleanup_failed=$true;$r.parent_exit_confirmed=$false;$r.native_exit=$null}
        }
        if($null -ne $start){foreach($key in @('QA_ISOLATED_DB_PASSWORD','PGPASSWORD')){$null=$start.Environment.Remove($key)}}
        if($null -ne $p){try{$p.Dispose()}catch{$r.cleanup_failed=$true}}
        try{$clock.Stop();$r.elapsed_ms=$clock.ElapsedMilliseconds}catch{$r.cleanup_failed=$true}
        [Array]::Clear($outBuffer,0,512);[Array]::Clear($errBuffer,0,512)
    }
    # Final cleanup flags precede all classification. Parent exit is not daemon cancellation.
    return [ordered]@{record=$r;stdout=$outText;stderr=$errText}
}
