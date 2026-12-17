"""Workspace management views: list, create, edit, switch and delete."""

from __future__ import annotations

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import HttpRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from apps.workspace.forms import WorkspaceForm
from apps.workspace.models import Workspace
from apps.workspace.services import (
    activate_workspace,
    create_workspace,
    delete_workspace,
    require_manager,
    require_member,
    switch_workspace,
    update_workspace,
    workspace_rows,
    workspaces_for_user,
)


def _safe_next(request, fallback: str) -> str:
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return fallback


def workspace_list(request: HttpRequest):
    rows = workspace_rows(request.user)
    return render(
        request,
        "workspace/list.html",
        {
            "rows": rows,
            "active_workspace": request.workspace,
            "total": len(rows),
        },
    )


def workspace_create(request: HttpRequest):
    if request.method == "POST":
        form = WorkspaceForm(request.POST)
        if form.is_valid():
            workspace = create_workspace(
                request.user,
                form.cleaned_data["name"],
                form.cleaned_data["description"],
                request=request,
            )
            activate_workspace(request, workspace)
            messages.success(request, f"Workspace '{workspace.name}' created and activated.")
            return redirect("workspace_list")
    else:
        form = WorkspaceForm()
    return render(
        request,
        "workspace/form.html",
        {"form": form, "is_edit": False, "workspace": None},
    )


def workspace_edit(request: HttpRequest, pk: int):
    workspace = get_object_or_404(Workspace, pk=pk)
    require_manager(workspace, request.user)

    if request.method == "POST":
        form = WorkspaceForm(request.POST, instance=workspace)
        if form.is_valid():
            update_workspace(
                workspace,
                request.user,
                form.cleaned_data["name"],
                form.cleaned_data["description"],
                request=request,
            )
            messages.success(request, f"Workspace '{workspace.name}' updated.")
            return redirect("workspace_list")
    else:
        form = WorkspaceForm(instance=workspace)

    return render(
        request,
        "workspace/form.html",
        {"form": form, "is_edit": True, "workspace": workspace},
    )


def workspace_delete(request: HttpRequest, pk: int):
    workspace = get_object_or_404(Workspace, pk=pk)
    if workspace.owner_id != request.user.pk:
        raise PermissionDenied("Only the workspace owner can delete it.")

    if request.method == "POST":
        try:
            delete_workspace(workspace, request.user, request=request)
        except ValidationError as exc:
            messages.error(request, "; ".join(exc.messages))
            return redirect("workspace_list")
        messages.success(request, f"Workspace '{workspace.name}' deleted.")
        return redirect("workspace_list")

    return render(
        request,
        "workspace/confirm_delete.html",
        {
            "workspace": workspace,
            "is_only_workspace": workspaces_for_user(request.user).count() <= 1,
        },
    )


@require_POST
def workspace_switch(request: HttpRequest):
    workspace_id = request.POST.get("workspace_id")
    workspace = get_object_or_404(Workspace, pk=workspace_id)
    require_member(workspace, request.user)
    switch_workspace(request, workspace)
    messages.success(request, f"Now working in '{workspace.name}'.")
    return redirect(_safe_next(request, reverse("workspace_list")))
