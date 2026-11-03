# R5 ONLY. Child of reviewed readiness wrapper, not a standalone retry route.
$ErrorActionPreference='Stop'
try {
    # Same PS7, direct named CDXML module; no WinPS compatibility session/fallback.
    $modulePath=Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/Modules/NetTCPIP/NetTCPIP.psd1'
    Import-Module -Name $modulePath -SkipEditionCheck -ErrorAction Stop
    $rows=@()
    try {
        $rows=@(Get-NetTCPConnection -LocalPort 5434 -State Listen -ErrorAction Stop |
            Select-Object -Property LocalAddress,LocalPort,State)
    }
    catch {
        $exactNotFound=@('CmdletizationQuery_NotFound,Get-NetTCPConnection','CmdletizationQuery_NotFound_LocalPort,Get-NetTCPConnection','CmdletizationQuery_NotFound_State,Get-NetTCPConnection')
        if ($_.CategoryInfo.Category -ne [Management.Automation.ErrorCategory]::ObjectNotFound -or $_.FullyQualifiedErrorId -cnotin $exactNotFound) { throw 'PORT_QUERY_UNCERTAIN' }
    }
    if ($rows.Count -gt 16) { throw 'TOO_MANY_EXACT_PORT_ROWS' }
    $safe=@($rows | ForEach-Object { [ordered]@{LocalAddress=[string]$_.LocalAddress;LocalPort=[int]$_.LocalPort;State=[string]$_.State} })
    $outcome=if ($safe.Count -eq 0) {'ABSENT'} else {'PRESENT'}
    [ordered]@{outcome=$outcome;rows=$safe} | ConvertTo-Json -Depth 4 -Compress
    exit 0
}
catch {
    Write-Output '{"outcome":"UNKNOWN","rows":[]}'
    exit 3
}
