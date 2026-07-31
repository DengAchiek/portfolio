"""ASGI config for the portfolio Django project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portfolio_project.settings")

application = get_asgi_application()

from portfolio_project.bootstrap import ensure_serverless_database

ensure_serverless_database()
