@echo off
chcp 65001 >nul
rem Double-click launcher for instant zero-Docker Live QA (Android + iOS) in your browser.
rem Starts Backend (--no-worker) + Frontend and opens http://127.0.0.1:3001/#/live automatically.
title QA Visual Automation - Live Web
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-app.ps1" -WebOnly -NoDb %*
if errorlevel 1 (
  echo.
  echo [QA] Live Web launcher exited with an error. See the message above.
  pause
)
endlocal
