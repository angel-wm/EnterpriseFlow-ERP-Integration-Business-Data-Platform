param(
    [Parameter(Mandatory, ValueFromRemainingArguments = $true)]
    [string[]]$DbtArgs
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$project = Join-Path $root 'analytics/dbt'
$secret = Join-Path $root 'infrastructure/secrets/dbt-builder-password.txt'
$env:DBT_ENV_SECRET_ENTERPRISEFLOW_PASSWORD = [IO.File]::ReadAllText($secret).Trim()
$env:ENTERPRISEFLOW_DBT_TARGET = 'build'
try {
    & dbt @DbtArgs --project-dir $project --profiles-dir $project
    if ($LASTEXITCODE) {
        throw 'EnterpriseFlow dbt command failed.'
    }
} finally {
    Remove-Item Env:DBT_ENV_SECRET_ENTERPRISEFLOW_PASSWORD, Env:ENTERPRISEFLOW_DBT_TARGET
}
