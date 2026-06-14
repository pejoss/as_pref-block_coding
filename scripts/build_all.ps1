
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent

Write-Host "--- Building client (CodingApp.exe) ---" -ForegroundColor Cyan
& "$PSScriptRoot\build_client.ps1"

Write-Host "`n--- Building server (EncodingServer.exe) ---" -ForegroundColor Cyan
& "$PSScriptRoot\build_server.ps1"

Write-Host "`n=== Done ===" -ForegroundColor Green
Write-Host "Client: $root\dist\client\CodingApp.exe"
Write-Host "Server: $root\dist\server\encodingServer.exe"
Write-Host "Instruction: docs\DEPLOYMENT.md"