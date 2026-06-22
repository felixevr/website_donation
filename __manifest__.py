{
    'name': 'Website Multi-Cause Donation',
    'version': '18.0.1.0.1',
    'category': 'Website/Website',
    'sequence': 100,
    'summary': 'Website portal to receive and manage multi-cause donations',
    'description': """
        Module to manage donations through the website.
        It allows donors to select multiple causes or missions
        and automatically distributes the revenue in analytic accounting.
    """,
    'depends': [
        'website',          # Web routing and layout (header/footer)
        'payment',          # payment.transaction inheritance
        'account',          # account.move inheritance and analytic accounts
        'website_payment',  # Bridge module for website payments
    ],
    'data': [
        # Security rules must be loaded first
        'security/ir.model.access.csv',

        # Data objects
        'data/donation_data.xml',
        'data/mail_template_data.xml',
        
        # Backend and frontend views
        'views/donation_templates.xml',
        'views/payment_portal_templates.xml',
        'views/donation_cause_views.xml',
        'views/payment_provider_views.xml',
        'views/portal_invoice_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'website_donation/static/src/js/donation_logic.js',
            'website_donation/static/src/scss/donation_splash.scss', 
            'website_donation/static/src/js/lib/confetti.browser.min.js', # Cargamos la librería localmente
            # 'website_donation/static/src/js/donation_splash.js',
        ],
    },
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}