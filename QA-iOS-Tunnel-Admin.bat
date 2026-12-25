@echo off
chcp 65001 >nul
rem Double-click launcher for the Windows iOS 17+ / 26+ Wintun security tunnel (go-ios).
rem Keep Microsoft Store "Apple Devices" open, approve the UAC prompt, and leave the tunnel window open during QA.
title QA Visual Automation - iOS Wintun Tunnel (Admin)
setlocal
set "GO_IOS_DIR=%~dp0desktop\resources\go-ios"
set "GO_IOS=%GO_IOS_DIR%\ios.exe"
if not exist "%GO_IOS%" (
  echo [QA] go-ios not found at "%GO_IOS%".
  echo [QA] Run: powershell -ExecutionPolicy Bypass -File "%~dp0scripts\prepare-go-ios.ps1"
  pause
  exit /b 1
)
if not exist "%GO_IOS_DIR%\wintun.dll" (
  echo [QA] wintun.dll not found next to ios.exe.
  echo [QA] Run: powershell -ExecutionPolicy Bypass -File "%~dp0scripts\prepare-go-ios.ps1"
  pause
  exit /b 1
)
echo [QA] Launching elevated go-ios Wintun security tunnel window (UAC prompt)...
echo [QA] Reminder: make sure the "Apple Devices" app is running before connecting iPad/iPhone.
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath $env:GO_IOS -ArgumentList 'tunnel','start' -WorkingDirectory $env:GO_IOS_DIR -Verb RunAs"
if errorlevel 1 (
  echo.
  echo [QA] Could not launch elevated tunnel window.
  pause
)
endlocal
