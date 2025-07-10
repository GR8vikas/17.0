/** @odoo-module **/

import { Component } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";

export class ProductConfigDialog extends Component {
  static template = 'website_product_snippet.product_config_dialog';
  static components = { Dialog };

  setup() {
    this.state = {
      filterBy: this.props.initialValues?.filterBy || '1',
      templateKey: this.props.initialValues?.templateKey || 'website_sale.dynamic_filter_template_product_product_borderless_1',
      productCategoryId: this.props.initialValues?.productCategoryId || 'all',
    };
    this.categories = this.props.categories;
  }

  confirm() {
    this.props.onConfirm(this.state);
    this.props.close();
  }
}
