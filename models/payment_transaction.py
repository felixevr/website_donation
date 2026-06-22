import logging

from odoo import api, fields, models
from odoo.http import request

_logger = logging.getLogger(__name__)

class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    donation_cause_ids = fields.Many2many(
        comodel_name='donation.cause',
        string='Causas de Donación',
        help='Las misiones a las que el donante decidió aportar en esta transacción.'
    )


    @api.model_create_multi
    def create(self, vals_list):
        # 1. Inyección de misiones desde la sesión
        if request and hasattr(request, 'session'):
            misiones_ids = request.session.get('donacion_misiones_pendientes')
            if misiones_ids:
                for vals in vals_list:
                    vals['donation_cause_ids'] = [(6, 0, misiones_ids)]

        # 2. Creación base
        txs = super().create(vals_list)

        # 3. Aplicación de la Bifurcación de Ruta
        for tx in txs:
            route_pref = tx.provider_id.landing_route_type
            
            if route_pref == 'thanks' and tx.donation_cause_ids:
                tx.landing_route = f'/donacion/gracias?tx_id={tx.id}'
            # El caso 'invoice' se manejará en _set_done porque la factura aún no existe aquí
                
        return txs
    


    def _validate_hybrid_security_access(self, request_session, url_access_token=None):
        """
        Verifica si el usuario actual (sesión o token) tiene derecho a ver esta transacción.
        Retorna True si es seguro mostrarla, False si es un intruso.
        """
        self.ensure_one()
        
        # 1. ¿Es el dueño logueado? (ej. Mitchell Admin)
        is_owner = (self.env.user.partner_id == self.partner_id)
        
        # 2. ¿Está en la sesión actual? (Usuario público que sobrevivió al checkout)
        monitored_txs = request_session.get('__payment_monitored_tx_ids__', [])
        in_session = (self.id in monitored_txs)
        
        # 3. ¿Trae la llave maestra en la URL? (Fallback)
        valid_token = (url_access_token and url_access_token == self.access_token)
        
        # Retorna True si CUALQUIERA de las 3 condiciones se cumple
        return bool(is_owner or in_session or valid_token)
    

    # def _set_done(self, **kwargs):
    #     """ Método Maestro: Procesa contabilidad y define ruta de aterrizaje """
    #     res = super()._set_done(**kwargs)
        
    #     for tx in self:
    #         # --- PARTE A: PROCESAMIENTO CONTABLE ---
    #         # Si es donación y aún no tiene factura, la creamos.
    #         if tx.donation_cause_ids and not tx.invoice_ids:
    #             invoice_vals = {
    #                 'move_type': 'out_invoice',
    #                 'partner_id': tx.partner_id.id,
    #                 'invoice_user_id': False, # Evitamos el error del 'Salesperson'
    #                 'currency_id': tx.currency_id.id,
    #                 'invoice_line_ids': [(0, 0, {
    #                     'name': f"Donación Web: {', '.join(tx.donation_cause_ids.mapped('name'))}",
    #                     'quantity': 1,
    #                     'price_unit': tx.amount,
    #                 })]
    #             }
    #             # Creamos, publicamos y vinculamos
    #             invoice = self.env['account.move'].sudo().create(invoice_vals)
    #             invoice.action_post()
    #             tx.invoice_ids = [(4, invoice.id)]

    #         # --- PARTE B: INTELIGENCIA DE ENRUTAMIENTO ---
    #         # Ahora que la factura existe (si correspondía), decidimos la ruta.
    #         route_pref = tx.provider_id.landing_route_type

    #         # if route_pref == 'invoice' and tx.invoice_ids:
    #             # Si el admin eligió 'Portal', enviamos a la factura recién creada.
    #             # tx.landing_route = tx.invoice_ids[0].get_portal_url()

    #         if route_pref == 'invoice' and tx.invoice_ids:
    #             # Si el admin eligió 'Portal', enviamos a la factura recién creada.
    #             # Obtenemos la URL base (ej: /my/invoices/76?access_token=...)
    #             base_url = tx.invoice_ids[0].get_portal_url()
    #             # Le inyectamos nuestra bandera "&donacion=exitosa" al final
    #             tx.landing_route = f"{base_url}&donacion=exitosa"
            
    #         elif route_pref == 'thanks' and tx.donation_cause_ids:
    #             # Si eligió 'Thanks', enviamos a nuestra página de confetti.
    #             tx.landing_route = f'/donacion/gracias?tx_id={tx.id}'
    #         # Si es 'default', Odoo ya habrá asignado /payment/confirmation por defecto.

    #     return res

    def _set_done(self, **kwargs):
        """ Método Maestro: Define ruta de aterrizaje (Sin facturación) """
        res = super()._set_done(**kwargs)
        
        for tx in self:
            # --- PARTE A: PROCESAMIENTO CONTABLE (ELIMINADO) ---
            # Ya no generamos facturas (account.move). 
            # El certificado en PDF se generará bajo demanda o mediante otra lógica.
            
            # --- PARTE B: INTELIGENCIA DE ENRUTAMIENTO ---
            route_pref = tx.provider_id.landing_route_type

            if route_pref == 'thanks' and tx.donation_cause_ids:
                # Si eligió 'Thanks', enviamos a nuestra página de confetti.
                # tx.landing_route = f'/donacion/gracias?tx_id={tx.id}'
                tx.landing_route = f'/donacion/gracias'

                
            # (Si prefieres un enrutamiento diferente, lo ajustaremos aquí)

        return res
    
    def _set_error(self, state_message):
        """ Interceptamos el fallo para cambiar la ruta de aterrizaje dinámicamente e inyectar el error """
        super()._set_error(state_message)
        for tx in self:
            # Si la transacción pertenece a nuestro módulo de donaciones
            # Solo redirigimos a /donar si la transacción fue originada en nuestro embudo
            if tx.donation_cause_ids and tx.operation != 'validation':
                tx.landing_route = '/donar?payment_error=1'
                
                # Inyectamos el mensaje dinámico en la sesión web
                if request and state_message:
                    request.session['donation_error_msg'] = state_message
                    
                # Cambiamos la ruta para que el botón "Volver" lo lleve a intentar de nuevo
                _logger.info("Transacción %s fallida. Ruta reasignada a /donar", tx.reference)

    

    def _set_canceled(self, state_message=None):
        """ Hacemos lo mismo si el usuario cancela la operación """
        super()._set_canceled(state_message)
        
        for tx in self:
            # Añadimos la misma protección para operaciones de validación
            if tx.donation_cause_ids and tx.operation != 'validation':
                tx.landing_route = '/donar'
                
                if request and state_message:
                    request.session['donation_error_msg'] = state_message