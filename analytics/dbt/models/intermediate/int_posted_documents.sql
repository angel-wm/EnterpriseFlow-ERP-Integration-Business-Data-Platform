select
    documents.*,
    case
        when document_type in ('out_refund', 'in_refund') then -1
        else 1
    end as document_sign,
    case
        when document_type in ('out_invoice', 'out_refund') then 'customer'
        when document_type in ('in_invoice', 'in_refund') then 'vendor'
    end as counterparty_role
from {{ ref('stg_odoo_account_moves') }} as documents
where state = 'posted'
    and document_type in ('out_invoice', 'out_refund', 'in_invoice', 'in_refund')
