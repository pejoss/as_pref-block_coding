# Сборка WinForms-клиента в один .exe
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$out = Join-Path $root "dist\client"
$proj = Join-Path $root "client\CodingApp\CodingApp.csproj"

$runningClient = Get-Process -Name "CodingApp" -ErrorAction SilentlyContinue
if ($runningClient) {
    Write-Host "Останавливаем запущенный CodingApp (PID: $($runningClient.Id -join ', '))..." -ForegroundColor Yellow
    $runningClient | Stop-Process -Force
    Start-Sleep -Seconds 2
}

Write-Host "Publish -> $out"
dotnet publish $proj `
    -c Release `
    -r win-x64 `
    --self-contained true `
    -p:PublishSingleFile=true `
    -p:IncludeNativeLibrariesForSelfExtract=true `
    -p:EnableCompressionInSingleFile=true `
    -o $out

if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Copy-Item -Force (Join-Path $root "scripts\templates\start_client.bat") (Join-Path $out "start_client.bat")
Write-Host "OK: $(Join-Path $out 'CodingApp.exe')"
