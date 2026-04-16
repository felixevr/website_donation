from odoo import fields, models


class DonationCause(models.Model):
    _name = 'donation.cause'
    _description = 'Causa o Misión para Donaciones'
    _order = 'sequence, id'

    name = fields.Char(
        string='Nombre de la Causa', 
        required=True, 
        translate=True,
        help='Ej: Escuela Effatá, Familia Hosanna Radio'
    )
    is_published = fields.Boolean(
        string='Publicado', 
        default=True,
        help=(
            'Si desmarcas esta opción, la misión se ocultará de '
            'la página web sin borrar el historial.'
        )
    )
    sequence = fields.Integer(
        string='Secuencia', 
        default=10,
        help=(
            'Determina el orden en que aparecen las misiones en '
            'la página web.'
        )
    )
    analytic_account_id = fields.Many2one(
        comodel_name='account.analytic.account',
        string='Cuenta Analítica',
        help=(
            'La cuenta contable donde se registrarán los ingresos de '
            'esta misión específica.'
        )
    )
    description = fields.Text(
        string='Descripción',
        translate=True,
        help=(
            'Una breve descripción que podría mostrarse debajo del '
            'nombre en la web.'
        )
    )