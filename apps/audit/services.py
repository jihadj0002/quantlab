"""Audit recorder and visibility helpers."""

from __future__ import annotations

import ipaddress
import json

from apps.audit.models import AuditLog

_UNSET = object()


def _client_ip(request) -> str | None:
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    candidate = (
        forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR", "")
    )
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


def _json_safe(metadata: dict) -> dict:
    try:
        return json.loads(json.dumps(metadata, default=str))
    except TypeError, ValueError:
        return {}


def record(
    action: str,
    *,
    user=None,
    workspace=_UNSET,
    description: str = "",
    object_type: str = "",
    object_id="",
    metadata: dict | None = None,
    request=None,
) -> AuditLog:
    """Create an audit entry.

    When ``request`` is supplied, user/workspace/IP are derived automatically unless
    explicitly overridden. Pass ``workspace=None`` to force an unscoped entry.
    """
    if request is not None:
        if user is None:
            request_user = getattr(request, "user", None)
            if request_user is not None and getattr(request_user, "is_authenticated", False):
                user = request_user
        if workspace is _UNSET:
            workspace = getattr(request, "workspace", None)
    elif workspace is _UNSET:
        workspace = None

    return AuditLog.objects.create(
        user=user,
        workspace=workspace,
        action=action,
        description=description or "",
        object_type=object_type or "",
        object_id=str(object_id) if object_id not in (None, "") else "",
        metadata=_json_safe(metadata or {}),
        ip_address=_client_ip(request),
    )


def visible_entries(user):
    """Entries the user may see: their own actions plus actions in their workspaces."""
    from django.db.models import Q

    from apps.workspace.services import workspaces_for_user

    workspace_ids = [workspace.pk for workspace in workspaces_for_user(user)]
    return (
        AuditLog.objects.filter(Q(workspace_id__in=workspace_ids) | Q(user=user))
        .select_related("user", "workspace")
        .distinct()
    )
