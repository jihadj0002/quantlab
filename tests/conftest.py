"""Shared pytest fixtures."""

import pytest


@pytest.fixture(autouse=True)
def _fast_password_hasher(settings):
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(
        username="tester",
        email="tester@example.com",
        password="Existing-Pass-123!",
    )


@pytest.fixture
def auth_client(client, user):
    client.force_login(user)
    return client
