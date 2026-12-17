"""Accounts views: registration and profile."""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest
from django.shortcuts import redirect, render

from apps.accounts.forms import ProfileForm, RegistrationForm
from apps.audit.services import record
from apps.workspace.services import create_default_workspace


def register(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("landing")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            workspace = create_default_workspace(user)
            login(request, user)
            record(
                "auth.registered",
                user=user,
                workspace=workspace,
                description=f"{user.username} registered",
                object_type="user",
                object_id=user.pk,
                metadata={"workspace": workspace.name},
                request=request,
            )
            messages.success(request, "Welcome to QuantLab. Your workspace is ready.")
            return redirect("landing")
    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request: HttpRequest):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile.html", {"form": form})
