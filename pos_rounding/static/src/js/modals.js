/** @odoo-module */

import { Order } from "@point_of_sale/app/store/models";
import { patch } from "@web/core/utils/patch";
import { round_pr } from "@web/core/utils/numbers";

patch(Order.prototype, {
  get_rounding_applied() {
    const rounding = this.rounding_adjustment || 0;
    return parseFloat(rounding);
  },

  set_rounding_adjustment(amount) {
    this.rounding_adjustment = parseFloat(amount) || 0;
  },


});