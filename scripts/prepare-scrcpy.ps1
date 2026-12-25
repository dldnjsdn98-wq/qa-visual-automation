<#
.SYNOPSIS
Downloads the official Genymobile scrcpy-server JAR (Apache-2.0) into desktop/resources/scrcpy/scrcpy-server
and verifies its SHA-256 checksum so the backend can stream Android devices at 12-24 fps via H.264 WebCodecs.
#>
param(
    [string]$Version = "3.1",
    [string]$TargetDir = (Join-Path (Split-Path -Parent $PSScriptRoot) "desktop\resources\scrcpy"),
    [string]$ExpectedSha256 = "",
    [switch]$SkipHashCheck
)

$ErrorActionPreference = "Stop"

# Known official Genymobile scrcpy-server release SHA-256 digests.
$PinnedSha256 = @{
    "3.1" = "958f0944a62f23b1f33a16e9eb14844c1a04b882ca175a738c16d23cb22b86c0"
}

$expected = $ExpectedSha256.Trim().ToLowerInvariant()
if (-not $expected -and -not $SkipHashCheck) {
    if ($PinnedSha256.ContainsKey($Version)) {
        $expected = $PinnedSha256[$Version]
    } else {
        throw "No pinned SHA-256 for scrcpy-server v$Version. Pass -ExpectedSha256 <hex> (or -SkipHashCheck to bypass)."
    }
}

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
$dest = Join-Path $TargetDir "scrcpy-server"
$tmp = Join-Path $TargetDir ("scrcpy-server." + [guid]::NewGuid().ToString("N") + ".tmp")
$url = "https://github.com/Genymobile/scrcpy/releases/download/v$Version/scrcpy-server-v$Version"

Write-Host "Downloading scrcpy-server v$Version from $url ..."
try {
    Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
    $hash = (Get-FileHash -Path $tmp -Algorithm SHA256).Hash.ToLowerInvariant()
    Write-Host "SHA-256 : $hash"

    if ($expected -and ($hash -ne $expected)) {
        throw "SHA-256 mismatch: expected $expected, got $hash"
    }
    if ($expected) {
        Write-Host "SHA-256 verified against pinned digest for v$Version."
    }
    Move-Item -Force -Path $tmp -Destination $dest
    Write-Host "Saved to: $dest"
} finally {
    if (Test-Path $tmp) {
        Remove-Item -Force $tmp
    }
}

Write-Host "Done. Backend will auto-detect scrcpy-server (or set QA_SCRCPY_SERVER_PATH / QA_SCRCPY_SERVER_VERSION=$Version)."
