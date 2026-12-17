"""Root URL configuration for QuantLab."""

from django.contrib import admin
from django.urls import include, path

from apps.core import navigation, views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("workspaces/", include("apps.workspace.urls")),
    path("audit/", include("apps.audit.urls")),
    path("datasets/", include("apps.datasets.urls")),
    path("", views.landing, name="landing"),
    path("health/", views.health, name="health"),
    path("progress/", views.progress, name="progress"),
    path("settings/", views.settings_page, name="settings"),
]

# Placeholder routes for every navigation destination not yet implemented.
# Each becomes a real app route on its scheduled day; until then it renders a
# consistent "planned for Day N" page so navigation never has a dead link.
_REAL_ROUTES = {
    "landing",
    "progress",
    "workspace_list",
    "audit_log",
    "settings",
    "datasets",
}
for _group in navigation.NAV_GROUPS:
    for _item in _group["items"]:
        if _item["url_name"] in _REAL_ROUTES:
            continue
        urlpatterns.append(
            path(
                _item["path"],
                views.placeholder,
                {"title": _item["label"], "planned_day": _item["day"]},
                name=_item["url_name"],
            )
        )

handler403 = "apps.core.views.error_403"
handler404 = "apps.core.views.error_404"
handler500 = "apps.core.views.error_500"
