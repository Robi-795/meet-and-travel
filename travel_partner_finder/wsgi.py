"""WSGI config for Travel Partner Finder."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "travel_partner_finder.settings")

application = get_wsgi_application()
