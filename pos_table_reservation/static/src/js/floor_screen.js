/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { FloorScreen } from "@pos_restaurant/app/floor_screen/floor_screen";
import { _t } from "@web/core/l10n/translation";
import { ErrorPopup } from "@point_of_sale/app/errors/popups/error_popup";
import { useService } from "@web/core/utils/hooks";

patch(FloorScreen.prototype, {
  setup() {
    super.setup();
    this.popup = useService("popup");
  },

  async onSelectTable(table, ev) {
    debugger
    console.log("Selected table:", table);
    console.log("Selected table cashier:", table.cashier_id);
    const cashier = this.pos.get_cashier();
    if (!table.cashier_id) {
      await super.onSelectTable(...arguments);
      // this.pos.reset_cashier();
      // await this.pos.showTempScreen('LoginScreen');
    }
    else if ((Array.isArray(table.cashier_id) && table.cashier_id[0] === cashier.id) ||
      (!Array.isArray(table.cashier_id) && table.cashier_id === cashier.name)) {
      await super.onSelectTable(...arguments);
    } else {
      await this.popup.add(ErrorPopup, {
        title: _t('Access Error'),
        body: _t('This table is already assigned to another cashier.')
      });
      return;
    }
  }
})