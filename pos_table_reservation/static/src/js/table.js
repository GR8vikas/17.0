/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { Table } from "@pos_restaurant/app/floor_screen/table";

patch(Table.prototype, {
  setup() {
    super.setup();
    this.cashier_name = this.props.table.cashier_id[1] || '';
  }
})