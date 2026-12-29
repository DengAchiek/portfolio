"""Cloudflare Python Worker entry point for Django."""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portfolio_project.settings")
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "1")

from django.core.wsgi import get_wsgi_application
from workers import wsgi

application = get_wsgi_application()
Default = wsgi.entrypoint(application)
