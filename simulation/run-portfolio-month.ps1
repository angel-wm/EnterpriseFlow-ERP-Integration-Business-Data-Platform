param(
    [ValidatePattern('^enterpriseflow-portfolio(?:-[a-z0-9][a-z0-9-]*)?$')]
    [string]$ComposeProject = 'enterpriseflow-portfolio',
    [ValidatePattern('^\d{4}-(0[1-9]|1[0-2])$')]
    [string]$Month = '2026-11',
    [ValidateRange(0, 2147483647)]
    [int]$Seed = 20261204,
    [ValidatePattern('^\d{4}-(0[1-9]|1[0-2])$')]
    [string]$HistoryStart,
    [switch]$WarehouseProfiles
)

$ErrorActionPreference = 'Stop'
$compose = Join-Path $PSScriptRoot '../infrastructure/compose.yaml'
$planArgs = @('--month', $Month, '--seed', $Seed)
if ($HistoryStart) { $planArgs += @('--history-start', $HistoryStart) }
if ($WarehouseProfiles) { $planArgs += '--warehouse-profiles' }
$json = & uv run --project $PSScriptRoot --locked python (Join-Path $PSScriptRoot 'generate_portfolio_month.py') @planArgs
if ($LASTEXITCODE -or $json -isnot [string]) { throw 'Portfolio month planning failed.' }
$payload = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json))
$shared = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'business_pilot.py')
$runner = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'portfolio_month.py')
"$shared`nportfolio_month_payload = '$payload'`n$runner" |
    docker compose -p $ComposeProject -f $compose exec -T odoo bash /bootstrap/odoo-entrypoint.sh odoo shell --database=enterpriseflow --no-http --log-level=error
if ($LASTEXITCODE) { throw 'Odoo portfolio month failed.' }
