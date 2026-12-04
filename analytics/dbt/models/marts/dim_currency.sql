select
    source_id as currency_id,
    {{ attr('name') }} as currency_code,
    {{ attr('rounding', 'numeric') }} as rounding_increment,
    {{ attr('active', 'boolean') }} as active
from {{ ref('stg_odoo_records') }}
where model = 'res.currency'
