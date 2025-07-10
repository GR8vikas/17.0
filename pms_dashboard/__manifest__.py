{
    "name": "pms_dashboard",
    "version": "17.0",
    "description": """
        
    """,
    "author": "odoo_vikas",
    "category": "Website",
    "depends": ["spreadsheet", "project", "web"],
    "data": ["views/menu_views.xml", "security/res_groups.xml"],
    "assets": {
        "web.assets_backend": [
            "pms_dashboard/static/src/js/dashboard.js",
            "pms_dashboard/static/src/xml/dashboard.xml",
            "pms_dashboard/static/src/css/dashboard.css",
        ],
    },
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "application": False,
    "auto_install": False,
}
