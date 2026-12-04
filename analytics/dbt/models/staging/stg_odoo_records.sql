{% set origin = env_var('ENTERPRISEFLOW_ODOO_URL', 'http://127.0.0.1:8069').rstrip('/') %}
{% set source_key = var('odoo_source', origin ~ '|enterpriseflow') %}

select
    model,
    source_id,
    source_write_date as source_write_date_utc,
    payload
from {{ source('odoo', 'odoo_record') }}
where missing_at is null
    and source = '{{ source_key | replace("'", "''") }}'
