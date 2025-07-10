from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "pos.config"

    pos_rounding_enabled = fields.Boolean(string="POS Rounding Enabled", default=False)

    pos_rounding_payment_method_id = fields.Many2one(
        "pos.payment.method", string="POS Rounding Payment Method"
    )
