"""ASGI config for Travel Partner Finder."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "travel_partner_finder.settings")

application = get_asgi_application()
