<#
.SYNOPSIS
    QA Visual Automation local launcher (1-click friendly).

.DESCRIPTION
    Three ways to run locally:
      * All-in-one managed desktop (default when Electron is installed and neither -WebOnly,
        -NoDb, nor -ExternalStack is given, or force with -ManagedDesktop): Electron supervises
        embedded/external DB + backend + Next standalone server.
      * Instant Live Web mode (-NoDb / -LiveOnly, or automatic fallback in -WebOnly when Docker
        PostgreSQL is not running): zero Docker required — launches FastAPI (--no-worker) + Next
        server and opens the browser straight to #/live (Live QA, Scenarios, Macro Recording).
      * External/dev full stack (-WebOnly / -ExternalStack with Docker Postgres on 5433):
        starts Postgres + alembic + backend + OCR worker + Next server, then browser or Electron.

.EXAMPLE
    .\scripts\start-app.ps1                       # managed all-in-one desktop
    .\scripts\start-app.ps1 -WebOnly -NoDb        # instant zero-Docker Live QA in browser
    .\scripts\start-app.ps1 -WebOnly              # browser mode (auto-falls back to NoDb if Docker off)
    .\scripts\start-app.ps1 -WebOnly -NoDb -StartIosTunnel  # also prompt UAC for iOS 17+ Wintun tunnel
    .\scripts\start-app.ps1 -DryRun               # pre-flight & plan check without launching servers
#>
[CmdletBinding()]
param(
    [switch]$WebOnly,
    [Alias('LiveOnly')]
    [switch]$NoDb,
    [switch]$WithDemoGame,
    [switch]$SkipBuild,
    [switch]$Rebuild,
    [switch]$StartIosTunnel,
    [switch]$NoBrowser,
    [switch]$DryRun,
    [int]$ApiPort = 8001,
    [int]$WebPort = 3001,
    [int]$DemoPort = 4173,
    [ValidateSet('auto', 'live', 'dashboard', 'scenarios', 'diagnostics')]
    [string]$StartPage = 'auto',
    [switch]$ManagedDesktop,
    [switch]$ExternalStack,
    [ValidateSet('auto', 'embedded', 'external')]
    [string]$DbMode = 'auto',
    [string]$AppDataDir
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Python = Join-Path $Root '.venv\Scripts\python.exe'
$Frontend = Join-Path $Root 'frontend'
$Desktop = Join-Path $Root 'desktop'
$Spawned = New-Object System.Collections.Generic.List[System.Diagnostics.Process]

function Write-Step([string]$m) { Write-Host "[QA] $m" -ForegroundColor Cyan }
function Write-Ok([string]$m)   { Write-Host "[QA] $m" -ForegroundColor Green }
function Write-Warn([string]$m) { Write-Host "[QA] $m" -ForegroundColor Yellow }

# Node/npm may be installed but not yet on PATH (fresh shell after install).
$NodeDir = 'C:\Program Files\nodejs'
if (((-not (Get-Command node -ErrorAction SilentlyContinue)) -or (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue))) -and
    (Test-Path (Join-Path $NodeDir 'node.exe'))) {
    $env:PATH = "$NodeDir;$env:PATH"
}

function Test-Port([int]$Port) {
    $c = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $c.BeginConnect('127.0.0.1', $Port, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne(500) -and $c.Connected) { return $true }
        return $false
    } catch { return $false } finally { $c.Close() }
}

function Resolve-FreePort([int]$Preferred, [int]$MaxProbe = 10) {
    for ($p = $Preferred; $p -le ($Preferred + $MaxProbe); $p++) {
        if (-not (Test-Port $p)) { return $p }
    }
    return -1
}

function Wait-Port([int]$Port, [int]$TimeoutSec = 30) {
    $end = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $end) {
        if (Test-Port $Port) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Wait-Http([string]$Url, [int]$TimeoutSec = 30, $Proc = $null) {
    $end = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $end) {
        if ($Proc -and $Proc.HasExited) { throw "Process exited early (code $($Proc.ExitCode)) while waiting for $Url" }
        try {
            $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            if ($r.StatusCode -eq 200) { return }
        } catch { }
        Start-Sleep -Milliseconds 500
    }
    throw "Timed out after ${TimeoutSec}s waiting for $Url"
}

function Start-Child([string]$File, [string[]]$ArgList, [string]$WorkDir) {
    $p = Start-Process -FilePath $File -ArgumentList $ArgList -WorkingDirectory $WorkDir -PassThru -NoNewWindow
    $Spawned.Add($p)
    return $p
}

function Stop-Tree([System.Diagnostics.Process]$P) {
    if (-not $P) { return }
    try {
        if (-not $P.HasExited) { & taskkill.exe /PID $P.Id /T /F | Out-Null }
    } catch { }
}

function Ensure-EnvFile {
    $envPath = Join-Path $Root '.env'
    $setupScript = Join-Path $PSScriptRoot 'setup-env.ps1'
    if ((-not (Test-Path -LiteralPath $envPath)) -and (Test-Path -LiteralPath $setupScript)) {
        Write-Step '.env 파일이 없어 기본 설정을 자동 생성합니다 (scripts\setup-env.ps1)...'
        if (-not $DryRun) {
            & $setupScript
        }
    }
}

function Test-FrontendNeedsBuild {
    if ($SkipBuild) { return $false }
    if ($Rebuild) { return $true }

    $buildId = Join-Path $Frontend '.next\BUILD_ID'
    $server = Join-Path $Frontend '.next\standalone\server.js'
    if ((-not (Test-Path -LiteralPath $buildId)) -or (-not (Test-Path -LiteralPath $server))) {
        return $true
    }

    # Rebuild if the baked NEXT_PUBLIC_API_BASE_URL port changed.
    $portStamp = Join-Path $Frontend '.next\.qa-api-port'
    if (Test-Path -LiteralPath $portStamp) {
        $savedPort = (Get-Content -LiteralPath $portStamp -Raw).Trim()
        if ($savedPort -and ($savedPort -ne "$ApiPort")) {
            Write-Step "프론트엔드 API 포트 변경 감지 ($savedPort -> $ApiPort) — 다시 빌드합니다."
            return $true
        }
    } elseif ($ApiPort -ne 8001) {
        Write-Step "기본 포트(8001)가 아닌 API 포트($ApiPort) 지정 — 프론트엔드를 다시 빌드합니다."
        return $true
    }

    # Rebuild automatically when frontend source files are newer than the last build.
    $buildTime = (Get-Item -LiteralPath $buildId).LastWriteTimeUtc
    $watchTargets = @(
        (Join-Path $Frontend 'app'),
        (Join-Path $Frontend 'components'),
        (Join-Path $Frontend 'lib'),
        (Join-Path $Frontend 'next.config.ts'),
        (Join-Path $Frontend 'package.json')
    )
    foreach ($target in $watchTargets) {
        if (-not (Test-Path -LiteralPath $target)) { continue }
        $item = Get-Item -LiteralPath $target
        if ($item.PSIsContainer) {
            $newer = Get-ChildItem -LiteralPath $target -Recurse -File -ErrorAction SilentlyContinue |
                Where-Object { $_.LastWriteTimeUtc -gt $buildTime } |
                Select-Object -First 1
            if ($newer) {
                Write-Step "프론트엔드 소스 변경 감지 ($($newer.Name)) — 최신 UI로 다시 빌드합니다."
                return $true
            }
        } elseif ($item.LastWriteTimeUtc -gt $buildTime) {
            Write-Step "프론트엔드 설정 변경 감지 ($($item.Name)) — 최신 UI로 다시 빌드합니다."
            return $true
        }
    }
    return $false
}

function Invoke-FrontendBuild {
    if (-not (Test-Path -LiteralPath (Join-Path $Frontend 'node_modules'))) {
        throw "frontend\node_modules가 없습니다. 먼저 'cd frontend; npm install'을 실행해 주세요."
    }
    Write-Step "프론트엔드 빌드 중 (API: http://127.0.0.1:$ApiPort)..."
    $env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:$ApiPort"
    Push-Location $Frontend
    try {
        & npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw 'frontend build failed' }
        $stampDir = Join-Path $Frontend '.next'
        if (Test-Path -LiteralPath $stampDir) {
            [IO.File]::WriteAllText((Join-Path $stampDir '.qa-api-port'), "$ApiPort")
        }
    } finally { Pop-Location }
}

function Ensure-DesktopBuild {
    $required = @('dist\main\app.cjs', 'dist\main\runtime-supervisor.cjs', 'dist\preload\app.cjs')
    $missing = @($required | Where-Object { -not (Test-Path (Join-Path $Desktop $_)) })
    if ($missing.Count -eq 0) { return }
    Write-Step "데스크톱 셸 빌드 중 (누락: $($missing -join ', '))..."
    Push-Location $Desktop
    try {
        & npm.cmd run build:app
        if ($LASTEXITCODE -ne 0) { throw 'desktop build:app failed' }
    } finally { Pop-Location }
}

# Next standalone output does not include .next/static or public; copy them next to server.js.
function Copy-StandaloneAssets {
    $staticSrc = Join-Path $Frontend '.next\static'
    $staticDst = Join-Path $Frontend '.next\standalone\.next\static'
    if (Test-Path $staticSrc) {
        New-Item -ItemType Directory -Force -Path $staticDst | Out-Null
        Copy-Item -Path (Join-Path $staticSrc '*') -Destination $staticDst -Recurse -Force
    }
    $publicSrc = Join-Path $Frontend 'public'
    $publicDst = Join-Path $Frontend '.next\standalone\public'
    if (Test-Path $publicSrc) {
        New-Item -ItemType Directory -Force -Path $publicDst | Out-Null
        Copy-Item -Path (Join-Path $publicSrc '*') -Destination $publicDst -Recurse -Force
    }
}

function Start-DemoGame {
    Write-Step "데모 게임 서버 시작 (port $DemoPort)"
    $demo = Start-Child $Python @('demo_game/server.py', '--port', "$DemoPort") $Root
    Wait-Http "http://127.0.0.1:$DemoPort/" 30 $demo
}

function Resolve-StartUrl([int]$Port, [bool]$StandaloneNoDb) {
    $effectivePage = $StartPage
    if ($effectivePage -eq 'auto') {
        $effectivePage = if ($StandaloneNoDb) { 'live' } else { 'dashboard' }
    }
    switch ($effectivePage) {
        'live'        { return "http://127.0.0.1:$Port/#/live" }
        'scenarios'   { return "http://127.0.0.1:$Port/#/scenarios" }
        'diagnostics' { return "http://127.0.0.1:$Port/#/diagnostics" }
        default       { return "http://127.0.0.1:$Port/" }
    }
}

function Show-PreflightSummary {
    Write-Step '환경 사전 점검'
    $adbCmd = Get-Command adb -ErrorAction SilentlyContinue
    $scrcpyJar = Join-Path $Root 'desktop\resources\scrcpy\scrcpy-server'
    $goIosExe = Join-Path $Root 'desktop\resources\go-ios\ios.exe'
    $wintunDll = Join-Path $Root 'desktop\resources\go-ios\wintun.dll'

    if ($adbCmd) {
        Write-Host "  - Android ADB     : OK ($($adbCmd.Source))"
    } else {
        Write-Host '  - Android ADB     : 미감지 (Android 연결 시 Platform-Tools 필요)' -ForegroundColor Yellow
    }

    if (Test-Path -LiteralPath $scrcpyJar) {
        Write-Host '  - scrcpy-server   : OK (실시간 H.264 스트림 가능)'
    } else {
        Write-Host '  - scrcpy-server   : 미설치 (실시간 스트림 필요 시 .\scripts\prepare-scrcpy.ps1 실행)' -ForegroundColor Yellow
    }

    if (Test-Path -LiteralPath $goIosExe) {
        $wintunText = if (Test-Path -LiteralPath $wintunDll) { 'wintun.dll OK' } else { 'wintun.dll 없음' }
        $usbmuxOpen = Test-Port 27015
        $usbmuxText = if ($usbmuxOpen) { 'Apple usbmuxd(:27015) 실행 중' } else { 'Apple Devices 앱 미실행(:27015 닫힘)' }
        Write-Host "  - iOS (go-ios)    : OK ($wintunText · $usbmuxText)"
        if ($StartIosTunnel -and (-not $DryRun)) {
            if (-not $usbmuxOpen) {
                Write-Warn 'iOS 터널 시작 전 Microsoft Store의 Apple Devices(Apple 기기) 앱을 열어 두어야 합니다.'
            }
            Write-Step '관리자 권한으로 iOS Wintun 보안 터널 창을 엽니다 (UAC 승인 필요 · 별도 창으로 유지됨)...'
            try {
                Start-Process -FilePath $goIosExe -ArgumentList @('tunnel', 'start') -WorkingDirectory (Split-Path -Parent $goIosExe) -Verb RunAs
            } catch {
                Write-Warn "iOS 터널 시작이 취소되었거나 실패했습니다 ($($_.Exception.Message)). 라이브 웹 실행은 계속 진행합니다."
            }
        }
    } else {
        Write-Host '  - iOS (go-ios)    : 미설치 (iOS 연결 필요 시 .\scripts\prepare-go-ios.ps1 실행)' -ForegroundColor DarkGray
        if ($StartIosTunnel) {
            Write-Warn '-StartIosTunnel이 지정되었지만 go-ios(ios.exe)가 없습니다. 먼저 .\scripts\prepare-go-ios.ps1을 실행해 주세요.'
        }
    }
}

$Electron = Join-Path $Desktop 'node_modules\.bin\electron.cmd'
$ElectronInstalled = Test-Path $Electron

if ($ManagedDesktop -and ($WebOnly -or $ExternalStack -or $NoDb)) {
    throw '-ManagedDesktop은 -WebOnly, -ExternalStack, -NoDb와 함께 사용할 수 없습니다.'
}
if ($ManagedDesktop -and -not $ElectronInstalled) {
    throw "-ManagedDesktop requires Electron at $Electron (run npm install in desktop/)."
}
if ($NoDb -and -not $ExternalStack) {
    # -NoDb / -LiveOnly defaults to fast browser Live QA unless -ExternalStack is explicitly requested.
    $WebOnly = $true
}
$UseManaged = $ManagedDesktop -or ((-not $WebOnly) -and (-not $ExternalStack) -and (-not $NoDb) -and $ElectronInstalled)

try {
    if (-not (Test-Path $Python)) {
        throw ".venv가 없습니다. 먼저 Python 3.12 가상환경을 생성하고 의존성을 설치해 주세요."
    }
    Ensure-EnvFile
    Show-PreflightSummary

    if ($UseManaged) {
        # ---------------- All-in-one managed desktop ----------------
        Write-Step '실행 모드: 올인원 데스크톱 앱 (Electron이 DB + 백엔드 + 웹을 자동 관리)'
        $needsWebBuild = Test-FrontendNeedsBuild
        if ($DryRun) {
            Write-Ok "[DryRun] Mode=ManagedDesktop DbMode=$DbMode ApiPort=$ApiPort WebPort=$WebPort NeedsWebBuild=$needsWebBuild"
            return
        }

        Write-Step 'Step 1/3: 데스크톱 셸 빌드 확인'
        Ensure-DesktopBuild

        Write-Step 'Step 2/3: 프론트엔드 standalone 서버 확인'
        $server = Join-Path $Frontend '.next\standalone\server.js'
        if ($needsWebBuild) {
            Invoke-FrontendBuild
        }
        if (-not (Test-Path $server)) {
            if ($SkipBuild) { throw "Frontend standalone server missing ($server) and -SkipBuild was given." }
            throw "Frontend build did not produce $server (next.config output: 'standalone' required)."
        }
        Copy-StandaloneAssets

        if ($WithDemoGame) { Start-DemoGame }

        Write-Step 'Step 3/3: Electron 데스크톱 앱 실행'
        $env:QA_MANAGED_RUNTIME = '1'
        if ($PSBoundParameters.ContainsKey('DbMode') -or -not $env:QA_DB_MODE) { $env:QA_DB_MODE = $DbMode }
        if ($AppDataDir) { $env:QA_APP_DATA_DIR = [IO.Path]::GetFullPath($AppDataDir) }
        $env:QA_API_PORT = "$ApiPort"
        $env:QA_WEB_PORT = "$WebPort"
        # Electron must run as a GUI app, not as Node; the supervisor sets this only for the web child.
        [Environment]::SetEnvironmentVariable('ELECTRON_RUN_AS_NODE', $null, 'Process')

        $el = Start-Process -FilePath $Electron -ArgumentList @('dist/main/app.cjs') -WorkingDirectory $Desktop -PassThru
        $Spawned.Add($el)
        Write-Ok "데스크톱 앱 실행 중 (DB mode: $env:QA_DB_MODE). 앱 창을 닫으면 모든 서비스가 자동 종료됩니다."
        $el.WaitForExit()
        return
    }

    # ---------------- Web / External stack ----------------
    if (-not $WebOnly -and -not $ExternalStack -and -not $ElectronInstalled) {
        Write-Warn 'Electron이 설치되지 않아 브라우저 모드로 실행합니다.'
    }

    # Determine DB availability cleanly (graceful fallback to standalone No-DB Live mode when DbMode=auto).
    $dbReady = $false
    if ($NoDb) {
        Write-Step '실행 모드: 로컬 독립 라이브 웹 (-NoDb · Docker/PostgreSQL 없이 바로 시작)'
    } elseif (Test-Port 5433) {
        $dbReady = $true
        Write-Ok 'Step 1/4: PostgreSQL (127.0.0.1:5433) 이미 실행 중'
    } else {
        $dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
        if ($DryRun) {
            if ($dockerCmd) {
                Write-Step 'Step 1/4: PostgreSQL(5433) 미감지 — 실제 실행 시 Docker 시작 시도 후 실패하면 로컬 독립 모드로 자동 전환됩니다.'
            } else {
                Write-Warn 'Step 1/4: Docker 미설치 — 실제 실행 시 로컬 독립 모드(-NoDb)로 자동 전환됩니다.'
            }
        } elseif ($dockerCmd) {
            Write-Step 'Step 1/4: PostgreSQL (127.0.0.1:5433) 시작 시도 중...'
            & docker compose up -d postgres
            if (($LASTEXITCODE -eq 0) -and (Wait-Port 5433 25)) {
                $dbReady = $true
            } elseif ($ExternalStack -or ($DbMode -eq 'external')) {
                throw 'docker compose up -d postgres failed (-ExternalStack 또는 -DbMode external이 지정되어 중단합니다).'
            } else {
                Write-Warn 'Docker PostgreSQL을 시작할 수 없어 로컬 독립 모드(라이브 QA·시나리오·녹화)로 자동 전환합니다.'
            }
        } elseif ($ExternalStack -or ($DbMode -eq 'external')) {
            throw 'docker 명령을 찾지 못했습니다 (-ExternalStack 또는 -DbMode external).'
        } else {
            Write-Warn 'Docker가 없어 로컬 독립 모드(라이브 QA·시나리오·녹화)로 자동 전환합니다.'
        }
    }

    $effectiveNoDb = (-not $dbReady)
    $startUrl = Resolve-StartUrl -Port $WebPort -StandaloneNoDb $effectiveNoDb
    $needsWebBuild = Test-FrontendNeedsBuild

    # Check port availability before launching.
    $resolvedWebPort = $WebPort
    $webPortBusy = Test-Port $WebPort
    if ($webPortBusy) {
        if (-not $PSBoundParameters.ContainsKey('WebPort')) {
            $freeWeb = Resolve-FreePort -Preferred ($WebPort + 1)
            if ($freeWeb -gt 0) {
                Write-Warn "웹 포트 $WebPort 사용 중 → $freeWeb 포트로 자동 전환합니다."
                $resolvedWebPort = $freeWeb
                $webPortBusy = $false
                $startUrl = Resolve-StartUrl -Port $resolvedWebPort -StandaloneNoDb $effectiveNoDb
            }
        }
    }

    if ($DryRun) {
        $modeLabel = if ($effectiveNoDb) { 'StandaloneWebNoDb' } else { 'ExternalStackFullDb' }
        Write-Ok "[DryRun] Mode=$modeLabel ApiPort=$ApiPort WebPort=$resolvedWebPort StartUrl=$startUrl NeedsWebBuild=$needsWebBuild"
        return
    }

    if (Test-Port $ApiPort) {
        throw "API 포트 $ApiPort 가 이미 사용 중입니다. 이전 실행 창을 닫거나 '-ApiPort 8002'처럼 다른 포트를 지정해 주세요."
    }
    if ($webPortBusy) {
        throw "웹 포트 $resolvedWebPort 가 이미 사용 중입니다. 이전 실행 창을 닫거나 '-WebPort 3002'처럼 다른 포트를 지정해 주세요."
    }

    if ($dbReady) {
        & $Python -m alembic upgrade head
        if ($LASTEXITCODE -ne 0) { throw 'alembic upgrade head failed' }
    }

    # Step 2: Backend (+ optional OCR worker when DB is ready)
    if ($effectiveNoDb) {
        Write-Step "Step 2/4: 백엔드 API 서버 시작 (로컬 독립 모드 · port $ApiPort)"
        $api = Start-Child $Python @('-m', 'backend.desktop.local_launcher', '--host', '127.0.0.1', '--port', "$ApiPort", '--no-worker') $Root
        Wait-Http "http://127.0.0.1:$ApiPort/health" 30 $api
    } else {
        Write-Step "Step 2/4: 백엔드 API + OCR 워커 시작 (port $ApiPort)"
        $api = Start-Child $Python @('-m', 'backend.desktop.local_launcher', '--host', '127.0.0.1', '--port', "$ApiPort") $Root
        Wait-Http "http://127.0.0.1:$ApiPort/ready" 30 $api
    }

    # Step 3: Frontend
    Write-Step "Step 3/4: 웹 UI 서버 시작 (port $resolvedWebPort)"
    if ($needsWebBuild) {
        Invoke-FrontendBuild
    }

    $server = Join-Path $Frontend '.next\standalone\server.js'
    $env:HOSTNAME = '127.0.0.1'
    $env:PORT = "$resolvedWebPort"
    $env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:$ApiPort"
    if (Test-Path $server) {
        Copy-StandaloneAssets
        $web = Start-Child 'node' @('.next/standalone/server.js') $Frontend
    } else {
        $web = Start-Child 'npx.cmd' @('next', 'start', '--hostname', '127.0.0.1', '--port', "$resolvedWebPort") $Frontend
    }
    Wait-Http "http://127.0.0.1:$resolvedWebPort/" 30 $web

    # Step 3b: demo game
    if ($WithDemoGame) { Start-DemoGame }

    # Step 4: Desktop or web
    Write-Step "Step 4/4: UI 열기 ($startUrl)"
    if (-not $WebOnly -and $ElectronInstalled) {
        Ensure-DesktopBuild
        $env:QA_FRONTEND_URL = "http://127.0.0.1:$resolvedWebPort"
        $env:QA_API_BASE_URL = "http://127.0.0.1:$ApiPort"
        $el = Start-Process -FilePath $Electron -ArgumentList @('dist/main/app.cjs') -WorkingDirectory $Desktop -PassThru
        $Spawned.Add($el)
        Write-Ok '데스크톱 앱 실행 중. 앱 창을 닫으면 모든 서비스가 자동 종료됩니다.'
        $el.WaitForExit()
    } else {
        if (-not $NoBrowser) {
            Start-Process $startUrl
        }
        Write-Ok "실행 완료! 브라우저 주소: $startUrl"
        if (-not [Console]::IsInputRedirected) { Write-Host '종료하려면 이 창에서 Enter 키 (또는 Ctrl+C)를 누르세요.' }
        if ([Console]::IsInputRedirected) {
            # No console to read from (background/agent launch): Read-Host would return at once and stop the servers.
            while (-not ($api.HasExited -or $web.HasExited)) { Start-Sleep -Seconds 1 }
            Write-Warn '서버 프로세스가 종료되어 실행을 마칩니다.'
        } else {
            [void](Read-Host)
        }
    }
}
finally {
    if ($Spawned.Count -gt 0) {
        Write-Step '실행 중인 서비스를 정리합니다...'
        for ($i = $Spawned.Count - 1; $i -ge 0; $i--) { Stop-Tree $Spawned[$i] }
    }
}
