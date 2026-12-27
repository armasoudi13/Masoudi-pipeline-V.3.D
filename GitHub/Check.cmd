@echo off
setlocal
wsl.exe -d Ubuntu --exec python3 -c "import sys; print(sys.version); sys.exit(sys.version_info < (3,11))"
if errorlevel 1 exit /b 1
wsl.exe -d Ubuntu --exec bash -ec "minimap2 --version && samtools --version && bcftools --version"
exit /b %errorlevel%
