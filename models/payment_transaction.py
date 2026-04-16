from odoo import fields, models


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    # Links a single payment transaction to multiple selected donation causes
    donation_cause_ids = fields.Many2many(
        comodel_name='donation.cause',
        string='Causas de Donación',
        help=(
            'Las misiones a las que el donante decidió aportar en '
            'esta transacción.'
        )
    )