param(
    [Parameter(Mandatory)]
    [string]$OdooResults,
    [string]$ComposeProject = 'enterpriseflow-portfolio-history-landing'
)

$ErrorActionPreference = 'Stop'
$compose = Join-Path $PSScriptRoot '../integration/compose.yaml'
$expected = @(Get-Content -LiteralPath $OdooResults | ForEach-Object { $_ | ConvertFrom-Json -AsHashtable })
$sql = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'portfolio-history-totals.sql')
$rows = $sql | docker compose -p $ComposeProject -f $compose exec -T landing psql -U postgres -d enterpriseflow_landing -X -qAt -v ON_ERROR_STOP=1
if ($LASTEXITCODE) { throw 'Could not read portfolio history totals.' }
$actual = @($rows | ForEach-Object { $_ | ConvertFrom-Json -AsHashtable })
if ($actual.Count -ne $expected.Count -or !$actual.Count) { throw 'Warehouse and ERP month counts differ.' }

for ($index = 0; $index -lt $actual.Count; $index++) {
    $erp = $expected[$index]
    $warehouse = $actual[$index]
    foreach ($key in $warehouse.Keys) {
        if ($key -eq 'ending_stock_by_warehouse') {
            $erpStock = $erp[$key]
            $actualStock = $warehouse[$key]
            if ($erpStock.Count -ne $actualStock.Count) { throw "Warehouse count differs in $($erp.month)." }
            foreach ($code in $erpStock.Keys) {
                if (!$actualStock.Contains($code) -or $actualStock[$code] -ne $erpStock[$code]) {
                    throw "Ending stock differs for $code in $($erp.month)."
                }
            }
        } elseif ($key -eq 'purchase_received_units') {
            if ($warehouse[$key] -ne $erp.received_units) { throw "Ordered-line receipts differ in $($erp.month)." }
        } elseif (!$erp.Contains($key) -or $null -eq $warehouse[$key] -or $warehouse[$key] -ne $erp[$key]) {
            throw "ERP and warehouse values differ for $key in $($erp.month)."
        }
    }
}

$rows
