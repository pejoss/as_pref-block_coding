@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist logs mkdir logs
if not exist .env (
  echo Создайте файл .env из .env.example
  pause
  exit /b 1
)
EncodingServer.exe
pause
