$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$project = Join-Path $root 'analytics/dbt'
$secret = Join-Path $root 'infrastructure/secrets/dbt-reader-password.txt'

$env:DBT_ENV_SECRET_ENTERPRISEFLOW_PASSWORD = [IO.File]::ReadAllText($secret).Trim()
$env:ENTERPRISEFLOW_DBT_TARGET = 'reader'
$env:DBT_PROJECT_DIR = $project
$env:DBT_PROFILES_DIR = $project
$env:DBT_PATH = (Get-Command dbt -CommandType Application).Source
$env:DBT_TARGET_PATH = Join-Path $project 'target/mcp'
$env:DBT_LOG_PATH = Join-Path $project 'logs/mcp'
$env:DBT_SEND_ANONYMOUS_USAGE_STATS = 'false'
$env:DO_NOT_TRACK = 'true'
$env:DISABLE_SEMANTIC_LAYER = 'true'
$env:DISABLE_DISCOVERY = 'true'
$env:DISABLE_ADMIN_API = 'true'
$env:DISABLE_SQL = 'true'
$env:DISABLE_LSP = 'true'
$env:DISABLE_PRODUCT_DOCS = 'true'
$env:DISABLE_MCP_APPS = 'true'
$env:DBT_MCP_ENABLE_TOOLS = 'list,get_node_details_dev,get_lineage_dev'

& uvx --from dbt-mcp==2.10.3 dbt-mcp
exit $LASTEXITCODE
