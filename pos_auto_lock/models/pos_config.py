from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "pos.config"

    auto_lock_enabled = fields.Boolean(string="POS Autolock Enabled", default=False)
    on_order_lock = fields.Boolean(
        string="Lock on Order",
        default=False,
        help="If enabled, the POS will lock automatically when an order is placed.",
    )
    on_payment_lock = fields.Boolean(
        string="Lock on Payment",
        default=False,
        help="If enabled, the POS will lock automatically when a payment is made.",
    )
    auto_lock_time = fields.Integer(
        string="POS Autolock Time (minutes)",
        default=15,
        help="Time in minutes after which the POS will automatically lock if no activity is detected.",
    )
