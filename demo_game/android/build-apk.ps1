param(
    [string]$OutDir = "$PSScriptRoot\build"
)
$ErrorActionPreference = "Stop"

$DemoRoot = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Write-Host "[1/2] Building Star Tap Quest offline Android APK in Docker..."
docker build `
    -f "$PSScriptRoot\Dockerfile" `
    --target export `
    --output "type=local,dest=$OutDir" `
    "$DemoRoot"

$ApkPath = Join-Path $OutDir "star-tap-quest.apk"
if (-not (Test-Path $ApkPath)) {
    throw "APK build did not produce $ApkPath"
}
$SizeKb = [Math]::Round((Get-Item $ApkPath).Length / 1KB, 1)
Write-Host "[2/2] Built APK: $ApkPath ($SizeKb KB)"
