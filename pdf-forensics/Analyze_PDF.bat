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
  echo     4. After it finishes, open this file again.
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
    echo     Check your internet connection and open this file again.
    echo.
    pause
    exit /b 1
  )
  echo done > .deps_installed
  echo Libraries installed.
  echo.
)

REM ---- 3. Get the PDF to analyze --------------------------------------
REM Easiest: DRAG a PDF onto this .bat (it arrives as %1, already clean).
set "PDF=%~1"

if not defined PDF (
  echo The easiest way: close this, then DRAG your PDF file on top of
  echo the Analyze_PDF.bat icon and let go.
  echo.
  echo Or paste the full path below. In File Explorer you can right-click
  echo the PDF while holding SHIFT and choose "Copy as path".
  echo.
  set /p "PDF=Paste the PDF path here, then press Enter: "
)

REM strip any surrounding quotes a pasted path may include (safe when empty)
if defined PDF set "PDF=!PDF:"=!"

if not defined PDF (
  echo.
  echo [X] No file was given.
  echo     Next time, just DRAG your PDF onto this .bat file.
  echo.
  pause
  exit /b 1
)

if not exist "!PDF!" (
  echo.
  echo [X] File not found:
  echo     !PDF!
  echo     Make sure the path is correct ^(no typos^).
  echo.
  pause
  exit /b 1
)

REM ---- 4. Run the analysis -------------------------------------------
echo.
echo Analyzing: !PDF!
echo ------------------------------------------------------------
%PY% cli.py analyze "!PDF!"
echo ------------------------------------------------------------

REM ---- 5. Open the newest HTML report --------------------------------
for /f "delims=" %%f in ('dir /b /o-d "reports\*_report.html" 2^>nul') do (
  echo Opening report: reports\%%f
  start "" "reports\%%f"
  goto :done
)
:done
echo.
echo Finished. You can close this window.
pause
