from odoo import Command
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged
from odoo.tests.common import new_test_user


@tagged("post_install", "-at_install")
class TestPurchaseJustification(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.po_double_validation = "one_step"
        cls.company.enterpriseflow_require_purchase_justification = True
        user_company = {"company_id": cls.company.id, "company_ids": [Command.set(cls.company.ids)]}
        cls.buyer = new_test_user(cls.env, login="eflow_test_buyer", groups="purchase.group_purchase_user",
                                  **user_company)
        cls.manager = new_test_user(cls.env, login="eflow_test_manager", groups="purchase.group_purchase_manager",
                                    **user_company)
        cls.outsider = new_test_user(cls.env, login="eflow_test_outsider", groups="base.group_user",
                                     **user_company)
        cls.supplier = cls.env["res.partner"].create({"name": "Synthetic test supplier"})
        cls.product = cls.env["product.product"].create({
            "name": "Synthetic test service", "type": "service", "purchase_ok": True,
        })

    def order_values(self, reason=False):
        return {
            "partner_id": self.supplier.id,
            "company_id": self.company.id,
            "enterpriseflow_purchase_justification": reason,
            "order_line": [Command.create({
                "product_id": self.product.id, "product_qty": 1, "price_unit": 50,
                "product_uom_id": self.product.uom_id.id,
            })],
        }

    def make_order(self, reason=False):
        return self.env["purchase.order"].with_user(self.buyer).create(self.order_values(reason))

    def test_buyer_confirms_documented_purchase(self):
        order = self.make_order()
        order.enterpriseflow_purchase_justification = "Replace a faulty component"
        order.button_confirm()
        self.assertEqual(order.state, "purchase")
        self.assertEqual(order.enterpriseflow_purchase_justification, "Replace a faulty component")

    def test_blank_and_whitespace_are_rejected(self):
        for reason in (False, " \t\n"):
            with self.subTest(reason=reason):
                order = self.make_order(reason)
                with self.assertRaisesRegex(UserError, "purchase justification"), self.env.cr.savepoint():
                    order.button_confirm()
                self.assertEqual(order.state, "draft")

    def test_orm_cannot_create_or_write_an_undocumented_confirmation(self):
        order = self.make_order()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            order.write({"state": "purchase"})
        self.assertEqual(order.state, "draft")
        model = self.env["purchase.order"].with_user(self.buyer).with_context(default_state="purchase")
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            model.create(self.order_values())

    def test_disabled_policy_preserves_historical_purchase(self):
        self.company.enterpriseflow_require_purchase_justification = False
        order = self.make_order()
        order.button_confirm()
        self.assertEqual(order.state, "purchase")
        self.company.enterpriseflow_require_purchase_justification = True
        order.partner_ref = "Historical order reference"
        self.assertEqual(order.state, "purchase")
        self.assertFalse(order.enterpriseflow_purchase_justification)

    def test_native_two_step_approval_is_preserved(self):
        self.company.write({"po_double_validation": "two_step", "po_double_validation_amount": 1})
        order = self.make_order("Stock replenishment")
        order.button_confirm()
        self.assertEqual(order.state, "to approve")
        order.button_approve()
        self.assertEqual(order.state, "to approve")
        order.with_user(self.manager).button_approve()
        self.assertEqual(order.state, "purchase")
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            order.enterpriseflow_purchase_justification = " "
        self.assertEqual(order.enterpriseflow_purchase_justification, "Stock replenishment")
        self.assertFalse(order.copy().enterpriseflow_purchase_justification)

    def test_native_access_restricts_users_and_company_policy(self):
        order = self.make_order("Synthetic requirement")
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            order.with_user(self.outsider).write({"enterpriseflow_purchase_justification": "Unauthorized edit"})
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.company.with_user(self.buyer).enterpriseflow_require_purchase_justification = False
        self.assertTrue(self.company.enterpriseflow_require_purchase_justification)

    def test_purchase_form_includes_the_control(self):
        view = self.env["purchase.order"].with_user(self.buyer).get_view(
            view_id=self.env.ref("purchase.purchase_order_form").id, view_type="form",
        )
        self.assertIn('name="enterpriseflow_purchase_justification"', view["arch"])
