
from odoo import models, fields , api

class AccountPartialReconcile(models.Model):
    _inherit = 'account.partial.reconcile'

    def _create_cash_commission(self):
        for rec in self:
            invoice = rec.debit_move_id.move_id

            if invoice.move_type != 'out_invoice':
                continue

            total_invoice = invoice.amount_total
            if not total_invoice:
                continue

            ratio = rec.amount / total_invoice

            for line in invoice.invoice_line_ids.filtered(lambda l: not l.display_type):
                product = line.product_id
                if not product or not product.commission_rate:
                    continue

                proportional_paid = line.price_subtotal * ratio
                commission = proportional_paid * product.commission_rate / 100

                self.env['sale.cash.commission.line'].create({
                    'invoice_id': invoice.id,
                    'invoice_line_id': line.id,
                    'salesperson_id': invoice.invoice_user_id.id,
                    'product_id': product.id,
                    'reconcile_id': rec.id,
                    'paid_amount': proportional_paid,
                    'commission_rate': product.commission_rate,
                    'commission_amount': commission,
                    'date': fields.Date.today(),
                })

    @api.model
    def create(self, vals):
        record = super().create(vals)
        record._create_cash_commission()
        return record