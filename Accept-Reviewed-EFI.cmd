@echo off
setlocal
cd /d "%~dp0"
echo This moves review\EFI into the Git project. Nothing will be published.
choice /C YN /N /M "Have you reviewed the files for privacy and redistribution rights? [Y/N] "
if errorlevel 2 exit /b
if not errorlevel 1 exit /b
where py.exe >nul 2>nul
if not errorlevel 1 (
  py -3 tools\efi.py --accept
) else (
  python tools\efi.py --accept
)
pause
