/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { ReceiptScreen } from "@point_of_sale/app/screens/receipt_screen/receipt_screen";

patch(ReceiptScreen.prototype, {
  async orderDone() {
    await super.orderDone(...arguments);
    if (this.pos.config.on_payment_lock) {
      this.pos.reset_cashier();
      await this.pos.showTempScreen('LoginScreen');
    }

  }

})