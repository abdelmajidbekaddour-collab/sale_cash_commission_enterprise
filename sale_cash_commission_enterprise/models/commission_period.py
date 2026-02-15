from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleCashCommissionPeriod(models.Model):
    _name = 'sale.cash.commission.period'
    _description = 'Cash Based Commission Period'
    _order = 'date_from desc'

    name = fields.Char(required=True)
    salesperson_id = fields.Many2one('res.users', required=True)
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('closed', 'Closed'),
        ('invoiced', 'Vendor Bill Created')
    ], default='draft')

    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        required=True
    )

    # ← الرابط مع الـ lines
    commission_line_ids = fields.One2many(
        'sale.cash.commission.line',  # target model
        'period_id',  # field in line model pointing back
        string='Commission Lines'
    )

    total_amount = fields.Monetary(
        compute='_compute_total',
        store=True,
        currency_field='currency_id'
    )

    @api.depends('commission_line_ids.commission_amount')
    def _compute_total(self):
        for rec in self:
            rec.total_amount = sum(rec.commission_line_ids.mapped('commission_amount'))

    # ---------------- Actions ----------------
    def action_close(self):
        """Close the period and assign lines to it"""
        lines = self.env['sale.cash.commission.line'].search([
            ('salesperson_id', '=', self.salesperson_id.id),
            ('state', '=', 'open'),
            ('date', '>=', self.date_from),
            ('date', '<=', self.date_to)
        ])
        lines.write({'period_id': self.id, 'state': 'closed'})
        self.state = 'closed'

    def action_create_vendor_bill(self):
        """Create vendor bill for the commission period"""
        total = sum(self.commission_line_ids.mapped('commission_amount'))
        partner = self.salesperson_id.partner_id
        if not partner:
            raise UserError("Salesperson does not have a linked partner!")

        bill = self.env['account.move'].create({
            'move_type': 'in_invoice',
            'partner_id': partner.id,
            'invoice_line_ids': [(0, 0, {
                'name': f'Commission {self.name}',
                'quantity': 1,
                'price_unit': total,
            })]
        })

        self.commission_line_ids.write({'state': 'invoiced'})
        self.state = 'invoiced'

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': bill.id,
            'view_mode': 'form',
        }