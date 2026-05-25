# Проверка установки стека (шаг 1)
$paths = @(
    "C:\Program Files\Git\cmd",
    "C:\Users\User\AppData\Local\Programs\Python\Python312",
    "C:\Users\User\AppData\Local\Programs\Python\Python312\Scripts",
    "C:\Program Files\PostgreSQL\17\bin",
    "C:\Program Files\GitHub CLI",
    "C:\Program Files\dotnet"
)
$env:Path = ($paths -join ";") + ";" + $env:Path

$checks = @(
    @{ Name = "Git"; Cmd = "git --version" },
    @{ Name = "GitHub CLI"; Cmd = "gh --version" },
    @{ Name = "Python 3.12"; Cmd = "python --version" },
    @{ Name = ".NET SDK"; Cmd = "dotnet --version" },
    @{ Name = "PostgreSQL"; Cmd = "psql --version" },
    @{ Name = "VS Code"; Cmd = "code --version" }
)

$root = Split-Path $PSScriptRoot -Parent
Write-Host "Project: $root`n"

foreach ($c in $checks) {
    Write-Host "[$($c.Name)]" -NoNewline
    try {
        $out = Invoke-Expression $c.Cmd 2>&1 | Select-Object -First 1
        Write-Host " OK — $out" -ForegroundColor Green
    } catch {
        Write-Host " FAIL" -ForegroundColor Red
    }
}

Write-Host "`n[Client build]"
Push-Location (Join-Path $root "client")
dotnet build EncodingClient.sln --verbosity quiet
Pop-Location

Write-Host "`n[Server stub]"
Push-Location (Join-Path $root "server")
if (Test-Path ".venv\Scripts\python.exe") {
    .\.venv\Scripts\python.exe -m app.main
} else {
    Write-Host "Create venv: py -3.12 -m venv .venv" -ForegroundColor Yellow
}
Pop-Location
