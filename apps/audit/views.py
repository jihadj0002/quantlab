"""Audit log table with workspace/action filters and pagination."""

from __future__ import annotations

from django.core.paginator import Paginator
from django.http import HttpRequest
from django.shortcuts import render
from django.urls import reverse
from django.utils.http import urlencode

from apps.audit.services import visible_entries
from apps.workspace.services import workspaces_for_user

PAGE_SIZE = 25


def audit_log(request: HttpRequest):
    qs = visible_entries(request.user)
    workspaces = list(workspaces_for_user(request.user))
    workspace_ids = {workspace.pk for workspace in workspaces}
    actions = list(qs.order_by("action").values_list("action", flat=True).distinct())

    selected_workspace = request.GET.get("workspace", "").strip()
    selected_action = request.GET.get("action", "").strip()

    if selected_workspace:
        try:
            workspace_id = int(selected_workspace)
        except ValueError:
            workspace_id = None
        if workspace_id in workspace_ids:
            qs = qs.filter(workspace_id=workspace_id)
        else:
            qs = qs.none()

    if selected_action:
        qs = qs.filter(action=selected_action)

    paginator = Paginator(qs, PAGE_SIZE)
    page = paginator.get_page(request.GET.get("page"))

    def page_url(number: int) -> str:
        params: dict[str, str] = {}
        if selected_workspace:
            params["workspace"] = selected_workspace
        if selected_action:
            params["action"] = selected_action
        if number > 1:
            params["page"] = str(number)
        query = urlencode(params)
        base = reverse("audit_log")
        return f"{base}?{query}" if query else base

    context = {
        "page": page,
        "entries": page.object_list,
        "workspaces": workspaces,
        "actions": actions,
        "selected_workspace": selected_workspace,
        "selected_action": selected_action,
        "total_entries": paginator.count,
        "current": page.number,
        "total": paginator.num_pages,
        "previous_url": page_url(page.previous_page_number()) if page.has_previous() else "",
        "next_url": page_url(page.next_page_number()) if page.has_next() else "",
    }
    return render(request, "audit/list.html", context)
