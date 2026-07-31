"""Django settings for the portfolio project."""

import os
from pathlib import Path

import dj_database_url

from portfolio_project.vercel_env import prepare_vercel_environment

prepare_vercel_environment()


BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
  "DJANGO_SECRET_KEY",
  "achiek-portfolio-local-dev-key-change-me-2026-strong-default",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "False" if os.environ.get("VERCEL") else "True").lower() == "true"

ALLOWED_HOSTS = [
  host.strip()
  for host in os.environ.get(
    "ALLOWED_HOSTS",
    "127.0.0.1,localhost,testserver,.vercel.app",
  ).split(",")
  if host.strip()
]

custom_domains = [
  domain.strip()
  for domain in os.environ.get("CUSTOM_DOMAINS", "achiek.info,www.achiek.info").split(",")
  if domain.strip()
]
for domain in custom_domains:
  if domain not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(domain)

render_hostname = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if render_hostname and render_hostname not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(render_hostname)

vercel_url = os.environ.get("VERCEL_URL")
if vercel_url and vercel_url not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(vercel_url)

vercel_branch_url = os.environ.get("VERCEL_BRANCH_URL")
if vercel_branch_url and vercel_branch_url not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(vercel_branch_url)

vercel_project_production_url = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL")
if vercel_project_production_url and vercel_project_production_url not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(vercel_project_production_url)

# Wildcard covers preview and production *.vercel.app deployments.
if ".vercel.app" not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(".vercel.app")

CSRF_TRUSTED_ORIGINS = [
  origin.strip()
  for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
  if origin.strip()
]
if render_hostname:
  render_origin = f"https://{render_hostname}"
  if render_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(render_origin)

if vercel_url:
  vercel_origin = f"https://{vercel_url}"
  if vercel_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(vercel_origin)

for vercel_host in (vercel_branch_url, vercel_project_production_url):
  if vercel_host:
    vercel_host_origin = f"https://{vercel_host}"
    if vercel_host_origin not in CSRF_TRUSTED_ORIGINS:
      CSRF_TRUSTED_ORIGINS.append(vercel_host_origin)

for domain in custom_domains:
  custom_origin = f"https://{domain}"
  if custom_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(custom_origin)

INSTALLED_APPS = [
  "django.contrib.admin",
  "django.contrib.auth",
  "django.contrib.contenttypes",
  "django.contrib.sessions",
  "django.contrib.messages",
  "django.contrib.staticfiles",
  "siteapp",
]

MIDDLEWARE = [
  "django.middleware.security.SecurityMiddleware",
  "whitenoise.middleware.WhiteNoiseMiddleware",
  "django.contrib.sessions.middleware.SessionMiddleware",
  "django.middleware.common.CommonMiddleware",
  "django.middleware.csrf.CsrfViewMiddleware",
  "django.contrib.auth.middleware.AuthenticationMiddleware",
  "django.contrib.messages.middleware.MessageMiddleware",
  "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "portfolio_project.urls"

TEMPLATES = [
  {
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {
      "context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
      ],
    },
  },
]

WSGI_APPLICATION = "portfolio_project.wsgi.application"
ASGI_APPLICATION = "portfolio_project.asgi.application"

DATABASES = {
  "default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "db.sqlite3",
  }
}

if os.environ.get("VERCEL") and not os.environ.get("DATABASE_URL"):
  # Vercel's function filesystem is read-only except /tmp.
  DATABASES["default"]["NAME"] = "/tmp/db.sqlite3"

database_url = os.environ.get("DATABASE_URL")
if database_url:
  DATABASES["default"] = dj_database_url.parse(database_url, conn_max_age=600, ssl_require=True)

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if not DEBUG:
  SECURE_SSL_REDIRECT = True
  SECURE_HSTS_SECONDS = 3600
  SESSION_COOKIE_SECURE = True
  CSRF_COOKIE_SECURE = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

if os.environ.get("VERCEL") and ".vercel.app" not in ALLOWED_HOSTS:
  ALLOWED_HOSTS.append(".vercel.app")
