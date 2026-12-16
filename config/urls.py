"""Root URL configuration for QuantLab."""

from django.contrib import admin
from django.urls import path

from apps.core import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.landing, name="landing"),
    path("health/", views.health, name="health"),
]
