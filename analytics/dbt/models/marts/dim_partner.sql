select
    source_id as partner_id,
    {{ attr('name') }} as partner_name,
    {{ attr('ref') }} as partner_reference,
    {{ attr('active', 'boolean') }} as active,
    {{ attr('customer_rank', 'integer') }} > 0 as is_customer,
    {{ attr('supplier_rank', 'integer') }} > 0 as is_supplier
from {{ ref('stg_odoo_records') }}
where model = 'res.partner'
