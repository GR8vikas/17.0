/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

patch(PaymentScreen.prototype, {

  async afterOrderValidation(suggestToSync = true) {
    debugger
    await super.afterOrderValidation(...arguments);
    if (this.pos.config.on_payment_lock && this.pos.config.iface_print_auto) {
      this.pos.reset_cashier();


      await this.pos.showTempScreen('LoginScreen')
    }

  }
})