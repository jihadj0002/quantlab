"""Workspace services."""

from __future__ import annotations

from apps.workspace.models import Workspace


def create_default_workspace(user) -> Workspace:
    """Create (or return) a default workspace for a newly registered user."""
    existing = Workspace.objects.filter(owner=user).first()
    if existing is not None:
        return existing
    label = user.display_name or user.username
    return Workspace.objects.create(name=f"{label}'s Workspace", owner=user)
