from odoo import models, fields, api


class PosSession(models.Model):
    _inherit = "pos.session"

    def _loader_params_restaurant_table(self):

        result = super()._loader_params_restaurant_table()
        result["search_params"]["fields"].append("cashier_id")
        return result
