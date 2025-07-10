/** @odoo-module **/
import { Component, useState, onMounted } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { useService } from "@web/core/utils/hooks";

export class ComboProductDialog extends Component {
  static template = 'website_selection_combo.ComboProductDialog';
  static components = { Dialog };

  setup() {
    this.rpcService = useService("rpc");

    this.state = useState({
      selectedProducts: {},
      comboCategories: this.props.comboLines || [],
      errors: {},
      totalPrice: 0
    });

    const originalClose = this.props.close;
    this.props.close = () => {
      if (originalClose) {
        originalClose();
      }
      window.location.reload();
    };

    onMounted(() => {
      if (this.props.existingSelections) {
        this.preSelectProducts(this.props.existingSelections);
      }
      this.calculateTotalPrice(this.props.isInculde);
    });
  }

  preSelectProducts(existingSelections) {
    try {
      const selections = typeof existingSelections === 'string'
        ? JSON.parse(existingSelections)
        : existingSelections;

      selections.forEach(category => {
        const categoryId = category.category_id;
        if (!this.state.selectedProducts[categoryId]) {
          this.state.selectedProducts[categoryId] = [];
        }

        category.products.forEach(product => {
          const comboCategory = this.state.comboCategories.find(c => c.category_id === categoryId);
          const comboProduct = comboCategory?.products.find(p => p.id === product.product_id);

          if (comboProduct) {
            this.state.selectedProducts[categoryId].push({
              ...comboProduct,
              quantity: product.quantity || 1
            });
          }
        });
        this.calculateTotalPrice();

      });
    } catch (error) {
      console.error('Error pre-selecting products:', error);
    }
  }

  validateSelection(category) {
    const selectedCount = (this.state.selectedProducts[category.category_id] || []).length;
    if (selectedCount < category.min_items) {
      this.state.errors[category.category_id] = `Please select at least ${category.min_items} items`;
      return false;
    }
    if (selectedCount > category.max_items) {
      this.state.errors[category.category_id] = `Please select no more than ${category.max_items} items`;
      return false;
    }
    delete this.state.errors[category.category_id];
    return true;
  }

  handleCardClick(ev, categoryId, product) {
    // Don't toggle if clicking on quantity controls
    if (ev.target.closest('.quantity-controls')) {
      return;
    }
    this.toggleProduct(categoryId, product);
  }

  toggleProduct(categoryId, product) {
    if (!this.state.selectedProducts[categoryId]) {
      this.state.selectedProducts[categoryId] = [];
    }
    const category = this.state.comboCategories.find(c => c.category_id === categoryId);
    const currentSelection = this.state.selectedProducts[categoryId];
    const productIndex = currentSelection.findIndex(p => p.id === product.id);

    if (productIndex === -1) {
      // Adding product
      if (!category.multiple_selection && currentSelection.length > 0) {
        currentSelection.length = 0;
      }
      if (currentSelection.length < category.max_items) {
        currentSelection.push({
          ...product,
          quantity: 1
        });
      }
    } else {
      currentSelection.splice(productIndex, 1);
    }

    console.log(currentSelection);
    this.validateSelection(category);
    this.calculateTotalPrice();
  }

  getProductQuantity(categoryId, productId) {
    const selectedProducts = this.state.selectedProducts[categoryId] || [];
    const product = selectedProducts.find(p => p.id === productId);
    return product ? product.quantity : 1;
  }

  changeQuantity(ev, categoryId, productId, delta) {
    ev.stopPropagation();
    const selectedProducts = this.state.selectedProducts[categoryId] || [];
    const productIndex = selectedProducts.findIndex(p => p.id === productId);

    if (productIndex !== -1) {
      const currentQuantity = selectedProducts[productIndex].quantity || 1;
      const newQuantity = Math.max(1, currentQuantity + delta);
      selectedProducts[productIndex].quantity = newQuantity;
      this.calculateTotalPrice();
    }
  }

  onQuantityChange(ev, categoryId, productId) {
    ev.stopPropagation();
    const value = parseInt(ev.target.value) || 1;
    const selectedProducts = this.state.selectedProducts[categoryId] || [];
    const productIndex = selectedProducts.findIndex(p => p.id === productId);

    if (productIndex !== -1) {
      selectedProducts[productIndex].quantity = Math.max(1, value);
      this.calculateTotalPrice();
    }
  }


  calculateTotalPrice(isInculde = this.props.isInculde) {
    debugger
    let total = 0;
    Object.values(this.state.selectedProducts).forEach(products => {
      products.forEach(product => {
        if (isInculde) {
          total += (product.price || 0) * (product.quantity || 1);
        }
      });
    });
    this.state.totalPrice = total.toFixed(2);
  }

  async onConfirm() {
    const hasErrors = this.state.comboCategories.some(category => !this.validateSelection(category));
    if (hasErrors) {
      return;
    }

    const selectedProducts = Object.entries(this.state.selectedProducts).map(([categoryId, products]) => ({
      category_id: parseInt(categoryId),
      product_ids: products.map(p => p.id),
      products: products.map(p => ({
        product_id: p.id,
        quantity: p.quantity || 1,
        price: p.price || 0.0
      }))
    }));

    if (this.props.onConfirm) {
      await this.props.onConfirm(selectedProducts);
    }
    if (this.props.close) {
      const addToCartBtn = document.querySelector('#add_to_cart');
      if (addToCartBtn) {
        addToCartBtn.classList.remove('o_website_btn_loading', 'disabled', 'pe-none');
      }
      this.props.close();
      window.location.reload();
    }
  }

  onCancel() {
    const addToCartBtn = document.querySelector('#add_to_cart');
    if (addToCartBtn) {
      addToCartBtn.classList.remove('o_website_btn_loading', 'disabled', 'pe-none');
    }
    if (this.props.onCancel) {
      this.props.onCancel();
    }
    this.props.close();
  }
}