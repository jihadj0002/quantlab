"""Tests for Day 4: registration, login/logout, protection, password change, profile."""

import pytest
from django.contrib.auth import authenticate, get_user_model
from django.test import Client
from django.urls import reverse

from apps.workspace.models import Workspace

pytestmark = pytest.mark.django_db

STRONG_PASSWORD = "Str0ng-Passw0rd!23"


def _register_payload(**overrides):
    data = {
        "username": "newuser",
        "email": "newuser@example.com",
        "display_name": "New User",
        "password1": STRONG_PASSWORD,
        "password2": STRONG_PASSWORD,
    }
    data.update(overrides)
    return data


# --- Registration -----------------------------------------------------------


def test_register_creates_user_workspace_and_logs_in(client):
    response = client.post(reverse("accounts:register"), _register_payload())
    assert response.status_code == 302
    assert response.url == reverse("landing")

    User = get_user_model()
    created = User.objects.get(username="newuser")
    assert created.check_password(STRONG_PASSWORD)
    assert created.email == "newuser@example.com"
    assert created.display_name == "New User"

    workspace = Workspace.objects.get(owner=created)
    assert workspace.name == "New User's Workspace"

    # Session is authenticated: landing renders the overview and profile is reachable.
    landing = client.get(reverse("landing"))
    assert landing.status_code == 200
    assert b"Overview" in landing.content
    profile = client.get(reverse("accounts:profile"))
    assert profile.status_code == 200


def test_register_rejects_duplicate_username(client, user):
    response = client.post(
        reverse("accounts:register"),
        _register_payload(username=user.username, email="other@example.com"),
    )
    assert response.status_code == 200
    assert b"already exists" in response.content
    assert client.session.get("_auth_user_id") is None


def test_register_rejects_duplicate_email(client, user):
    response = client.post(
        reverse("accounts:register"),
        _register_payload(username="another", email=user.email.upper()),
    )
    assert response.status_code == 200
    assert b"email already exists" in response.content


def test_register_rejects_mismatched_passwords(client):
    response = client.post(
        reverse("accounts:register"),
        _register_payload(password2="Different-Pass-999!"),
    )
    assert response.status_code == 200
    assert b"two passwords do not match" in response.content


def test_register_rejects_weak_password(client):
    response = client.post(
        reverse("accounts:register"),
        _register_payload(password1="12345678", password2="12345678"),
    )
    assert response.status_code == 200
    assert b"too common" in response.content or b"entirely numeric" in response.content


def test_register_redirects_authenticated_user(auth_client):
    response = auth_client.get(reverse("accounts:register"))
    assert response.status_code == 302
    assert response.url == reverse("landing")


def test_register_post_requires_csrf():
    csrf_client = Client(enforce_csrf_checks=True)
    response = csrf_client.post(reverse("accounts:register"), _register_payload())
    assert response.status_code == 403


# --- Login / logout ---------------------------------------------------------


def test_login_success(client, user):
    response = client.post(
        reverse("accounts:login"),
        {"username": user.username, "password": "Existing-Pass-123!"},
    )
    assert response.status_code == 302
    assert response.url == reverse("landing")
    landing = client.get(reverse("landing"))
    assert b"Overview" in landing.content


def test_login_wrong_credentials_shows_error(client, user):
    response = client.post(
        reverse("accounts:login"),
        {"username": user.username, "password": "wrong-password"},
    )
    assert response.status_code == 200
    assert b"Please enter a correct username and password" in response.content
    assert client.session.get("_auth_user_id") is None


def test_logout_requires_post_and_redirects(auth_client, user):
    get_response = auth_client.get(reverse("accounts:logout"))
    assert get_response.status_code == 405
    response = auth_client.post(reverse("accounts:logout"))
    assert response.status_code == 302
    assert response.url == reverse("landing")
    protected = auth_client.get(reverse("datasets"))
    assert protected.status_code == 302
    assert protected.url.startswith(reverse("accounts:login"))


# --- Login-required protection ---------------------------------------------


@pytest.mark.parametrize("url_name", ["datasets", "lab_mathematics", "finance_assets", "progress"])
def test_protected_routes_redirect_anonymous_to_login(client, url_name):
    response = client.get(reverse(url_name))
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={reverse(url_name)}"


def test_public_landing_and_auth_pages_are_accessible_anonymous(client):
    for url_name in ("landing", "accounts:login", "accounts:register"):
        response = client.get(reverse(url_name))
        assert response.status_code == 200


def test_public_landing_shows_sign_in_actions(client):
    response = client.get(reverse("landing"))
    assert b"Create account" in response.content
    assert b"Sign in" in response.content
    assert b"Overview" not in response.content


# --- Password change / profile ---------------------------------------------


def test_password_change_updates_password(auth_client, user):
    response = auth_client.post(
        reverse("accounts:password_change"),
        {
            "old_password": "Existing-Pass-123!",
            "new_password1": "Brand-New-Pass-456!",
            "new_password2": "Brand-New-Pass-456!",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("accounts:password_change_done")
    assert authenticate(username=user.username, password="Brand-New-Pass-456!") is not None
    assert authenticate(username=user.username, password="Existing-Pass-123!") is None


def test_password_change_requires_login(client):
    response = client.get(reverse("accounts:password_change"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("accounts:login"))


def test_profile_update(auth_client, user):
    response = auth_client.post(
        reverse("accounts:profile"),
        {"display_name": "Updated Name", "email": "updated@example.com"},
    )
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.display_name == "Updated Name"
    assert user.email == "updated@example.com"
