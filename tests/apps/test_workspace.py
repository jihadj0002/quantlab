"""Tests for Day 5: workspaces, membership, active-workspace session and isolation."""

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.workspace.models import (
    ROLE_ADMIN,
    ROLE_MEMBER,
    ROLE_OWNER,
    Workspace,
    WorkspaceMembership,
)
from apps.workspace.services import (
    add_member,
    create_workspace,
    remove_member,
    workspace_role,
)

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def other_user():
    return User.objects.create_user(
        username="other",
        email="other@example.com",
        password="Other-Pass-123!",
    )


# --- Provisioning and listing ----------------------------------------------


def test_default_workspace_is_provisioned_with_owner_membership(auth_client, user):
    response = auth_client.get(reverse("workspace_list"))
    assert response.status_code == 200

    workspace = Workspace.objects.get(owner=user)
    membership = WorkspaceMembership.objects.get(workspace=workspace, user=user)
    assert membership.role == ROLE_OWNER
    assert membership.is_owner and membership.can_manage and membership.can_write
    assert b"Workspace" in response.content


def test_active_workspace_defaults_to_first_membership(auth_client, user):
    response = auth_client.get(reverse("landing"))
    workspace = Workspace.objects.filter(owner=user).order_by("id").first()
    assert response.wsgi_request.workspace == workspace
    assert auth_client.session["active_workspace_id"] == workspace.pk


def test_workspace_list_shows_all_memberships(auth_client, user, other_user):
    own = create_workspace(user, "Alpha Lab")
    shared = create_workspace(user, "Beta Lab")
    add_member(shared, other_user, ROLE_MEMBER, actor=user)

    response = auth_client.get(reverse("workspace_list"))
    assert response.status_code == 200
    content = response.content
    assert b"Alpha Lab" in content
    assert b"Beta Lab" in content
    assert b"Active" in content
    assert b"owner" in content
    assert own.pk is not None
    row = next(r for r in response.context["rows"] if r["workspace"].pk == shared.pk)
    assert row["member_count"] == 2


# --- Create / edit / delete -------------------------------------------------


def test_create_workspace_activates_and_audits(auth_client, user):
    response = auth_client.post(
        reverse("workspace_create"),
        {"name": "Research Lab", "description": "Alpha signals"},
    )
    assert response.status_code == 302
    assert response.url == reverse("workspace_list")

    workspace = Workspace.objects.get(owner=user, name="Research Lab")
    assert workspace.description == "Alpha signals"
    assert WorkspaceMembership.objects.filter(
        workspace=workspace, user=user, role=ROLE_OWNER
    ).exists()
    assert auth_client.session["active_workspace_id"] == workspace.pk

    entry = AuditLog.objects.get(action="workspace.created", workspace=workspace)
    assert entry.user == user
    assert entry.object_type == "workspace"


def test_create_workspace_rejects_short_name(auth_client, user):
    response = auth_client.post(reverse("workspace_create"), {"name": "x"})
    assert response.status_code == 200
    assert b"at least 2 characters" in response.content
    assert not Workspace.objects.filter(owner=user, name="x").exists()


def test_edit_workspace_updates_and_audits(auth_client, user):
    workspace = create_workspace(user, "Alpha")
    response = auth_client.post(
        reverse("workspace_edit", args=[workspace.pk]),
        {"name": "Beta", "description": "Renamed"},
    )
    assert response.status_code == 302
    workspace.refresh_from_db()
    assert workspace.name == "Beta"
    assert workspace.description == "Renamed"
    assert AuditLog.objects.filter(
        action="workspace.updated", workspace=workspace, user=user
    ).exists()


def test_edit_foreign_workspace_is_forbidden(auth_client, other_user):
    foreign = create_workspace(other_user, "Other Lab")
    assert auth_client.get(reverse("workspace_edit", args=[foreign.pk])).status_code == 403
    response = auth_client.post(
        reverse("workspace_edit", args=[foreign.pk]),
        {"name": "Hijacked"},
    )
    assert response.status_code == 403
    foreign.refresh_from_db()
    assert foreign.name == "Other Lab"


def test_delete_workspace_owner_only_and_audited(auth_client, user):
    main = create_workspace(user, "Main")
    second = create_workspace(user, "Second")

    response = auth_client.post(reverse("workspace_delete", args=[second.pk]))
    assert response.status_code == 302
    assert not Workspace.objects.filter(pk=second.pk).exists()

    entry = AuditLog.objects.get(action="workspace.deleted", object_id=str(second.pk))
    assert entry.workspace is None
    assert entry.metadata["name"] == "Second"

    # The last remaining workspace cannot be deleted.
    response = auth_client.post(reverse("workspace_delete", args=[main.pk]), follow=True)
    assert response.status_code == 200
    assert Workspace.objects.filter(pk=main.pk).exists()
    assert b"only workspace" in response.content


def test_member_cannot_manage_or_delete_workspace(client, user, other_user):
    workspace = create_workspace(user, "Shared")
    add_member(workspace, other_user, ROLE_MEMBER, actor=user)

    client.force_login(other_user)
    listing = client.get(reverse("workspace_list"))
    assert listing.status_code == 200
    assert b"Shared" in listing.content
    assert client.get(reverse("workspace_edit", args=[workspace.pk])).status_code == 403
    assert client.post(reverse("workspace_delete", args=[workspace.pk])).status_code == 403


def test_delete_foreign_workspace_forbidden(auth_client, other_user):
    foreign = create_workspace(other_user, "Other Lab")
    response = auth_client.post(reverse("workspace_delete", args=[foreign.pk]))
    assert response.status_code == 403
    assert Workspace.objects.filter(pk=foreign.pk).exists()


# --- Switching --------------------------------------------------------------


def test_switch_between_workspaces_and_audit(auth_client, user):
    first = create_workspace(user, "First")
    second = create_workspace(user, "Second")

    response = auth_client.post(
        reverse("workspace_switch"),
        {"workspace_id": first.pk, "next": reverse("workspace_list")},
    )
    assert response.status_code == 302
    assert response.url == reverse("workspace_list")
    assert auth_client.session["active_workspace_id"] == first.pk

    response = auth_client.post(reverse("workspace_switch"), {"workspace_id": second.pk})
    assert response.status_code == 302
    assert response.url == reverse("workspace_list")
    assert auth_client.session["active_workspace_id"] == second.pk

    assert (
        AuditLog.objects.filter(action="workspace.switched", workspace=first, user=user).count()
        == 1
    )
    assert (
        AuditLog.objects.filter(action="workspace.switched", workspace=second, user=user).count()
        == 1
    )


def test_switch_to_foreign_workspace_is_forbidden(auth_client, other_user):
    foreign = create_workspace(other_user, "Other Lab")
    response = auth_client.post(reverse("workspace_switch"), {"workspace_id": foreign.pk})
    assert response.status_code == 403
    assert auth_client.session.get("active_workspace_id") != foreign.pk


def test_switch_ignores_external_next(auth_client, user):
    create_workspace(user, "Alpha")
    second = create_workspace(user, "Beta")
    response = auth_client.post(
        reverse("workspace_switch"),
        {"workspace_id": second.pk, "next": "https://evil.example/"},
    )
    assert response.status_code == 302
    assert response.url == reverse("workspace_list")


def test_switch_requires_post(auth_client, user):
    workspace = create_workspace(user, "Alpha")
    response = auth_client.get(reverse("workspace_switch"))
    assert response.status_code == 405
    assert workspace.pk is not None


# --- Membership service -----------------------------------------------------


def test_add_and_remove_members(user, other_user):
    workspace = create_workspace(user, "Team")

    membership = add_member(workspace, other_user, ROLE_ADMIN, actor=user)
    assert membership.role == ROLE_ADMIN
    assert workspace_role(workspace, other_user) == ROLE_ADMIN
    assert AuditLog.objects.filter(action="workspace.member_added", workspace=workspace).exists()

    with pytest.raises(PermissionDenied):
        add_member(workspace, other_user, ROLE_OWNER, actor=other_user)

    with pytest.raises(ValidationError):
        remove_member(workspace, user, actor=user)

    remove_member(workspace, other_user, actor=user)
    assert workspace_role(workspace, other_user) is None
    assert AuditLog.objects.filter(action="workspace.member_removed", workspace=workspace).exists()


# --- Direct service permission guards --------------------------------------


def test_service_guards_reject_outsiders(user, other_user):
    workspace = create_workspace(user, "Private")
    from apps.workspace.services import require_manager, require_member

    with pytest.raises(PermissionDenied):
        require_member(workspace, other_user)
    with pytest.raises(PermissionDenied):
        require_manager(workspace, other_user)
