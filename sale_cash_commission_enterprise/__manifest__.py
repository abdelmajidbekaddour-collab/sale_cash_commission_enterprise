{
    'name': 'Cash Based Sales Commission (Enterprise)',
    'version': '18.0.1.0.0',
    'category': 'Sales',
    'summary': 'Cash based commission calculated on partial reconciliation',
    'author': ' Company',
    'license': 'OEEL-1',
    'depends': [
        'sale',
        'account',
        'hr'
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',

        'data/sequence.xml',

        'views/product_views.xml',
        'views/commission_line_views.xml',
        'views/commission_period_views.xml',
       # 'views/account_move_views.xml',
        'views/menus.xml',
    ],
    'installable': True,
    'application': True,
}