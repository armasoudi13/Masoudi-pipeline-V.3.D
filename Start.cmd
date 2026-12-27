@echo off
cd /d "%~dp0"
".tools\jdk21.0.13_1\bin\java.exe" -jar "target\app\pipeline-3.D.jar"
if errorlevel 1 pause
