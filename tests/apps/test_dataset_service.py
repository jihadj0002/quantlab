"""Tests for Day 8: Parquet normalization, DatasetService, preview and metadata editing."""

import hashlib
from pathlib import Path

import pyarrow as pa
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.audit.models import AuditLog
from apps.datasets.dataset_service import (
    DatasetFrameError,
    DatasetService,
    preview_version,
)
from apps.datasets.import_service import import_dataset_file
from apps.datasets.models import (
    ColumnDataType,
    DatasetColumn,
    DatasetVersion,
    ImportStatus,
    MissingPolicy,
    VersionStatus,
)
from apps.datasets.normalization import (
    DatasetNormalizationError,
    normalize_table,
)
from apps.datasets.parsers import parse_csv
from apps.datasets.services import create_dataset
from apps.workspace.models import ROLE_VIEWER
from apps.workspace.services import add_member, create_workspace

pytestmark = pytest.mark.django_db
User = get_user_model()

CSV_V1 = (
    b"name,count,price,active,when,stamp\n"
    b"Alpha,1,1.5,true,2024-01-02,2024-01-02T10:30:00\n"
    b"Beta,,2.5,false,2024-01-03,2024-01-03T11:00:00\n"
)
CSV_V2 = (
    b"name,count,price,active,when,stamp\n"
    b"Gamma,7,9.5,true,2024-02-01,2024-02-01T09:00:00\n"
    b"Delta,8,10.5,false,2024-02-02,2024-02-02T09:30:00\n"
    b"Epsilon,9,11.5,true,2024-02-03,2024-02-03T10:00:00\n"
)


@pytest.fixture
def workspace(user):
    return create_workspace(user, "Alpha Lab")


@pytest.fixture
def dataset(user, workspace):
    return create_dataset(user, workspace, name="Prices")


@pytest.fixture
def media_root(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


@pytest.fixture
def other_user():
    return User.objects.create_user(
        username="other",
        email="other@example.com",
        password="Other-Pass-123!",
    )


def upload(content, name="prices.csv"):
    return SimpleUploadedFile(name, content, content_type="text/csv")


def import_csv(dataset, user, content=CSV_V1, name="prices.csv"):
    return import_dataset_file(dataset, user, upload(content, name))


# --- Normalization -----------------------------------------------------------


def test_normalize_table_produces_typed_arrow_columns():
    table = normalize_table(parse_csv(CSV_V1))
    assert isinstance(table, pa.Table)
    assert table.num_rows == 2
    assert table.column_names == ["name", "count", "price", "active", "when", "stamp"]
    assert pa.types.is_string(table.schema.field("name").type)
    assert pa.types.is_int64(table.schema.field("count").type)
    assert pa.types.is_float64(table.schema.field("price").type)
    assert pa.types.is_boolean(table.schema.field("active").type)
    assert pa.types.is_date32(table.schema.field("when").type)
    assert pa.types.is_timestamp(table.schema.field("stamp").type)
    assert table.column("count").to_pylist() == [1, None]
    assert table.schema.field("count").nullable is True
    assert table.column("active").to_pylist() == [True, False]


def test_normalize_table_rejects_overflowing_integer():
    parsed = parse_csv(b"big\n999999999999999999999999999999\n")
    with pytest.raises(DatasetNormalizationError, match="big"):
        normalize_table(parsed)


# --- Import artifacts and DatasetService ------------------------------------


def test_import_writes_parquet_artifact_and_schema(user, dataset, media_root):
    entry = import_csv(dataset, user)

    assert entry.status == ImportStatus.COMPLETED
    version = entry.version
    assert version.artifact_path.endswith(".parquet")
    assert version.artifact_path != entry.stored_path
    assert version.schema["columns"][0]["name"] == "name"
    assert version.schema["columns"][1]["missing_policy"] == MissingPolicy.NULL
    assert version.schema["source_format"] == "csv"
    assert version.schema["header_count"] == 6

    original = Path(media_root) / entry.stored_path
    artifact = Path(media_root) / version.artifact_path
    assert original.exists()
    assert artifact.exists()
    assert version.checksum == hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert entry.checksum == hashlib.sha256(original.read_bytes()).hexdigest()

    columns = list(version.columns.order_by("position"))
    assert [column.name for column in columns] == [
        "name",
        "count",
        "price",
        "active",
        "when",
        "stamp",
    ]
    assert columns[1].data_type == ColumnDataType.INTEGER
    assert columns[1].nullable is True
    assert columns[1].missing_policy == MissingPolicy.NULL


def test_dataset_service_returns_schema_and_frame(user, dataset, media_root):
    entry = import_csv(dataset, user)
    service = DatasetService(user)

    assert service.get_dataset(dataset.pk) == dataset
    assert service.get_version(dataset.pk).pk == entry.version.pk
    schema = service.get_schema(dataset.pk)
    assert schema["version"] == 1
    assert schema["row_count"] == 2
    assert [column["name"] for column in schema["columns"]][:3] == [
        "name",
        "count",
        "price",
    ]
    assert schema["columns"][1]["data_type"] == "integer"

    frame = service.get_frame(dataset.pk)
    assert frame.num_rows == 2
    assert frame.column_names == ["name", "count", "price", "active", "when", "stamp"]
    assert frame.column("name").to_pylist() == ["Alpha", "Beta"]

    subset = service.get_frame(dataset.pk, columns=["name", "price"])
    assert subset.column_names == ["name", "price"]
    assert subset.column("price").to_pylist() == [1.5, 2.5]

    with pytest.raises(DatasetFrameError, match="Unknown column"):
        service.get_frame(dataset.pk, columns=["name", "missing"])


def test_dataset_service_enforces_membership_and_artifact_checks(
    user, other_user, dataset, media_root
):
    entry = import_csv(dataset, user)
    other_service = DatasetService(other_user)
    with pytest.raises(PermissionDenied):
        other_service.get_frame(dataset.pk)

    entry.version.artifact_path = ""
    entry.version.save(update_fields=["artifact_path"])
    with pytest.raises(DatasetFrameError, match="no stored artifact"):
        DatasetService(user).get_frame(dataset.pk)

    entry.version.artifact_path = "../../outside.parquet"
    entry.version.save(update_fields=["artifact_path"])
    with pytest.raises(DatasetFrameError, match="outside storage"):
        DatasetService(user).get_frame(dataset.pk)


def test_dataset_service_rejects_missing_or_non_ready_versions(user, dataset, media_root):
    entry = import_csv(dataset, user)
    entry.version.status = VersionStatus.PROCESSING
    entry.version.save(update_fields=["status"])
    with pytest.raises(DatasetFrameError, match="not ready"):
        DatasetService(user).get_frame(dataset.pk)
    with pytest.raises(DatasetVersion.DoesNotExist):
        DatasetService(user).get_version(dataset.pk, version=99)


def test_failed_normalization_marks_import_failed(user, dataset, media_root):
    entry = import_csv(
        dataset,
        user,
        b"big\n999999999999999999999999999999\n",
        name="overflow.csv",
    )
    assert entry.status == ImportStatus.FAILED
    assert entry.error_count == 1
    assert "could not be normalized" in entry.errors[0]["message"]
    assert not DatasetVersion.objects.filter(dataset=dataset).exists()
    assert AuditLog.objects.filter(action="dataset.import_failed", object_id=entry.pk).exists()


# --- Version bump and immutability ------------------------------------------


def test_reupload_creates_v2_while_v1_remains_accessible(user, dataset, media_root):
    first = import_csv(dataset, user, CSV_V1, name="v1.csv")
    v1 = first.version
    v1_path = Path(media_root) / v1.artifact_path
    v1_bytes = v1_path.read_bytes()
    v1_checksum = v1.checksum

    second = import_csv(dataset, user, CSV_V2, name="v2.csv")
    v2 = second.version
    assert second.status == ImportStatus.COMPLETED
    assert (v1.version, v2.version) == (1, 2)
    assert v2.artifact_path != v1.artifact_path
    assert dataset.versions.count() == 2

    v1.refresh_from_db()
    assert v1.artifact_path == v1.artifact_path
    assert v1.checksum == v1_checksum
    assert v1_path.read_bytes() == v1_bytes
    assert DatasetColumn.objects.filter(version=v1).count() == 6
    assert DatasetColumn.objects.filter(version=v2).count() == 6

    service = DatasetService(user)
    old_frame = service.get_frame(dataset.pk, version=1)
    new_frame = service.get_frame(dataset.pk)
    assert old_frame.column("name").to_pylist() == ["Alpha", "Beta"]
    assert new_frame.column("name").to_pylist() == ["Gamma", "Delta", "Epsilon"]
    assert service.get_version(dataset.pk, version=1).pk == v1.pk


# --- Preview view ------------------------------------------------------------


def test_preview_view_shows_rows_and_profile(auth_client, user, dataset, media_root):
    import_csv(dataset, user)
    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert response.status_code == 200
    content = response.content
    assert b"Data preview" in content
    assert b"Alpha" in content
    assert b"Beta" in content
    assert b"Column profile" in content
    assert response.context["version"].version == 1
    stats = {column["name"]: column for column in response.context["preview"]["columns"]}
    assert stats["count"]["null_count"] == 1
    assert stats["price"]["min"] == "1.5"
    assert stats["price"]["max"] == "2.5"
    assert stats["when"]["min"] == "2024-01-02"


def test_preview_view_limits_rows_and_selects_version(auth_client, user, dataset, media_root):
    import_csv(dataset, user, CSV_V1, name="v1.csv")
    import_csv(dataset, user, CSV_V2, name="v2.csv")

    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert response.context["version"].version == 2
    assert response.context["preview"]["row_count"] == 3
    assert response.context["is_latest"] is True

    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]), {"version": "1"})
    assert response.status_code == 200
    assert response.context["version"].version == 1
    assert b"Alpha" in response.content
    assert response.context["is_latest"] is False

    assert (
        auth_client.get(
            reverse("dataset_preview", args=[dataset.pk]), {"version": "99"}
        ).status_code
        == 404
    )
    assert (
        auth_client.get(
            reverse("dataset_preview", args=[dataset.pk]), {"version": "abc"}
        ).status_code
        == 404
    )


def test_preview_limits_to_ten_rows(auth_client, user, dataset, media_root):
    rows = "\n".join(f"row{index},{index}" for index in range(15))
    import_csv(dataset, user, f"name,value\n{rows}\n".encode(), name="many.csv")
    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    preview = response.context["preview"]
    assert preview["row_count"] == 15
    assert len(preview["rows"]) == 10
    assert b"showing first 10" in response.content


def test_preview_handles_no_versions_missing_artifact_and_failed_status(
    auth_client, user, dataset, media_root
):
    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"No versions to preview" in response.content

    entry = import_csv(dataset, user)
    (Path(media_root) / entry.version.artifact_path).unlink()
    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"artifact is missing" in response.content

    entry.version.status = VersionStatus.FAILED
    entry.version.save(update_fields=["status"])
    response = auth_client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert b"not ready for preview" in response.content


def test_preview_allows_viewer_and_blocks_foreign_user(
    client, user, other_user, dataset, workspace, media_root
):
    import_csv(dataset, user)
    add_member(workspace, other_user, ROLE_VIEWER, actor=user)
    client.force_login(other_user)
    response = client.get(reverse("dataset_preview", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"Alpha" in response.content
    assert b"Edit column metadata" not in response.content

    outsider = User.objects.create_user(
        username="outsider", email="outsider@example.com", password="Out-Pass-123!"
    )
    client.force_login(outsider)
    assert client.get(reverse("dataset_preview", args=[dataset.pk])).status_code == 403


def test_preview_version_helper_reports_limit(user, dataset, media_root):
    rows = "\n".join(f"{index},{index}" for index in range(12))
    entry = import_csv(dataset, user, f"name,value\n{rows}\n".encode())
    preview = preview_version(entry.version, limit=5)
    assert len(preview["rows"]) == 5
    assert preview["row_count"] == 12
    assert preview["preview_limit"] == 5


# --- Column metadata editor --------------------------------------------------


def test_column_metadata_edit_updates_schema_without_touching_artifact(
    auth_client, user, dataset, media_root
):
    entry = import_csv(dataset, user)
    version = entry.version
    artifact_path = Path(media_root) / version.artifact_path
    before_bytes = artifact_path.read_bytes()
    before_checksum = version.checksum

    response = auth_client.get(reverse("dataset_columns", args=[dataset.pk, version.version]))
    assert response.status_code == 200
    assert b"Column metadata" in response.content

    columns = list(version.columns.order_by("position"))
    data = {
        "form-TOTAL_FORMS": str(len(columns)),
        "form-INITIAL_FORMS": str(len(columns)),
        "form-MIN_NUM_FORMS": "0",
        "form-MAX_NUM_FORMS": "1000",
    }
    for index, column in enumerate(columns):
        data[f"form-{index}-id"] = str(column.pk)
        data[f"form-{index}-unit"] = "USD" if column.name == "price" else ""
        data[f"form-{index}-timezone"] = "UTC" if column.name == "when" else ""
        data[f"form-{index}-missing_policy"] = (
            MissingPolicy.FORWARD_FILL if column.name == "count" else MissingPolicy.NULL
        )
        data[f"form-{index}-description"] = "Closing price" if column.name == "price" else ""
        if column.name != "count":
            data[f"form-{index}-nullable"] = "on"

    response = auth_client.post(
        reverse("dataset_columns", args=[dataset.pk, version.version]), data
    )
    assert response.status_code == 302
    assert f"?version={version.version}" in response["Location"]

    version.refresh_from_db()
    price = version.columns.get(name="price")
    assert price.unit == "USD"
    assert price.description == "Closing price"
    when = version.columns.get(name="when")
    assert when.timezone == "UTC"
    count = version.columns.get(name="count")
    assert count.missing_policy == MissingPolicy.FORWARD_FILL
    assert count.nullable is False

    schema_columns = {item["name"]: item for item in version.schema["columns"]}
    assert schema_columns["price"]["unit"] == "USD"
    assert schema_columns["count"]["missing_policy"] == MissingPolicy.FORWARD_FILL
    assert version.schema["source_format"] == "csv"

    assert artifact_path.read_bytes() == before_bytes
    assert version.checksum == before_checksum
    assert DatasetService(user).get_frame(dataset.pk).num_rows == 2
    assert AuditLog.objects.filter(action="dataset.columns_updated", object_id=version.pk).exists()


def test_column_metadata_editor_restrictions(
    auth_client, user, other_user, dataset, workspace, media_root
):
    first = import_csv(dataset, user, CSV_V1, name="v1.csv")
    second = import_csv(dataset, user, CSV_V2, name="v2.csv")
    v1 = first.version
    v2 = second.version

    old_url = reverse("dataset_columns", args=[dataset.pk, v1.version])
    assert auth_client.get(old_url).status_code == 403
    assert auth_client.get(reverse("dataset_columns", args=[dataset.pk, 99])).status_code == 404

    add_member(workspace, other_user, ROLE_VIEWER, actor=user)
    auth_client.force_login(other_user)
    assert (
        auth_client.get(reverse("dataset_columns", args=[dataset.pk, v2.version])).status_code
        == 403
    )


def test_column_metadata_post_validates_policy_and_foreign_access(
    auth_client, user, other_user, dataset, media_root
):
    entry = import_csv(dataset, user)
    version = entry.version
    url = reverse("dataset_columns", args=[dataset.pk, version.version])

    columns = list(version.columns.order_by("position"))
    data = {
        "form-TOTAL_FORMS": str(len(columns)),
        "form-INITIAL_FORMS": str(len(columns)),
        "form-MIN_NUM_FORMS": "0",
        "form-MAX_NUM_FORMS": "1000",
    }
    for index, column in enumerate(columns):
        data[f"form-{index}-id"] = str(column.pk)
        data[f"form-{index}-missing_policy"] = "not-a-policy"

    response = auth_client.post(url, data)
    assert response.status_code == 200
    assert response.context["formset"].errors

    foreign_workspace = create_workspace(other_user, "Beta Lab")
    foreign = create_dataset(other_user, foreign_workspace, name="Secret")
    foreign_entry = import_csv(foreign, other_user)
    response = auth_client.get(
        reverse(
            "dataset_columns",
            args=[foreign.pk, foreign_entry.version.version],
        )
    )
    assert response.status_code == 403
