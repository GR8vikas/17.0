from odoo import models, fields, api, _



class ProductTemplate(models.Model):
    _inherit = 'product.template'

    competitor_price_ids = fields.One2many(
        'competitor.price', 
        'product_tmpl_id',
        string='Competitor Prices',
    )
    

   
