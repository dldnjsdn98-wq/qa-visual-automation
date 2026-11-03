# DIAG-EXIT-01, source-only submission. Requested sol/high; actual unverified.
# This is an inert-fixture caller, never an API/credential entry point.
param(
    [Parameter(Mandatory)]
    [ValidateSet('Explicit0', 'Explicit2', 'Explicit4', 'Explicit7',
        'Stale7Explicit2', 'UnsetReturn', 'Stale0Return', 'Stale0Missing', 'Stale0Throw')]
    [string] $Mode,
    [Parameter(Mandatory)]
    [string] $FixtureSha256
)

$ErrorActionPreference = 'Stop'
$root = 'C:/Dev/qa-visual-automation'
$executor = 'C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
$callerPath = "$root/backend/dev/isolated-db/api-ready-observation-20261025-01/caller.ps1"
$fixturePath = "$root/tests/backend/fixtures/ready_exit_stub.ps1"
$missingPath = "$root/tests/backend/fixtures/ready_exit_missing_target.ps1"
$invocations = 0
$forwarded = $null
$verified = $false
$outcome = 'UNKNOWN'
$outer = 91
$fixtureStream = $null
$fixtureReader = $null
$hashAlgorithm = $null

function Assert-DiagRegularPath {
    param([string] $Path)
    $full = [IO.Path]::GetFullPath($Path)
    $boundary = [IO.Path]::GetFullPath('C:/Dev/qa-visual-automation') + [IO.Path]::DirectorySeparatorChar
    if (-not $full.StartsWith($boundary, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'DIAG_EXIT_BOUNDARY'
    }
    $item = [IO.FileInfo]::new($full)
    $attributes = [IO.File]::GetAttributes($full)
    if (($attributes -band [IO.FileAttributes]::Directory) -ne 0 -or
        ($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
        throw 'DIAG_EXIT_REGULAR'
    }
    # Walk ALL directory ancestors, including the drive root, without following links.
    $ancestor = $item.Directory
    while ($null -ne $ancestor) {
        $attributes = [IO.File]::GetAttributes($ancestor.FullName)
        if (($attributes -band [IO.FileAttributes]::Directory) -eq 0 -or
            ($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw 'DIAG_EXIT_ANCESTOR'
        }
        $ancestor = $ancestor.Parent
    }
}

try {
    if ($FixtureSha256 -cnotmatch '\A[0-9a-fA-F]{64}\z') { throw 'DIAG_EXIT_PIN' }
    if ($PSVersionTable.PSVersion.Major -ne 7 -or
        -not [string]::Equals([IO.Path]::GetFullPath([Environment]::ProcessPath),
            [IO.Path]::GetFullPath($executor), [StringComparison]::OrdinalIgnoreCase) -or
        -not [string]::Equals([IO.Path]::GetFullPath($PSCommandPath),
            [IO.Path]::GetFullPath($callerPath), [StringComparison]::OrdinalIgnoreCase)) {
        throw 'DIAG_EXIT_TOPOLOGY'
    }
    Assert-DiagRegularPath -Path $callerPath
    Assert-DiagRegularPath -Path $fixturePath
    Set-Location -LiteralPath $root
    [Environment]::CurrentDirectory = [IO.Path]::GetFullPath($root)

    # Any existing file/directory/reparse entry at this exact public path is fatal.
    # Only FileNotFound is absence; denied access or other errors fail closed.
    $absent = $false
    try { $null = [IO.File]::GetAttributes($missingPath) }
    catch [IO.FileNotFoundException] { $absent = $true }
    if (-not $absent) { throw 'DIAG_EXIT_MISSING_PRESENT' }

    # Hold a read-only, no-write/no-delete sharing handle through the target call.
    $fixtureStream = [IO.FileStream]::new($fixturePath, [IO.FileMode]::Open,
        [IO.FileAccess]::Read, [IO.FileShare]::Read)
    if ($fixtureStream.Length -gt 4096) { throw 'DIAG_EXIT_SOURCE_SIZE' }
    $hashAlgorithm = [Security.Cryptography.SHA256]::Create()
    $actualHash = [Convert]::ToHexString($hashAlgorithm.ComputeHash($fixtureStream))
    if (-not [string]::Equals($actualHash, $FixtureSha256, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'DIAG_EXIT_PIN'
    }
    $fixtureStream.Position = 0
    $fixtureReader = [IO.StreamReader]::new($fixtureStream,
        [Text.UTF8Encoding]::new($false, $true), $false, 1024, $true)
    $fixtureSource = $fixtureReader.ReadToEnd()
    # Hash alone is insufficient: enforce the entire no-native topology as text.
    # CRLF is permitted; otherwise the complete source, including final LF, is exact.
    $expectedFixture = @'
# DIAG-EXIT-01: inert, fixed script-only topology. No native commands or output.
param(
    [Parameter(Mandatory)]
    [ValidateSet('Explicit0', 'Explicit2', 'Explicit4', 'Explicit7',
        'Stale7Explicit2', 'UnsetReturn', 'Stale0Return', 'Stale0Missing', 'Stale0Throw')]
    [string] $Mode
)
switch -Exact ($Mode) {
    'Explicit0'      { exit 0 }
    'Explicit2'      { exit 2 }
    'Explicit4'      { exit 4 }
    'Explicit7'      { exit 7 }
    'Stale7Explicit2' { exit 2 }
    'UnsetReturn'    { return }
    'Stale0Return'   { return }
    'Stale0Missing'  { return }
    'Stale0Throw'    { throw 'DIAG_EXIT_FIXED_THROW' }
}
'@
    if ($fixtureSource.Replace("`r`n", "`n") -cne ($expectedFixture.Replace("`r`n", "`n") + "`n")) {
        throw 'DIAG_EXIT_SOURCE'
    }

    switch -Exact ($Mode) {
        'Stale7Explicit2' { $global:LASTEXITCODE = 7 }
        'UnsetReturn' { Remove-Variable -Name LASTEXITCODE -Scope Global -ErrorAction SilentlyContinue }
        'Stale0Return' { $global:LASTEXITCODE = 0 }
        'Stale0Missing' { $global:LASTEXITCODE = 0 }
        'Stale0Throw' { $global:LASTEXITCODE = 0 }
    }
    $targetScript = $fixturePath
    if ($Mode -ceq 'Stale0Missing') { $targetScript = $missingPath }
    $invocations = 1
    $ErrorActionPreference = 'Stop'
    # Child .ps1 exit writes global LASTEXITCODE. Observe that exact global slot,
    # with no local/script shadow and no numeric/null/string coercion.
    $global:LASTEXITCODE = [object]::new()
    & $targetScript -Mode $Mode
    $observedExit = $global:LASTEXITCODE
    if ($null -ne $observedExit -and $observedExit.GetType() -eq [int] -and
        $observedExit -in @(0, 2, 4, 7)) {
        $forwarded = $observedExit
        $verified = $true
        $outcome = 'EXPLICIT_EXIT'
        $outer = $observedExit
    }
}
catch {
    # Never stringify exceptions, their types, arguments, private state or paths.
    $forwarded = $null
    $verified = $false
    $outcome = 'UNKNOWN'
    $outer = 91
}
finally {
    # Disposal cannot turn an uncertain observation into success.
    try {
        if ($null -ne $fixtureReader) { $fixtureReader.Dispose() }
        if ($null -ne $fixtureStream) { $fixtureStream.Dispose() }
        if ($null -ne $hashAlgorithm) { $hashAlgorithm.Dispose() }
    }
    catch {
        $forwarded = $null
        $verified = $false
        $outcome = 'UNKNOWN'
        $outer = 91
    }
}
# All interpolated values are fixed enums/integers. No exception formatting and
# no module/native invocation is needed to publish the five-key single-line JSON.
$verifiedJson = 'false'
$exitJson = 'null'
if ($verified) {
    $verifiedJson = 'true'
    $exitJson = $forwarded.ToString([Globalization.CultureInfo]::InvariantCulture)
}
[Console]::Out.WriteLine('{"mode":"' + $Mode + '","outcome":"' + $outcome +
    '","verified":' + $verifiedJson + ',"forwarded_exit":' + $exitJson +
    ',"target_invocations":' + $invocations + '}')
exit $outer
