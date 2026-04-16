import uuid

from odoo import http
from odoo.http import request
from odoo.addons.payment import utils as payment_utils


class DonationController(http.Controller):
    
    @http.route(['/donar', '/donate'], type='http', auth='public', website=True)
    def display_donation_page(self, **kwargs):
        # Sudo is required to allow anonymous web visitors to read records
        causes = request.env['donation.cause'].sudo().search([
            ('is_published', '=', True)
        ])
        
        values = {
            'misiones': causes,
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

        # 4. Prepare payment requirements
        order_ref = f"FHP-DONA-{str(uuid.uuid4())[:8].upper()}"
        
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