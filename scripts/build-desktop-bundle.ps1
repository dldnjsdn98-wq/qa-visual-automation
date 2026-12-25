#Requires -Version 5.1
<#
.SYNOPSIS
  Stages the all-in-one desktop bundle inputs consumed by desktop/electron-builder.json.

.DESCRIPTION
  Builds (optionally) the Next.js standalone frontend and the Electron main/preload
  bundles, then stages frontend / backend / runtime trees plus bundle-manifest.json
  under -StageDir. Non-destructive: never deletes anything; files are overwritten with
  Copy-Item -Force. Stale files from earlier stagings are NOT removed.

.EXAMPLE
  .\scripts\build-desktop-bundle.ps1 -DryRun
  .\scripts\build-desktop-bundle.ps1 -IncludePortablePg
#>
[CmdletBinding()]
param(
    [string]$StageDir,
    [switch]$SkipFrontendBuild,
    [switch]$SkipDesktopBuild,
    [switch]$IncludePortablePg,
    [switch]$IncludePortablePython,
    [switch]$IncludeAdb,
    [switch]$IncludeGoIos,
    [switch]$IncludeScrcpy,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ([string]::IsNullOrWhiteSpace($StageDir)) {
    $StageDir = Join-Path $RepoRoot 'build\bundle-stage'
} elseif (-not [IO.Path]::IsPathRooted($StageDir)) {
    $StageDir = Join-Path $RepoRoot $StageDir
}
$StageDir = [IO.Path]::GetFullPath($StageDir).TrimEnd('\')

$FrontendDir = Join-Path $RepoRoot 'frontend'
$DesktopDir  = Join-Path $RepoRoot 'desktop'
$PgSource     = Join-Path $DesktopDir 'resources\postgres'
$PythonSource = Join-Path $DesktopDir 'resources\python'
$AdbSource    = Join-Path $DesktopDir 'resources\adb'
$GoIosSource  = Join-Path $DesktopDir 'resources\go-ios'
$ScrcpySource = Join-Path $DesktopDir 'resources\scrcpy'
$StageFrontend = Join-Path $StageDir 'frontend'
$StageBackend  = Join-Path $StageDir 'backend'
$StageRuntime  = Join-Path $StageDir 'runtime'
$ManifestPath  = Join-Path $StageDir 'bundle-manifest.json'
$NoticesPath   = Join-Path $StageDir 'THIRD_PARTY_NOTICES.txt'

$BackendDirs  = @('backend', 'agent', 'worker', 'shared')
$BackendFiles = @('alembic.ini', 'pyproject.toml')
$ExcludeDirNames  = @('__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache')
$ExcludeFilePatterns = @('*.pyc', '*.pyo', '.env', '.env.*')
$DesktopArtifacts = @('dist\main\app.cjs', 'dist\main\runtime-supervisor.cjs', 'dist\preload\app.cjs')

function Write-Step([string]$Message) { Write-Host "[bundle] $Message" }

# Safety: the stage dir must not be the repo root, an ancestor of it, or inside a staged source.
$repoWithSep = $RepoRoot.TrimEnd('\') + '\'
$stageWithSep = $StageDir + '\'
if ($repoWithSep.StartsWith($stageWithSep, [StringComparison]::OrdinalIgnoreCase)) {
    throw "StageDir '$StageDir' must not be the repository root or one of its ancestors."
}
foreach ($src in @($BackendDirs + @('frontend', 'desktop'))) {
    $srcWithSep = (Join-Path $RepoRoot $src) + '\'
    if ($stageWithSep.StartsWith($srcWithSep, [StringComparison]::OrdinalIgnoreCase)) {
        throw "StageDir '$StageDir' must not be inside staged source '$src'."
    }
}

function Test-Excluded([string]$RelativePath) {
    $parts = $RelativePath -split '[\\/]'
    for ($i = 0; $i -lt $parts.Count - 1; $i++) {
        if ($ExcludeDirNames -contains $parts[$i]) { return $true }
    }
    $leaf = $parts[-1]
    foreach ($pattern in $ExcludeFilePatterns) {
        if ($leaf -like $pattern) { return $true }
    }
    return $false
}

function Copy-Tree([string]$Source, [string]$Destination, [switch]$NoExclude) {
    $Source = [IO.Path]::GetFullPath($Source).TrimEnd('\')
    $count = 0
    foreach ($file in Get-ChildItem -LiteralPath $Source -Recurse -File -Force) {
        $relative = $file.FullName.Substring($Source.Length + 1)
        if (-not $NoExclude -and (Test-Excluded $relative)) { continue }
        $target = Join-Path $Destination $relative
        $targetDir = Split-Path -Parent $target
        if (-not (Test-Path -LiteralPath $targetDir)) {
            New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
        }
        Copy-Item -LiteralPath $file.FullName -Destination $target -Force
        $count++
    }
    Write-Step "  copied $count file(s): $Source -> $Destination"
}

function Initialize-Npm {
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
        $fallback = 'C:\Program Files\nodejs'
        if (Test-Path -LiteralPath (Join-Path $fallback 'npm.cmd')) {
            $env:PATH = "$fallback;$env:PATH"
            Write-Step "npm.cmd not on PATH; using fallback $fallback"
        } else {
            throw "npm.cmd not found on PATH or in $fallback."
        }
    }
}

function Invoke-NpmScript([string]$WorkingDir, [string]$ScriptName) {
    Initialize-Npm
    Write-Step "npm.cmd run $ScriptName  (in $WorkingDir)"
    Push-Location -LiteralPath $WorkingDir
    try {
        & npm.cmd run $ScriptName
        if ($LASTEXITCODE -ne 0) { throw "npm.cmd run $ScriptName failed in $WorkingDir (exit $LASTEXITCODE)." }
    } finally {
        Pop-Location
    }
}

function Get-Sha256([string]$Path) { (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

$standaloneDir = Join-Path $FrontendDir '.next\standalone'
$staticDir     = Join-Path $FrontendDir '.next\static'
$publicDir     = Join-Path $FrontendDir 'public'

if ($DryRun) {
    Write-Step 'DRY RUN - nothing will be built or written.'
    Write-Step "RepoRoot : $RepoRoot"
    Write-Step "StageDir : $StageDir"
    $n = 1
    if ($SkipFrontendBuild) { Write-Step "$n. (skip) frontend build" } else { Write-Step "$n. npm.cmd run build in $FrontendDir" }; $n++
    Write-Step "$n. verify $standaloneDir\server.js"; $n++
    if ($SkipDesktopBuild) { Write-Step "$n. (skip) desktop build" } else { Write-Step "$n. npm.cmd run build:app in $DesktopDir" }; $n++
    Write-Step "$n. verify $(($DesktopArtifacts | ForEach-Object { "desktop\$_" }) -join ', ')"; $n++
    Write-Step "$n. stage frontend: $standaloneDir -> $StageFrontend (+ .next\static, public if present)"; $n++
    Write-Step "$n. stage backend : $(($BackendDirs + $BackendFiles) -join ', ') -> $StageBackend (excluding $($ExcludeDirNames -join ', '), $($ExcludeFilePatterns -join ', '))"; $n++
    if ($IncludePortablePg) {
        $pgState = if (Test-Path -LiteralPath $PgSource) { 'present' } else { 'MISSING - would warn and skip' }
        Write-Step "$n. stage runtime : $PgSource -> $StageRuntime\postgres ($pgState)"
    } else {
        Write-Step "$n. stage runtime : create empty $StageRuntime (portable PG not requested)"
    }
    $n++
    if ($IncludePortablePython) {
        $pyState = if (Test-Path -LiteralPath $PythonSource) { 'present' } else { 'MISSING - would warn and skip' }
        Write-Step "$n. stage python  : $PythonSource -> $StageRuntime\python ($pyState)"; $n++
    }
    if ($IncludeAdb) {
        $adbState = if (Test-Path -LiteralPath $AdbSource) { 'present' } else { 'check local WinGet/SDK fallback' }
        Write-Step "$n. stage adb     : $AdbSource -> $StageRuntime\adb ($adbState)"; $n++
    }
    if ($IncludeGoIos) {
        $iosState = if (Test-Path -LiteralPath $GoIosSource) { 'present' } else { 'MISSING - would warn and skip' }
        Write-Step "$n. stage go-ios  : $GoIosSource -> $StageRuntime\go-ios ($iosState)"; $n++
    }
    if ($IncludeScrcpy) {
        $scrcpyState = if (Test-Path -LiteralPath $ScrcpySource) { 'present' } else { 'MISSING - would warn and skip' }
        Write-Step "$n. stage scrcpy  : $ScrcpySource -> $StageRuntime\scrcpy ($scrcpyState)"; $n++
    }
    Write-Step "$n. write $NoticesPath and $ManifestPath"
    Write-Step 'DRY RUN complete.'
    exit 0
}

# 1. Frontend build
if (-not $SkipFrontendBuild) { Invoke-NpmScript $FrontendDir 'build' }
if (-not (Test-Path -LiteralPath (Join-Path $standaloneDir 'server.js'))) {
    throw "Missing $standaloneDir\server.js. Ensure next.config output is 'standalone' and the frontend build succeeded."
}

# 2. Desktop build
if (-not $SkipDesktopBuild) { Invoke-NpmScript $DesktopDir 'build:app' }
foreach ($artifact in $DesktopArtifacts) {
    $p = Join-Path $DesktopDir $artifact
    if (-not (Test-Path -LiteralPath $p)) { throw "Missing desktop artifact: $p" }
}

# 3. Staging
New-Item -ItemType Directory -Path $StageDir -Force | Out-Null
$components = New-Object System.Collections.Generic.List[string]

Write-Step 'Staging frontend (Next.js standalone)'
Copy-Tree $standaloneDir $StageFrontend -NoExclude
if (Test-Path -LiteralPath $staticDir) { Copy-Tree $staticDir (Join-Path $StageFrontend '.next\static') -NoExclude }
if (Test-Path -LiteralPath $publicDir) { Copy-Tree $publicDir (Join-Path $StageFrontend 'public') -NoExclude }
$components.Add('frontend')

Write-Step 'Staging backend (Python sources)'
New-Item -ItemType Directory -Path $StageBackend -Force | Out-Null
foreach ($dir in $BackendDirs) {
    $src = Join-Path $RepoRoot $dir
    if (Test-Path -LiteralPath $src) {
        Copy-Tree $src (Join-Path $StageBackend $dir)
        $components.Add("backend/$dir")
    } else {
        Write-Warning "Backend source directory not found, skipped: $src"
    }
}
foreach ($file in $BackendFiles) {
    $src = Join-Path $RepoRoot $file
    if (Test-Path -LiteralPath $src) {
        Copy-Item -LiteralPath $src -Destination (Join-Path $StageBackend $file) -Force
        $components.Add("backend/$file")
    } else {
        Write-Warning "Backend file not found, skipped: $src"
    }
}

Write-Step 'Staging runtime'
New-Item -ItemType Directory -Path $StageRuntime -Force | Out-Null
if ($IncludePortablePg) {
    if (Test-Path -LiteralPath $PgSource) {
        Copy-Tree $PgSource (Join-Path $StageRuntime 'postgres') -NoExclude
        $components.Add('runtime/postgres')
    } else {
        Write-Warning "Portable PostgreSQL not found at $PgSource (run scripts/prepare-portable-pg.ps1); runtime/postgres not staged."
    }
}
if ($IncludePortablePython) {
    if (Test-Path -LiteralPath $PythonSource) {
        Copy-Tree $PythonSource (Join-Path $StageRuntime 'python')
        $components.Add('runtime/python')
    } else {
        Write-Warning "Portable Python not found at $PythonSource (run scripts/prepare-portable-python.ps1); runtime/python not staged."
    }
}
if ($IncludeAdb) {
    $resolvedAdbDir = $null
    if (Test-Path -LiteralPath (Join-Path $AdbSource 'adb.exe')) {
        $resolvedAdbDir = $AdbSource
    } elseif ($env:LOCALAPPDATA) {
        $winget = Get-ChildItem -Path (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages\Google.PlatformTools*\platform-tools') -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($winget -and (Test-Path -LiteralPath (Join-Path $winget.FullName 'adb.exe'))) {
            $resolvedAdbDir = $winget.FullName
        } else {
            $sdkDir = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools'
            if (Test-Path -LiteralPath (Join-Path $sdkDir 'adb.exe')) { $resolvedAdbDir = $sdkDir }
        }
    }
    if ($resolvedAdbDir) {
        $dstAdb = Join-Path $StageRuntime 'adb'
        New-Item -ItemType Directory -Path $dstAdb -Force | Out-Null
        foreach ($adbFile in @('adb.exe', 'AdbWinApi.dll', 'AdbWinUsbApi.dll', 'NOTICE.txt')) {
            $srcFile = Join-Path $resolvedAdbDir $adbFile
            if (Test-Path -LiteralPath $srcFile -PathType Leaf) {
                Copy-Item -LiteralPath $srcFile -Destination (Join-Path $dstAdb $adbFile) -Force
            }
        }
        $components.Add('runtime/adb')
    } else {
        Write-Warning "ADB binaries not found at $AdbSource or local SDK/WinGet; runtime/adb not staged."
    }
}
if ($IncludeGoIos) {
    if (Test-Path -LiteralPath $GoIosSource) {
        Copy-Tree $GoIosSource (Join-Path $StageRuntime 'go-ios') -NoExclude
        $components.Add('runtime/go-ios')
    } else {
        Write-Warning "go-ios binaries not found at $GoIosSource; runtime/go-ios not staged."
    }
}
if ($IncludeScrcpy) {
    if (Test-Path -LiteralPath $ScrcpySource) {
        Copy-Tree $ScrcpySource (Join-Path $StageRuntime 'scrcpy') -NoExclude
        $components.Add('runtime/scrcpy')
    } else {
        Write-Warning "scrcpy-server not found at $ScrcpySource (run scripts/prepare-scrcpy.ps1); runtime/scrcpy not staged."
    }
}

$noticesContent = @(
    'QA Visual Automation - Third-Party Software Notices',
    '====================================================',
    '',
    'This local distribution may bundle the following permissive open-source components:',
    '- Electron (electron/electron) - MIT License',
    '- Next.js / React (vercel/next.js, facebook/react) - MIT License',
    '- FastAPI / Starlette / Pydantic / Uvicorn - MIT / BSD-3-Clause',
    '- PaddleOCR / PaddlePaddle / OpenCV / RapidFuzz - Apache-2.0 / MIT',
    '- Portable Python (astral-sh/python-build-standalone) - PSF / BSD',
    '- Portable PostgreSQL (postgresql-binaries) - PostgreSQL / MIT / Apache-2.0',
    '- Android Platform Tools (adb) - Apache-2.0 (when bundled with -IncludeAdb)',
    '- go-ios (danielpaulus/go-ios) - MIT License (when bundled with -IncludeGoIos)',
    '- scrcpy-server (Genymobile/scrcpy) - Apache-2.0 (when bundled with -IncludeScrcpy)',
    ''
) -join "`r`n"
[IO.File]::WriteAllText($NoticesPath, $noticesContent, (New-Object Text.UTF8Encoding($false)))
$components.Add('THIRD_PARTY_NOTICES.txt')

$desktopPkg = Get-Content -LiteralPath (Join-Path $DesktopDir 'package.json') -Raw | ConvertFrom-Json
$manifest = [ordered]@{
    version    = [string]$desktopPkg.version
    built_at   = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    components = @($components)
    sha256     = [ordered]@{
        'dist/main/app.cjs'    = Get-Sha256 (Join-Path $DesktopDir 'dist\main\app.cjs')
        'dist/preload/app.cjs' = Get-Sha256 (Join-Path $DesktopDir 'dist\preload\app.cjs')
    }
}
[IO.File]::WriteAllText($ManifestPath, ($manifest | ConvertTo-Json -Depth 5), (New-Object Text.UTF8Encoding($false)))
Write-Step "Wrote $ManifestPath"

# 4. Next steps
Write-Step 'Staging complete. Next step (config paths resolve relative to desktop/):'
Write-Host '  cd desktop'
Write-Host '  npx electron-builder --config electron-builder.json --win portable'
Write-Host '  (equivalent from repo root: npx electron-builder --projectDir desktop --config electron-builder.json --win portable)'
