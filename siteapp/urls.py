from django.urls import path

from .views import download_cv, health, home


urlpatterns = [
  path("health/", health, name="health"),
  path("", home, name="home"),
  path("cv/download/", download_cv, name="cv_download"),
]
