from odoo import models, fields, api, _
from odoo.exceptions import UserError
import requests
from bs4 import BeautifulSoup
import re
import logging
import json
from datetime import datetime, timezone

_logger = logging.getLogger(__name__)


class CompetitorPrice(models.Model):
    _name = "competitor.price"
    _description = "Competitor Price Information"
    _order = "product_tmpl_id, competitor_name"
    _rec_name = "competitor_url"

    product_tmpl_id = fields.Many2one(
        "product.template", string="Product Template", required=True, ondelete="cascade"
    )
    competitor_name = fields.Many2one(
        "competitor.name",
        string="Competitor",
        required=True,
        ondelete="cascade",
    )
    competitor_url = fields.Char(required=True)
    current_price = fields.Float(string="Current Price", readonly=True)
    last_price = fields.Float(string="Last Price", readonly=True)

    error_message = fields.Text(string="Last Error", readonly=True)

    def expand_short_url(self, short_url):
        try:
            response = requests.head(short_url, allow_redirects=False, timeout=5)
            if "location" in response.headers:
                return response.headers["location"]
            else:
                return short_url
        except requests.exceptions.RequestException:
            return short_url

    def _execute_python_price_extractor(self, soup, python_code, url):
        """Execute Python code to extract price from soup object"""

        safe_globals = {
            "__builtins__": {
                "len": len,
                "str": str,
                "float": float,
                "int": int,
                "list": list,
                "dict": dict,
                "range": range,
                "enumerate": enumerate,
                "print": print,
            },
            "soup": soup,
            "url": url,
            "requests": requests,
            "re": re,
            "BeautifulSoup": BeautifulSoup,
        }

        local_vars = {}
        print("=====================", python_code)

        exec(python_code, safe_globals, local_vars)

        print("=====================", local_vars)
        if "price" in local_vars:
            return float(local_vars["price"])
        else:
            raise UserError(_("Python code must set a 'price' variable"))

    def _fetch_price_from_url(self, url, competitor):
        """Fetch price from competitor URL based on competitor configuration"""

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate,UTF-8",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }

        expanded_url = self.expand_short_url(url)
        print("==============", expanded_url)
        response = requests.get(expanded_url, headers=headers, timeout=15)
        response.raise_for_status()
        print("==========", response.status_code)
        # import pdb

        # pdb.set_trace()
        soup = BeautifulSoup(response.content, "html.parser")

        price = self._execute_python_price_extractor(
            soup, competitor.price_selectors, expanded_url
        )

        if not price or price <= 0:
            raise UserError(_("Could not extract valid price from webpage"))

        return price

    # @api.onchange("competitor_url")
    # def _onchange_competitor_url(self):
    #     if self.competitor_url and self.competitor_name:
    #         try:
    #             price = self._fetch_price_from_url(
    #                 self.competitor_url, self.competitor_name
    #             )
    #             if price > 0:
    #                 self.current_price = price
    #                 self.error_message = False
    #         except UserError as e:
    #             self.error_message = str(e)
    #             _logger.warning("Price fetch failed on URL change: %s", str(e))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)

        for record in records:
            if record.competitor_url and record.competitor_name:

                price = record._fetch_price_from_url(
                    record.competitor_url, record.competitor_name
                )
                if price > 0:
                    record.write(
                        {
                            "current_price": price,
                            "last_price": 5000.0,
                            "error_message": False,
                        }
                    )

        return records

    def write(self, vals):
        price_rules = self.env["price.update.rule"].search([])

        if (
            vals.get("competitor_url") or vals.get("competitor_name")
        ) and not self._context.get("skip_price_fetch"):
            for record in self:
                url = vals.get("competitor_url", record.competitor_url)
                competitor_name_id = vals.get(
                    "competitor_name", record.competitor_name.id
                )
                competitor_name = (
                    self.env["competitor.name"].browse(competitor_name_id)
                    if competitor_name_id
                    else record.competitor_name
                )

                if url and competitor_name:
                    try:
                        price = record._fetch_price_from_url(url, competitor_name)
                        if price > 0:
                            vals.update(
                                {
                                    "last_price": record.current_price,
                                    "current_price": price,
                                    "error_message": False,
                                }
                            )
                        if price < record.current_price:
                            for rule in price_rules:
                                template = rule.template_id
                                if (
                                    template
                                    and rule.responsible_id
                                    and rule.responsible_id.exists()
                                ):
                                    for responsible in rule.responsible_id:
                                        try:
                                            template.with_context(
                                                {
                                                    "email_to_name": responsible.name,
                                                    "product_name": record.product_tmpl_id.name,
                                                    "your_price": record.current_price,
                                                    "lowest_price": price,
                                                    "website_price_list": [
                                                        (
                                                            record.competitor_name.name,
                                                            price,
                                                        )
                                                    ],
                                                    "email_to": responsible.email,
                                                    "lang": responsible.lang
                                                    or self.env.user.lang,
                                                }
                                            ).send_mail(
                                                record.id,
                                                force_send=True,
                                            )
                                        except Exception as mail_error:
                                            _logger.error(
                                                "Failed to send price update email to %s: %s",
                                                responsible.email,
                                                str(mail_error),
                                            )
                    except UserError as e:
                        vals["error_message"] = str(e)
                        _logger.warning("Price fetch failed on write: %s", str(e))

        return super().write(vals)

    @api.model
    def cron_send_daily_price(self):
        """Scheduled action to update all competitor prices"""
        _logger.info("Starting scheduled competitor price update")
        records = self.search([])
        price_rules = self.env["price.update.rule"].search([])

        product_prices = {}

        for record in records:
            try:
                price = record._fetch_price_from_url(
                    record.competitor_url, record.competitor_name
                )
                if price > 0:
                    old_price = record.current_price
                    record.write(
                        {
                            "last_price": old_price,
                            "current_price": price,
                            "error_message": False,
                        }
                    )

                    product_id = record.product_tmpl_id.id
                    if product_id not in product_prices:
                        product_prices[product_id] = {
                            "prices": [],
                            "product_name": record.product_tmpl_id.name,
                            "your_price": old_price,
                        }
                    product_prices[product_id]["prices"].append(
                        (record.competitor_name.name, price)
                    )

                    if price < old_price:
                        for rule in price_rules:
                            if (
                                rule.action == "notify_price_drop"
                                and rule.responsible_id
                            ):
                                template = rule.template_id
                                for responsible in rule.responsible_id:
                                    template.with_context(
                                        {
                                            "email_to_name": responsible.name,
                                            "product_name": record.product_tmpl_id.name,
                                            "your_price": old_price,
                                            "lowest_price": price,
                                            "website_price_list": [
                                                (record.competitor_name.name, price)
                                            ],
                                            "email_to": responsible.email,
                                        }
                                    ).send_mail(record.id, force_send=True)

                    else:
                        for rule in price_rules:
                            if rule.action == "always_notify" and rule.responsible_id:
                                template = rule.template_id
                                for product_id, data in product_prices.items():
                                    lowest_price = min(
                                        price for _, price in data["prices"]
                                    )
                                    for responsible in rule.responsible_id:
                                        template.with_context(
                                            {
                                                "email_to_name": responsible.name,
                                                "product_name": data["product_name"],
                                                "your_price": data["your_price"],
                                                "lowest_price": lowest_price,
                                                "website_price_list": data["prices"],
                                                "email_to": responsible.email,
                                            }
                                        ).send_mail(records[0].id, force_send=True)

            except Exception as e:
                _logger.error("Error updating price: %s", str(e))
                record.write({"error_message": str(e)})
