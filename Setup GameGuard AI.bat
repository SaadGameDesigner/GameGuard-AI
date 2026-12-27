@echo off
setlocal
cd /d "%~dp0" || exit /b 1
echo First-time setup requires 64-bit Python 3.12 and internet access.
if not exist ".tmp" mkdir ".tmp"
set "TEMP=%CD%\.tmp"
set "TMP=%TEMP%"
set "PIP_CACHE_DIR=%TEMP%\pip"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto verify
if exist ".venv" goto failed
if not "%~1"=="" (
    "%~1" -m venv .venv
) else (
    powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $registered = Get-ItemPropertyValue -Path 'HKCU:\SOFTWARE\Python\PythonCore\3.12\InstallPath' -Name ExecutablePath -ErrorAction SilentlyContinue; if (Get-Command py.exe -ErrorAction SilentlyContinue) { py.exe -3.12 -m venv .venv } elseif ($registered) { & $registered -m venv .venv } else { python.exe -m venv .venv }; exit $LASTEXITCODE"
)
if errorlevel 1 goto failed
:verify
"%PY%" -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32 else 1)"
if errorlevel 1 goto failed
"%PY%" -m pip install torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 goto failed
"%PY%" -m pip install -r requirements.txt -c docs\installed-versions.txt
if errorlevel 1 goto failed
"%PY%" -m pip check
if errorlevel 1 goto failed
if not defined HF_HUB_OFFLINE set "HF_HUB_OFFLINE=0"
"%PY%" -c "from src.toxicity_detector import ToxicityDetector; print(ToxicityDetector().predict('Ready for the match.'))"
if errorlevel 1 goto failed
echo Setup finished. Double-click Start GameGuard AI.bat to open the dashboard.
pause
exit /b 0
:failed
echo Setup stopped. Check the Python 3.12 path and error above. See README.md.
pause
exit /b 1
