"""Dataset catalogue views: list, create, detail and edit."""

from __future__ import annotations

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import Http404, HttpRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode

from apps.datasets.forms import DatasetForm, DatasetImportForm
from apps.datasets.import_service import ImportValidationError, import_dataset_file
from apps.datasets.models import (
    DataImport,
    Dataset,
    DatasetStatus,
    DatasetType,
    ImportStatus,
)
from apps.datasets.services import (
    create_dataset,
    get_dataset_for_user,
    list_datasets,
    update_dataset,
)
from apps.workspace.models import WRITER_ROLES, WorkspaceMembership
from apps.workspace.services import membership_for, require_writer, workspaces_for_user

PAGE_SIZE = 12


def _page_url(params: dict[str, str], number: int) -> str:
    clean = {key: value for key, value in params.items() if value}
    if number > 1:
        clean["page"] = str(number)
    query = urlencode(clean)
    base = reverse("datasets")
    return f"{base}?{query}" if query else base


def dataset_list(request: HttpRequest):
    user = request.user
    active_workspace = getattr(request, "workspace", None)
    workspaces = list(workspaces_for_user(user))
    selected_workspace = request.GET.get("workspace", "").strip()
    search = request.GET.get("q", "").strip()
    selected_type = request.GET.get("type", "").strip()
    selected_status = request.GET.get("status", "").strip()

    if selected_workspace == "all":
        dataset_qs = list_datasets(
            user,
            all_workspaces=True,
            search=search,
            dataset_type=selected_type,
            status=selected_status,
        )
    elif selected_workspace:
        workspaces_by_id = {workspace.pk: workspace for workspace in workspaces}
        try:
            workspace_id = int(selected_workspace)
        except ValueError:
            workspace_id = None
        workspace_filter = workspaces_by_id.get(workspace_id)
        if workspace_filter is None:
            dataset_qs = Dataset.objects.none()
        else:
            dataset_qs = list_datasets(
                user,
                workspace=workspace_filter,
                search=search,
                dataset_type=selected_type,
                status=selected_status,
            )
    else:
        selected_workspace = str(active_workspace.pk) if active_workspace else "all"
        dataset_qs = list_datasets(
            user,
            workspace=active_workspace,
            all_workspaces=active_workspace is None,
            search=search,
            dataset_type=selected_type,
            status=selected_status,
        )

    paginator = Paginator(dataset_qs, PAGE_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    roles = dict(WorkspaceMembership.objects.filter(user=user).values_list("workspace_id", "role"))

    rows = []
    for dataset in page.object_list:
        versions = list(dataset.versions.all())
        latest = versions[0] if versions else None
        rows.append(
            {
                "dataset": dataset,
                "can_edit": roles.get(dataset.workspace_id) in WRITER_ROLES,
                "version_count": len(versions),
                "latest_version": latest,
                "status_tone": dataset.status_tone,
            }
        )

    params = {
        "workspace": selected_workspace,
        "q": search,
        "type": selected_type,
        "status": selected_status,
    }
    context = {
        "rows": rows,
        "total": paginator.count,
        "current": page.number,
        "total_pages": paginator.num_pages,
        "previous_url": _page_url(params, page.previous_page_number())
        if page.has_previous()
        else "",
        "next_url": _page_url(params, page.next_page_number()) if page.has_next() else "",
        "workspaces": workspaces,
        "active_workspace": active_workspace,
        "selected_workspace": selected_workspace,
        "search": search,
        "selected_type": selected_type,
        "selected_status": selected_status,
        "dataset_types": DatasetType.choices,
        "statuses": DatasetStatus.choices,
        "has_filters": bool(
            search or selected_type or selected_status or selected_workspace == "all"
        ),
    }
    return render(request, "datasets/list.html", context)


def dataset_create(request: HttpRequest):
    workspace = request.workspace
    require_writer(workspace, request.user)

    if request.method == "POST":
        form = DatasetForm(request.POST, workspace=workspace)
        if form.is_valid():
            try:
                dataset = create_dataset(
                    request.user,
                    workspace,
                    name=form.cleaned_data["name"],
                    description=form.cleaned_data["description"],
                    dataset_type=form.cleaned_data["dataset_type"],
                    slug=form.cleaned_data["slug"],
                    status=form.cleaned_data["status"],
                    request=request,
                )
            except ValidationError as exc:
                form.add_error(None, "; ".join(exc.messages))
            else:
                messages.success(request, f"Dataset '{dataset.name}' created.")
                return redirect("dataset_detail", pk=dataset.pk)
    else:
        form = DatasetForm(workspace=workspace)

    return render(
        request,
        "datasets/form.html",
        {"form": form, "is_edit": False, "dataset": None, "workspace": workspace},
    )


def dataset_detail(request: HttpRequest, pk: int):
    try:
        dataset = get_dataset_for_user(pk, request.user)
    except Dataset.DoesNotExist as exc:
        raise Http404("Dataset not found.") from exc

    versions = list(dataset.versions.select_related("created_by").prefetch_related("columns").all())
    latest_version = versions[0] if versions else None
    membership = membership_for(dataset.workspace, request.user)
    context = {
        "dataset": dataset,
        "status_tone": dataset.status_tone,
        "versions": versions,
        "latest_version": latest_version,
        "columns": list(latest_version.columns.all()) if latest_version else [],
        "imports": list(dataset.imports.select_related("created_by", "version").all()[:20]),
        "can_edit": bool(membership and membership.can_write),
    }
    return render(request, "datasets/detail.html", context)


def dataset_edit(request: HttpRequest, pk: int):
    try:
        dataset = get_dataset_for_user(pk, request.user, write=True)
    except Dataset.DoesNotExist as exc:
        raise Http404("Dataset not found.") from exc

    if request.method == "POST":
        form = DatasetForm(request.POST, instance=dataset, workspace=dataset.workspace)
        if form.is_valid():
            try:
                update_dataset(
                    dataset,
                    request.user,
                    name=form.cleaned_data["name"],
                    description=form.cleaned_data["description"],
                    dataset_type=form.cleaned_data["dataset_type"],
                    slug=form.cleaned_data["slug"],
                    status=form.cleaned_data["status"],
                    request=request,
                )
            except ValidationError as exc:
                form.add_error(None, "; ".join(exc.messages))
            else:
                messages.success(request, f"Dataset '{dataset.name}' updated.")
                return redirect("dataset_detail", pk=dataset.pk)
    else:
        form = DatasetForm(instance=dataset, workspace=dataset.workspace)

    return render(
        request,
        "datasets/form.html",
        {
            "form": form,
            "is_edit": True,
            "dataset": dataset,
            "workspace": dataset.workspace,
        },
    )


def dataset_import(request: HttpRequest, pk: int):
    try:
        dataset = get_dataset_for_user(pk, request.user, write=True)
    except Dataset.DoesNotExist as exc:
        raise Http404("Dataset not found.") from exc

    report = None
    if request.method == "POST":
        form = DatasetImportForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                report = import_dataset_file(
                    dataset,
                    request.user,
                    form.cleaned_data["file"],
                    request=request,
                )
            except ImportValidationError as exc:
                form.add_error("file", str(exc))
            else:
                if report.status == ImportStatus.COMPLETED:
                    messages.success(
                        request,
                        f"Imported {report.row_count} rows from '{report.original_filename}'.",
                    )
                    return redirect("dataset_detail", pk=dataset.pk)
                messages.error(
                    request,
                    "The file failed validation. Review the report below.",
                )
    else:
        form = DatasetImportForm()

    return render(
        request,
        "datasets/import.html",
        {
            "dataset": dataset,
            "form": form,
            "report": report,
            "max_bytes": getattr(settings, "DATASET_IMPORT_MAX_BYTES", 10 * 1024 * 1024),
            "max_rows": getattr(settings, "DATASET_IMPORT_MAX_ROWS", 100_000),
        },
    )


def dataset_import_report(request: HttpRequest, pk: int):
    entry = (
        DataImport.objects.select_related("dataset", "version", "created_by").filter(pk=pk).first()
    )
    if entry is None:
        raise Http404("Import not found.")
    try:
        dataset = get_dataset_for_user(entry.dataset_id, request.user)
    except Dataset.DoesNotExist as exc:
        raise Http404("Import not found.") from exc

    return render(
        request,
        "datasets/import_report.html",
        {"dataset": dataset, "entry": entry},
    )
