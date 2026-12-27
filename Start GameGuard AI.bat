@echo off
setlocal
title GameGuard AI
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Run Setup GameGuard AI.bat first. See README.md for setup.
    pause
    exit /b 1
)
rem Reopen the dashboard if the local GameGuard server is already running.
PowerShell.exe -NoProfile -Command "try { $config = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:7860/config' -TimeoutSec 4; if ($config.Content.Contains('Intelligent Gaming Chat Moderation')) { exit 0 } } catch {} exit 1"
if not errorlevel 1 (
    start "" "http://127.0.0.1:7860"
    exit /b 0
)
echo Starting GameGuard AI. Keep this window open while using the dashboard.
".venv\Scripts\python.exe" app.py --open-browser
if errorlevel 1 (
    pause
    exit /b 1
)
