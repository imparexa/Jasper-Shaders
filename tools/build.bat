@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
rem Double-click builds release ZIPs. Explicit arguments keep their usual meaning.
set "JASPER_DEFAULT="
if "%~1"=="" set "JASPER_DEFAULT=--release"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 tools\build.py %JASPER_DEFAULT% %*
) else (
    python tools\build.py %JASPER_DEFAULT% %*
)
set "JASPER_RESULT=%ERRORLEVEL%"
if not "%JASPER_RESULT%"=="0" (
    echo Build failed. Install Python 3.9 or newer if Python was not found.
) else (
    echo All requested shaderpacks are in the dist folder.
)
if not defined CI pause
exit /b %JASPER_RESULT%
