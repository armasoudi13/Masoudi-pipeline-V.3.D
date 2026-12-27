@echo off
cd /d "%~dp0"
wsl.exe -d Ubuntu --exec bash scripts/setup.sh
if errorlevel 1 pause
