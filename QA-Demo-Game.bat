@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [QA] .venv not found. Run scripts\setup-env.ps1 first.
  pause
  exit /b 1
)
start "" "http://127.0.0.1:4173/?lang=ko&screen=lobby&bug=none"
".venv\Scripts\python.exe" demo_game\server.py --port 4173
if errorlevel 1 pause
endlocal
