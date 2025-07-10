/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";
import DynamicSnippet from "@website/snippets/s_dynamic_snippet/000";

const DynamicSnippetProducts = DynamicSnippet.extend({
  selector: '.s_product_dynamic_snippet',


  /**
     * Gets the category search domain
     *
     * @private
     */
  _getCategorySearchDomain() {
    const searchDomain = [];
    let productCategoryId = this.$el.get(0).dataset.productCategoryId;
    if (productCategoryId && productCategoryId !== 'all') {
      if (productCategoryId === 'current') {
        productCategoryId = undefined;
        const productCategoryField = $("#product_details").find(".product_category_id");
        if (productCategoryField && productCategoryField.length) {
          productCategoryId = parseInt(productCategoryField[0].value);
        }
        if (!productCategoryId) {
          this.trigger_up('main_object_request', {
            callback: function (value) {
              if (value.model === "product.public.category") {
                productCategoryId = value.id;
              }
            },
          });
        }
        if (!productCategoryId) {

          const productTemplateId = $("#product_details").find(".product_template_id");
          if (productTemplateId && productTemplateId.length) {
            searchDomain.push(['public_categ_ids.product_tmpl_ids', '=', parseInt(productTemplateId[0].value)]);
          }
        }
      }
      if (productCategoryId) {
        searchDomain.push(['public_categ_ids', 'child_of', parseInt(productCategoryId)]);
      }
    }
    return searchDomain;
  },
  /**
    * Method to be overridden in child components in order to provide a search
    * domain if needed.
    * @override
    * @private
    */
  _getSearchDomain: function () {
    const searchDomain = this._super.apply(this, arguments);
    searchDomain.push(...this._getCategorySearchDomain());
    const productNames = this.$el.get(0).dataset.productNames;
    if (productNames) {
      const nameDomain = [];
      for (const productName of productNames.split(',')) {
        // Ignore empty names
        if (!productName.length) {
          continue;
        }
        if (nameDomain.length) {
          nameDomain.unshift('|');
        }
        nameDomain.push(...[
          '|', '|', ['name', 'ilike', productName],
          ['default_code', '=', productName],
          ['barcode', '=', productName],
        ]);
      }
      searchDomain.push(...nameDomain);
    }
    return searchDomain;
  },
  _getRpcParameters: function () {
    const productTemplateId = $("#product_details").find(".product_template_id");
    return Object.assign(this._super.apply(this, arguments), {
      productTemplateId: productTemplateId && productTemplateId.length ? productTemplateId[0].value : undefined,
    });
  },
});

publicWidget.registry.product_dynamic_snippet = DynamicSnippetProducts;

export default DynamicSnippetProducts;
