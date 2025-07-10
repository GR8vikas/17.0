from odoo import models, fields, api
import json
import logging

_logger = logging.getLogger(__name__)


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    is_combo_parent = fields.Boolean("Is Combo Parent", default=False)
    is_combo_child = fields.Boolean("Is Combo Child", default=False)
    combo_parent_line_id = fields.Many2one("sale.order.line", "Combo Parent Line")
    combo_child_line_ids = fields.One2many(
        "sale.order.line", "combo_parent_line_id", "Combo Child Lines"
    )
    combo_category_id = fields.Integer("Combo Category ID")
    combo_selections = fields.Text("Combo Selections JSON")

    def _get_combo_hierarchy_data(self):
        """Get structured combo data for cart display"""
        combo_lines = []
        processed_parent_ids = set()

        for line in self.filtered(
            lambda l: l.is_combo_parent and l.id not in processed_parent_ids
        ):
            combo_data = {
                "parent_line": line,
                "child_lines": line.combo_child_line_ids.sorted(
                    lambda l: (l.combo_category_id, l.id)
                ),
                "combo_selections": (
                    json.loads(line.combo_selections) if line.combo_selections else []
                ),
            }
            combo_lines.append(combo_data)
            processed_parent_ids.add(line.id)

        return combo_lines

    def _action_launch_stock_rule(self, previous_product_uom_qty=False):
        """Override to handle combo products in stock moves"""
        if self._context.get("skip_procurement"):
            return True

        non_combo_lines = self.filtered(lambda l: not l.is_combo_parent)
        result = True
        if non_combo_lines:
            result = super(SaleOrderLine, non_combo_lines)._action_launch_stock_rule(
                previous_product_uom_qty
            )

        combo_lines = self.filtered(lambda l: l.is_combo_parent)
        if combo_lines:
            for line in combo_lines:

                if line.combo_selections:

                    combo_selections = json.loads(line.combo_selections)

                    for category in combo_selections:
                        for product_data in category.get("products", []):
                            product_id = product_data.get("product_id")
                            quantity = product_data.get("quantity", 1)
                            if product_id and quantity:
                                product = self.env["product.product"].browse(product_id)
                                if product.exists():
                                    # Get parent line sequence and add 1
                                    print("===========", line.sequence)
                                    sequence = line.sequence + 1 if line.sequence else 1

                                    self.env["sale.order.line"].create(
                                        {
                                            "order_id": line.order_id.id,
                                            "product_id": product.id,
                                            "product_uom_qty": float(quantity),
                                            "price_unit": 0.0,
                                            "is_combo_child": True,
                                            "combo_parent_line_id": line.id,
                                            "combo_category_id": category.get(
                                                "category_id"
                                            ),
                                            "sequence": sequence,
                                        }
                                    )

        return result

    @api.depends("product_id", "product_uom", "product_uom_qty", "combo_selections")
    def _compute_price_unit(self):
        for line in self:
            if line.qty_invoiced > 0 or (
                line.product_id.expense_policy == "cost" and line.is_expense
            ):
                continue
            if not line.product_uom or not line.product_id:
                line.price_unit = 0.0
            else:
                line = line.with_company(line.company_id)
                price = line._get_display_price()

                if line.is_combo_parent and line.product_id.combo_product:
                    if line.product_id.inculded_price and line.combo_selections:
                        combo_selections = json.loads(line.combo_selections)
                        additional_price = 0.0

                        for category in combo_selections:
                            for product_data in category.get("products", []):
                                product_id = product_data.get("product_id")
                                qty = product_data.get("quantity", 1)
                                original_qty = product_data.get(
                                    "original_quantity", qty
                                )

                                if product_id:
                                    product = self.env["product.product"].browse(
                                        product_id
                                    )
                                    if product.exists():
                                        additional_price += product.list_price * float(
                                            original_qty
                                        )

                        price += additional_price

                line.price_unit = (
                    line.product_id._get_tax_included_unit_price_from_price(
                        price,
                        line.currency_id or line.order_id.currency_id,
                        product_taxes=line.product_id.taxes_id.filtered(
                            lambda tax: tax.company_id == line.env.company
                        ),
                        fiscal_position=line.order_id.fiscal_position_id,
                    )
                )
