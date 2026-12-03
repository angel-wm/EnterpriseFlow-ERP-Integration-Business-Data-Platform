"""Configure the fictional company from an Odoo shell."""

company = env.ref("base.main_company")
company.write(
    {
        "name": "Nexus Distribution",
        "country_id": env.ref("base.pa").id,
        "currency_id": env.ref("base.USD").id,
    }
)
env.cr.commit()
print(f"{company.name}: {company.country_id.code}/{company.currency_id.name}")
