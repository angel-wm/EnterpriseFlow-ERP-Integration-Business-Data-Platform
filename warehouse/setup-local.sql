\set ON_ERROR_STOP on
\getenv builder_password ENTERPRISEFLOW_DBT_BUILDER_PASSWORD
\getenv reader_password ENTERPRISEFLOW_DBT_READER_PASSWORD

BEGIN;
SELECT 'CREATE ROLE enterpriseflow_dbt LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'enterpriseflow_dbt')
\gexec
SELECT 'CREATE ROLE enterpriseflow_analytics_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'enterpriseflow_analytics_reader')
\gexec
SELECT format('ALTER ROLE enterpriseflow_dbt PASSWORD %L', :'builder_password')
\gexec
SELECT format('ALTER ROLE enterpriseflow_analytics_reader PASSWORD %L', :'reader_password')
\gexec

GRANT CONNECT ON DATABASE enterpriseflow_landing TO enterpriseflow_dbt, enterpriseflow_analytics_reader;
GRANT USAGE ON SCHEMA raw TO enterpriseflow_dbt;
GRANT SELECT ON raw.odoo_record TO enterpriseflow_dbt;

CREATE SCHEMA IF NOT EXISTS staging AUTHORIZATION enterpriseflow_dbt;
CREATE SCHEMA IF NOT EXISTS intermediate AUTHORIZATION enterpriseflow_dbt;
CREATE SCHEMA IF NOT EXISTS analytics AUTHORIZATION enterpriseflow_dbt;
GRANT USAGE ON SCHEMA analytics TO enterpriseflow_analytics_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO enterpriseflow_analytics_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE enterpriseflow_dbt IN SCHEMA analytics
    GRANT SELECT ON TABLES TO enterpriseflow_analytics_reader;
COMMIT;
