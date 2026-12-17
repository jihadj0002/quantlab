"""Template context for the active workspace and the user's workspace list."""

from __future__ import annotations

from apps.workspace.services import get_active_workspace, workspaces_for_user


def workspace_context(request):
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {"active_workspace": None, "user_workspaces": []}
    active = getattr(request, "workspace", None) or get_active_workspace(request)
    return {
        "active_workspace": active,
        "user_workspaces": list(workspaces_for_user(user)),
    }
