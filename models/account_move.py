from odoo import models

class AccountMove(models.Model):
    _inherit = 'account.move'

    def _post(self, soft=True):
        # 1. Primero, dejamos que Odoo haga su trabajo normal de publicar el asiento
        res = super()._post(soft=soft)
        
        # 2. Una vez publicado, recorremos los asientos que se están confirmando
        for move in self:
            # Buscamos si este asiento está enlazado a una transacción de pago nuestra
            transaction = self.env['payment.transaction'].search([
                ('invoice_ids', 'in', move.id),
                ('donation_cause_ids', '!=', False)
            ], limit=1)

            # Si encontramos la transacción y tiene misiones seleccionadas...
            if transaction and transaction.donation_cause_ids:
                
                # Calculamos el porcentaje equitativo para cada misión
                causes_count = len(transaction.donation_cause_ids)
                percentage_per_cause = 100.0 / causes_count
                
                # Construimos el diccionario de distribución analítica
                # El ORM exige que el ID de la cuenta analítica sea un string en este diccionario
                distribution = {}
                for cause in transaction.donation_cause_ids:
                    if cause.analytic_account_id:
                        distribution[str(cause.analytic_account_id.id)] = percentage_per_cause
                
                # Si logramos armar la distribución, se la aplicamos a la línea de ingreso
                if distribution:
                    # Filtramos solo las líneas contables que son de tipo "Ingreso" (Crédito)
                    revenue_lines = move.line_ids.filtered(
                        lambda l: l.account_id.account_type in ('income', 'income_other')
                    )
                    for line in revenue_lines:
                        # ¡Magia! Asignamos la distribución y Odoo hace el resto
                        line.analytic_distribution = distribution
        
        return res