"""Runtime setup for serverless deployments."""

import os


def ensure_serverless_database():
  if not os.environ.get("VERCEL"):
    return

  from django.core.management import call_command

  from siteapp.content import seed_portfolio_content

  call_command("migrate", run_syncdb=True, verbosity=0)
  seed_portfolio_content()
