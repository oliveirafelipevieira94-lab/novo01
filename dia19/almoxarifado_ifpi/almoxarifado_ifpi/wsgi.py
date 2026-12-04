import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'almoxarifado_ifpi.settings')
application = get_wsgi_application()
