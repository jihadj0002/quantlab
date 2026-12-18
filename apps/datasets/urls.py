"""Dataset URL configuration (top-level names)."""

from django.urls import path

from apps.datasets import views

urlpatterns = [
    path("", views.dataset_list, name="datasets"),
    path("create/", views.dataset_create, name="dataset_create"),
    path("<int:pk>/", views.dataset_detail, name="dataset_detail"),
    path("<int:pk>/edit/", views.dataset_edit, name="dataset_edit"),
    path("<int:pk>/import/", views.dataset_import, name="dataset_import"),
    path(
        "imports/<int:pk>/",
        views.dataset_import_report,
        name="dataset_import_report",
    ),
]
