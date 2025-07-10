from odoo import http, fields
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.addons.payment import utils as payment_utils
import json
import logging

_logger = logging.getLogger(__name__)


class ComboWebsiteSale(WebsiteSale):

    @http.route(
        ["/website_selection_combo/is_combo_product"],
        type="json",
        auth="public",
        website=True,
        csrf=False,
    )
    def is_combo_product(self, product_id):
        try:
            product = (
                request.env["product.product"]
                .sudo()
                .search(
                    [("id", "=", int(product_id)), ("combo_product", "=", True)],
                    limit=1,
                )
            )
            return bool(product.exists())
        except Exception as e:
            _logger.error(f"Error checking combo product: {str(e)}")
            return False

    @http.route(
        ["/website_selection_combo/is_inculded_price"],
        type="json",
        auth="public",
        website=True,
        csrf=False,
    )
    def is_inculded_price(self, product_id):
        try:
            product = (
                request.env["product.product"]
                .sudo()
                .search(
                    [("id", "=", int(product_id)), ("inculded_price", "=", True)],
                    limit=1,
                )
            )
            print("==============", product)
            print("Product exists:", product.exists())
            return bool(product.exists())
        except Exception as e:
            _logger.error(f"Error checking combo product: {str(e)}")
            return False

    @http.route(
        ["/website_selection_combo/get_combo_lines"],
        type="json",
        auth="public",
        website=True,
        csrf=False,
    )
    def get_combo_lines(self, product_id, line_id=None):
        try:
            product = request.env["product.product"].sudo().browse(int(product_id))
            if not product.exists():
                return []

            # Get existing combo line if line_id is provided
            existing_selections = None
            if line_id:
                order_line = request.env["sale.order.line"].sudo().browse(int(line_id))
                if order_line.exists() and order_line.combo_selections:
                    try:
                        existing_selections = json.loads(order_line.combo_selections)
                    except json.JSONDecodeError:
                        _logger.error(
                            "Invalid JSON in combo_selections for line %s", line_id
                        )

            combo_lines = []
            for line in product.product_line_ids:
                available_products = []
                products_to_iterate = (
                    line.product_id
                    if hasattr(line.product_id, "__iter__")
                    else [line.product_id]
                )

                for product_item in products_to_iterate:
                    if product_item:
                        product_data = {
                            "id": product_item.id,
                            "name": product_item.name,
                            "price": float(product_item.list_price),
                            "image_url": product_item.image_1920,
                        }

                        # If there's an existing line with selections, mark products as selected
                        if existing_selections:
                            for category in existing_selections:
                                if category.get("category_id") == line.category.id:
                                    for selected_product in category.get(
                                        "products", []
                                    ):
                                        if (
                                            selected_product.get("product_id")
                                            == product_item.id
                                        ):
                                            product_data["selected"] = True
                                            product_data["quantity"] = (
                                                selected_product.get("quantity", 1)
                                            )

                        available_products.append(product_data)

                combo_lines.append(
                    {
                        "category_id": line.category.id if line.category else False,
                        "category_name": (
                            line.category.name if line.category else "Uncategorized"
                        ),
                        "multiple_selection": getattr(line, "multiple_selection", False)
                        or getattr(line, "mutliple_selection", False),
                        "min_items": line.min_items,
                        "max_items": line.max_items,
                        "products": available_products,
                    }
                )

            return {
                "combo_lines": combo_lines,
                "existing_selections": existing_selections,
            }
        except Exception as e:
            _logger.error(f"Error getting combo lines: {str(e)}")
            return []

    @http.route(["/shop/cart"], type="http", auth="public", website=True, sitemap=False)
    def cart(self, access_token=None, revive="", **post):
        """Override cart display to handle combo products"""
        try:
            order = request.website.sale_get_order()
            if order and order.state != "draft":
                request.session["sale_order_id"] = None
                order = request.website.sale_get_order()
            if order and order.carrier_id:
                order._remove_delivery_line()

            if order:
                request.session["website_sale_cart_quantity"] = order.cart_quantity

            values = {}
            if access_token:
                abandoned_order = (
                    request.env["sale.order"]
                    .sudo()
                    .search([("access_token", "=", access_token)], limit=1)
                )
                if not abandoned_order:
                    from werkzeug.exceptions import NotFound

                    raise NotFound()

                request.session["sale_order_id"] = None
                order = request.website.sale_get_order(force_create=True)

                for line in abandoned_order.order_line:
                    line.copy({"order_id": order.id})

                abandoned_order.action_cancel()
                return request.redirect("/shop/cart")

            values.update(
                {
                    "website_sale_order": order,
                    "date": fields.Date.today(),
                    "suggested_products": [],
                }
            )

            if order:
                order.order_line.filtered(
                    lambda l: l.product_id and not l.product_id.active
                ).unlink()
                values["suggested_products"] = order._cart_accessories()

                values.update(self._get_express_shop_payment_values(order))

                if hasattr(order, "get_combo_cart_lines"):
                    values["cart_data"] = order.get_combo_cart_lines()

            if hasattr(self, "_cart_values"):
                values.update(self._cart_values(**post))
            print("Combo cart values:", values)
            return request.render("website_sale.cart", values)

        except Exception as e:
            _logger.error(f"Error in cart display: {str(e)}")

            return super(ComboWebsiteSale, self).cart(access_token, revive, **post)

    @http.route(
        ["/shop/cart/update_json"],
        type="json",
        auth="public",
        methods=["POST"],
        website=True,
        csrf=False,
    )
    def cart_update_json(
        self,
        product_id,
        line_id=None,
        add_qty=None,
        set_qty=None,
        display=True,
        product_custom_attribute_values=None,
        no_variant_attribute_values=None,
        **kw,
    ):
        order = request.website.sale_get_order(force_create=True)
        if order.state != "draft":
            request.website.sale_reset()
            if kw.get("force_create"):
                order = request.website.sale_get_order(force_create=True)
            else:
                return {}

        product = request.env["product.product"].sudo().browse(product_id)
        if product.combo_product:
            try:
                if line_id:
                    existing_line = (
                        request.env["sale.order.line"].sudo().browse(int(line_id))
                    )
                    print("Existing line:", existing_line)
                    if existing_line and existing_line.combo_selections:
                        kw["combo_selections"] = existing_line.combo_selections
                else:
                    combo_selections = kw.get("combo_selections", "[]")
                    existing_line = order._find_matching_combo_line(
                        product_id, combo_selections
                    )
                    print("Existing line from combo selections:", existing_line)
                    if existing_line:
                        line_id = existing_line.id
                    elif "HTTP_REFERER" in request.httprequest.environ:
                        # Extract line_id from URL if no matching line found
                        from urllib.parse import urlparse, parse_qs

                        parsed_url = urlparse(
                            request.httprequest.environ["HTTP_REFERER"]
                        )
                        query_params = parse_qs(parsed_url.query)
                        url_line_id = query_params.get("line_id", [None])[0]
                        if url_line_id:
                            line_id = int(url_line_id)
                    print("Line ID after extraction:", line_id)
                update_kwargs = {**kw}
                if (
                    "combo_selections" in update_kwargs
                    and not update_kwargs["combo_selections"]
                ):
                    del update_kwargs["combo_selections"]

                values = order._cart_update(
                    product_id=product_id,
                    line_id=False if line_id is None else int(line_id),
                    add_qty=add_qty,
                    set_qty=set_qty,
                    **update_kwargs,
                )
            except json.JSONDecodeError:
                values = {"error": "Invalid combo selections"}
                return values
        else:

            values = order._cart_update(
                product_id=product_id,
                line_id=line_id,
                add_qty=add_qty,
                set_qty=set_qty,
                product_custom_attribute_values=product_custom_attribute_values,
                no_variant_attribute_values=no_variant_attribute_values,
                **kw,
            )

        values["notification_info"] = self._get_cart_notification_information(
            order, [values.get("line_id")]
        )
        values["notification_info"]["warning"] = values.pop("warning", "")
        request.session["website_sale_cart_quantity"] = order.cart_quantity

        if not order.cart_quantity:
            request.website.sale_reset()
            return values

        values["cart_quantity"] = order.cart_quantity
        values["minor_amount"] = payment_utils.to_minor_currency_units(
            order.amount_total, order.currency_id
        )
        values["amount"] = order.amount_total

        if not display:
            return values

        values["cart_ready"] = order._is_cart_ready()

        cart_data = (
            order.get_combo_cart_lines()
            if hasattr(order, "get_combo_cart_lines")
            else None
        )
        print("Combo cart data:", cart_data)

        values["website_sale.cart_lines"] = request.env["ir.ui.view"]._render_template(
            "website_sale.cart_lines",
            {
                "website_sale_order": order,
                "date": fields.Date.today(),
                "suggested_products": order._cart_accessories(),
                "cart_data": cart_data,
            },
        )
        values["website_sale.total"] = request.env["ir.ui.view"]._render_template(
            "website_sale.total",
            {
                "website_sale_order": order,
            },
        )
        print("Combo cart update values:", values["amount"])

        return values
