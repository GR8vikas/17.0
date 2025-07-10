{
    "name": "pos_table_reservation",
    "version": "17.0.1.0.0",
    "description": """
    
    """,
    "author": "odoo_vikas",
    "category": "Website",
    "depends": ["pos_restaurant", "pos_hr"],
    "data": ["security/ir.model.access.csv"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_table_reservation/static/src/js/floor_screen.js",
            "pos_table_reservation/static/src/xml/table.xml",
            "pos_table_reservation/static/src/js/table.js",
            "pos_table_reservation/static/src/js/pos_store.js",
            "pos_table_reservation/static/src/js/receipt_screen.js",
            "pos_table_reservation/static/src/js/pos_bus.js",
        ],
    },
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "application": False,
    "auto_install": False,
}
