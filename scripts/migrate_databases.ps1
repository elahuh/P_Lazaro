param(
    [string[]]$DBNames
)

# PowerShell helper: pass DB names as args, or set DB_MIGRATE_LIST env var (comma separated),
# or rely on DB_NAME for a single database.

if (-not $DBNames -or $DBNames.Count -eq 0) {
    $envList = $env:DB_MIGRATE_LIST
    if ($envList) {
        $DBNames = $envList -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' }
    }
}

if (-not $DBNames -or $DBNames.Count -eq 0) {
    if ($env:DB_NAME) {
        $DBNames = @($env:DB_NAME)
    } else {
        Write-Error "No DB names provided. Pass as args or set DB_MIGRATE_LIST or DB_NAME."
        exit 1
    }
}

foreach ($db in $DBNames) {
    Write-Host "=== Migrating database: $db ==="
    $env:DB_NAME = $db
    & $env:VIRTUAL_ENV\Scripts\python.exe manage.py migrate
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Migration failed for $db"
        exit $LASTEXITCODE
    }
}
