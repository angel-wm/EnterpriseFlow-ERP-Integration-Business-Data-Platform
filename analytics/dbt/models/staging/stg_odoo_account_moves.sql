select
    source_id as document_id,
    {{ attr('name') }} as name,
    {{ attr('state') }} as state,
    {{ attr('date', 'date') }} as accounting_date,
    {{ attr('move_type') }} as document_type,
    {{ attr('partner_id', 'bigint') }} as partner_id,
    {{ attr('currency_id', 'bigint') }} as currency_id,
    {{ attr('reversed_entry_id', 'bigint') }} as reversed_document_id,
    {{ attr('invoice_origin') }} as invoice_origin,
    {{ attr('amount_untaxed', 'numeric') }} as untaxed,
    {{ attr('amount_tax', 'numeric') }} as tax,
    {{ attr('amount_total', 'numeric') }} as gross
from {{ ref('stg_odoo_records') }}
where model = 'account.move'
