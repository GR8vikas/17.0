from odoo import models, fields, api, _


class PriceUpdateRule(models.Model):
    _name = "price.update.rule"
    _description = "price update rule"

    name = fields.Char(string="Rule Name", required=True)
    action = fields.Selection(
        selection=[
            ("always_notify", "Always Notify"),
            ("notify_price_drop", "Notify when aggregate price drops"),
        ],
        string="Action",
        required=True,
        default="always_notify",
    )
    # price_aggregate = fields.Selection(
    #     selection=[
    #         ("average", "Average Price"),
    #         ("lowest", "Lowest Price"),
    #     ],
    #     string="Price Aggregate ",
    #     required=True
    #     default="lowest",
    # )
    responsible_id = fields.Many2many(
        "res.users",
        string="Responsible User",
        required=True,
        default=lambda self: self.env.user,
    )
    template_id = fields.Many2one(
        "mail.template",
        string="Notification Template",
        required=True,
        domain=[("model", "=", "competitor.price")],
    )
