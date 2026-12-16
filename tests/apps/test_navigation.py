"""Tests for the application shell, navigation, progress page and error pages."""

import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.test import RequestFactory, override_settings
from django.urls import reverse

from apps.core import navigation, views

ALL_NAV_NAMES = [item["url_name"] for item in navigation.all_items()]


@pytest.mark.parametrize("url_name", ALL_NAV_NAMES)
def test_every_navigation_route_resolves_and_renders(client, url_name):
    response = client.get(reverse(url_name))
    assert response.status_code == 200
    assert b"QuantLab" in response.content


def test_progress_page_shows_summary(client):
    response = client.get(reverse("progress"))
    assert response.status_code == 200
    assert b"Build Progress" in response.content
    assert b"MVP acceptance criteria" in response.content


def test_sidebar_lists_every_navigation_destination(client):
    response = client.get(reverse("landing"))
    html = response.content.decode()
    for item in navigation.all_items():
        assert reverse(item["url_name"]) in html


def test_placeholder_shows_planned_day(client):
    response = client.get(reverse("datasets"))
    assert response.status_code == 200
    assert b"Planned for Day 6" in response.content


@override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
def test_custom_404_page(client):
    response = client.get("/this-page-does-not-exist/")
    assert response.status_code == 404
    assert b"404" in response.content
    assert b"QuantLab" in response.content


@pytest.mark.django_db
def test_custom_500_page():
    request = RequestFactory().get("/boom/")
    request.session = SessionStore()
    response = views.error_500(request)
    assert response.status_code == 500
    assert b"500" in response.content
