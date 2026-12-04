select
    source_id as purchase_order_id,
    {{ attr('name') }} as name,
    {{ attr('state') }} as state,
    {{ attr('date_order', 'timestamp') }} as ordered_at_utc,
    {{ attr('partner_id', 'bigint') }} as supplier_id,
    {{ attr('currency_id', 'bigint') }} as currency_id,
    {{ attr('amount_total', 'numeric') }} as order_total
from {{ ref('stg_odoo_records') }}
where model = 'purchase.order'
