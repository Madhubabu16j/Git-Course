@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title PDF Forensics - Analyze

echo ============================================================
echo   PDF FORENSICS - tamper / modification detector
echo ============================================================
echo.

REM ---- 1. Find Python -------------------------------------------------
set "PY="
where py  >nul 2>&1 && set "PY=py"
if not defined PY ( where python >nul 2>&1 && set "PY=python" )
if not defined PY (
  echo [X] Python is not installed on this PC.
  echo.
  echo     1. Go to:  https://www.python.org/downloads/
  echo     2. Download and run the installer.
  echo     3. IMPORTANT: on the first screen, TICK the box
  echo        "Add Python to PATH", then click Install.
  echo     4. After it finishes, double-click this file again.
  echo.
  pause
  exit /b 1
)

REM ---- 2. Install libraries (first run only) --------------------------
if not exist ".deps_installed" (
  echo Installing required libraries ^(first run only, needs internet^)...
  echo This can take a minute. Please wait.
  echo.
  %PY% -m pip install --quiet -r requirements.txt
  if errorlevel 1 (
    echo.
    echo [X] Could not install the libraries.
    echo     Check your internet connection and run this file again.
    echo.
    pause
    exit /b 1
  )
  echo done > .deps_installed
  echo Libraries installed.
  echo.
)

REM ---- 3. Get the PDF to analyze --------------------------------------
set "PDF=%~1"
if "%PDF%"=="" (
  echo Tip: next time you can just DRAG a PDF onto this .bat file.
  echo.
  set /p "PDF=Type or paste the full path to your PDF, then press Enter: "
)
set "PDF=%PDF:"=%"
if not exist "%PDF%" (
  echo.
  echo [X] File not found: %PDF%
  echo.
  pause
  exit /b 1
)

REM ---- 4. Run the analysis -------------------------------------------
echo.
echo Analyzing: %PDF%
echo ------------------------------------------------------------
%PY% cli.py analyze "%PDF%"
echo ------------------------------------------------------------

REM ---- 5. Open the HTML report ---------------------------------------
for /f "delims=" %%f in ('dir /b /o-d "reports\*_report.html" 2^>nul') do (
  echo Opening report: reports\%%f
  start "" "reports\%%f"
  goto :done
)
:done
echo.
echo Finished. You can close this window.
pause
