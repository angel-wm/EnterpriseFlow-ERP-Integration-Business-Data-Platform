#!/bin/bash
set -euo pipefail

export ODOO_DB_PASSWORD
ODOO_DB_PASSWORD=$(cat /run/secrets/odoo_db_password)

psql --no-psqlrc --set ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
\getenv odoo_db_password ODOO_DB_PASSWORD
CREATE ROLE odoo LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD :'odoo_db_password';
CREATE DATABASE enterpriseflow OWNER odoo;
REVOKE ALL ON DATABASE enterpriseflow FROM PUBLIC;
GRANT CONNECT ON DATABASE enterpriseflow TO odoo;
SQL
