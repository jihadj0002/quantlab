"""Tests for the core app: landing page and health check."""

import pytest
from django.urls import reverse

from apps.core import views


@pytest.mark.django_db
def test_health_ok(client):
    response = client.get(reverse("health"))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["app"] == "quantlab"


def test_health_failure(client, monkeypatch):
    monkeypatch.setattr(views, "_database_ok", lambda: False)
    response = client.get(reverse("health"))
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "error"
    assert body["database"] == "error"


def test_landing_renders(client):
    response = client.get(reverse("landing"))
    assert response.status_code == 200
    assert b"QuantLab" in response.content


@pytest.mark.django_db
def test_landing_shows_overview_when_authenticated(auth_client):
    response = auth_client.get(reverse("landing"))
    assert response.status_code == 200
    assert b"Overview" in response.content
    assert b"Days complete" in response.content


@pytest.mark.django_db
def test_settings_page_shows_account_workspace_and_platform(auth_client, user):
    response = auth_client.get(reverse("settings"))
    assert response.status_code == 200
    assert b"Active workspace" in response.content
    assert b"Platform" in response.content
    assert b"sqlite" in response.content
    assert user.username.encode() in response.content
