# Pure classifier only: no environment, file, module, provider or process access.
function ConvertFrom-FixedReadinessReply {
    param([string]$Id, [int]$ExitCode, [string]$Stdout, [string]$Stderr)
    $r = [ordered]@{ request=$Id; status='UNKNOWN_STOP'; code='UNCLASSIFIED_REPLY' }
    $out = $Stdout.TrimEnd([char[]]@(13,10))
    $err = $Stderr.TrimEnd([char[]]@(13,10))
    if ($Id -notin @('R1','R2','R3','R4','R5')) { return $r }
    # Absence requires this exact CLI error for this exact request, never empty/nonzero alone.
    $notFound = @{
        R2='Error response from daemon: No such image: postgres:17-alpine'
        R3='Error response from daemon: get qa-visual-proto-isolated-20261014_isolated_pgdata: no such volume'
        R4='Error response from daemon: network qa-visual-proto-isolated-20261014_isolated_db not found'
    }
    if ($ExitCode -eq 1 -and $out.Length -eq 0 -and $notFound.ContainsKey($Id) -and $err -ceq $notFound[$Id]) {
        $r.status='ABSENT'; $r.code='EXACT_RESOURCE_NOT_FOUND'; return $r
    }
    if ($ExitCode -ne 0 -or $err.Length -ne 0) { $r.code='REQUEST_ERROR'; return $r }
    if ($Id -eq 'R1' -and $out -cmatch '^([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}(?:[-+][A-Za-z0-9.-]{1,40})?)\|(linux|windows)$') {
        $r.status='PRESENT'; $r.code='DAEMON_FIELDS'; $r['server_version']=$Matches[1]; $r['os_type']=$Matches[2]; return $r
    }
    if ($Id -eq 'R2' -and $out -cmatch '^sha256:[0-9a-f]{64}$') {
        $r.status='PRESENT'; $r.code='LOCAL_IMAGE_ID'; $r['image_id']=$out; return $r
    }
    if ($Id -eq 'R3' -and $out -ceq 'qa-visual-proto-isolated-20261014_isolated_pgdata') {
        $r.status='PRESENT'; $r.code='EXACT_VOLUME_NAME'; return $r
    }
    if ($Id -eq 'R4' -and $out -ceq 'qa-visual-proto-isolated-20261014_isolated_db') {
        $r.status='PRESENT'; $r.code='EXACT_NETWORK_NAME'; return $r
    }
    if ($Id -eq 'R5') {
        try {
            $j = ConvertFrom-Json -InputObject $out -ErrorAction Stop
            if (@($j.PSObject.Properties).Count -ne 2 -or -not $j.PSObject.Properties['outcome'] -or -not $j.PSObject.Properties['rows'] -or $j.rows -isnot [array]) { return $r }
            if ($j.outcome -ceq 'ABSENT' -and $j.rows.Count -eq 0) {
                $r.status='ABSENT'; $r.code='EXACT_LISTEN_FILTER_EMPTY'; return $r
            }
            if ($j.outcome -cne 'PRESENT' -or $j.rows.Count -lt 1 -or $j.rows.Count -gt 16) { return $r }
            $safeRows = @()
            foreach ($row in $j.rows) {
                if (@($row.PSObject.Properties).Count -ne 3 -or -not $row.PSObject.Properties['LocalAddress'] -or -not $row.PSObject.Properties['LocalPort'] -or -not $row.PSObject.Properties['State']) { return $r }
                $ip = $null
                if ($row.LocalAddress -isnot [string] -or $row.LocalAddress.Length -gt 64 -or -not [Net.IPAddress]::TryParse($row.LocalAddress,[ref]$ip) -or $row.LocalPort -isnot [long] -or $row.LocalPort -ne 5434 -or $row.State -cne 'Listen') { return $r }
                $safeRows += [ordered]@{LocalAddress=$row.LocalAddress;LocalPort=5434;State='Listen'}
            }
            $r.status='PRESENT'; $r.code='EXACT_LISTEN_ROWS'; $r['listeners']=$safeRows
        }
        catch { $r.code='MALFORMED_REPLY' }
    }
    return $r
}
