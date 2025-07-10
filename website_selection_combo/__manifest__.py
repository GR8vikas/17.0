{
    "name": "website selection combo",
    "version": "1.0.0",
    "category": "Sales",
    "summary": "Product combo management with website integration",
    "description": """
        This module adds:
        - Boolean fields to product template
        - Store combo items management
        - Website product selection popup
        - Sale order creation from combos
    """,
    "author": "Your Company",
    "depends": ["base", "product", "sale", "website", "website_sale"],
    "data": [
        "security/ir.model.access.csv",
        "views/product_template_views.xml",
        "views/combo_cart_template.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "website_selection_combo/static/src/css/combo_product.scss",
            "website_selection_combo/static/src/js/website_sale_combo.js",
            # "website_selection_combo/static/src/js/website_sale.js",
            "website_selection_combo/static/src/js/combo_product_dialog.js",
            "website_selection_combo/static/src/xml/combo_product_dialog.xml",
        ],
    },
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "auto_install": False,
    "application": False,
}
