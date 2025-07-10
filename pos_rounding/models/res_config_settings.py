# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_rounding_enabled = fields.Boolean(
        string="Enable POS Rounding",
        related="pos_config_id.pos_rounding_enabled",
        readonly=False,
    )

    pos_rounding_journal_id = fields.Many2one(
        related="pos_config_id.pos_rounding_payment_method_id",
        string="Rounding Payment Method",
        readonly=False,
    )
