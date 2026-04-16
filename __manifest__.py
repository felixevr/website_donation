{
    'name': 'Donaciones FHP',
    'version': '1.0',
    'category': 'Website/Website',
    'sequence': 100,
    'summary': 'Portal de donaciones para la Familia Hosanna y Pustinik',
    'description': """
        Módulo para gestionar donaciones a través de la página web.
        Permite seleccionar múltiples misiones (Escuela Effatá, Radio, etc.)
        y distribuye automáticamente los ingresos en la contabilidad analítica.
    """,
    'depends': [
        'website',  # Necesario para el enrutamiento web y el layout (cabecera/pie de página)
        'payment',  # Necesario para heredar payment.transaction
        'account',  # Necesario para heredar account.move y usar cuentas analíticas
        'website_payment', # Necesario para hacer el puente con paymente (módulo bridge)
    ],
    'data': [
        # 1. Seguridad SIEMPRE va primero
        'security/ir.model.access.csv',
        
        # 2. Vistas del backend y frontend
        'views/donation_templates.xml',     # Pagina para selección de causa/misión
        'views/donation_cause_views.xml',   # Vista del backend para crear las causas/misiones
    ],
    'assets': {
        'web.assets_frontend': [
            'website_donation/static/src/js/donation_logic.js',
        ],
    },
    'application': True, # Lo marcamos como True para que aparezca como una App principal
    'installable': True,
    'license': 'LGPL-3',
}