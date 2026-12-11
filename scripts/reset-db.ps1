# Rebuild a shop database from db/init/sql (schema + example data).
#   .\scripts\reset-db.ps1             -> shop_test_db
#   .\scripts\reset-db.ps1 shop_db     -> operational database
param([string]$Database = "shop_test_db")
$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    foreach ($f in "schema.sql", "seed.sql") {
        docker compose exec -T db psql -v ON_ERROR_STOP=1 -q -U shop -d $Database -f "/docker-entrypoint-initdb.d/sql/$f"
        if ($LASTEXITCODE -ne 0) { throw "psql failed on $f" }
    }
    Write-Host "Reset $Database"
} finally { Pop-Location }
