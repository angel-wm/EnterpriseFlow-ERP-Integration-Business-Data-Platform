with line_totals as (
    select
        document_id,
        sum(signed_line_untaxed) filter (where line_type = 'product') as line_untaxed,
        sum(company_currency_balance) as ledger_balance
    from {{ ref('fct_financial_line') }}
    group by document_id
)

select documents.document_id
from {{ ref('fct_financial_document') }} as documents
join {{ ref('dim_currency') }} as currency using (currency_id)
left join line_totals using (document_id)
where abs(documents.signed_untaxed + documents.signed_tax - documents.signed_gross)
        >= currency.rounding_increment / 2
    or abs(documents.signed_untaxed - coalesce(line_totals.line_untaxed, 0))
        >= currency.rounding_increment / 2
    or line_totals.ledger_balance is null
    or round(line_totals.ledger_balance, 2) <> 0
    or (documents.document_type in ('in_refund', 'out_refund') and documents.signed_gross > 0)
