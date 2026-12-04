select
    source_id as account_line_id,
    {{ attr('move_id', 'bigint') }} as document_id,
    {{ attr('product_id', 'bigint') }} as product_id,
    {{ attr('currency_id', 'bigint') }} as currency_id,
    {{ attr('display_type') }} as line_type,
    {{ attr('quantity', 'numeric') }} as quantity,
    {{ attr('price_subtotal', 'numeric') }} as line_untaxed,
    {{ attr('amount_currency', 'numeric') }} as amount_currency,
    {{ attr('balance', 'numeric') }} as ledger_balance
from {{ ref('stg_odoo_records') }}
where model = 'account.move.line'
