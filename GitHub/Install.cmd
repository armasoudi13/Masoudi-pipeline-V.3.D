@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "package=installer\Masoudi-Pipeline-3.0.5.msi"
if not exist "%package%" goto failed
"%SystemRoot%\System32\where.exe" wsl.exe >nul 2>&1
if errorlevel 1 goto nowSL
powershell.exe -NoProfile -Command "$rows = (wsl.exe -l -v 2>$null) -replace [char]0,''; if (-not ($rows -match '^\s*\*?\s*Ubuntu\s+.+\s+2\s*$')) { exit 1 }"
if errorlevel 1 goto ubuntu
wsl.exe -d Ubuntu --exec bash -ec "sudo apt-get update && sudo apt-get install python3 minimap2 samtools bcftools"
if errorlevel 1 goto failed
call Check.cmd
if errorlevel 1 goto failed
msiexec.exe /i "%package%"
if errorlevel 1 goto failed
exit /b 0
:nowSL
echo WSL command unavailable. Check Windows version and system PATH.
echo On Windows 11 open Administrator PowerShell and try: wsl --install -d Ubuntu
echo If wsl is still unavailable, update Windows and check INSTALL.md.
goto resume
:ubuntu
echo Ubuntu on WSL 2 was not detected. Check with: wsl -l -v
echo For new installations run in Administrator PowerShell: wsl --install -d Ubuntu
echo For Ubuntu on WSL 1 run: wsl --set-version Ubuntu 2
:resume
echo Restart if prompted, open Ubuntu, create your Linux user, then rerun Install.cmd.
pause
exit /b 1
:failed
echo Setup stopped. See INSTALL.md for WSL setup and troubleshooting.
pause
exit /b 1
