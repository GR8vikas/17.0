/** @odoo-module **/

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { useState } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class PosRoundingPaymentScreen extends PaymentScreen {
  static template = PaymentScreen.template;
  static components = PaymentScreen.components;

  static props = {
    ...PaymentScreen.props,
    isShown: { type: Boolean, optional: true }
  };

  setup() {
    super.setup();
    this.state = useState({
      isRoundingSelected: false
    });
  }

  toggleRounding() {
    this.state.isRoundingSelected = !this.state.isRoundingSelected;

    const order = this.currentOrder;
    if (this.state.isRoundingSelected && this.pos.config.pos_rounding_enabled) {
      const amount = order.get_total_with_tax();
      const decimal = amount - Math.floor(amount);
      const roundingDiff = this.getRoundedAmount(amount) - amount;
      const paymentMethodArray = this.pos.config.pos_rounding_payment_method_id;
      const paymentMethodId = paymentMethodArray[0];
      const paymentMethod = this.pos.payment_methods.find(method => method.id === paymentMethodId);
      let roundingAmount = 0;

      if (decimal >= 0.5) {
        roundingAmount = Math.ceil(amount) - amount;
      } else if (decimal > 0 && decimal < 0.5) {
        roundingAmount = Math.floor(amount) - amount;
      }
      console.log("Rounding Amount:", roundingAmount, "Rounding Diff:", roundingDiff);
      if (roundingAmount !== 0) {
        order.set_rounding_adjustment(roundingAmount);
        // const mainPaymentLine = order.add_paymentline(paymentMethod);
        // if (mainPaymentLine) {
        //   mainPaymentLine.set_amount(roundingDiff);
        // }
      }
    } else {
      order.set_rounding_adjustment(0);
    }
  }


  getRoundedAmount(amount) {
    const decimal = amount - Math.floor(amount);
    if (decimal >= 0.5) {
      return Math.ceil(amount);
    } else if (decimal > 0 && decimal < 0.5) {
      return Math.floor(amount);
    }
    return amount;
  }

  get isRoundingSelected() {
    return this.state.isRoundingSelected;
  }
};

registry.category("pos_screens").add("PaymentScreen", PosRoundingPaymentScreen, { force: true });