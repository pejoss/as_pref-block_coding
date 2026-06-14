# Настройка PostgreSQL для проекта
param(
    [Parameter(Mandatory = $true)]
    [string]$PostgresPassword
)

$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
if (-not (Test-Path $psql)) {
    Write-Error "PostgreSQL not found."
}

$env:PGPASSWORD = $PostgresPassword
$sql = @"
DO `$`$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'encoding_user') THEN
    CREATE USER encoding_user WITH PASSWORD 'encoding_pass';
  END IF;
END `$`$;
"@

& $psql -U postgres -h localhost -c $sql
& $psql -U postgres -h localhost -tc "SELECT 1 FROM pg_database WHERE datname='encoding_db'" | Out-Null
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$exists = & $psql -U postgres -h localhost -tAc "SELECT 1 FROM pg_database WHERE datname='encoding_db'"
if (-not $exists.Trim()) {
    & $psql -U postgres -h localhost -c "CREATE DATABASE encoding_db OWNER encoding_user;"
}

$schema = Join-Path $PSScriptRoot "..\server\db\init_db.sql"
& $psql -U encoding_user -d encoding_db -f $schema
Write-Host "Done . DATABASE_URL=postgresql+asyncpg://encoding_user:encoding_pass@localhost:5432/encoding_db"
