"""
ASGI config for diapredict project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'diapredict.settings')

application = get_asgi_application()
