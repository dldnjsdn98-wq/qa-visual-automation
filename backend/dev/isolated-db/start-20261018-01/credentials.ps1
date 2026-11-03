# Runtime-only CurrentUser DPAPI. No credential generation/decryption in preparation tests.
function Read-IsolatedLocalPassword {
    $base='C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01'
    $evidence='C:/Dev/qa-visual-automation/.orchestration/reports/BACKEND-OCR-001-03-isolated-db-start-20261018-01'
    $path=$base+'/.env.credentials.dpapi'
    Assert-IsolatedPlainPath $path;Assert-IsolatedPlainPath ($evidence+'/start-result.json')
    $info=Get-Item -LiteralPath $path -ErrorAction Stop
    if($info.Length -gt 32768 -or ($info.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'LOCAL_CREDENTIAL_BOUNDARY'}
    $stored=[IO.File]::ReadAllText($path) | ConvertFrom-Json -ErrorAction Stop
    $receipt=[IO.File]::ReadAllText($evidence+'/start-result.json') | ConvertFrom-Json -ErrorAction Stop
    if($receipt.status -cne 'STARTED_SELECT1_AND_HOST_TCP_CONFIRMED' -or $stored.run -cne $receipt.run -or
        $stored.protection -cne 'CURRENT_USER_DPAPI' -or $stored.run -cnotmatch '\A[0-9a-f]{32}\z'){throw 'LOCAL_CREDENTIAL_BINDING'}
    $secure=ConvertTo-SecureString -String $stored.ciphertext -ErrorAction Stop
    $ptr=[Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
    try {
        $password=[Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
        if($password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'LOCAL_CREDENTIAL_INVALID'}
        return $password
    } finally {[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr);$secure.Dispose()}
}

function Set-IsolatedBackendEnvironment {
    param([Diagnostics.ProcessStartInfo]$StartInfo)
    # A future independently scoped caller supplies its own child PSI; this function NEVER starts it.
    # No returned environment/credential; do not print, serialize or debug the caller's PSI.
    $password=$null
    try {$password=Read-IsolatedLocalPassword;Set-IsolatedBackendValues -Environment $StartInfo.Environment -Password $password}
    catch {throw 'LOCAL_BACKEND_CREDENTIAL_UNAVAILABLE'}
    finally {$password=$null}
}
