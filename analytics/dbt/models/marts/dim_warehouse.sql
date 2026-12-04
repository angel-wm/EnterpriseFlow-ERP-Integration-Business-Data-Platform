select warehouse_id, warehouse_code, name as warehouse_name, stock_location_id, active
from {{ ref('stg_odoo_warehouses') }}
