from odoo import models, fields, api, _
from odoo.exceptions import UserError
import requests
from bs4 import BeautifulSoup
import re
import logging
import json


_logger = logging.getLogger(__name__)


class CompetitorName(models.Model):
    _name = "competitor.name"
    _description = "Competitor Information"
    _rec_name = "name"
    _sql_constraints = [
        ("name_uniq", "unique(name)", "Competitor name must be unique!")
    ]

    name = fields.Char(string="Name", required=True, index=True)
    base_url = fields.Char(string="Base URL", required=True)
    price_selectors = fields.Text(
        string="Price Selectors/Python Code",
        required=True,
        help="Either CSS selectors (comma-separated) or Python code to extract price",
    )
