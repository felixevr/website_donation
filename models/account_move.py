from odoo import models


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _post(self, soft=True):
        # Call super to ensure the move is properly posted first
        res = super()._post(soft=soft)
        
        for move in self:
            # Find the related payment transaction linked to donation causes
            transaction = self.env['payment.transaction'].search([
                ('invoice_ids', 'in', move.id),
                ('donation_cause_ids', '!=', False)
            ], limit=1)

            if transaction and transaction.donation_cause_ids:
                causes_count = len(transaction.donation_cause_ids)
                percentage = 100.0 / causes_count
                
                # Build analytic distribution dict (ORM expects string keys)
                distribution = {}
                for cause in transaction.donation_cause_ids:
                    if cause.analytic_account_id:
                        str_id = str(cause.analytic_account_id.id)
                        distribution[str_id] = percentage
                
                if distribution:
                    # Apply the distribution exclusively to income lines
                    revenue_lines = move.line_ids.filtered(
                        lambda l: l.account_id.account_type in (
                            'income', 'income_other'
                        )
                    )
                    
                    for line in revenue_lines:
                        line.analytic_distribution = distribution
        
        return res