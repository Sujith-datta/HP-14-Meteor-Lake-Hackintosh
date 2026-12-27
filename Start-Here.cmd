@echo off
setlocal
cd /d "%~dp0"
where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 tools\publish.py
) else (
    python tools\publish.py
)
if errorlevel 1 echo See START-HERE.txt for requirements and recovery steps.
pause
