from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    enterpriseflow_require_purchase_justification = fields.Boolean(
        string="Require purchase justification",
        help="Require an internal reason before confirming purchase orders for this company.",
    )
