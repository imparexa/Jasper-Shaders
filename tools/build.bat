@echo off
setlocal
cd /d "%~dp0.."
where py >nul 2>nul
if not errorlevel 1 (
    py -3 tools\build.py %*
) else (
    python tools\build.py %*
)
set "JASPER_RESULT=%ERRORLEVEL%"
if not "%JASPER_RESULT%"=="0" (
    echo Build failed. Install Python 3.9 or newer if Python was not found.
) else (
    echo All requested shaderpacks are in the dist folder.
)
pause
exit /b %JASPER_RESULT%
