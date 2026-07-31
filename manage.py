#!/usr/bin/env python3
"""Django's command-line utility for administrative tasks."""

import os
import sys


def main():
  from portfolio_project.vercel_env import prepare_vercel_environment

  prepare_vercel_environment()
  os.environ.setdefault("DJANGO_SETTINGS_MODULE", "portfolio_project.settings")
  try:
    from django.core.management import execute_from_command_line
  except ImportError as exc:
    raise ImportError(
      "Couldn't import Django. Make sure it's installed and available on your PYTHONPATH.",
    ) from exc
  execute_from_command_line(sys.argv)


if __name__ == "__main__":
  main()
