from odoo import models, fields

class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    # Creamos una relación Muchos-a-Muchos. 
    # Una transacción puede ir a varias misiones, y una misión tiene muchas transacciones.
    donation_cause_ids = fields.Many2many(
        comodel_name='donation.cause',
        string='Causas de Donación',
        help='Las misiones a las que el donante decidió aportar en esta transacción.'
    )