"""Django settings for the portfolio project."""

import os
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
ON_CLOUDFLARE_WORKER = sys.platform == "emscripten"

if ON_CLOUDFLARE_WORKER:
  from workers import env as worker_env


def setting(name, default=""):
  if ON_CLOUDFLARE_WORKER:
    return str(getattr(worker_env, name, default))
  return os.environ.get(name, default)


if ON_CLOUDFLARE_WORKER:
  SECRET_KEY = setting("DJANGO_SECRET_KEY")
else:
  SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "local-only-achiek-portfolio-key-change-before-deploy",
  )

DEBUG = setting("DJANGO_DEBUG", "False" if ON_CLOUDFLARE_WORKER else "True").lower() == "true"

ALLOWED_HOSTS = [
  host.strip()
  for host in setting(
    "ALLOWED_HOSTS",
    "127.0.0.1,localhost,testserver,.workers.dev,achiek.info,www.achiek.info",
  ).split(",")
  if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
  origin.strip()
  for origin in setting(
    "CSRF_TRUSTED_ORIGINS",
    "https://achiek.info,https://www.achiek.info,https://*.workers.dev",
  ).split(",")
  if origin.strip()
]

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

PASSWORD_HASHERS = [
  "siteapp.hashers.WorkerPBKDF2PasswordHasher",
  "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
  "django.contrib.auth.hashers.Argon2PasswordHasher",
  "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
  "django.contrib.auth.hashers.ScryptPasswordHasher",
]

if ON_CLOUDFLARE_WORKER:
  DATABASES = {
    "default": {
      "ENGINE": "django_cf.db.backends.d1",
      "CLOUDFLARE_BINDING": "DB",
    },
  }
else:
  DATABASES = {
    "default": {
      "ENGINE": "django.db.backends.sqlite3",
      "NAME": BASE_DIR / "db.sqlite3",
    },
  }

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "public" / "static"
STORAGES = {
  "default": {
    "BACKEND": "django.core.files.storage.FileSystemStorage",
  },
  "staticfiles": {
    "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
  },
}

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if not DEBUG:
  SECURE_SSL_REDIRECT = True
  SECURE_HSTS_SECONDS = 3600
  SESSION_COOKIE_SECURE = True
  CSRF_COOKIE_SECURE = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
