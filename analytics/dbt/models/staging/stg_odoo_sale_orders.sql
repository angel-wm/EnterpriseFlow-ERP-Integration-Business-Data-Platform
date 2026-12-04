select
    source_id as sale_order_id,
    {{ attr('name') }} as name,
    {{ attr('state') }} as state,
    {{ attr('date_order', 'timestamp') }} as ordered_at_utc,
    {{ attr('partner_id', 'bigint') }} as customer_id,
    {{ attr('currency_id', 'bigint') }} as currency_id,
    {{ attr('warehouse_id', 'bigint') }} as warehouse_id,
    {{ attr('amount_total', 'numeric') }} as order_total
from {{ ref('stg_odoo_records') }}
where model = 'sale.order'
