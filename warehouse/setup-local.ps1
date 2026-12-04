$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$secrets = Join-Path $root 'infrastructure/secrets'
$compose = Join-Path $root 'integration/compose.yaml'

foreach ($name in @('dbt-builder-password.txt', 'dbt-reader-password.txt')) {
    $path = Join-Path $secrets $name
    if (-not (Test-Path -LiteralPath $path)) {
        [IO.File]::WriteAllText($path, [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)))
    }
}

$env:ENTERPRISEFLOW_DBT_BUILDER_PASSWORD = [IO.File]::ReadAllText((Join-Path $secrets 'dbt-builder-password.txt')).Trim()
$env:ENTERPRISEFLOW_DBT_READER_PASSWORD = [IO.File]::ReadAllText((Join-Path $secrets 'dbt-reader-password.txt')).Trim()
try {
    Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'setup-local.sql') |
        docker compose -f $compose exec -T -e ENTERPRISEFLOW_DBT_BUILDER_PASSWORD -e ENTERPRISEFLOW_DBT_READER_PASSWORD landing psql -U postgres -d enterpriseflow_landing -X
    if ($LASTEXITCODE) {
        throw 'Warehouse schema and role setup failed.'
    }
} finally {
    Remove-Item Env:ENTERPRISEFLOW_DBT_BUILDER_PASSWORD, Env:ENTERPRISEFLOW_DBT_READER_PASSWORD
}
