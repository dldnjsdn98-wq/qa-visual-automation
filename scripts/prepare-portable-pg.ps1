<#
.SYNOPSIS
    Prepare portable PostgreSQL 17 Windows binaries for the all-in-one local app (no Docker).

.DESCRIPTION
    Downloads (or takes an offline -ZipPath) the official PostgreSQL 17 Windows x64
    "binaries" zip, optionally verifies its SHA256, extracts it into a fresh staging
    directory next to the target, and copies the `pgsql` tree into
    desktop/resources/postgres/ (or -TargetDir). Afterwards bin/initdb.exe,
    bin/pg_ctl.exe and bin/postgres.exe must exist.

    Non-destructive: an existing non-empty target is left untouched unless -Force
    (which only overwrites files; nothing in the target is removed). The only thing
    the script ever removes is the uniquely named staging directory it created itself.
    Zip entries escaping the staging directory are rejected.

.EXAMPLE
    .\scripts\prepare-portable-pg.ps1 -ZipPath C:\Downloads\postgresql-17.6-1-windows-x64-binaries.zip -ExpectedSha256 <hex>

.EXAMPLE
    .\scripts\prepare-portable-pg.ps1 -Version 17.6-1 -ExpectedSha256 <hex> -DryRun
#>
[CmdletBinding()]
param(
    [string]$TargetDir,
    [string]$ZipPath,
    [string]$Version = '17.6-1',
    [string]$Url,
    [string]$ExpectedSha256,
    [switch]$AllowUnverifiedDownload,
    [switch]$Force,
    [switch]$SkipVersionCheck,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$Root = Split-Path -Parent $PSScriptRoot
if (-not $TargetDir) { $TargetDir = Join-Path $Root 'desktop\resources\postgres' }
$TargetDir = [System.IO.Path]::GetFullPath($TargetDir)
if (-not $Url) { $Url = "https://get.enterprisedb.com/postgresql/postgresql-$Version-windows-x64-binaries.zip" }
$RequiredBins = @('initdb.exe', 'pg_ctl.exe', 'postgres.exe')

function Write-Step([string]$m) { Write-Host "[pg-prepare] $m" -ForegroundColor Cyan }

function Test-ReparsePoint([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $item = Get-Item -LiteralPath $Path -Force
    return [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
}

function Test-PgBin([string]$Dir) {
    foreach ($b in $RequiredBins) {
        $p = Join-Path $Dir "bin\$b"
        if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { return $false }
        if (Test-ReparsePoint $p) { return $false }
    }
    return $true
}

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Assert-Sha256([string]$Path) {
    if (-not $ExpectedSha256) { return }
    $actual = Get-Sha256 $Path
    if ($actual -ne $ExpectedSha256.Trim().ToLowerInvariant()) {
        throw "SHA256 mismatch for ${Path}: expected $ExpectedSha256, got $actual"
    }
    Write-Step "SHA256 verified: $actual"
}

function Expand-ZipSafely([string]$Zip, [string]$Dest) {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $destFull = [System.IO.Path]::GetFullPath($Dest).TrimEnd('\') + '\'
    $archive = [System.IO.Compression.ZipFile]::OpenRead($Zip)
    try {
        foreach ($entry in $archive.Entries) {
            $out = [System.IO.Path]::GetFullPath((Join-Path $Dest $entry.FullName))
            if (-not $out.StartsWith($destFull, [System.StringComparison]::OrdinalIgnoreCase)) {
                throw "Zip entry escapes staging directory: $($entry.FullName)"
            }
            if ($entry.FullName.EndsWith('/') -or $entry.FullName.EndsWith('\')) {
                New-Item -ItemType Directory -Force -Path $out | Out-Null
                continue
            }
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $out) | Out-Null
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $out, $false)
        }
    } finally {
        $archive.Dispose()
    }
}

# --- preflight ---------------------------------------------------------------
if (Test-ReparsePoint $TargetDir) { throw "TargetDir must not be a symlink/junction: $TargetDir" }
if (Test-PgBin $TargetDir) {
    if (-not $Force) {
        Write-Step "Portable PostgreSQL already present at $TargetDir (use -Force to overwrite files)."
        exit 0
    }
} elseif ((Test-Path -LiteralPath $TargetDir) -and (Get-ChildItem -LiteralPath $TargetDir -Force | Select-Object -First 1) -and -not $Force) {
    throw "TargetDir exists, is not empty and has no valid PostgreSQL bin: $TargetDir (inspect it, or pass -Force to overwrite files without removing anything)"
}

$source = if ($ZipPath) { [System.IO.Path]::GetFullPath($ZipPath) } else { $Url }
if (-not $ZipPath -and -not $ExpectedSha256 -and -not $AllowUnverifiedDownload) {
    throw "Refusing an unverified download. Pass -ExpectedSha256 <hex> (recommended), -ZipPath for an offline verified zip, or -AllowUnverifiedDownload."
}
if ($ZipPath -and -not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "ZipPath not found: $source" }

$parent = Split-Path -Parent $TargetDir
$staging = Join-Path $parent (".postgres-staging-" + [guid]::NewGuid().ToString('N'))

if ($DryRun) {
    Write-Step "DRY RUN - nothing will be downloaded, extracted or written."
    Write-Step "Source        : $source"
    Write-Step "ExpectedSha256: $(if ($ExpectedSha256) { $ExpectedSha256 } else { '(none)' })"
    Write-Step "Staging dir   : $staging"
    Write-Step "Target dir    : $TargetDir"
    Write-Step "Required bins : $($RequiredBins -join ', ')"
    if ($ZipPath) { Write-Step "Zip SHA256    : $(Get-Sha256 $source)" }
    exit 0
}

# --- staging -------------------------------------------------------------------
New-Item -ItemType Directory -Force -Path $parent | Out-Null
New-Item -ItemType Directory -Path $staging | Out-Null
try {
    if ($ZipPath) {
        $zip = $source
    } else {
        $zip = Join-Path $staging 'postgresql-binaries.zip'
        Write-Step "Downloading $Url"
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $Url -OutFile $zip -UseBasicParsing
        if (-not $ExpectedSha256) { Write-Warning "Download not hash-verified (-AllowUnverifiedDownload). SHA256: $(Get-Sha256 $zip)" }
    }
    Assert-Sha256 $zip

    $extract = Join-Path $staging 'extract'
    New-Item -ItemType Directory -Path $extract | Out-Null
    Write-Step "Extracting into staging $extract"
    Expand-ZipSafely $zip $extract

    $pgRoot = Join-Path $extract 'pgsql'
    if (-not (Test-Path -LiteralPath $pgRoot -PathType Container)) { $pgRoot = $extract }
    if (-not (Test-PgBin $pgRoot)) { throw "Archive does not contain bin\$($RequiredBins -join ', bin\')" }

    if (-not $SkipVersionCheck) {
        $ver = & (Join-Path $pgRoot 'bin\initdb.exe') --version
        if ($LASTEXITCODE -ne 0) { throw "initdb.exe --version failed (exit $LASTEXITCODE); a Visual C++ runtime may be missing" }
        if ($ver -notmatch '\b17\.') { throw "Expected PostgreSQL 17, got: $ver" }
        Write-Step "Version: $ver"
    }

    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    # Only the runtime trees are needed (skip pgAdmin 4 / StackBuilder / docs).
    foreach ($sub in @('bin', 'lib', 'share')) {
        $src = Join-Path $pgRoot $sub
        if (-not (Test-Path -LiteralPath $src -PathType Container)) {
            if ($sub -eq 'bin') { throw "Archive has no bin directory" }
            continue
        }
        $dst = Join-Path $TargetDir $sub
        New-Item -ItemType Directory -Force -Path $dst | Out-Null
        Write-Step "Copying $sub into $dst"
        Copy-Item -Path (Join-Path $src '*') -Destination $dst -Recurse -Force
    }

    if (-not (Test-PgBin $TargetDir)) { throw "Verification failed: required binaries missing under $TargetDir\bin" }
    Write-Step "OK: portable PostgreSQL ready at $TargetDir"
    Write-Step "The all-in-one backend auto-detects $TargetDir\bin (or set QA_PG_BIN_DIR)."
} finally {
    # Remove only the uniquely named staging directory created above.
    if ((Test-Path -LiteralPath $staging) -and ((Split-Path -Leaf $staging) -like '.postgres-staging-*')) {
        Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction SilentlyContinue
    }
}
