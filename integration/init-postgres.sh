#!/bin/bash
set -euo pipefail

export LANDING_LOADER_PASSWORD
LANDING_LOADER_PASSWORD=$(cat /run/secrets/loader_password)
psql --no-psqlrc --set ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
\getenv loader_password LANDING_LOADER_PASSWORD
CREATE ROLE enterpriseflow_loader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD :'loader_password';
ALTER DATABASE enterpriseflow_landing OWNER TO enterpriseflow_loader;
REVOKE ALL ON DATABASE enterpriseflow_landing FROM PUBLIC;
GRANT CONNECT ON DATABASE enterpriseflow_landing TO enterpriseflow_loader;
SQL
