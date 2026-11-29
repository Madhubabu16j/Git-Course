@echo off
setlocal
cd /d "%~dp0"
title Starting PDF Forensics...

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
  echo   2. Download and run the installer.
  echo   3. IMPORTANT: on the first screen, TICK the box
  echo      "Add Python to PATH", then click Install.
  echo   4. After it finishes, open this file again.
  echo.
  pause
  exit /b 1
)

REM ---- Install libraries (first run only) ----------------------------
if not exist ".deps_installed" (
  echo Setting up PDF Forensics for the first time...
  echo Installing required libraries ^(needs internet, about a minute^).
  echo.
  %PY% -m pip install --quiet -r requirements.txt
  if errorlevel 1 (
    echo.
    echo [X] Could not install the libraries.
    echo     Check your internet connection and open this file again.
    echo.
    pause
    exit /b 1
  )
  echo done > .deps_installed
)

REM ---- Launch the window (no black console) --------------------------
set "PYW=pythonw"
where pythonw >nul 2>&1 || set "PYW=pyw"
where %PYW% >nul 2>&1 || set "PYW=%PY%"
start "" %PYW% "pdf_forensics_gui.py"
exit /b 0
