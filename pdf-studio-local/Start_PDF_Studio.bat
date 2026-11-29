@echo off
setlocal
cd /d "%~dp0"
title PDF Studio (local)

REM ---- Find Python ---------------------------------------------------
set "PY="
where py  >nul 2>&1 && set "PY=py"
if not defined PY ( where python >nul 2>&1 && set "PY=python" )
if not defined PY (
  echo ============================================================
  echo   Python is not installed on this PC.
  echo ============================================================
  echo.
  echo   1. Go to:  https://www.python.org/downloads/
  echo   2. Run the installer and TICK "Add Python to PATH".
  echo   3. Open this file again.
  echo.
  pause
  exit /b 1
)

REM ---- Install libraries (first run only) ----------------------------
if not exist ".deps_installed" (
  echo Setting up PDF Studio for the first time...
  echo Installing libraries ^(needs internet once, about a minute^).
  echo.
  %PY% -m pip install --quiet -r requirements.txt
  if errorlevel 1 (
    echo.
    echo [X] Could not install the libraries. Check internet and retry.
    pause
    exit /b 1
  )
  echo done > .deps_installed
)

echo.
echo PDF Studio is starting. Your web browser will open automatically.
echo KEEP THIS WINDOW OPEN while you use the app.
echo Close this window when you are finished to stop PDF Studio.
echo.
%PY% server.py
