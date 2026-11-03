# Runtime only: no tests may invoke this during source/pure preparation.
function Invoke-SchemaApplyChild {
    param([Diagnostics.ProcessStartInfo]$StartInfo)
    $r=[ordered]@{attempted=0;started=$false;native_exit=$null;parent_exit_confirmed=$false;streams_drained=$false
        failed=$false;timed_out=$false;output_limit=$false;cleanup_failed=$false;cancel_requests=0
        stdout_chars_capped=0;stderr_chars_capped=0;elapsed_ms=0;descendant_termination='UNKNOWN'}
    $p=$null;$clock=[Diagnostics.Stopwatch]::new();$outText='';$errText=''
    $outBuffer=[char[]]::new(512);$errBuffer=[char[]]::new(512)
    try{
        $p=[Diagnostics.Process]::new();$p.StartInfo=$StartInfo;$r.attempted=1;$clock.Start()
        if(-not $p.Start()){throw 'START_NOT_CONFIRMED'};$r.started=$true
        $null=$StartInfo.Environment.Remove('POSTGRES_PASSWORD')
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
            if($clock.ElapsedMilliseconds -ge 90000){$r.timed_out=$true;break}
            [Threading.Thread]::Sleep(10)
        }
    }catch{$r.failed=$true}
    finally{
        $null=$StartInfo.Environment.Remove('POSTGRES_PASSWORD')
        if($null -ne $p -and $r.started){
            try{
                if(-not $p.HasExited){$r.cancel_requests=1;$p.Kill()}
                $r.parent_exit_confirmed=$p.WaitForExit(3000)
                if($r.parent_exit_confirmed){$r.native_exit=$p.ExitCode}
            }catch{$r.cleanup_failed=$true;$r.parent_exit_confirmed=$false;$r.native_exit=$null}
        }
        if($null -ne $p){try{$p.Dispose()}catch{$r.cleanup_failed=$true}}
        try{$clock.Stop();$r.elapsed_ms=$clock.ElapsedMilliseconds}catch{$r.cleanup_failed=$true}
        [Array]::Clear($outBuffer,0,512);[Array]::Clear($errBuffer,0,512)
    }
    return [ordered]@{record=$r;stdout=$outText;stderr=$errText}
}
