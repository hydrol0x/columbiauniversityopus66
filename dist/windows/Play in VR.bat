@echo off
cd /d "%~dp0"
echo Start Quest Link in the headset first, then press a key.
echo Loading takes a few minutes. Keep the headset on, or cover the sensor between its lenses, or it goes to sleep.
pause >nul
morningside.exe --vr
if errorlevel 1 (
  echo.
  echo The program ended with a fault. The reason is above and in vr-log.txt in this folder.
  pause
)
