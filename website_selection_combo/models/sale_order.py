from odoo import models, fields, api, http
import json
from urllib.parse import urlparse, parse_qs


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _cart_update(
        self, product_id=None, line_id=None, add_qty=0, set_qty=0, **kwargs
    ):
        """Override to handle combo products"""
        product = self.env["product.product"].browse(product_id)

        parsed_url = urlparse(http.request.httprequest.environ["HTTP_REFERER"])
        query_params = parse_qs(parsed_url.query)
        url_line_id = query_params.get("line_id", [None])[0]
        print("========== url_line_id:", url_line_id)
        print("=============line_id:", line_id)
        int_line = int(line_id) if line_id else None
        int_url_line_id = int(url_line_id) if url_line_id else None

        if int_line == int_url_line_id:
            existing_line = self.env["sale.order.line"].browse(line_id)
            if existing_line and existing_line.exists():
                existing_line.write(
                    {
                        "combo_selections": kwargs.get("combo_selections", "[]"),
                    }
                )
                return {
                    "line_id": existing_line.id,
                    "quantity": existing_line.product_uom_qty,
                    "option_ids": existing_line.option_line_ids.ids,
                }

        if (
            product.combo_product
            and not self._context.get("skip_combo_check")
            and kwargs.get("combo_selections")
        ):
            existing_line = self._find_matching_combo_line(
                product_id, kwargs.get("combo_selections")
            )
            print("========== existing_line:", existing_line)
            if existing_line:
                line_id = existing_line.id
                try:
                    if add_qty:
                        add_qty = int(add_qty)
                except ValueError:
                    add_qty = 1

                try:
                    if set_qty:
                        set_qty = int(set_qty)
                except ValueError:
                    set_qty = 0

                quantity = 0
                if set_qty:
                    quantity = set_qty
                elif add_qty is not None:
                    if existing_line:
                        quantity = existing_line.product_uom_qty + (add_qty or 0)
                else:
                    quantity = add_qty or 0

                if quantity > 0:
                    quantity, warning = self._verify_updated_quantity(
                        existing_line,
                        product_id,
                        quantity,
                        **kwargs,
                    )
                else:

                    warning = ""

            else:
                kwargs["is_combo_parent"] = True
                quantity = 0

        if kwargs.get("product_custom_attribute_values"):
            kwargs["product_custom_attribute_values"] = json.loads(
                kwargs["product_custom_attribute_values"]
            )
        if kwargs.get("no_variant_attribute_values"):
            kwargs["no_variant_attribute_values"] = [
                (4, int(ptav))
                for ptav in json.loads(kwargs["no_variant_attribute_values"])
            ]

        result = super()._cart_update(
            product_id=product_id,
            line_id=line_id,
            add_qty=add_qty,
            set_qty=set_qty,
            **kwargs,
        )

        if result and result.get("line_id"):
            line = self.env["sale.order.line"].browse(result["line_id"])
            if kwargs.get("is_combo_parent"):
                line.write(
                    {
                        "is_combo_parent": True,
                        "combo_selections": kwargs.get("combo_selections", "[]"),
                    }
                )
            elif kwargs.get("is_combo_child"):
                line.write(
                    {
                        "is_combo_child": True,
                        "combo_parent_line_id": kwargs.get("combo_parent_line_id"),
                        "combo_category_id": kwargs.get("combo_category_id"),
                        "price_unit": 0,
                    }
                )

        return result

    def get_combo_cart_lines(self):
        """Get cart lines organized by combo structure"""
        regular_lines = self.order_line.filtered(
            lambda l: not l.is_combo_parent and not l.is_combo_child
        )
        combo_groups = self.order_line.filtered(
            "is_combo_parent"
        )._get_combo_hierarchy_data()
        return {"regular_lines": regular_lines, "combo_groups": combo_groups}

    def _find_matching_combo_line(self, product_id, combo_selections):
        """Find existing combo line with exactly matching selections"""
        try:
            if not combo_selections or combo_selections == "[]":
                return self.order_line.filtered(
                    lambda l: l.is_combo_parent
                    and l.product_id.id == product_id
                    and (not l.combo_selections or l.combo_selections == "[]")
                )[:1]

            if isinstance(combo_selections, str):
                new_selections = json.loads(combo_selections)
            else:
                new_selections = combo_selections

            for line in self.order_line.filtered(
                lambda l: l.is_combo_parent and l.product_id.id == product_id
            ):
                if not line.combo_selections:
                    continue

                try:
                    existing_selections = json.loads(line.combo_selections)
                    if self._compare_combo_selections(
                        existing_selections, new_selections
                    ):
                        return line
                except json.JSONDecodeError:
                    continue
            return False
        except (json.JSONDecodeError, TypeError):
            return False

    def _compare_combo_selections(self, selections1, selections2):
        """Compare two combo selections for exact equality"""
        if not selections1 or not selections2:
            return False

        if len(selections1) != len(selections2):
            return False

        def normalize_selection(selection):
            normalized = []
            for category in selection:
                category_products = []
                for product in category.get("products", []):

                    prod_dict = {
                        "product_id": product.get("product_id") or product.get("id"),
                        "quantity": int(product.get("quantity", 1)),
                        "price": float(product.get("price", 0)),
                    }

                    if product.get("attributes"):
                        prod_dict["attributes"] = dict(product.get("attributes"))
                    category_products.append(prod_dict)

                sorted_products = sorted(
                    category_products,
                    key=lambda x: (
                        x["product_id"],
                        x["quantity"],
                        x["price"],
                        str(x.get("attributes", {})),
                    ),
                )

                normalized.append(
                    {
                        "category_id": category.get("category_id"),
                        "products": sorted_products,
                    }
                )

            return sorted(normalized, key=lambda x: x["category_id"])

        norm_sel1 = normalize_selection(selections1)
        norm_sel2 = normalize_selection(selections2)

        return norm_sel1 == norm_sel2

    def _verify_updated_quantity(self, order_line, product_id, new_qty, **kwargs):
        """Override to handle combo product quantities"""
        verified_qty, warning = super()._verify_updated_quantity(
            order_line, product_id, new_qty, **kwargs
        )

        if order_line.is_combo_parent and order_line.combo_selections:
            try:
                combo_selections = json.loads(order_line.combo_selections)
                for category in combo_selections:
                    for product in category.get("products", []):
                        original_qty = int(
                            product.get(
                                "original_quantity",
                                (
                                    product.get("quantity", 1)
                                    / order_line.product_uom_qty
                                    if order_line.product_uom_qty
                                    else 1
                                ),
                            )
                        )
                        product["quantity"] = original_qty * verified_qty
                        product["original_quantity"] = original_qty

                kwargs["combo_selections"] = json.dumps(combo_selections)
                order_line.write({"combo_selections": kwargs["combo_selections"]})
            except (json.JSONDecodeError, TypeError, ZeroDivisionError) as e:
                print(f"Error updating combo quantities: {str(e)}")

        return verified_qty, warning
