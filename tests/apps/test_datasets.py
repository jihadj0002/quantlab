"""Tests for Day 6: dataset catalogue models, services, permissions and views."""

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.datasets.models import (
    ColumnDataType,
    DataImport,
    Dataset,
    DatasetColumn,
    DatasetStatus,
    DatasetType,
    DatasetVersion,
    DataSource,
    FileFormat,
    ImportStatus,
    VersionStatus,
)
from apps.datasets.services import (
    create_dataset,
    get_dataset_for_user,
    list_datasets,
    update_dataset,
)
from apps.workspace.models import ROLE_MEMBER, ROLE_VIEWER, Workspace
from apps.workspace.services import add_member, create_workspace

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def workspace(user):
    return create_workspace(user, "Alpha Lab")


@pytest.fixture
def other_user():
    return User.objects.create_user(
        username="other",
        email="other@example.com",
        password="Other-Pass-123!",
    )


@pytest.fixture
def other_workspace(other_user):
    return create_workspace(other_user, "Other Lab")


def make_version(dataset, **kwargs):
    defaults = {"status": VersionStatus.READY, "row_count": 10, "column_count": 1}
    defaults.update(kwargs)
    return DatasetVersion.objects.create(dataset=dataset, **defaults)


# --- Models -----------------------------------------------------------------


def test_model_full_clean_requires_name_and_valid_slug(workspace):
    dataset = Dataset(workspace=workspace, name="", slug="")
    with pytest.raises(ValidationError) as excinfo:
        dataset.full_clean()
    assert "name" in excinfo.value.message_dict

    dataset = Dataset(workspace=workspace, name="Prices", slug="Bad Slug!")
    with pytest.raises(ValidationError) as excinfo:
        dataset.full_clean()
    assert "slug" in excinfo.value.message_dict


def test_slug_is_generated_and_suffixed_on_collision(workspace):
    first = Dataset.objects.create(workspace=workspace, name="Market Prices")
    second = Dataset.objects.create(workspace=workspace, name="Market Prices")
    assert first.slug == "market-prices"
    assert second.slug == "market-prices-2"


def test_slug_uniqueness_is_scoped_per_workspace(workspace, other_workspace):
    Dataset.objects.create(workspace=workspace, name="Prices", slug="prices")
    Dataset.objects.create(workspace=other_workspace, name="Prices", slug="prices")

    with pytest.raises(IntegrityError), transaction.atomic():
        Dataset.objects.create(workspace=workspace, name="Prices Again", slug="prices")

    duplicate = Dataset(workspace=workspace, name="Prices Again", slug="prices")
    with pytest.raises(ValidationError):
        duplicate.full_clean()


def test_version_numbers_auto_increment_per_dataset(workspace):
    dataset = Dataset.objects.create(workspace=workspace, name="Prices")
    assert make_version(dataset).version == 1
    assert make_version(dataset).version == 2
    assert dataset.latest_version.version == 2

    with pytest.raises(IntegrityError), transaction.atomic():
        DatasetVersion.objects.create(dataset=dataset, version=1)


def test_columns_are_unique_per_version(workspace):
    dataset = Dataset.objects.create(workspace=workspace, name="Prices")
    version = make_version(dataset)
    DatasetColumn.objects.create(
        version=version,
        name="close",
        data_type=ColumnDataType.FLOAT,
        position=0,
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        DatasetColumn.objects.create(version=version, name="close", position=1)

    other_version = make_version(dataset)
    DatasetColumn.objects.create(version=other_version, name="close", position=0)


def test_related_models_persist(workspace):
    source = DataSource.objects.create(
        workspace=workspace,
        name="Exchange feed",
        provider="manual",
    )
    dataset = Dataset.objects.create(
        workspace=workspace,
        name="Prices",
        source=source,
        dataset_type=DatasetType.FINANCIAL_OHLCV,
    )
    version = make_version(dataset)
    entry = DataImport.objects.create(
        dataset=dataset,
        version=version,
        source=source,
        status=ImportStatus.COMPLETED,
        file_format=FileFormat.CSV,
        original_filename="prices.csv",
        row_count=10,
    )
    assert dataset.source == source
    assert version.is_ready
    assert entry.status_tone == "ok"
    assert dataset.status_tone == "progress"


# --- Services and permissions ----------------------------------------------


def test_create_dataset_generates_slug_and_audits(user, workspace):
    dataset = create_dataset(
        user,
        workspace,
        name="  Market Prices  ",
        description="Daily close prices",
        dataset_type=DatasetType.TIME_SERIES,
        status=DatasetStatus.ACTIVE,
    )
    assert dataset.name == "Market Prices"
    assert dataset.slug == "market-prices"
    assert dataset.created_by == user
    assert AuditLog.objects.filter(
        action="dataset.created", object_type="dataset", object_id=dataset.pk
    ).exists()


def test_create_dataset_rejects_duplicate_explicit_slug(user, workspace):
    create_dataset(user, workspace, name="Prices", slug="prices")
    with pytest.raises(ValidationError):
        create_dataset(user, workspace, name="Prices Again", slug="Prices!")


def test_create_dataset_requires_writer(user, other_user, workspace):
    add_member(workspace, other_user, ROLE_VIEWER, actor=user)
    with pytest.raises(PermissionDenied):
        create_dataset(other_user, workspace, name="Blocked")


def test_create_dataset_validates_type_status_and_source(user, workspace, other_workspace):
    with pytest.raises(ValidationError):
        create_dataset(user, workspace, name="Bad type", dataset_type="nope")
    with pytest.raises(ValidationError):
        create_dataset(user, workspace, name="Bad status", status="nope")
    foreign_source = DataSource.objects.create(workspace=other_workspace, name="Other feed")
    with pytest.raises(ValidationError):
        create_dataset(user, workspace, name="Bad source", source=foreign_source)


def test_update_dataset_requires_writer_and_audits(user, other_user, workspace):
    dataset = create_dataset(user, workspace, name="Prices")
    add_member(workspace, other_user, ROLE_VIEWER, actor=user)

    with pytest.raises(PermissionDenied):
        update_dataset(dataset, other_user, name="Hacked")

    updated = update_dataset(
        dataset,
        user,
        name="Market Prices",
        description="Updated",
        status=DatasetStatus.ACTIVE,
    )
    assert updated.name == "Market Prices"
    assert updated.description == "Updated"
    assert updated.status == DatasetStatus.ACTIVE
    assert AuditLog.objects.filter(
        action="dataset.updated", object_type="dataset", object_id=dataset.pk
    ).exists()


def test_update_dataset_rejects_slug_collision_with_other_dataset(user, workspace):
    create_dataset(user, workspace, name="First", slug="first")
    second = create_dataset(user, workspace, name="Second", slug="second")
    with pytest.raises(ValidationError):
        update_dataset(second, user, slug="first")

    same = update_dataset(second, user, slug="second")
    assert same.slug == "second"


def test_get_dataset_for_user_enforces_membership_and_roles(
    user, other_user, workspace, other_workspace
):
    dataset = create_dataset(user, workspace, name="Prices")
    assert get_dataset_for_user(dataset.pk, user).pk == dataset.pk

    with pytest.raises(Dataset.DoesNotExist):
        get_dataset_for_user(999_999, user)
    with pytest.raises(PermissionDenied):
        get_dataset_for_user(dataset.pk, other_user)

    add_member(workspace, other_user, ROLE_VIEWER, actor=user)
    assert get_dataset_for_user(dataset.pk, other_user).pk == dataset.pk
    with pytest.raises(PermissionDenied):
        get_dataset_for_user(dataset.pk, other_user, write=True)


def test_list_datasets_filters_and_workspace_scoping(user, other_user, workspace, other_workspace):
    time_series = create_dataset(
        user,
        workspace,
        name="Daily Closes",
        description="Equity close prices",
        dataset_type=DatasetType.TIME_SERIES,
        status=DatasetStatus.ACTIVE,
    )
    create_dataset(
        user,
        workspace,
        name="Macro Table",
        dataset_type=DatasetType.CUSTOM,
        status=DatasetStatus.DRAFT,
    )
    foreign = create_dataset(other_user, other_workspace, name="Secret Daily")

    names = lambda qs: {ds.name for ds in qs}  # noqa: E731
    assert names(list_datasets(user, workspace=workspace)) == {"Daily Closes", "Macro Table"}
    assert names(list_datasets(user, all_workspaces=True)) == {
        "Daily Closes",
        "Macro Table",
    }
    assert names(list_datasets(user, workspace=workspace, search="equity")) == {"Daily Closes"}
    assert names(list_datasets(user, workspace=workspace, search=time_series.slug)) == {
        "Daily Closes"
    }
    assert names(list_datasets(user, workspace=workspace, dataset_type="custom")) == {"Macro Table"}
    assert names(list_datasets(user, workspace=workspace, status="active")) == {"Daily Closes"}
    assert foreign.pk not in {ds.pk for ds in list_datasets(user, all_workspaces=True)}


# --- Views ------------------------------------------------------------------


def test_list_view_shows_active_workspace_and_filters(auth_client, user, other_user, workspace):
    auth_client.get(reverse("datasets"))
    own = Workspace.objects.get(owner=user)
    other = create_workspace(other_user, "Beta Lab")
    create_dataset(user, own, name="Alpha Prices", dataset_type="time_series")
    create_dataset(user, own, name="Beta Signals", dataset_type="custom")
    create_dataset(other_user, other, name="Gamma Secret")

    response = auth_client.get(reverse("datasets"))
    assert response.status_code == 200
    assert {row["dataset"].name for row in response.context["rows"]} == {
        "Alpha Prices",
        "Beta Signals",
    }

    response = auth_client.get(reverse("datasets"), {"workspace": "all"})
    assert {row["dataset"].name for row in response.context["rows"]} == {
        "Alpha Prices",
        "Beta Signals",
    }

    response = auth_client.get(reverse("datasets"), {"q": "beta"})
    assert [row["dataset"].name for row in response.context["rows"]] == ["Beta Signals"]

    response = auth_client.get(reverse("datasets"), {"type": "custom"})
    assert [row["dataset"].name for row in response.context["rows"]] == ["Beta Signals"]

    response = auth_client.get(reverse("datasets"), {"status": "archived"})
    assert response.context["rows"] == []

    response = auth_client.get(reverse("datasets"), {"workspace": str(other.pk)})
    assert response.status_code == 200
    assert response.context["rows"] == []


def test_list_view_paginates(auth_client, user):
    auth_client.get(reverse("datasets"))
    own = Workspace.objects.get(owner=user)
    for index in range(15):
        create_dataset(user, own, name=f"Dataset {index:02d}")

    response = auth_client.get(reverse("datasets"))
    assert len(response.context["rows"]) == 12
    assert response.context["total"] == 15
    assert response.context["total_pages"] == 2
    assert "page=2" in response.context["next_url"]

    response = auth_client.get(reverse("datasets"), {"page": 2})
    assert len(response.context["rows"]) == 3
    assert response.context["previous_url"]


def test_create_view_creates_dataset_and_redirects(auth_client, user):
    response = auth_client.get(reverse("dataset_create"))
    assert response.status_code == 200
    assert b"New dataset" in response.content

    response = auth_client.post(
        reverse("dataset_create"),
        {
            "name": "Market Prices",
            "slug": "",
            "dataset_type": DatasetType.TIME_SERIES,
            "status": DatasetStatus.DRAFT,
            "description": "Daily OHLC",
        },
    )
    dataset = Dataset.objects.get(workspace__owner=user, name="Market Prices")
    assert response.status_code == 302
    assert response["Location"] == reverse("dataset_detail", args=[dataset.pk])
    assert dataset.slug == "market-prices"
    assert dataset.dataset_type == DatasetType.TIME_SERIES


def test_create_view_rejects_invalid_input(auth_client, user):
    response = auth_client.post(
        reverse("dataset_create"),
        {
            "name": "A",
            "slug": "",
            "dataset_type": DatasetType.CUSTOM,
            "status": DatasetStatus.DRAFT,
            "description": "",
        },
    )
    assert response.status_code == 200
    assert response.context["form"].errors["name"]
    assert not Dataset.objects.filter(workspace__owner=user).exists()


def test_viewer_cannot_create_or_edit(client, user, other_user, workspace):
    add_member(workspace, other_user, ROLE_VIEWER, actor=user)
    dataset = create_dataset(user, workspace, name="Prices")
    client.force_login(other_user)

    assert client.get(reverse("dataset_create")).status_code == 403
    assert (
        client.post(
            reverse("dataset_create"),
            {
                "name": "Blocked",
                "slug": "",
                "dataset_type": DatasetType.CUSTOM,
                "status": DatasetStatus.DRAFT,
                "description": "",
            },
        ).status_code
        == 403
    )
    assert client.get(reverse("dataset_edit", args=[dataset.pk])).status_code == 403
    assert client.get(reverse("dataset_detail", args=[dataset.pk])).status_code == 200


def test_detail_view_renders_versions_and_schema(auth_client, user, workspace):
    dataset = create_dataset(
        user,
        workspace,
        name="Market Prices",
        dataset_type=DatasetType.TIME_SERIES,
    )
    auth_client.get(reverse("datasets"))
    version = make_version(dataset, row_count=120, column_count=2, checksum="a" * 64)
    DatasetColumn.objects.create(
        version=version,
        name="timestamp",
        data_type=ColumnDataType.DATETIME,
        position=0,
        timezone="UTC",
    )
    DatasetColumn.objects.create(
        version=version,
        name="close",
        data_type=ColumnDataType.FLOAT,
        position=1,
        unit="USD",
    )
    DataImport.objects.create(
        dataset=dataset,
        version=version,
        status=ImportStatus.COMPLETED,
        file_format=FileFormat.CSV,
        original_filename="prices.csv",
        row_count=120,
    )

    response = auth_client.get(reverse("dataset_detail", args=[dataset.pk]))
    assert response.status_code == 200
    content = response.content
    assert b"Market Prices" in content
    assert b"v1" in content
    assert b"timestamp" in content
    assert b"close" in content
    assert b"prices.csv" in content
    assert response.context["latest_version"] == version
    assert len(response.context["columns"]) == 2
    assert response.context["can_edit"] is True


def test_detail_view_handles_empty_catalogue_sections(auth_client, user, workspace):
    dataset = create_dataset(user, workspace, name="Empty Dataset")
    response = auth_client.get(reverse("dataset_detail", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"No versions yet" in response.content
    assert b"No schema yet" in response.content
    assert b"No imports yet" in response.content


def test_detail_view_requires_membership_and_existing_object(auth_client, user, other_user):
    foreign_workspace = create_workspace(other_user, "Beta Lab")
    foreign = create_dataset(other_user, foreign_workspace, name="Secret")
    assert auth_client.get(reverse("dataset_detail", args=[foreign.pk])).status_code == 403
    assert auth_client.get(reverse("dataset_detail", args=[999_999])).status_code == 404
    own = create_dataset(user, create_workspace(user, "Alpha Lab"), name="Own")
    assert auth_client.get(reverse("dataset_detail", args=[own.pk])).status_code == 200


def test_edit_view_updates_dataset(auth_client, user, workspace):
    dataset = create_dataset(user, workspace, name="Prices")
    auth_client.get(reverse("datasets"))
    response = auth_client.get(reverse("dataset_edit", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"Edit dataset" in response.content

    response = auth_client.post(
        reverse("dataset_edit", args=[dataset.pk]),
        {
            "name": "Market Prices",
            "slug": "market-prices",
            "dataset_type": DatasetType.MULTIVARIATE,
            "status": DatasetStatus.ACTIVE,
            "description": "Edited",
        },
    )
    assert response.status_code == 302
    dataset.refresh_from_db()
    assert dataset.name == "Market Prices"
    assert dataset.slug == "market-prices"
    assert dataset.dataset_type == DatasetType.MULTIVARIATE
    assert dataset.status == DatasetStatus.ACTIVE
    assert dataset.description == "Edited"


def test_edit_view_returns_404_for_missing_dataset(auth_client):
    assert auth_client.get(reverse("dataset_edit", args=[999_999])).status_code == 404


def test_two_workspaces_share_no_catalogue(auth_client, user, other_user):
    own = create_workspace(user, "Alpha Lab")
    foreign = create_workspace(other_user, "Beta Lab")
    create_dataset(user, own, name="Mine", slug="prices")
    create_dataset(other_user, foreign, name="Theirs", slug="prices")

    add_member(foreign, user, ROLE_MEMBER, actor=other_user)
    response = auth_client.get(reverse("datasets"), {"workspace": str(foreign.pk)})
    assert [row["dataset"].name for row in response.context["rows"]] == ["Theirs"]
