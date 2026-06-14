# Сборка Python-сервера в EncodingServer.exe (PyInstaller)
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$server = Join-Path $root "server"
$out = Join-Path $root "dist\server"
$venvPip = Join-Path $server ".venv\Scripts\pip.exe"
$venvPy = Join-Path $server ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPy)) {
    Write-Error "Не найден venv: $venvPy. Выполните: cd server; py -3.12 -m venv .venv; pip install -r requirements.txt pyinstaller"
}

Set-Location $server

#& $venvPip install pyinstaller -q -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com 2>$null
#if (-not (Test-Path (Join-Path $server ".venv\Scripts\pyinstaller.exe"))) {
#    & $venvPip install pyinstaller -q
#}

& $venvPy -m PyInstaller encoding_server.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

New-Item -ItemType Directory -Force -Path $out | Out-Null

$targetExe = Join-Path $out "EncodingServer.exe"
$running = Get-Process -Name "EncodingServer" -ErrorAction SilentlyContinue
if ($running) {
    Write-Host "Останавливаем запущенный EncodingServer (PID: $($running.Id -join ', '))..." -ForegroundColor Yellow
    $running | Stop-Process -Force
    Start-Sleep -Seconds 2
}

try {
    Copy-Item -Force "dist\EncodingServer.exe" $targetExe
} catch {
    Write-Error @"
Не удалось обновить $targetExe — файл занят другим процессом.
Закройте окно EncodingServer.exe и повторите сборку.
Новый exe уже собран: $(Join-Path $server 'dist\EncodingServer.exe')
"@
}
Copy-Item -Force ".env.example" (Join-Path $out ".env.example")

if (-not (Test-Path (Join-Path $out ".env"))) {
    Copy-Item -Force ".env.example" (Join-Path $out ".env")
}

New-Item -ItemType Directory -Force -Path (Join-Path $out "logs") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $out "db") | Out-Null
Copy-Item -Force "db\init_db.sql" (Join-Path $out "db\init_db.sql")
Copy-Item -Force (Join-Path $root "scripts\templates\start_server.bat") (Join-Path $out "start_server.bat")

# SSL для HTTPS (если ещё нет)
if (-not (Test-Path (Join-Path $out "cert.pem"))) {
    $openssl = "C:\Program Files\Git\usr\bin\openssl.exe"
    if (Test-Path $openssl) {
        Push-Location $out
        & $openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=localhost" 2>$null
        Pop-Location
    }
}

Write-Host "OK: $(Join-Path $out 'EncodingServer.exe')"
