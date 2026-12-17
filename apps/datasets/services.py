"""Dataset catalogue services: workspace scoping, permissions, slug uniqueness and queries."""

from __future__ import annotations

from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.utils.text import slugify

from apps.audit.services import record
from apps.datasets.models import (
    Dataset,
    DatasetStatus,
    DatasetType,
    generate_unique_slug,
)
from apps.workspace.services import (
    membership_for,
    require_writer,
    workspaces_for_user,
)

MAX_NAME_LENGTH = 200
MAX_SLUG_LENGTH = 220


def _clean_name(name: str) -> str:
    cleaned = (name or "").strip()
    if len(cleaned) < 2:
        raise ValidationError("Dataset name must be at least 2 characters.")
    if len(cleaned) > MAX_NAME_LENGTH:
        raise ValidationError(f"Dataset name must be at most {MAX_NAME_LENGTH} characters.")
    return cleaned


def _clean_slug(slug: str) -> str:
    cleaned = slugify((slug or "").strip())[:MAX_SLUG_LENGTH]
    if not cleaned:
        raise ValidationError("Slug must contain letters or numbers.")
    return cleaned


def _assert_slug_available(workspace, slug: str, *, exclude_pk=None) -> str:
    queryset = Dataset.objects.filter(workspace=workspace, slug=slug)
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    if queryset.exists():
        raise ValidationError("A dataset with this slug already exists in the workspace.")
    return slug


def create_dataset(
    user,
    workspace,
    name: str,
    description: str = "",
    dataset_type: str = DatasetType.CUSTOM,
    slug: str = "",
    status: str = DatasetStatus.DRAFT,
    source=None,
    *,
    request=None,
) -> Dataset:
    require_writer(workspace, user)
    cleaned_name = _clean_name(name)
    if dataset_type not in DatasetType.values:
        raise ValidationError("Unknown dataset type.")
    if status not in DatasetStatus.values:
        raise ValidationError("Unknown dataset status.")
    if source is not None and source.workspace_id != workspace.pk:
        raise ValidationError("The data source belongs to another workspace.")

    if slug.strip():
        final_slug = _assert_slug_available(workspace, _clean_slug(slug))
    else:
        final_slug = generate_unique_slug(workspace, cleaned_name)

    dataset = Dataset.objects.create(
        workspace=workspace,
        name=cleaned_name,
        slug=final_slug,
        description=(description or "").strip(),
        dataset_type=dataset_type,
        status=status,
        source=source,
        created_by=user,
    )
    record(
        "dataset.created",
        user=user,
        workspace=workspace,
        description=f"Created dataset '{dataset.name}'",
        object_type="dataset",
        object_id=dataset.pk,
        metadata={
            "name": dataset.name,
            "slug": dataset.slug,
            "dataset_type": dataset.dataset_type,
            "status": dataset.status,
        },
        request=request,
    )
    return dataset


def update_dataset(
    dataset: Dataset,
    user,
    *,
    name: str | None = None,
    description: str | None = None,
    dataset_type: str | None = None,
    slug: str | None = None,
    status: str | None = None,
    source=None,
    request=None,
) -> Dataset:
    workspace = dataset.workspace
    require_writer(workspace, user)

    if name is not None:
        dataset.name = _clean_name(name)
    if description is not None:
        dataset.description = description.strip()
    if dataset_type is not None:
        if dataset_type not in DatasetType.values:
            raise ValidationError("Unknown dataset type.")
        dataset.dataset_type = dataset_type
    if status is not None:
        if status not in DatasetStatus.values:
            raise ValidationError("Unknown dataset status.")
        dataset.status = status
    if slug is not None and slug.strip():
        cleaned = _clean_slug(slug)
        dataset.slug = _assert_slug_available(workspace, cleaned, exclude_pk=dataset.pk)
    if source is not None:
        if source.workspace_id != workspace.pk:
            raise ValidationError("The data source belongs to another workspace.")
        dataset.source = source

    dataset.save()
    record(
        "dataset.updated",
        user=user,
        workspace=workspace,
        description=f"Updated dataset '{dataset.name}'",
        object_type="dataset",
        object_id=dataset.pk,
        metadata={
            "name": dataset.name,
            "slug": dataset.slug,
            "dataset_type": dataset.dataset_type,
            "status": dataset.status,
        },
        request=request,
    )
    return dataset


def accessible_datasets(user):
    workspace_ids = [workspace.pk for workspace in workspaces_for_user(user)]
    return Dataset.objects.filter(workspace_id__in=workspace_ids)


def get_dataset_for_user(dataset_id, user, *, write: bool = False) -> Dataset:
    """Return a dataset the user may access, enforcing workspace membership/write role."""
    dataset = (
        Dataset.objects.select_related("workspace", "source", "created_by")
        .filter(pk=dataset_id)
        .first()
    )
    if dataset is None:
        raise Dataset.DoesNotExist("Dataset not found.")
    if membership_for(dataset.workspace, user) is None:
        raise PermissionDenied("You do not have access to this dataset.")
    if write:
        require_writer(dataset.workspace, user)
    return dataset


def list_datasets(
    user,
    *,
    workspace=None,
    all_workspaces: bool = False,
    search: str = "",
    dataset_type: str = "",
    status: str = "",
):
    """Query datasets visible to the user with optional workspace, search and facet filters."""
    queryset = accessible_datasets(user)
    if not all_workspaces and workspace is not None:
        queryset = queryset.filter(workspace=workspace)
    if search:
        term = search.strip()
        queryset = queryset.filter(
            Q(name__icontains=term) | Q(slug__icontains=term) | Q(description__icontains=term)
        )
    if dataset_type:
        queryset = queryset.filter(dataset_type=dataset_type)
    if status:
        queryset = queryset.filter(status=status)
    return (
        queryset.select_related("workspace", "created_by", "source")
        .prefetch_related("versions")
        .order_by("-updated_at", "name")
    )
