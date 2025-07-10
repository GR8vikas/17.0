from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ComboProductLine(models.Model):
    _name = "combo.product.line"
    _description = "Combo Product Line"

    combo_id = fields.Many2one("product.template", string="Combo")
    category = fields.Many2one(
        "product.public.category",
        string="Category",
    )

    inculded_all_products = fields.Boolean(
        string="Include All Products",
        default=False,
    )
    product_id = fields.Many2many("product.product", string="Product", required=True)
    quantity = fields.Float(string="Quantity", default=1.0, required=True)
    # uom_id = fields.Many2one(
    #     "uom.uom", string="Unit of Measure", related="product_id.uom_id", readonly=True
    # )
    # price_unit = fields.Float(related="product_id.list_price", string="Unit Price")
    mutliple_selection = fields.Boolean(
        string="Multiple Selection",
        default=False,
    )

    max_items = fields.Integer(
        string="Max Items",
        default=1,
    )

    min_items = fields.Integer(
        string="Min Items",
        default=1,
    )

    @api.constrains("max_items", "min_items")
    def _check_items_constraints(self):
        for record in self:
            if record.max_items < record.min_items:
                raise ValidationError(
                    _("Maximum items cannot be less than minimum items")
                )
            if record.min_items < 0:
                raise ValidationError(_("Minimum items cannot be negative"))
            if record.max_items < 1:
                raise ValidationError(_("Maximum items must be at least 1"))

    @api.onchange("inculded_all_products", "category")
    def _onchange_included_all_products(self):
        if self.inculded_all_products and self.category:
            domain = [("public_categ_ids", "child_of", self.category.id)]
            products = self.env["product.product"].search(domain)
            self.product_id = [(6, 0, products.ids)]
