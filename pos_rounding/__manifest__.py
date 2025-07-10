{
    "name": "pos_rounding",
    "version": "17.0.1.0.0",
    "description": """
    This module adds a rounding feature to the Point of Sale (POS) system in Odoo.
    It allows for rounding the total amount of a POS order to the nearest specified value,
    which can be useful for cash transactions or specific pricing strategies.
    The rounding can be configured in the POS settings, and it applies automatically
    when finalizing a sale. This feature enhances the flexibility of payment options
    and can help in managing cash transactions more effectively.
    """,
    "author": "odoo_vikas",
    "category": "Website",
    "depends": ["point_of_sale"],
    "data": ["views/res_config_setting.xml", "views/pos_order_view.xml"],
    "assets": {
        "point_of_sale._assets_pos": [
            "/pos_rounding/static/src/xml/payment_screen.xml",
            "pos_rounding/static/src/js/payment_screen.js",
            "pos_rounding/static/src/css/payment_screen.scss",
            "pos_rounding/static/src/js/modals.js",
        ],
    },
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "application": False,
    "auto_install": False,
}
