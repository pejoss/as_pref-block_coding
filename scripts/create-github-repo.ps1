# Создание репозитория на GitHub (выполнить после gh auth login)
# Использование: .\scripts\create-github-repo.ps1 -RepoName encoding-cs-kr -Visibility public

param(
    [string]$RepoName = "encoding-cs-kr",
    [ValidateSet("public", "private")]
    [string]$Visibility = "public"
)

$env:Path = "C:\Program Files\GitHub CLI;" + $env:Path
$root = Split-Path $PSScriptRoot -Parent

Push-Location $root
$visFlag = if ($Visibility -eq "private") { "--private" } else { "--public" }

gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "Сначала выполните: gh auth login" -ForegroundColor Yellow
    exit 1
}

gh repo create $RepoName $visFlag --source=. --remote=origin --description "Клиент-серверная АС: Хаффман, Шеннон-Фано, Хэмминг" --push
Pop-Location
