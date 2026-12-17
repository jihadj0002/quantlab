"""Dataset URL configuration (top-level names)."""

from django.urls import path

from apps.datasets import views

urlpatterns = [
    path("", views.dataset_list, name="datasets"),
    path("create/", views.dataset_create, name="dataset_create"),
    path("<int:pk>/", views.dataset_detail, name="dataset_detail"),
    path("<int:pk>/edit/", views.dataset_edit, name="dataset_edit"),
]
