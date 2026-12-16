"""Core platform views: landing page and health check."""

from __future__ import annotations

import logging

from django.db import connection
from django.http import HttpRequest, JsonResponse
from django.shortcuts import render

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
    return render(request, "dashboard/landing.html")


def health(request: HttpRequest) -> JsonResponse:
    db_ok = _database_ok()
    payload = {
        "status": "ok" if db_ok else "error",
        "app": "quantlab",
        "database": "ok" if db_ok else "error",
    }
    return JsonResponse(payload, status=200 if db_ok else 503)
