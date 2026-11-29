@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title PDF Forensics - Compare two PDFs

echo ============================================================
echo   PDF FORENSICS - compare an original and an edited PDF
echo ============================================================
echo.

REM ---- Find Python ---------------------------------------------------
set "PY="
where py  >nul 2>&1 && set "PY=py"
if not defined PY ( where python >nul 2>&1 && set "PY=python" )
if not defined PY (
  echo [X] Python is not installed. Open "Analyze_PDF.bat" first - it
  echo     explains how to install Python.
  pause
  exit /b 1
)

REM ---- Install libraries if needed -----------------------------------
if not exist ".deps_installed" (
  echo Installing required libraries ^(first run only^)...
  %PY% -m pip install --quiet -r requirements.txt
  if errorlevel 1 (
    echo [X] Could not install libraries. Check internet and retry.
    pause
    exit /b 1
  )
  echo done > .deps_installed
)

REM ---- Get the two files ---------------------------------------------
echo Tip: hold SHIFT, right-click a PDF in Explorer, "Copy as path",
echo then paste it here.
echo.
set "A=%~1"
set "B=%~2"
if not defined A set /p "A=Paste the path to the ORIGINAL pdf: "
if not defined B set /p "B=Paste the path to the EDITED pdf:   "

if defined A set "A=!A:"=!"
if defined B set "B=!B:"=!"

if not defined A ( echo [X] No original file given. & pause & exit /b 1 )
if not defined B ( echo [X] No edited file given.   & pause & exit /b 1 )
if not exist "!A!" ( echo [X] Not found: !A! & pause & exit /b 1 )
if not exist "!B!" ( echo [X] Not found: !B! & pause & exit /b 1 )

echo.
%PY% cli.py diff "!A!" "!B!"

REM ---- Open newest report + the reports folder -----------------------
for /f "delims=" %%f in ('dir /b /o-d "reports\*_report.html" 2^>nul') do (
  start "" "reports\%%f"
  goto :opened
)
:opened
start "" "reports"
echo.
echo Finished. The red-boxed *_diff.png images are in the reports folder.
pause
