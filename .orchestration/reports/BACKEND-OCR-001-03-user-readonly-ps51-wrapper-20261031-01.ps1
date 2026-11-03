& {
    $ErrorActionPreference = 'Stop'
    if ($ExecutionContext.SessionState.LanguageMode -ne 'FullLanguage') {
        Write-Output '{"kind":"USER_PREFLIGHT_HOLD","code":"FULL_LANGUAGE_REQUIRED","invocationAttempted":false}'
        return
    }
    $userStartUtc = [DateTimeOffset]::UtcNow
    $userClock = [Diagnostics.Stopwatch]::StartNew()
    $stage = 'SHELL_RUNTIME'
    $invocationAttempted = $false
    $scriptReturned = $false
    try {
        $edition = $PSVersionTable.PSEdition
        $version = $PSVersionTable.PSVersion
        $desktop51 = $edition -eq 'Desktop' -and $version.Major -eq 5 -and $version.Minor -eq 1
        $core7 = $edition -eq 'Core' -and $version.ToString() -match '^7\.(4|5|6)\.\d+$'
        if (-not ($desktop51 -or $core7) -or [IntPtr]::Size -ne 8 -or [Environment]::OSVersion.Platform -ne 'Win32NT') {
            Write-Output '{"kind":"USER_PREFLIGHT_HOLD","code":"WINDOWS_X64_APPROVED_SHELL_REQUIRED","invocationAttempted":false}'
            return
        }
        if ($null -eq [DateTimeOffset].GetMethod('ToUnixTimeMilliseconds',[Type[]]@())) {
            Write-Output '{"kind":"USER_PREFLIGHT_HOLD","code":"REQUIRED_TIME_API_UNAVAILABLE","invocationAttempted":false}'
            return
        }
        $dispatchD = $userStartUtc.ToUnixTimeMilliseconds()
        $cutoffC = $dispatchD + [long]3600000
        [pscustomobject]@{
            kind='USER_PREFLIGHT_BUDGET';dispatchUnixMs=$dispatchD;cutoffUnixMs=$cutoffC
            cutoffKst=$userStartUtc.AddHours(1).ToOffset([TimeSpan]::FromHours(9)).ToString('o')
            expectedSourceSha256='a4dc0e9e28b3d80a91a0abf7ec53aa432a3fcd544095dced839a995b5ac8c788'
            expectedSourceSha256Meaning='EXPECTED_PIN_NOT_YET_VERIFIED';sourcePinVerified=$false
        } | ConvertTo-Json -Compress
        $stage = 'CWD'
        Set-Location -LiteralPath 'C:\Dev\qa-visual-automation' -ErrorAction Stop
        $stage = 'SOURCE_PIN'
        $dScript = 'C:\Dev\qa-visual-automation\.orchestration\reports\BACKEND-OCR-001-03-layout-ps51-candidate-20261031-01.ps1'
        $actualHash = (Get-FileHash -LiteralPath $dScript -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
        if ($actualHash -cne 'a4dc0e9e28b3d80a91a0abf7ec53aa432a3fcd544095dced839a995b5ac8c788') {
            Write-Output '{"kind":"USER_PREFLIGHT_HOLD","code":"SOURCE_PIN_MISMATCH","invocationAttempted":false}'
            return
        }
        if ($userClock.ElapsedMilliseconds -ge 3600000 -or [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() -ge $cutoffC) {
            Write-Output '{"kind":"USER_PREFLIGHT_HOLD","code":"DISPATCH_CUTOFF_EXPIRED","invocationAttempted":false}'
            return
        }
        [pscustomobject]@{
            kind='USER_PREFLIGHT_BEGIN';edition=$edition;shellVersion=$version.ToString()
            dispatchUnixMs=$dispatchD;cutoffUnixMs=$cutoffC
            cutoffKst=$userStartUtc.AddHours(1).ToOffset([TimeSpan]::FromHours(9)).ToString('o')
            sourceSha256=$actualHash;rights='UNKNOWN'
        } | ConvertTo-Json -Compress
        $stage = 'SOURCE_CALL'
        $invocationAttempted = $true
        & $dScript -DUseRightsDecision UNKNOWN -DispatchUnixMs $dispatchD -CutoffUnixMs $cutoffC
        $scriptExitCode = $LASTEXITCODE
        $scriptReturned = $true
        $stage = 'SOURCE_RETURNED'
        [pscustomobject]@{
            kind='USER_PREFLIGHT_RETURNED';scriptReturned=$scriptReturned;scriptExitCode=$scriptExitCode
            elapsedMs=$userClock.ElapsedMilliseconds
            observedWithinCutoff=($userClock.ElapsedMilliseconds -lt 3600000 -and [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() -lt $cutoffC)
            hostProcessExit='NOT_REQUESTED_INTERACTIVE_CONSOLE'
            nextAction='STOP_NO_RETRY_NO_FALLBACK'
        } | ConvertTo-Json -Compress
    }
    catch [System.Management.Automation.PSSecurityException] {
        [pscustomobject]@{
            kind='USER_PREFLIGHT_HOLD';code='EXECUTION_POLICY_OR_SECURITY_HOLD';stage=$stage
            invocationAttempted=$invocationAttempted;scriptReturned=$scriptReturned
            nextAction='STOP_NO_POLICY_CHANGE_NO_RETRY'
        } | ConvertTo-Json -Compress
    }
    catch {
        [pscustomobject]@{
            kind='USER_PREFLIGHT_HOLD';code=($stage+'_FAILED');stage=$stage
            invocationAttempted=$invocationAttempted;scriptReturned=$scriptReturned
            nextAction='STOP_NO_RETRY_NO_FALLBACK'
        } | ConvertTo-Json -Compress
    }
    finally { $userClock.Stop() }
}
