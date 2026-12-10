@echo off
cd /d "%~dp0"
if not exist "dist\FishReader\FishReader.exe" (
  echo Stable build missing. Use run-dev.bat for source version.
  pause
  exit /b 1
)
start "" "%~dp0dist\FishReader\FishReader.exe"
