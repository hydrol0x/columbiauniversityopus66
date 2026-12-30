@echo off
cd /d "%~dp0"
morningside.exe
if errorlevel 1 pause
