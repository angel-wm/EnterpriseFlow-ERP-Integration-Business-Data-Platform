$ErrorActionPreference = 'Stop'
$keyFile = Join-Path $PSScriptRoot 'secrets/odoo-mcp-key.txt'
if (-not (Test-Path -LiteralPath $keyFile -PathType Leaf)) {
    throw 'Create the local Odoo MCP key using the ERP setup guide.'
}

$env:ODOO_API_KEY = [System.IO.File]::ReadAllText($keyFile).Trim()
if ($env:ODOO_API_KEY -cnotmatch '^[a-f0-9]{40}$') {
    throw 'The local Odoo MCP API key format is invalid.'
}
$port = $env:ENTERPRISEFLOW_ODOO_PORT
if (-not $port) {
    $port = '8069'
}
$env:ODOO_URL = "http://127.0.0.1:$port"
$env:ODOO_DB = 'enterpriseflow'
$env:ODOO_YOLO = 'read'
$env:ODOO_RPC_TRANSPORT = 'json2'
$env:ODOO_MCP_ENABLE_METHOD_CALLS = 'false'
$env:ODOO_MCP_TRANSPORT = 'stdio'

& uvx --from mcp-server-odoo==0.9.0 mcp-server-odoo
exit $LASTEXITCODE
