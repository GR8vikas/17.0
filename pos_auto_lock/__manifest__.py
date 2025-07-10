{
    "name": "pos_auto_lock",
    "version": "17.0.1.0.0",
    "description": """
    
    """,
    "author": "odoo_vikas",
    "category": "Website",
    "depends": [
        "point_of_sale",
    ],
    "data": ["views/res_config_setting.xml"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_auto_lock/static/src/js/pos_store.js",
            "pos_auto_lock/static/src/js/payment_screen.js",
            "pos_auto_lock/static/src/js/receipt_screen.js",
            "pos_auto_lock/static/src/js/actionpad_widget.js",
        ],
    },
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "application": False,
    "auto_install": False,
}
