"""Resolve the active workspace for every authenticated request."""

from __future__ import annotations

from apps.workspace.services import get_active_workspace


class ActiveWorkspaceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.workspace = None
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            get_active_workspace(request)
        return self.get_response(request)
