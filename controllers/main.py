import logging
import random
import re
import uuid

from odoo import http
from odoo.http import request
from odoo.addons.payment import utils as payment_utils

_logger = logging.getLogger(__name__)


class DonationController(http.Controller):

    
    @http.route(['/donar', '/donate'], type='http', auth='public', website=True)
    def display_donation_page(self, **kwargs):
        # Sudo is required to allow anonymous web visitors to read records
        causes = request.env['donation.cause'].sudo().search([
            ('is_published', '=', True)
        ])

        # 1. Capturamos la bandera de error de la URL
        hubo_error_pago = kwargs.get('payment_error') == '1'
        
        # 2. Extraemos y DESTRUIMOS ambos errores de la sesión siempre.
        err_paymentez = request.session.pop('paymentez_error_msg', None)
        err_donacion = request.session.pop('donation_error_msg', None)
        
        # 3. Priorizamos: Si hay error de banco, mostramos ese. Si no, el de negocio.
        error_msg = err_paymentez or err_donacion
        
        values = {
            'misiones': causes,
            'payment_error': hubo_error_pago, # Mantiene compatibilidad
            'error_msg': error_msg,           # El nuevo error dinámico
        }
        
        return request.render('website_donation.donation_page_template', values)


    @http.route(
        ['/donar/procesar'], type='http', auth='public', website=True,
        methods=['GET','POST']
    )
    def process_donation(self, **kwargs):

        # Redirect GET requests (e.g., page refresh or website editor mode) 
        # to the initial step to prevent errors due to missing POST data.
        if request.httprequest.method == 'GET':
            return request.redirect('/donar')
        
        mission_ids = []
        
        # Extract selected mission IDs from kwargs (inputs matching 'mision_*')
        for key, value in kwargs.items():
            if key.startswith('mision_') and value == 'on':
                try:
                    mission_id = int(key.split('_')[1])
                    mission_ids.append(mission_id)
                except ValueError:
                    continue
        
        # Backend validation: verify injected IDs exist and are published
        selected_causes = request.env['donation.cause'].sudo().search([
            ('id', 'in', mission_ids), 
            ('is_published', '=', True)
        ])
        
        if not selected_causes:
            return request.redirect('/donar')
            
        values = {
            'misiones': selected_causes,
        }
        
        return request.render(
            'website_donation.donation_checkout_template', values
        )
    

    @http.route(
        ['/donar/pago'], type='http', auth='public', website=True,
        methods=['POST']
    )
    def process_donation_payment(self, **kwargs):
        # 1. Capture and validate donation amount
        try:
            amount = float(kwargs.get('amount', 0.0))
        except ValueError:
            amount = 0.0

        if amount <= 0:
            return request.redirect('/donar')

        # 2. Extract full list of mission IDs from the raw HTTP request
        mission_ids_str = request.httprequest.form.getlist('mision_ids')
        mission_ids = [int(m_id) for m_id in mission_ids_str if m_id.isdigit()]

        if not mission_ids:
            return request.redirect('/donar')

        # 3. Store IDs in session to persist them after payment redirection
        request.session['donacion_misiones_pendientes'] = mission_ids

        # # 4. Prepare payment requirements
        order_ref = f"DONA-WEB-{str(uuid.uuid4())[:8].upper()}" # <-- VALOR QUEMADO
        
        usd_currency = request.env['res.currency'].sudo().search(
            [('name', '=', 'USD')], limit=1
        )
        partner = request.env.user.partner_id

        # 5. Generate HMAC token to secure the transaction data
        access_token = payment_utils.generate_access_token(
            partner.id, amount, usd_currency.id
        )

        # 6. Redirect to Odoo's native payment flow with the token
        pay_url = (
            f"/payment/pay?amount={amount}&currency_id={usd_currency.id}"
            f"&reference={order_ref}&partner_id={partner.id}"
            f"&access_token={access_token}"
        )

        return request.redirect(pay_url)



    @http.route('/donacion/gracias', type='http', auth='public', website=True)
    def donacion_gracias(self, tx_id=None, access_token=None, **kwargs):
        """ Renderiza la página de agradecimiento con seguridad híbrida Anti-IDOR """
        
        # 1. Validaciones básicas de que el ID existe y es un número
        if not tx_id:
            return request.redirect('/donar')
            
        try:
            tx_id_int = int(tx_id)
        except (ValueError, TypeError):
            return request.redirect('/donar')

        # 2. Buscamos la transacción como sudo() porque el usuario público no tiene permisos de lectura directos
        tx_sudo = request.env['payment.transaction'].sudo().browse(tx_id_int)
        if not tx_sudo.exists():
            return request.redirect('/donar')

        # --- 3. EL BLINDAJE HÍBRIDO ---
        # Invocamos la abstracción que creamos en el modelo
        if not tx_sudo._validate_hybrid_security_access(request.session, access_token):
            _logger.warning("🚨 Intento de acceso NO AUTORIZADO (IDOR) a la transacción %s", tx_id_int)
            # Como castigo/fallback, lo devolvemos a la página de inicio de donaciones
            return request.redirect('/donar')

        # 4. Si pasó la seguridad, mostramos la victoria
        return request.render('website_donation.donacion_gracias_template', {
            'tx': tx_sudo
        })