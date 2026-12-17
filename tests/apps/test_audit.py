"""Tests for Day 5: audit recorder, visibility isolation, list filters and pagination."""

import pytest
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import RequestFactory
from django.urls import reverse

from apps.audit.decorators import audit_action
from apps.audit.models import AuditLog
from apps.audit.services import record, visible_entries
from apps.workspace.services import create_workspace

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def other_user():
    return User.objects.create_user(
        username="other",
        email="other@example.com",
        password="Other-Pass-123!",
    )


def test_record_creates_entry_and_sanitizes_metadata(user):
    workspace = create_workspace(user, "Alpha")
    entry = record(
        "test.action",
        user=user,
        workspace=workspace,
        description="hello",
        object_type="thing",
        object_id=7,
        metadata={"obj": object(), "n": 3},
    )
    assert entry.user == user
    assert entry.workspace == workspace
    assert entry.action == "test.action"
    assert entry.object_type == "thing"
    assert entry.object_id == "7"
    assert isinstance(entry.metadata["obj"], str)
    assert entry.metadata["n"] == 3


def test_record_can_force_unscoped_entry(user):
    workspace = create_workspace(user, "Alpha")
    entry = record("test.unscoped", user=user, workspace=None, object_id=workspace.pk)
    assert entry.workspace is None


def test_visibility_is_scoped_to_memberships(user, other_user):
    mine = create_workspace(user, "Mine")
    theirs = create_workspace(other_user, "Theirs")
    record("mine.action", user=user, workspace=mine)
    record("their.action", user=other_user, workspace=theirs)
    record("own.global", user=user, workspace=None)

    actions = set(visible_entries(user).values_list("action", flat=True))
    assert "mine.action" in actions
    assert "own.global" in actions
    assert "their.action" not in actions


def test_audit_list_shows_and_filters_entries(auth_client, user, other_user):
    workspace = create_workspace(user, "Alpha")
    other_workspace = create_workspace(other_user, "Other")
    record("alpha.one", user=user, workspace=workspace, description="first")
    record("alpha.two", user=user, workspace=workspace, description="second")
    record("secret.action", user=other_user, workspace=other_workspace)

    response = auth_client.get(reverse("audit_log"))
    assert response.status_code == 200
    assert b"alpha.one" in response.content
    assert b"alpha.two" in response.content
    assert b"secret.action" not in response.content

    filtered = auth_client.get(reverse("audit_log"), {"action": "alpha.one"})
    assert filtered.status_code == 200
    assert [entry.action for entry in filtered.context["entries"]] == ["alpha.one"]

    workspace_filtered = auth_client.get(reverse("audit_log"), {"workspace": workspace.pk})
    assert workspace_filtered.status_code == 200
    assert "alpha.one" in [e.action for e in workspace_filtered.context["entries"]]

    foreign_filtered = auth_client.get(reverse("audit_log"), {"workspace": other_workspace.pk})
    assert foreign_filtered.status_code == 200
    assert list(foreign_filtered.context["entries"]) == []


def test_audit_list_paginates(auth_client, user):
    workspace = create_workspace(user, "Alpha")
    for index in range(30):
        record("page.action", user=user, workspace=workspace, description=f"entry {index}")

    first = auth_client.get(reverse("audit_log"), {"action": "page.action"})
    assert first.status_code == 200
    assert len(first.context["entries"]) == 25
    assert first.context["total"] == 2
    assert first.context["next_url"]
    assert not first.context["previous_url"]

    second = auth_client.get(reverse("audit_log"), {"action": "page.action", "page": 2})
    assert second.status_code == 200
    assert len(second.context["entries"]) == 5
    assert second.context["previous_url"]
    assert not second.context["next_url"]


def test_login_and_logout_are_audited(client, user):
    response = client.post(
        reverse("accounts:login"),
        {"username": user.username, "password": "Existing-Pass-123!"},
    )
    assert response.status_code == 302
    login_entry = AuditLog.objects.get(action="auth.login", user=user)
    assert login_entry.workspace is not None

    client.post(reverse("accounts:logout"))
    assert AuditLog.objects.filter(action="auth.logout", user=user).exists()


def test_audit_action_decorator_records_successful_post(user):
    workspace = create_workspace(user, "Alpha")

    @audit_action("decorated.action", description="done", object_type="thing")
    def view(request, pk=None):
        return HttpResponse("ok")

    request = RequestFactory().post("/")
    request.user = user
    request.workspace = workspace

    response = view(request, pk=42)
    assert response.status_code == 200
    entry = AuditLog.objects.get(action="decorated.action")
    assert entry.user == user
    assert entry.workspace == workspace
    assert entry.object_id == "42"


def test_admin_access_control(client, user):
    client.force_login(user)
    response = client.get("/admin/")
    assert response.status_code == 302
    assert "/admin/login/" in response.url


def test_admin_accessible_to_staff(client):
    admin = User.objects.create_superuser(
        username="root",
        email="root@example.com",
        password="Root-Pass-123!",
    )
    client.force_login(admin)
    response = client.get("/admin/")
    assert response.status_code == 200
    assert b"Site administration" in response.content
