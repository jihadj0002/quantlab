"""Workspace URL configuration (top-level names)."""

from django.urls import path

from apps.workspace import views

urlpatterns = [
    path("", views.workspace_list, name="workspace_list"),
    path("create/", views.workspace_create, name="workspace_create"),
    path("switch/", views.workspace_switch, name="workspace_switch"),
    path("<int:pk>/edit/", views.workspace_edit, name="workspace_edit"),
    path("<int:pk>/delete/", views.workspace_delete, name="workspace_delete"),
]
