@echo off
setlocal
cd /d "%~dp0"
where py.exe >nul 2>nul
if not errorlevel 1 (
  py -3 tools\efi.py --choose
) else (
  python tools\efi.py --choose
)
if errorlevel 1 echo If Python is missing, install Python 3.9+ with Tcl/Tk from python.org.
pause
