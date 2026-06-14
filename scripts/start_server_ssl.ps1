# Запуск сервера с HTTPS (шаг 5.1)
$ErrorActionPreference = "Stop"
$serverRoot = Join-Path $PSScriptRoot "..\server"
Set-Location $serverRoot

if (-not (Test-Path "cert.pem") -or -not (Test-Path "key.pem")) {
    $openssl = "C:\Program Files\Git\usr\bin\openssl.exe"
    if (-not (Test-Path $openssl)) {
        throw "openssl не найден. Установите Git for Windows или создайте cert.pem/key.pem вручную."
    }
    & $openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost"
}

$python = Join-Path $serverRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = "python"
}

Write-Host "Сервер: https://localhost:8000 (документация: /docs)"
& $python -m uvicorn main:app --host 0.0.0.0 --port 8000 --ssl-keyfile key.pem --ssl-certfile cert.pem
