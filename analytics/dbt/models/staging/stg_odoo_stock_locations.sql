select
    source_id as location_id,
    {{ attr('name') }} as name,
    {{ attr('location_id', 'bigint') }} as parent_location_id,
    {{ attr('usage') }} as usage,
    {{ attr('active', 'boolean') }} as active
from {{ ref('stg_odoo_records') }}
where model = 'stock.location'
