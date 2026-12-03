param(
    [ValidateSet('rfq', 'purchase', 'transfer', 'quote', 'sales', 'variants', 'reconcile', 'all')]
    [string]$Stage = 'all'
)

$ErrorActionPreference = 'Stop'
$compose = Join-Path $PSScriptRoot '../infrastructure/compose.yaml'
$fixture = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'business-pilot.json') -Raw
$encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($fixture))
$script = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'business_pilot.py') -Raw
("pilot_stage = '$Stage'`npilot_fixture = '$encoded'`n" + $script) |
    docker compose -f $compose exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=error
if ($LASTEXITCODE) {
    throw "Business pilot stage '$Stage' failed."
}
