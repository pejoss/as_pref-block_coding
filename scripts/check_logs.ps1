# Проверка записей в таблице logs (шаг 5.4)
param(
    [string]$DbUser = "encoding_user",
    [string]$DbName = "encoding_db",
    [int]$Limit = 20
)

$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
if (-not (Test-Path $psql)) {
    Write-Error "psql не найден. Укажите путь к PostgreSQL."
}

$sql = @"
SELECT l.id, l.user_id, u.login, l.action, l.status, l.time
FROM logs l
LEFT JOIN users u ON u.id = l.user_id
ORDER BY l.id DESC
LIMIT $Limit;
"@

Write-Host "Последние записи в logs:"
& $psql -U $DbUser -d $DbName -c $sql
