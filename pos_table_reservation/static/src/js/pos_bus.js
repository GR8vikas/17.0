/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosBus } from "@point_of_sale/app/bus/pos_bus_service";

patch(PosBus.prototype, {
  async ws_syncTableCount(data) {
    await super.ws_syncTableCount(...arguments);
    debugger
    for (const table of data) {
      const table_obj = this.pos.tables_by_id[table.id];
      if (table_obj) {
        table_obj.cashier_id = table.cashier_id;
      }
    }
  },
})