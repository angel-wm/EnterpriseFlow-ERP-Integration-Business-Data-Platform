select
    document_id, name as document_number, accounting_date, document_type, counterparty_role,
    partner_id, currency_id, reversed_document_id, invoice_origin,
    document_sign * untaxed as signed_untaxed,
    document_sign * tax as signed_tax,
    document_sign * gross as signed_gross
from {{ ref('int_posted_documents') }}
