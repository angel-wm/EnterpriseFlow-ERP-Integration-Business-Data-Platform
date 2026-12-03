from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    enterpriseflow_purchase_justification = fields.Text(
        string="Purchase justification",
        tracking=True,
        copy=False,
        help="Internal business reason for this purchase. Enter it before confirming the order.",
    )
    enterpriseflow_purchase_justification_required = fields.Boolean(
        related="company_id.enterpriseflow_require_purchase_justification",
    )

    def _enterpriseflow_justification_missing(self):
        self.ensure_one()
        return self.enterpriseflow_purchase_justification_required and not (
            self.enterpriseflow_purchase_justification or ""
        ).strip()

    def _confirmation_error_message(self):
        message = super()._confirmation_error_message()
        if message:
            return message
        if self._enterpriseflow_justification_missing():
            return _("Enter a purchase justification before confirming this order.")
        return False

    @api.constrains("state", "company_id", "enterpriseflow_purchase_justification")
    def _check_enterpriseflow_purchase_justification(self):
        for order in self:
            if order.state in ("to approve", "purchase") and order._enterpriseflow_justification_missing():
                raise ValidationError(_("Enter a purchase justification before confirming this order."))

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        # Include status or company values supplied by ORM defaults.
        orders._check_enterpriseflow_purchase_justification()
        return orders
