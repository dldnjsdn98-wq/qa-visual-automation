#Requires -Version 5.1
<#
.SYNOPSIS
    Stage the go-ios CLI (MIT, danielpaulus/go-ios) for the all-in-one local desktop bundle.

.DESCRIPTION
    Downloads (or takes an offline -ArchivePath) the official danielpaulus/go-ios Windows
    release zip, optionally verifies its SHA256, extracts it safely (zip-slip protected)
    into a fresh staging directory next to the target, and copies the directory holding
    ios.exe into desktop/resources/go-ios/ (or -TargetDir). Afterwards ios.exe must exist.

    go-ios is MIT licensed; keep its LICENSE file next to ios.exe when redistributing.

    Optional: iOS 17+ tunnels on Windows need wintun.dll (https://www.wintun.net/, the
    amd64 build) placed next to ios.exe (or in System32), and `ios tunnel start` must be
    run from an elevated PowerShell. This script never elevates and never installs drivers.

    Non-destructive: an existing non-empty target is left untouched unless -Force
    (which only overwrites files; nothing in the target is removed).

.EXAMPLE
    .\scripts\prepare-go-ios.ps1 -DryRun -AllowUnverifiedDownload
    .\scripts\prepare-go-ios.ps1 -ArchivePath C:\Downloads\go-ios-win.zip -ExpectedSha256 <hex>
#>
[CmdletBinding()]
param(
    [string]$TargetDir,
    [string]$ArchivePath,
    [string]$Version = 'v1.0.182',
    [string]$Url,
    [string]$ExpectedSha256,
    [switch]$AllowUnverifiedDownload,
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$Root = Split-Path -Parent $PSScriptRoot
if (-not $TargetDir) { $TargetDir = Join-Path $Root 'desktop\resources\go-ios' }
$TargetDir = [System.IO.Path]::GetFullPath($TargetDir)
if ($Version -notmatch '^v?\d+(\.\d+){1,3}$') { throw "Invalid -Version: $Version (expected e.g. v1.0.182)" }
if (-not $Url) {
    $encodedTag = [System.Uri]::EscapeDataString($Version)
    $Url = "https://github.com/danielpaulus/go-ios/releases/download/$encodedTag/go-ios-win.zip"
}
if (-not $ArchivePath -and $Url -notmatch '^https://') { throw "Refusing a non-HTTPS download URL: $Url" }

function Write-Step([string]$m) { Write-Host "[go-ios-prepare] $m" -ForegroundColor Cyan }

function Test-ReparsePoint([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $item = Get-Item -LiteralPath $Path -Force
    return [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
}

function Test-GoIos([string]$Dir) {
    $exe = Join-Path $Dir 'ios.exe'
    return (Test-Path -LiteralPath $exe -PathType Leaf) -and (-not (Test-ReparsePoint $exe))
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

function Find-GoIosRoot([string]$Dir) {
    if (Test-GoIos $Dir) { return $Dir }
    $match = Get-ChildItem -LiteralPath $Dir -Recurse -Force -Filter 'ios.exe' -File |
        Where-Object { -not ($_.Attributes -band [System.IO.FileAttributes]::ReparsePoint) } |
        Select-Object -First 1
    if ($match) { return $match.DirectoryName }
    return $null
}

if (Test-ReparsePoint $TargetDir) { throw "TargetDir must not be a symlink/junction: $TargetDir" }
if (Test-GoIos $TargetDir) {
    if (-not $Force) {
        Write-Step "go-ios already present at $TargetDir (use -Force to overwrite files)."
        exit 0
    }
} elseif ((Test-Path -LiteralPath $TargetDir) -and (Get-ChildItem -LiteralPath $TargetDir -Force | Select-Object -First 1) -and -not $Force) {
    throw "TargetDir exists, is not empty and has no valid ios.exe: $TargetDir (pass -Force to overwrite without removing anything)"
}

$source = if ($ArchivePath) { [System.IO.Path]::GetFullPath($ArchivePath) } else { $Url }
if (-not $ArchivePath -and -not $ExpectedSha256 -and -not $AllowUnverifiedDownload) {
    throw "Refusing an unverified download. Pass -ExpectedSha256 <hex>, -ArchivePath for an offline archive, or -AllowUnverifiedDownload."
}
if ($ArchivePath) {
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "ArchivePath not found: $source" }
    if (Test-ReparsePoint $source) { throw "ArchivePath must not be a symlink/reparse point: $source" }
    if (-not $source.ToLowerInvariant().EndsWith('.zip')) { throw "ArchivePath must be a .zip archive: $source" }
}

$parent = Split-Path -Parent $TargetDir
$staging = Join-Path $parent (".go-ios-staging-" + [guid]::NewGuid().ToString('N'))

if ($DryRun) {
    Write-Step "DRY RUN - nothing will be downloaded, extracted or written."
    Write-Step "Source        : $source"
    Write-Step "Version       : $Version"
    Write-Step "ExpectedSha256: $(if ($ExpectedSha256) { $ExpectedSha256 } else { '(none)' })"
    Write-Step "TargetDir     : $TargetDir"
    Write-Step "Optional      : place wintun.dll (amd64) next to ios.exe for iOS 17+ tunnels (elevated 'ios tunnel start')."
    exit 0
}

if (Test-ReparsePoint $parent) { throw "TargetDir parent must not be a symlink/junction: $parent" }

try {
    New-Item -ItemType Directory -Force -Path $staging | Out-Null
    $localArchive = $source
    if (-not $ArchivePath) {
        $localArchive = Join-Path $staging 'go-ios-win.zip'
        Write-Step "Downloading go-ios $Version from $Url"
        Invoke-WebRequest -Uri $Url -OutFile $localArchive -UseBasicParsing
    } else {
        Write-Step "Using offline archive $localArchive"
    }
    Assert-Sha256 $localArchive

    $extractDir = Join-Path $staging 'extracted'
    New-Item -ItemType Directory -Force -Path $extractDir | Out-Null
    Expand-ZipSafely $localArchive $extractDir

    $goIosRoot = Find-GoIosRoot $extractDir
    if (-not $goIosRoot) { throw "Extracted archive does not contain ios.exe" }

    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    if (Test-ReparsePoint $TargetDir) { throw "TargetDir must not be a symlink/junction: $TargetDir" }
    Copy-Item -Path (Join-Path $goIosRoot '*') -Destination $TargetDir -Recurse -Force
    if (-not (Test-GoIos $TargetDir)) {
        throw "ios.exe missing after copy in $TargetDir"
    }

    $targetExe = Join-Path $TargetDir 'ios.exe'
    $verOut = & $targetExe version 2>&1 | Select-Object -First 1
    Write-Step "Staged go-ios: $verOut ($targetExe)"
    Write-Step "SHA256(ios.exe): $(Get-Sha256 $targetExe)"

    $wintun = Join-Path $TargetDir 'wintun.dll'
    if ((Test-Path -LiteralPath $wintun -PathType Leaf) -and -not (Test-ReparsePoint $wintun)) {
        Write-Step "wintun.dll present: $wintun"
    } else {
        Write-Step "Optional: for iOS 17+ on Windows, copy wintun.dll (amd64, https://www.wintun.net/) to $TargetDir"
        Write-Step "          then run from an elevated PowerShell: & `"$targetExe`" tunnel start"
    }
} finally {
    if (Test-Path -LiteralPath $staging) {
        Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction SilentlyContinue
    }
}
