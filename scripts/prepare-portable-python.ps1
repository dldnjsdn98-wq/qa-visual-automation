#Requires -Version 5.1
<#
.SYNOPSIS
    Prepare a relocatable portable Python 3.12 runtime (python-build-standalone)
    for the all-in-one local desktop bundle (no system Python/venv dependency).

.DESCRIPTION
    Downloads (or takes an offline -ArchivePath) an official astral-sh/python-build-standalone
    archive (.tar.gz or .zip), optionally verifies its SHA256, extracts it into a fresh
    staging directory next to the target, and copies the `python/` runtime into
    desktop/resources/python/ (or -TargetDir). Afterwards python.exe must exist.

    Non-destructive: an existing non-empty target is left untouched unless -Force
    (which only overwrites files; nothing in the target is removed).

.EXAMPLE
    .\scripts\prepare-portable-python.ps1 -DryRun
    .\scripts\prepare-portable-python.ps1 -ArchivePath C:\Downloads\cpython-3.12.10+20250409-x86_64-pc-windows-msvc-install_only.tar.gz -ExpectedSha256 <hex>
#>
[CmdletBinding()]
param(
    [string]$TargetDir,
    [string]$ArchivePath,
    [string]$PythonVersion = '3.12.10',
    [string]$ReleaseTag = '20250409',
    [string]$Url,
    [string]$ExpectedSha256,
    [switch]$AllowUnverifiedDownload,
    [switch]$InstallDependencies,
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3.0

$Root = Split-Path -Parent $PSScriptRoot
if (-not $TargetDir) { $TargetDir = Join-Path $Root 'desktop\resources\python' }
$TargetDir = [System.IO.Path]::GetFullPath($TargetDir)
if (-not $Url) {
    $encodedTag = [System.Uri]::EscapeDataString($ReleaseTag)
    $Url = "https://github.com/astral-sh/python-build-standalone/releases/download/$encodedTag/cpython-$PythonVersion+$ReleaseTag-x86_64-pc-windows-msvc-install_only.tar.gz"
}

function Write-Step([string]$m) { Write-Host "[python-prepare] $m" -ForegroundColor Cyan }

function Test-ReparsePoint([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $item = Get-Item -LiteralPath $Path -Force
    return [bool]($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)
}

function Test-PortablePython([string]$Dir) {
    $exe = Join-Path $Dir 'python.exe'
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

function Expand-TarGzSafely([string]$TarGz, [string]$Dest) {
    $tar = Get-Command tar.exe -ErrorAction SilentlyContinue
    if (-not $tar) {
        throw "tar.exe is required to extract .tar.gz archives (or provide a .zip via -ArchivePath)."
    }
    $list = & $tar.Source -tzf $TarGz
    if ($LASTEXITCODE -ne 0) { throw "Failed to inspect archive: $TarGz" }
    $destFull = [System.IO.Path]::GetFullPath($Dest).TrimEnd('\') + '\'
    foreach ($entry in $list) {
        if ([string]::IsNullOrWhiteSpace($entry)) { continue }
        $normalized = $entry.TrimStart('.', '/', '\')
        if ([string]::IsNullOrWhiteSpace($normalized)) { continue }
        $out = [System.IO.Path]::GetFullPath((Join-Path $Dest $normalized))
        if (-not $out.StartsWith($destFull, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Tar entry escapes staging directory: $entry"
        }
    }
    & $tar.Source -xzf $TarGz -C $Dest
    if ($LASTEXITCODE -ne 0) { throw "tar extraction failed (exit $LASTEXITCODE)." }
}

if (Test-ReparsePoint $TargetDir) { throw "TargetDir must not be a symlink/junction: $TargetDir" }
if (Test-PortablePython $TargetDir) {
    if (-not $Force) {
        Write-Step "Portable Python already present at $TargetDir (use -Force to overwrite files)."
        exit 0
    }
} elseif ((Test-Path -LiteralPath $TargetDir) -and (Get-ChildItem -LiteralPath $TargetDir -Force | Select-Object -First 1) -and -not $Force) {
    throw "TargetDir exists, is not empty and has no valid python.exe: $TargetDir (pass -Force to overwrite without removing anything)"
}

$source = if ($ArchivePath) { [System.IO.Path]::GetFullPath($ArchivePath) } else { $Url }
if (-not $ArchivePath -and -not $ExpectedSha256 -and -not $AllowUnverifiedDownload) {
    throw "Refusing an unverified download. Pass -ExpectedSha256 <hex>, -ArchivePath for an offline archive, or -AllowUnverifiedDownload."
}
if ($ArchivePath -and -not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "ArchivePath not found: $source" }

$parent = Split-Path -Parent $TargetDir
$staging = Join-Path $parent (".python-staging-" + [guid]::NewGuid().ToString('N'))

if ($DryRun) {
    Write-Step "DRY RUN - nothing will be downloaded, extracted or written."
    Write-Step "Source        : $source"
    Write-Step "ExpectedSha256: $(if ($ExpectedSha256) { $ExpectedSha256 } else { '(none)' })"
    Write-Step "TargetDir     : $TargetDir"
    Write-Step "InstallDeps   : $InstallDependencies"
    exit 0
}

try {
    New-Item -ItemType Directory -Force -Path $staging | Out-Null
    $localArchive = $source
    if (-not $ArchivePath) {
        $localArchive = Join-Path $staging 'python-build-standalone.tar.gz'
        Write-Step "Downloading portable Python $PythonVersion ($ReleaseTag) from $Url"
        Invoke-WebRequest -Uri $Url -OutFile $localArchive -UseBasicParsing
    } else {
        Write-Step "Using offline archive $localArchive"
    }
    Assert-Sha256 $localArchive

    $extractDir = Join-Path $staging 'extracted'
    New-Item -ItemType Directory -Force -Path $extractDir | Out-Null
    if ($localArchive.ToLowerInvariant().EndsWith('.zip')) {
        Expand-ZipSafely $localArchive $extractDir
    } else {
        Expand-TarGzSafely $localArchive $extractDir
    }

    $pythonRoot = if (Test-PortablePython $extractDir) {
        $extractDir
    } elseif (Test-PortablePython (Join-Path $extractDir 'python')) {
        Join-Path $extractDir 'python'
    } else {
        throw "Extracted archive does not contain python.exe or python\python.exe"
    }

    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    Copy-Item -Path (Join-Path $pythonRoot '*') -Destination $TargetDir -Recurse -Force
    if (-not (Test-PortablePython $TargetDir)) {
        throw "Portable python.exe missing after copy in $TargetDir"
    }

    $targetExe = Join-Path $TargetDir 'python.exe'
    $verOut = & $targetExe --version 2>&1
    Write-Step "Staged portable Python: $verOut ($targetExe)"

    if ($InstallDependencies) {
        Write-Step "Installing project runtime dependencies into $TargetDir"
        & $targetExe -m pip install --no-warn-script-location $Root
        if ($LASTEXITCODE -ne 0) { throw "pip install failed (exit $LASTEXITCODE)." }
    }
} finally {
    if (Test-Path -LiteralPath $staging) {
        Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction SilentlyContinue
    }
}
