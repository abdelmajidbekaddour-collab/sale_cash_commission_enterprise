from odoo import models, fields


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    commission_rate = fields.Float(
        string="Commission %",
        digits='Product Price',
        help="Commission percentage applied on collected cash."
    )

    commission_account_id = fields.Many2one(
        'account.account',
        string="Commission Expense Account",
        domain="[('account_type', '=', 'expense')]",
        help="Expense account used when generating vendor bill for commissions."
    )
