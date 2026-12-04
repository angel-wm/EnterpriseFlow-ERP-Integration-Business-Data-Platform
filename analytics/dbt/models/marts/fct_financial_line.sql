select
    lines.account_line_id, lines.document_id, lines.product_id, lines.currency_id,
    documents.accounting_date, lines.line_type,
    documents.document_sign * lines.quantity as signed_quantity,
    documents.document_sign * lines.line_untaxed as signed_line_untaxed,
    lines.amount_currency as native_amount_currency,
    lines.ledger_balance as company_currency_balance
from {{ ref('stg_odoo_account_lines') }} as lines
join {{ ref('int_posted_documents') }} as documents using (document_id)
