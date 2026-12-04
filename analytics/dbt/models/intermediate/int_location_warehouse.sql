with recursive warehouse_locations as (
    select stock_location_id as location_id, warehouse_id
    from {{ ref('stg_odoo_warehouses') }}

    union

    select location.location_id, parent.warehouse_id
    from {{ ref('stg_odoo_stock_locations') }} as location
    join warehouse_locations as parent on location.parent_location_id = parent.location_id
)

select location_id, warehouse_id
from warehouse_locations
