from odoo import fields, models
import json
from collections import defaultdict


class ResCompany(models.Model):
    _inherit = "pos.config"

    def get_tables_order_count_and_printing_changes(self):
        result = super().get_tables_order_count_and_printing_changes()
        tables = self.env["restaurant.table"].search(
            [("id", "in", [r["id"] for r in result])]
        )
        table_dict = {table.id: table for table in tables}

        for entry in result:
            table = table_dict.get(entry["id"])
            if table:
                entry["cashier_id"] = (
                    [table.cashier_id.id, table.cashier_id.name]
                    if table.cashier_id
                    else False
                )
        print("===============", result)
        return result
