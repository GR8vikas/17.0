from odoo import models, fields, api, _


class ProductTemplate(models.Model):
    _inherit = "product.template"

    combo_product = fields.Boolean(string="Combo product", default=False)
    inculded_price = fields.Boolean(
        string="Include Price",
        default=False,
    )
    product_line_ids = fields.One2many(
        "combo.product.line", "combo_id", string="Product Lines"
    )
