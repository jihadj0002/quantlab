"""Auth signal receivers that write login/logout audit entries."""

from __future__ import annotations

from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver

from apps.audit.services import record
from apps.workspace.services import get_active_workspace


@receiver(user_logged_in)
def record_login(sender, request, user, **kwargs):
    workspace = get_active_workspace(request) if request is not None else None
    record(
        "auth.login",
        user=user,
        workspace=workspace,
        description=f"{user.username} signed in",
        object_type="user",
        object_id=user.pk,
        request=request,
    )


@receiver(user_logged_out)
def record_logout(sender, request, user, **kwargs):
    if user is None:
        return
    workspace = getattr(request, "workspace", None) if request is not None else None
    record(
        "auth.logout",
        user=user,
        workspace=workspace,
        description=f"{user.username} signed out",
        object_type="user",
        object_id=user.pk,
        request=request,
    )
