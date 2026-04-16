from odoo import http
from odoo.http import request
import uuid  
from odoo.addons.payment import utils as payment_utils

class DonationController(http.Controller):

    # El decorador @http.route es el que define la URL pública
    # @http.route(['/donar', '/donate'], type='http', auth='public', website=True)
    # def donation_page(self, **kwargs):
        
    #     # 1. Consultamos la base de datos buscando las misiones activas.
    #     # Gracias a nuestro archivo ir.model.access.csv, el usuario público tiene permiso de leer esto.
    #     causes = request.env['donation.cause'].search([('active', '=', True)])
        
    #     # 2. Preparamos un diccionario con los datos que enviaremos a la pantalla
    #     values = {
    #         'causes': causes,
    #     }
        
    #     # 3. Le decimos a Odoo que renderice (dibuje) una plantilla específica usando estos valores
    #     return request.render('website_donation.donation_page_template', values)

    
    @http.route(['/donar', '/donate'], type='http', auth='public', website=True)
    def mostrar_pagina_donacion(self, **kwargs):
        
        # 1. ORM en acción: Buscamos todas las misiones que estén activas en PostgreSQL
        # Usamos sudo() para garantizar que cualquier visitante anónimo de la web pueda leerlas
        misiones_db = request.env['donation.cause'].sudo().search([('is_published', '=', True)])
        
        # 2. Empaquetamos los resultados en el diccionario que QWeb está esperando
        # ¡OJO! La clave del diccionario DEBE llamarse 'misiones' para que haga match con tu t-if
        valores = {
            'misiones': misiones_db,
        }
        
        # 3. Renderizamos la plantilla inyectando nuestros valores
        return request.render('website_donation.donation_page_template', valores)

    
    @http.route(['/donar/procesar'], type='http', auth='public', website=True, methods=['POST'])
    def procesar_donacion(self, **kwargs):
        
        # 1. Creamos una lista vacía para guardar los IDs de las misiones elegidas
        mision_ids = []
        
        # 2. Iteramos sobre todo lo que nos envió el formulario
        for key, value in kwargs.items():
            # Buscamos solo las llaves que empiecen con 'mision_' y que estén marcadas ('on')
            if key.startswith('mision_') and value == 'on':
                try:
                    # Extraemos el número. Ejemplo: de 'mision_5' sacamos el '5' y lo convertimos a entero
                    mision_id = int(key.split('_')[1])
                    mision_ids.append(mision_id)
                except ValueError:
                    # Si alguien manipuló el HTML y mandó letras en lugar de números, lo ignoramos
                    continue
        
        # 3. SALVAGUARDA DE SEGURIDAD (Backend Validation)
        # Nunca confíes en el Frontend. ¿Qué pasa si el usuario inyectó un ID que no existe?
        # Le pedimos a Odoo que busque en la base de datos esos IDs y nos devuelva solo los válidos y activos.
        misiones_seleccionadas = request.env['donation.cause'].sudo().search([
            ('id', 'in', mision_ids), 
            ('is_published', '=', True)
        ])
        
        # Si por alguna razón llegaron hasta aquí sin misiones válidas, los regresamos a la página anterior
        if not misiones_seleccionadas:
            return request.redirect('/donar')
            
        # 4. Preparamos los datos validados para la siguiente pantalla (El Resumen de Pago)
        valores = {
            'misiones': misiones_seleccionadas,
        }
        
        # Por ahora, vamos a renderizar una plantilla temporal para confirmar que atrapamos los datos.
        return request.render('website_donation.donation_checkout_template', valores)
    

    @http.route(['/donar/pago'], type='http', auth='public', website=True, methods=['POST'])
    def procesar_pago_donacion(self, **kwargs):
        
        # 1. CAPTURA Y VALIDACIÓN DEL MONTO
        try:
            amount = float(kwargs.get('amount', 0.0))
        except ValueError:
            amount = 0.0

        # Nunca confíes en el Frontend. Si intentaron inyectar un monto negativo o cero, los bloqueamos.
        if amount <= 0:
            return request.redirect('/donar')

        # 2. CAPTURA DE LAS MISIONES (El truco de Werkzeug)
        # Nota Geek: Cuando el HTML envía varios inputs con el mismo 'name' (mision_ids), 
        # el diccionario **kwargs solo captura el ÚLTIMO valor. 
        # Para obtener la lista completa, debemos leer la petición HTTP en crudo (getlist).
        mision_ids_str = request.httprequest.form.getlist('mision_ids')
        mision_ids = [int(m_id) for m_id in mision_ids_str if m_id.isdigit()]

        if not mision_ids:
            return request.redirect('/donar')

        # 3. LA MEMORIA DEL SERVIDOR (Session)
        # Cuando el donante pague en Nuvei y regrese, Odoo generará la transacción, 
        # pero para ese momento ya habrá olvidado a qué misiones quería donar.
        # Solución: Guardamos los IDs en la cookie de sesión del usuario temporalmente.
        request.session['donacion_misiones_pendientes'] = mision_ids

        # 4. PREPARACIÓN DEL TERRENO PARA ODOO PAYMENT
        # Todo pago en el mundo bancario requiere una Referencia Única (Order Reference).
        # Generamos una al vuelo: ej. FHP-DONA-A1B2C3D4
        referencia_unica = f"FHP-DONA-{str(uuid.uuid4())[:8].upper()}"

        # Buscamos el ID interno de la moneda USD en PostgreSQL
        usd_currency = request.env['res.currency'].sudo().search([('name', '=', 'USD')], limit=1)

        # Identificamos quién está donando (Si no ha iniciado sesión, será el 'Public User')
        partner = request.env.user.partner_id

        # 5. GENERACIÓN DEL SELLO CRIPTOGRÁFICO (HMAC)
        # Sellamos matemáticamente al contacto, el monto y la moneda. 
        # Si alguien altera la URL, este token será inválido.
        access_token = payment_utils.generate_access_token(partner.id, amount, usd_currency.id)

        # 6. EL REDIRECCIONAMIENTO CON EL TOKEN INYECTADO
        url_pago = f'/payment/pay?amount={amount}&currency_id={usd_currency.id}&reference={referencia_unica}&partner_id={partner.id}&access_token={access_token}'

        return request.redirect(url_pago)