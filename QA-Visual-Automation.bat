@echo off
chcp 65001 >nul
rem QA Visual Automation launcher.
rem Default: all-in-one managed desktop (Electron supervises DB + backend + web server).
rem For instant zero-Docker browser Live QA, double-click QA-Live-Web.bat (or pass -WebOnly -NoDb).
rem For iOS 17+/26+ Wintun security tunnel on Windows, double-click QA-iOS-Tunnel-Admin.bat.
rem Other options: -DbMode auto/embedded/external, -AppDataDir PATH, -ApiPort, -WebPort,
rem -StartPage auto/live/dashboard/scenarios/diagnostics, -StartIosTunnel, -Rebuild, -DryRun,
rem -WithDemoGame, -DemoPort, -SkipBuild. See scripts\start-app.ps1.
title QA Visual Automation
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-app.ps1" %*
if errorlevel 1 (
  echo.
  echo [QA] Launcher exited with an error. See the message above.
  pause
)
endlocal
