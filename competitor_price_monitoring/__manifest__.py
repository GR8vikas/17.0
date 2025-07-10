{
    "name": "Competitor Price Monitoring",
    "version": "17.0.1.0.0",
    "description": """
      
    """,
    "author": "odoo_vikas",
    "category": "Sales",
    "summary": "Monitor competitor product prices",
    "depends": ["product"],
    "data": [
        "data/mail_template.xml",
        "security/ir.model.access.csv",
        "views/price_update_rule_views.xml",
        "views/competitor_price.xml",
        "views/product_template_views.xml",
        "data/cron_data.xml",
    ],
    "assets": {},
    "license": "LGPL-3",
    "sequence": -100,
    "installable": True,
    "application": True,
    "auto_install": False,
}
