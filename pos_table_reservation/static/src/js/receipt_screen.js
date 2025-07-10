/** @odoo-module */

import { ReceiptScreen } from "@point_of_sale/app/screens/receipt_screen/receipt_screen";
import { Order } from "@point_of_sale/app/store/models";
import { patch } from "@web/core/utils/patch";



patch(ReceiptScreen.prototype, {
  get nextScreen() {

    if (this.pos.config.module_pos_restaurant) {
      const table = this.pos.table;
      const order = this.pos.get_order();
      if (table) {
        table.cashier_id = false;
        this.orm.write("restaurant.table", [table.id], {
          cashier_id: false,
        });
        if (order) {
          order.setBooked(false);
        }
      }
      return { name: "FloorScreen", props: { floor: table ? table.floor : null } };
    } else {
      return super.nextScreen;
    }
  },
});