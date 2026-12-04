select locations.location_id, locations.name as location_name, locations.parent_location_id,
    locations.usage, locations.active, scope.warehouse_id
from {{ ref('stg_odoo_stock_locations') }} as locations
left join {{ ref('int_location_warehouse') }} as scope using (location_id)
