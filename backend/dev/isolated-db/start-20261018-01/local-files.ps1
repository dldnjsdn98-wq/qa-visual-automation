# Runtime-only exact in-project paths. Never changes ACLs or removes existing files.
function Assert-IsolatedPlainPath {
    param([string]$Path)
    $full=[IO.Path]::GetFullPath($Path).Replace('\','/')
    if(-not $full.StartsWith('C:/Dev/qa-visual-automation/',[StringComparison]::OrdinalIgnoreCase)){throw 'LOCAL_PATH_OUTSIDE_ROOT'}
    $walk=$full
    while(-not [string]::IsNullOrEmpty($walk)){
        if([IO.File]::Exists($walk) -or [IO.Directory]::Exists($walk)){
            if(([IO.File]::GetAttributes($walk) -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'LOCAL_REPARSE_STOP'}
        }
        $parent=[IO.Path]::GetDirectoryName($walk)
        if([string]::Equals($parent,$walk,[StringComparison]::OrdinalIgnoreCase)){break};$walk=$parent
    }
}
function Write-IsolatedNewUtf8 {
    param([string]$Path,[string]$Text)
    Assert-IsolatedPlainPath $Path
    $s=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try{$b=[Text.UTF8Encoding]::new($false).GetBytes($Text);$s.Write($b,0,$b.Length);$s.Flush($true)}finally{$s.Dispose()}
}
function Save-IsolatedLocalPassword {
    param([string]$Nonce,[string]$Password)
    if($Nonce -cnotmatch '\A[0-9a-f]{32}\z' -or $Password -cnotmatch '\A[A-Za-z0-9_-]{43}\z'){throw 'LOCAL_CREDENTIAL_INVALID'}
    $secure=ConvertTo-SecureString -String $Password -AsPlainText -Force -ErrorAction Stop
    try{
        $cipher=ConvertFrom-SecureString -SecureString $secure -ErrorAction Stop
        $stored=[ordered]@{run=$Nonce;protection='CURRENT_USER_DPAPI';ciphertext=$cipher}
        Write-IsolatedNewUtf8 -Path 'C:/Dev/qa-visual-automation/backend/dev/isolated-db/start-20261018-01/.env.credentials.dpapi' -Text ($stored | ConvertTo-Json -Compress)
    } finally {$secure.Dispose();$cipher=$null;$stored=$null}
}
