from odoo import fields, models, _, api

from odoo.tools import float_is_zero, float_round, float_repr, float_compare
from odoo.exceptions import ValidationError, UserError, AccessError


class PosOrder(models.Model):
    _inherit = "pos.order"

    rounding = fields.Float(
        string="Rounding",
        compute="_compute_rounding",
        store=True,
        readonly=True,
    )

    def action_pos_order_paid(self):
        self.ensure_one()

        # TODO: add support for mix of cash and non-cash payments when both cash_rounding and only_round_cash_method are True
        if (
            not self.config_id.cash_rounding
            or self.config_id.only_round_cash_method
            and not any(p.payment_method_id.is_cash_count for p in self.payment_ids)
        ):
            total = self.amount_total
        else:
            total = float_round(
                self.amount_total,
                precision_rounding=self.config_id.rounding_method.rounding,
                rounding_method=self.config_id.rounding_method.rounding_method,
            )

        if self.config_id.pos_rounding_enabled:
            decimal = total - float(int(total))
            totalAmount = total
            roundingAmount = 0

            if decimal >= 0.5:
                roundingAmount = 1.0 - decimal
                totalAmount = float(int(total)) + 1.0
            elif decimal > 0:
                roundingAmount = -decimal
                totalAmount = float(int(total))

            if float_is_zero(
                totalAmount - self.amount_paid,
                precision_rounding=self.currency_id.rounding,
            ):
                self.write({"state": "paid"})
                return True

        isPaid = float_is_zero(
            total - self.amount_paid, precision_rounding=self.currency_id.rounding
        )

        if not isPaid and not self.config_id.cash_rounding:
            raise UserError(_("Order %s is not fully paid.", self.name))
        elif not isPaid and self.config_id.cash_rounding:
            currency = self.currency_id
            if self.config_id.rounding_method.rounding_method == "HALF-UP":
                maxDiff = currency.round(self.config_id.rounding_method.rounding / 2)
            else:
                maxDiff = currency.round(self.config_id.rounding_method.rounding)

            diff = currency.round(self.amount_total - self.amount_paid)
            if not abs(diff) <= maxDiff:
                raise UserError(_("Order %s is not fully paid.", self.name))

        self.write({"state": "paid"})
        return True

    @api.depends("amount_total", "amount_paid")
    def _compute_rounding(self):
        self.rounding = self.amount_paid - self.amount_total
