"""Template context processors for the application shell."""

from __future__ import annotations

from apps.core import navigation


def navigation_context(request) -> dict:
    return {"nav_groups": navigation.NAV_GROUPS}
