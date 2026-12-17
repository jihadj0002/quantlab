"""Core platform views: landing, health, progress, placeholders and error pages."""

from __future__ import annotations

import logging

from django.db import connection
from django.http import HttpRequest, JsonResponse
from django.shortcuts import render

from apps.core import progress_data, settings_service

logger = logging.getLogger(__name__)


def _database_ok() -> bool:
    """Return True when a trivial database query succeeds."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return True
    except Exception:
        logger.exception("Database health check failed")
        return False


def landing(request: HttpRequest):
    if not request.user.is_authenticated:
        return render(request, "public/landing.html", {"release": progress_data.RELEASE})
    return render(
        request,
        "dashboard/landing.html",
        {"summary": progress_data.summary(), "release": progress_data.RELEASE},
    )


def health(request: HttpRequest) -> JsonResponse:
    db_ok = _database_ok()
    payload = {
        "status": "ok" if db_ok else "error",
        "app": "quantlab",
        "database": "ok" if db_ok else "error",
    }
    return JsonResponse(payload, status=200 if db_ok else 503)


def progress(request: HttpRequest):
    return render(
        request,
        "dashboard/progress.html",
        {
            "summary": progress_data.summary(),
            "phases": progress_data.PHASES,
            "days": progress_data.DAYS,
            "gates": progress_data.GATES,
            "acceptance": progress_data.ACCEPTANCE,
            "release": progress_data.RELEASE,
        },
    )


def settings_page(request: HttpRequest):
    return render(
        request,
        "settings/index.html",
        settings_service.build_settings_context(request),
    )


def placeholder(request: HttpRequest, title: str = "", planned_day: int | None = None):
    return render(
        request,
        "base/placeholder.html",
        {"title": title, "planned_day": planned_day},
    )


def error_403(request: HttpRequest, exception: Exception | None = None):
    return render(request, "errors/403.html", status=403)


def error_404(request: HttpRequest, exception: Exception):
    return render(request, "errors/404.html", status=404)


def error_500(request: HttpRequest):
    return render(request, "errors/500.html", status=500)
