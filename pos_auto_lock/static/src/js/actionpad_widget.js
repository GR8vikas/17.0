/** @odoo-module */
import { patch } from "@web/core/utils/patch";
import { ActionpadWidget } from "@point_of_sale/app/screens/product_screen/action_pad/action_pad";
/**
 * @props partner
 */

patch(ActionpadWidget.prototype, {

    async submitOrder() {
        debugger
        await super.submitOrder(...arguments);
        if (this.pos.config.on_order_lock) {
            this.pos.reset_cashier();
            await this.pos.showTempScreen('LoginScreen');
        }

    },

});
