"""Dataset URL configuration (top-level names)."""

from django.urls import path

from apps.datasets import views

urlpatterns = [
    path("", views.dataset_list, name="datasets"),
    path("create/", views.dataset_create, name="dataset_create"),
    path("<int:pk>/", views.dataset_detail, name="dataset_detail"),
    path("<int:pk>/edit/", views.dataset_edit, name="dataset_edit"),
    path("<int:pk>/import/", views.dataset_import, name="dataset_import"),
    path("<int:pk>/preview/", views.dataset_preview, name="dataset_preview"),
    path(
        "<int:pk>/versions/<int:version>/columns/",
        views.dataset_columns,
        name="dataset_columns",
    ),
    path(
        "imports/<int:pk>/",
        views.dataset_import_report,
        name="dataset_import_report",
    ),
]
