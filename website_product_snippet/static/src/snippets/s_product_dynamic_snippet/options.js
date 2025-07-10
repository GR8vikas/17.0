/** @odoo-module **/
import { _t } from "@web/core/l10n/translation";
import options from "@web_editor/js/editor/snippets.options";
import dynamicSnippetOptions from "@website/snippets/s_dynamic_snippet/options";
import wUtils from "@website/js/utils";
import { ProductConfigDialog } from "../dialog_config/product_config_dialog";

const ProductDynamicSnippetOptions = dynamicSnippetOptions.extend({
  init() {
    this._super(...arguments);
    this.modelNameFilter = 'product.product';
    this.dialog = this.bindService("dialog");
    this.orm = this.bindService("orm");
    this.productCategories = {};
    this.categories = [];
  },

  onBuilt() {
    this._super(...arguments);
    this._openConfigDialog();
  },

  async _fetchProductCategories() {
    return this.orm.searchRead("product.public.category", wUtils.websiteDomain(this), ["id", "name"]);
  },

  _computeWidgetVisibility(widgetName, params) {
    if (this.isAlternativeProductSnippet && alternativeSnippetRemovedOptions.includes(widgetName)) {
      return false;
    }
    return this._super(...arguments);
  },

  async _renderCustomXML(uiFragment) {
    await this._super(...arguments);
    await this._renderProductCategorySelector(uiFragment);
  },

  async _renderProductCategorySelector(uiFragment) {
    const productCategories = await this._fetchProductCategories();
    console.log('productCategories', productCategories)
    productCategories.forEach(category => {
      this.productCategories[category.id] = category;
    });

    const productCategoriesSelectorEl = uiFragment.querySelector('[data-name="product_category_opt"]');
    if (productCategoriesSelectorEl) {
      return this._renderSelectUserValueWidgetButtons(productCategoriesSelectorEl, this.productCategories);
    }
  },

  _setOptionsDefaultValues() {
    this._setOptionValue('productCategoryId', 'all');
    this._super(...arguments);
  },

  _openConfigDialog: async function () {
    const currentFilterBy = this.$target[0].dataset.filterBy;
    const currentTemplateKey = this.$target[0].dataset.templateKey;
    const currentCategoryId = this.$target[0].dataset.productCategoryId;
    const categories = await this._fetchProductCategories();

    const props = {
      title: "Configure Product Snippet",
      categories: categories,
      initialValues: {
        filterBy: currentFilterBy,
        templateKey: currentTemplateKey,
        productCategoryId: currentCategoryId,
      },
      onConfirm: (values) => {
        this.$target[0].dataset.filterBy = values.filterBy;
        this.$target[0].dataset.templateKey = values.templateKey;
        this.$target[0].dataset.productCategoryId = values.productCategoryId;

        this._applyConfigValues({
          ...values,
          currentTemplateKey: currentTemplateKey
        });
      },
    };

    this.dialog.add(ProductConfigDialog, props);
  },

  _applyConfigValues(values) {
    try {
      if (values.filterBy) {
        const filterId = values.filterBy;
        this.$target[0].dataset.filterId = filterId;
        console.log(" Filter By:", filterId);
      }

      if (values.templateKey) {
        const existingClass = this._getTemplateClassFromKey(values.currentTemplateKey);
        console.log("Existing Template Key:", values.currentTemplateKey);
        this.$target.removeClass(existingClass);
        const templateClass = this._getTemplateClassFromKey(values.templateKey);
        console.log("Template Key:", values.templateKey);
        this.$target.addClass(templateClass);
      }

      if (values.productCategoryId) { // Fixed: was values.categoryId
        const categoryId = values.productCategoryId;
        this.$target[0].dataset.productCategoryId = categoryId;
        console.log("Category ID:", categoryId);
      }
      this._refreshSnippet();
    } catch (error) {
      console.error("Error applying config values:", error);
    }
  },

  _refreshSnippet() {
    this.trigger_up('widgets_start_request', {
      editableMode: true,
      $target: this.$target,
    });
  },

  _getTemplateClassFromKey(templateKey) {
    return templateKey.replace(/.*\.dynamic_filter_template_/, "s_");
  },
});

options.registry.product_dynamic_snippet = ProductDynamicSnippetOptions;
export default ProductDynamicSnippetOptions;