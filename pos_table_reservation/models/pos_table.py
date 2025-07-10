from odoo import models, fields, api
from odoo.exceptions import UserError


class RestaurantTable(models.Model):
    _inherit = "restaurant.table"

    cashier_id = fields.Many2one(
        "hr.employee",
        string="Cashier",
        help="Name of the cashier who is currently serving this table.",
    )

    def get_cashier_name(self):
        print("======================", self.cashier_id.name)
        return self.cashier_id.name if self.cashier_id else False
