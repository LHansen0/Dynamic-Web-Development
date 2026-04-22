import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'evolution.settings.dev')
application = get_wsgi_application()
