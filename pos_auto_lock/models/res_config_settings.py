# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    auto_lock_enabled = fields.Boolean(
        string="Enable POS Rounding",
        related="pos_config_id.auto_lock_enabled",
        readonly=False,
    )
    on_order_lock = fields.Boolean(
        string="Lock on Order",
        related="pos_config_id.on_order_lock",
        readonly=False,
        help="If enabled, the POS will lock automatically when an order is placed.",
    )
    on_payment_lock = fields.Boolean(
        string="Lock on Payment",
        related="pos_config_id.on_payment_lock",
        readonly=False,
        help="If enabled, the POS will lock automatically when a payment is made.",
    )
    auto_lock_time = fields.Integer(
        string="POS Autolock Time (seconds)",
        related="pos_config_id.auto_lock_time",
        readonly=False,
        help="Time in seconds after which the POS will automatically lock if no activity is detected.",
    )
