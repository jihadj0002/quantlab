"""Workspace services: provisioning, scoping, permissions and active-workspace session."""

from __future__ import annotations

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Count

from apps.audit.services import record
from apps.workspace.models import (
    MANAGER_ROLES,
    ROLE_ADMIN,
    ROLE_CHOICES,
    ROLE_MEMBER,
    ROLE_OWNER,
    ROLE_VIEWER,
    WRITER_ROLES,
    Workspace,
    WorkspaceMembership,
)

SESSION_KEY = "active_workspace_id"
MAX_NAME_LENGTH = 200
ROLE_TONES = {
    ROLE_OWNER: "ok",
    ROLE_ADMIN: "progress",
    ROLE_MEMBER: "",
    ROLE_VIEWER: "warn",
}


def _clean_name(name: str) -> str:
    cleaned = (name or "").strip()
    if len(cleaned) < 2:
        raise ValidationError("Workspace name must be at least 2 characters.")
    if len(cleaned) > MAX_NAME_LENGTH:
        raise ValidationError(f"Workspace name must be at most {MAX_NAME_LENGTH} characters.")
    return cleaned


def _create_workspace(user, name: str, description: str = "") -> Workspace:
    with transaction.atomic():
        workspace = Workspace.objects.create(
            name=name,
            description=(description or "").strip(),
            owner=user,
        )
        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=ROLE_OWNER,
        )
    return workspace


def create_default_workspace(user) -> Workspace:
    """Return the user's first owned workspace, creating it (with owner membership) if absent."""
    existing = Workspace.objects.filter(owner=user).order_by("id").first()
    if existing is not None:
        WorkspaceMembership.objects.get_or_create(
            workspace=existing,
            user=user,
            defaults={"role": ROLE_OWNER},
        )
        return existing
    label = user.display_name or user.username
    return _create_workspace(user, f"{label}'s Workspace")


def create_workspace(user, name: str, description: str = "", *, request=None) -> Workspace:
    workspace = _create_workspace(user, _clean_name(name), description)
    record(
        "workspace.created",
        user=user,
        workspace=workspace,
        description=f"Created workspace '{workspace.name}'",
        object_type="workspace",
        object_id=workspace.pk,
        metadata={"name": workspace.name},
        request=request,
    )
    return workspace


def update_workspace(
    workspace: Workspace,
    user,
    name: str,
    description: str = "",
    *,
    request=None,
) -> Workspace:
    require_manager(workspace, user)
    workspace.name = _clean_name(name)
    workspace.description = (description or "").strip()
    workspace.save(update_fields=["name", "description", "updated_at"])
    record(
        "workspace.updated",
        user=user,
        workspace=workspace,
        description=f"Updated workspace '{workspace.name}'",
        object_type="workspace",
        object_id=workspace.pk,
        metadata={"name": workspace.name},
        request=request,
    )
    return workspace


def delete_workspace(workspace: Workspace, user, *, request=None) -> None:
    role = workspace_role(workspace, user)
    if role != ROLE_OWNER:
        raise PermissionDenied("Only the workspace owner can delete it.")
    if WorkspaceMembership.objects.filter(user=user).count() <= 1:
        raise ValidationError("You cannot delete your only workspace.")

    workspace_id = workspace.pk
    workspace_name = workspace.name
    active = request is not None and request.session.get(SESSION_KEY) == workspace_id
    workspace.delete()
    if active:
        request.session.pop(SESSION_KEY, None)
        request._active_workspace = None  # noqa: SLF001
        if getattr(request, "workspace", None) is not None:
            request.workspace = None

    record(
        "workspace.deleted",
        user=user,
        workspace=None,
        description=f"Deleted workspace '{workspace_name}'",
        object_type="workspace",
        object_id=workspace_id,
        metadata={"workspace_id": workspace_id, "name": workspace_name},
        request=request,
    )


def workspaces_for_user(user):
    return Workspace.objects.filter(memberships__user=user).distinct().order_by("name")


def workspace_rows(user) -> list[dict]:
    """Workspace list entries with role and member count for the management screen."""
    workspaces = list(workspaces_for_user(user).order_by("name"))
    workspace_ids = [workspace.pk for workspace in workspaces]
    counts = dict(
        WorkspaceMembership.objects.filter(workspace_id__in=workspace_ids)
        .values_list("workspace_id")
        .annotate(total=Count("id"))
    )
    roles = dict(WorkspaceMembership.objects.filter(user=user).values_list("workspace_id", "role"))
    rows = []
    for workspace in workspaces:
        role = roles.get(workspace.pk, "")
        rows.append(
            {
                "workspace": workspace,
                "role": role,
                "tone": ROLE_TONES.get(role, ""),
                "member_count": counts.get(workspace.pk, 0),
                "can_manage": role in MANAGER_ROLES,
                "is_owner": role == ROLE_OWNER,
            }
        )
    return rows


def membership_for(workspace: Workspace, user):
    if not getattr(user, "is_authenticated", False):
        return None
    return WorkspaceMembership.objects.filter(workspace=workspace, user=user).first()


def workspace_role(workspace: Workspace, user) -> str | None:
    membership = membership_for(workspace, user)
    return membership.role if membership else None


def can_manage(workspace: Workspace, user) -> bool:
    return workspace_role(workspace, user) in MANAGER_ROLES


def require_member(workspace: Workspace, user) -> Workspace:
    if membership_for(workspace, user) is None:
        raise PermissionDenied("You do not have access to this workspace.")
    return workspace


def require_manager(workspace: Workspace, user) -> Workspace:
    if workspace_role(workspace, user) not in MANAGER_ROLES:
        raise PermissionDenied("You do not have permission to manage this workspace.")
    return workspace


def can_write(workspace: Workspace, user) -> bool:
    return workspace_role(workspace, user) in WRITER_ROLES


def require_writer(workspace: Workspace, user) -> Workspace:
    if workspace_role(workspace, user) not in WRITER_ROLES:
        raise PermissionDenied("You do not have permission to modify this workspace.")
    return workspace


def add_member(
    workspace: Workspace,
    target_user,
    role: str = ROLE_MEMBER,
    *,
    actor=None,
    request=None,
) -> WorkspaceMembership:
    """Add or update a workspace member. Managers may invite; only owners may grant ownership."""
    if role not in dict(ROLE_CHOICES):
        raise ValidationError("Unknown workspace role.")
    if actor is not None:
        require_manager(workspace, actor)
        if role == ROLE_OWNER and workspace_role(workspace, actor) != ROLE_OWNER:
            raise PermissionDenied("Only the workspace owner can grant ownership.")

    membership, created = WorkspaceMembership.objects.get_or_create(
        workspace=workspace,
        user=target_user,
        defaults={"role": role},
    )
    if not created and membership.role != role:
        membership.role = role
        membership.save(update_fields=["role"])

    verb = "Added" if created else "Updated"
    record(
        "workspace.member_added" if created else "workspace.member_updated",
        user=actor or target_user,
        workspace=workspace,
        description=f"{verb} member '{target_user.username}' as {role}",
        object_type="workspace_membership",
        object_id=membership.pk,
        metadata={"target_user": target_user.username, "role": role},
        request=request,
    )
    return membership


def remove_member(
    workspace: Workspace,
    target_user,
    *,
    actor=None,
    request=None,
) -> None:
    """Remove a member. The workspace owner cannot be removed."""
    if actor is not None:
        require_manager(workspace, actor)
    if target_user.pk == workspace.owner_id:
        raise ValidationError("The workspace owner cannot be removed.")
    WorkspaceMembership.objects.filter(workspace=workspace, user=target_user).delete()
    record(
        "workspace.member_removed",
        user=actor or target_user,
        workspace=workspace,
        description=f"Removed member '{target_user.username}'",
        object_type="workspace_membership",
        metadata={"target_user": target_user.username},
        request=request,
    )


def activate_workspace(request, workspace: Workspace) -> Workspace:
    """Store a workspace as active in the session (membership required)."""
    require_member(workspace, request.user)
    request.session[SESSION_KEY] = workspace.pk
    request._active_workspace = workspace  # noqa: SLF001
    request.workspace = workspace
    return workspace


def switch_workspace(request, workspace: Workspace) -> Workspace:
    activate_workspace(request, workspace)
    record(
        "workspace.switched",
        user=request.user,
        workspace=workspace,
        description=f"Switched to workspace '{workspace.name}'",
        object_type="workspace",
        object_id=workspace.pk,
        metadata={"name": workspace.name},
        request=request,
    )
    return workspace


def get_active_workspace(request) -> Workspace | None:
    """Resolve the active workspace from the session, falling back to membership order."""
    user = getattr(request, "user", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    cached = getattr(request, "_active_workspace", None)
    if cached is not None:
        return cached

    workspace = None
    workspace_id = request.session.get(SESSION_KEY)
    if workspace_id is not None:
        workspace = Workspace.objects.filter(pk=workspace_id, memberships__user=user).first()
    if workspace is None:
        workspace = Workspace.objects.filter(memberships__user=user).order_by("id").first()
    if workspace is None:
        workspace = create_default_workspace(user)

    if request.session.get(SESSION_KEY) != workspace.pk:
        request.session[SESSION_KEY] = workspace.pk
    request._active_workspace = workspace  # noqa: SLF001
    request.workspace = workspace
    return workspace
