"""Normalize Vercel-related environment variables before Django loads settings."""

import os


def prepare_vercel_environment():
  if not os.environ.get("VERCEL"):
    return

  allowed_hosts = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
  ]

  for host in (".vercel.app", "127.0.0.1", "localhost"):
    if host not in allowed_hosts:
      allowed_hosts.append(host)

  for key in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
    value = os.environ.get(key, "").strip()
    if value and value not in allowed_hosts:
      allowed_hosts.append(value)

  os.environ["ALLOWED_HOSTS"] = ",".join(allowed_hosts)

  os.environ.setdefault("DJANGO_DEBUG", "False")
