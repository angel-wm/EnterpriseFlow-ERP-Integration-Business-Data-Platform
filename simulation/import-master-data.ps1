param(
    [ValidateRange(0, 2147483647)]
    [int]$Seed = 20261203,
    [switch]$VerifyOnly
)

$ErrorActionPreference = 'Stop'
$project = $PSScriptRoot
$compose = Join-Path $project '../infrastructure/compose.yaml'
$json = & uv run --project $project --locked python (Join-Path $project 'generate_master_data.py') --seed $Seed
if ($LASTEXITCODE -or $json -isnot [string]) {
    throw 'Master-data fixture generation failed.'
}
$encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json))
$importer = Get-Content -Raw -LiteralPath (Join-Path $project 'import_master_data.py')
$verify = if ($VerifyOnly) { 'True' } else { 'False' }
("fixture_base64 = '$encoded'" + "`nverify_only = $verify`n" + $importer) |
    docker compose -f $compose exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=error
if ($LASTEXITCODE) {
    throw 'Odoo master-data import failed.'
}
