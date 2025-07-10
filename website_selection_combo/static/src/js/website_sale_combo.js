/** @odoo-module **/

import { WebsiteSale } from '@website_sale/js/website_sale';
import { ComboProductDialog } from './combo_product_dialog';
import { jsonrpc } from '@web/core/network/rpc_service';
import { registry } from '@web/core/registry';
import { addButtonLoadingEffect } from '@web/legacy/js/core/minimal_dom';

WebsiteSale.include({
  /**
   * @override
   */
  init: function () {
    this._super.apply(this, arguments);
    this.dialog = this.bindService("dialog");
    this.orm = this.bindService("orm");
  },

  /**
   * @override
   */
  start: function () {
    const res = this._super.apply(this, arguments);
    this.$el.on('click', '.combo-product-link', this._onClickComboProduct.bind(this));

    // Check URL parameters for combo selections when on product page
    if (window.location.pathname.includes('/shop/') && window.location.pathname.includes('/product/')) {
      const urlParams = new URLSearchParams(window.location.search);
      const comboSelections = urlParams.get('combo_selections');

      if (comboSelections) {
        // Store selections in sessionStorage for use when Add to Cart is clicked
        sessionStorage.setItem('pendingComboSelections', comboSelections);
      }
    }
  },

  /**
   * Handle click on combo product link
   * @private
   */
  _onClickComboProduct: function (ev) {
    ev.preventDefault();
    const $link = $(ev.currentTarget);
    const href = $link.closest('a').attr('href');
    const lineId = $link.data('line-id');


    if (lineId) {
      const url = new URL(href, window.location.origin);
      url.searchParams.set('line_id', JSON.stringify(lineId));
      window.location.href = url.toString();
    } else {
      window.location.href = href;
    }
  },

  /**
   * Override the submit form to handle combo products
   * @override
   */
  _submitForm: async function () {
    if (!this.rootProduct || !this._super) {
      return Promise.reject(new Error('Invalid form submission state'));
    }

    const params = this.rootProduct;
    const productId = params.product_id;

    try {
      const isCombo = await jsonrpc('/website_selection_combo/is_combo_product', {
        product_id: productId
      });


      if (isCombo) {
        const storedSelections = sessionStorage.getItem('pendingComboSelections');
        sessionStorage.removeItem('pendingComboSelections');
        return await this._handleComboProduct(this.$form, productId, null, storedSelections);
      } else {
        const $product = $('#product_detail');
        const productTrackingInfo = $product.data('product-tracking-info');
        if (productTrackingInfo) {
          productTrackingInfo.quantity = params.quantity;
          $product.trigger('add_to_cart_event', [productTrackingInfo]);
        }

        params.add_qty = params.quantity;
        params.product_custom_attribute_values = JSON.stringify(params.product_custom_attribute_values);
        params.no_variant_attribute_values = JSON.stringify(params.no_variant_attribute_values);
        delete params.quantity;
        return this.addToCart(params);
      }
    } catch (error) {
      console.error('Error in submit form:', error);
      return this._super?.apply(this, arguments);
    }
  },

  /**
   * Check if product is a combo product
   * @private
   */
  _isComboProduct: async function (productId) {
    const result = await jsonrpc('/website_selection_combo/is_combo_product', {
      product_id: productId
    });
    return result;
  },

  /**
   * Handle combo product selection
   * @private
   */
  _handleComboProduct: async function ($form, productId, initialLineId = null, existingSelections = null) {
    try {
      const urlParams = new URLSearchParams(window.location.search);
      const lineId = urlParams.get('line_id') || initialLineId;
      let selections = existingSelections;

      const response = await jsonrpc('/website_selection_combo/get_combo_lines', {
        product_id: productId,
        line_id: lineId
      });
      const isInculde = await jsonrpc('/website_selection_combo/is_inculded_price', {
        product_id: productId
      });
      console.log('Combo lines response:', isInculde);
      const comboLines = response.combo_lines || [];
      const existingLineSelections = response.existing_selections;

      return new Promise((resolve, reject) => {
        debugger
        const dialogInstance = this.dialog.add(ComboProductDialog, {


          comboLines: comboLines,
          isInculde: isInculde,
          existingSelections: existingLineSelections || selections || [],
          hasPreselected: Boolean(lineId || selections),
          onConfirm: async (selectedProducts) => {
            try {

              const comboSelections = selectedProducts.map(category => ({
                category_id: category.category_id,
                products: category.products.map(p => ({
                  product_id: p.product_id,
                  quantity: p.quantity || 1
                }))
              }));

              const mainComboParams = {
                product_id: productId,
                add_qty: this.rootProduct.quantity || 1,
                is_combo_parent: true,
                combo_selections: JSON.stringify(comboSelections)
              };

              const mainResult = await this.addToCart(mainComboParams);

              if (mainResult && mainResult.cart_line_id) {
                const childPromises = [];

                selectedProducts.forEach((category) => {
                  category.products.forEach((product) => {
                    const childParams = {
                      product_id: product.product_id,
                      add_qty: product.quantity || 1,
                      is_combo_child: true,
                      combo_parent_line_id: mainResult.cart_line_id,
                      combo_category_id: category.category_id
                    };
                    childPromises.push(this.addToCart(childParams));
                  });
                });

                await Promise.all(childPromises);
              }

              resolve(mainResult);
            } catch (error) {
              console.error('Error adding combo to cart:', error);
              reject(error);
            }
          },
          onClose: async () => {
            const addToCartBtn = document.querySelector('#add_to_cart');
            if (addToCartBtn) {
              const restore = addButtonLoadingEffect(addToCartBtn);
              restore();
            }
            resolve();
          }
        });

        // Add click handler for close button after dialog is created


        const closeBtn = dialogInstance.el.querySelector('.btn-close');
        if (closeBtn) {
          closeBtn.addEventListener('click', () => dialogInstance.props.onClose());
        }


      });
    } catch (error) {
      console.error('Error handling combo product:', error);
      throw error;
    }
  },

});