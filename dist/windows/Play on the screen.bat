@echo off
cd /d "%~dp0"
morningside.exe --tier 1 --cooked campus
if errorlevel 1 pause
