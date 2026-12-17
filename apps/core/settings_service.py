"""Settings page service: assembles account, workspace and platform context."""

from __future__ import annotations

import platform

import django
from django.conf import settings
from django.db import connection

from apps.core import progress_data


def build_settings_context(request) -> dict:
    user = request.user
    workspace = getattr(request, "workspace", None)
    membership = workspace.membership_for(user) if workspace else None
    return {
        "account": {
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "date_joined": user.date_joined,
        },
        "workspace": workspace,
        "workspace_role": membership.role if membership else None,
        "can_manage_workspace": bool(membership and membership.can_manage),
        "platform": {
            "release": progress_data.RELEASE,
            "django_version": django.get_version(),
            "python_version": platform.python_version(),
            "database": connection.vendor,
            "timezone": settings.TIME_ZONE,
            "debug": settings.DEBUG,
        },
    }
