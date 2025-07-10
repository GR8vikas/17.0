/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";
import { _t } from "@web/core/l10n/translation";
import { ErrorPopup } from "@point_of_sale/app/errors/popups/error_popup";
import { useService } from "@web/core/utils/hooks";


patch(PosStore.prototype, {
  // setup() {
  //   super.setup();
  //   this.popup = useService("popup");
  // },
  async unsetTable() {
    debugger
    const order = this.get_order();
    const table = this.table;

    if (!table) {
      return super.unsetTable(...arguments);
    }

    if (order && order.booked) {
      const cashier = this.get_cashier();
      if (cashier) {
        table.cashier_id = cashier.name;
        await this.orm.write("restaurant.table", [table.id], {
          cashier_id: cashier.id
        });
      }
    }
    const json = order.export_as_JSON()
    const lastOrderChange = JSON.parse(json.last_order_preparation_change) || [];
    console.log("Order JSON:", json);
    console.log("Last Order Preparation Change:", lastOrderChange);
    if (order && order.orderlines && order.orderlines.length <= 0 && json.last_order_preparation_change.length == 2) {
      this.removeOrder(order);

      if (table) {
        table.cashier_id = false;
        await this.orm.write("restaurant.table", [table.id], {
          cashier_id: false,
        });
      }
    }

    await super.unsetTable(...arguments);
    console.log("Table unset successfully", order);
    console.log("Table:", table);
  },
  set_cashier(employee) {
    const table = this.table;
    // if (table && !table.cashier_id) {
    //   super.set_cashier(...arguments);

    // } else
    if (table && table.cashier_id && table.cashier_id[0] !== employee.id) {
      this.popup.add(ErrorPopup, {
        title: _t('Access Error'),
        body: _t('This table is already assigned to another cashier.')
      });
    } else {
      super.set_cashier(...arguments);
    }

  }
})