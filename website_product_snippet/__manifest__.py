{
    'name': 'Website Product Snippet',
    'version': '17.0.1.0.0',
    'description': """
    This module provides a dynamic snippet for displaying products on the website.
    Features:
    - Multiple display templates
    - Category filtering
    - Various product filters (newest, recently sold, etc.)
    """,
    'author': 'odoo_vikas',
    'category': 'Website',
    'depends': ['website', 'product', 'website_sale', 'web_editor'],
    'data': [
        'views/snippets/snippet.xml',
        'views/snippets/s_product_dynamic_snippet.xml'
    ],
    'assets': {
        'web.assets_frontend': [
            'website_product_snippet/static/src/snippets/s_product_dynamic_snippet/000.js',
        ],
        'website.assets_wysiwyg': [
            'website_product_snippet/static/src/snippets/dialog_config/product_config_dialog.xml',
            'website_product_snippet/static/src/snippets/dialog_config/product_config_dialog.js',
            'website_product_snippet/static/src/snippets/s_product_dynamic_snippet/options.js',
        ],
    },
    'license': 'LGPL-3',
    'sequence': -100,
    'installable': True,
    'application': False,  
    'auto_install': False,
}