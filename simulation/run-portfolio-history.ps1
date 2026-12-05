param(
    [ValidatePattern('^enterpriseflow-portfolio-[a-z0-9][a-z0-9-]*$')]
    [string]$ComposeProject = 'enterpriseflow-portfolio-history',
    [ValidatePattern('^\d{4}-(0[1-9]|1[0-2])$')]
    [string]$StartMonth = '2024-12',
    [ValidateRange(1, 24)]
    [int]$Months = 24,
    [ValidateRange(0, 2147483647)]
    [int]$Seed = 20261204,
    [switch]$WarehouseProfiles
)

$ErrorActionPreference = 'Stop'
$start = [datetime]::ParseExact("$StartMonth-01", 'yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture)
$script = Join-Path $PSScriptRoot 'run-portfolio-month.ps1'
for ($index = 0; $index -lt $Months; $index++) {
    $month = $start.AddMonths($index).ToString('yyyy-MM')
    & $script -ComposeProject $ComposeProject -Month $month -Seed $Seed -HistoryStart $StartMonth -WarehouseProfiles:$WarehouseProfiles
    if ($LASTEXITCODE) { throw "Portfolio history stopped at $month." }
}
