from odoo import fields, models

class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    landing_route_type = fields.Selection(
        selection=[
            ('default', 'Estándar Odoo'),
            ('thanks', 'Página de Gracias'),
            ('invoice', 'Factura en Portal'),
        ],
        string="Destino Post-Pago",
        default='default',
        help="Ruta de aterrizaje tras un pago exitoso."
    )
