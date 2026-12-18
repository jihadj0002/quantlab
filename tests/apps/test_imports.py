"""Tests for Day 7: import parsers, validation, storage security and UI."""

from io import BytesIO
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook

from apps.audit.models import AuditLog
from apps.datasets.import_service import (
    ImportValidationError,
    import_dataset_file,
    sanitize_filename,
)
from apps.datasets.models import (
    ColumnDataType,
    DatasetColumn,
    DatasetVersion,
    FileFormat,
    ImportStatus,
    VersionStatus,
)
from apps.datasets.parsers import DatasetParseError, parse_csv, parse_json, parse_xlsx
from apps.datasets.services import create_dataset
from apps.workspace.models import ROLE_VIEWER
from apps.workspace.services import add_member, create_workspace

pytestmark = pytest.mark.django_db
User = get_user_model()

GOOD_CSV = (
    b"name,count,price,active,when\nAlpha,1,1.5,true,2024-01-02\nBeta,2,2.5,false,2024-01-03\n"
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


def make_upload(name, content, content_type="text/csv"):
    return SimpleUploadedFile(name, content, content_type=content_type)


def make_xlsx(rows):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Data"
    for row in rows:
        sheet.append(row)
    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


# --- CSV parsing ------------------------------------------------------------


def test_csv_parses_headers_rows_and_infers_types():
    table = parse_csv(GOOD_CSV)
    assert table.ok
    assert table.headers == ["name", "count", "price", "active", "when"]
    assert table.row_count == 2
    assert table.column_count == 5
    assert table.skipped_empty_rows == 0
    assert [column.data_type for column in table.columns] == [
        ColumnDataType.STRING,
        ColumnDataType.INTEGER,
        ColumnDataType.FLOAT,
        ColumnDataType.BOOLEAN,
        ColumnDataType.DATE,
    ]
    assert not any(column.nullable for column in table.columns)


def test_csv_detects_nullable_columns_and_datetimes():
    table = parse_csv(b"a,b,c\n1,2.5,2024-01-01T10:30:00\n,3.5,2024-01-01T11:00:00\n")
    assert table.columns[0].nullable is True
    assert table.columns[0].data_type == ColumnDataType.INTEGER
    assert table.columns[1].data_type == ColumnDataType.FLOAT
    assert table.columns[2].data_type == ColumnDataType.DATETIME


def test_csv_supports_semicolon_delimiter():
    table = parse_csv(b"a;b\n1;2\n3;4\n")
    assert table.headers == ["a", "b"]
    assert table.row_count == 2


def test_csv_rejects_duplicate_and_empty_headers():
    with pytest.raises(DatasetParseError, match="Duplicate column name"):
        parse_csv(b"a,A\n1,2\n")
    with pytest.raises(DatasetParseError, match="empty column name"):
        parse_csv(b"a,,c\n1,2,3\n")


def test_csv_reports_row_level_column_mismatch():
    table = parse_csv(b"a,b\n1,2\n3\n4,5,6\n")
    assert table.row_count == 1
    assert [error["row"] for error in table.errors] == [3, 4]
    assert "Expected 2 columns, found 1." in table.errors[0]["message"]


def test_csv_skips_empty_rows():
    table = parse_csv(b"a,b\n1,2\n,\n3,4\n")
    assert table.row_count == 2
    assert table.skipped_empty_rows == 1
    assert table.ok


def test_csv_rejects_empty_header_only_and_invalid_encoding():
    with pytest.raises(DatasetParseError, match="empty"):
        parse_csv(b"")
    with pytest.raises(DatasetParseError, match="no data rows"):
        parse_csv(b"a,b\n")
    with pytest.raises(DatasetParseError, match="UTF-8"):
        parse_csv(b"a,b\n\xff,2\n")


def test_csv_enforces_row_limit():
    with pytest.raises(DatasetParseError, match="maximum of 2 rows"):
        parse_csv(b"a\n1\n2\n3\n", max_rows=2)


# --- XLSX parsing -----------------------------------------------------------


def test_xlsx_parses_workbook():
    content = make_xlsx(
        [
            ["name", "count", "when"],
            ["Alpha", 1, "2024-01-02"],
            ["Beta", 2, "2024-01-03"],
        ]
    )
    table = parse_xlsx(content)
    assert table.sheet_name == "Data"
    assert table.headers == ["name", "count", "when"]
    assert table.row_count == 2
    assert [column.data_type for column in table.columns] == [
        ColumnDataType.STRING,
        ColumnDataType.INTEGER,
        ColumnDataType.DATE,
    ]


def test_xlsx_rejects_duplicate_headers_and_bad_files():
    content = make_xlsx([["a", "a"], [1, 2]])
    with pytest.raises(DatasetParseError, match="Duplicate column name"):
        parse_xlsx(content)
    with pytest.raises(DatasetParseError, match="Excel workbook"):
        parse_xlsx(b"not a workbook")


# --- JSON parsing -----------------------------------------------------------


def test_json_parses_list_of_objects():
    content = b'[{"name": "Alpha", "count": 1}, {"name": "Beta", "count": 2}]'
    table = parse_json(content)
    assert table.headers == ["name", "count"]
    assert table.row_count == 2
    assert table.columns[1].data_type == ColumnDataType.INTEGER


def test_json_parses_data_with_explicit_columns():
    content = b'{"columns": ["name", "count"], "data": [{"name": "A", "count": 1}]}'
    table = parse_json(content)
    assert table.headers == ["name", "count"]
    assert table.row_count == 1


def test_json_rejects_invalid_and_empty_payloads():
    with pytest.raises(DatasetParseError, match="Invalid JSON"):
        parse_json(b"{nope")
    with pytest.raises(DatasetParseError, match="empty"):
        parse_json(b"[]")
    with pytest.raises(DatasetParseError, match="JSON must be"):
        parse_json(b'"text"')


# --- Import service ---------------------------------------------------------


def test_import_creates_version_columns_and_audit(user, dataset, media_root, settings):
    entry = import_dataset_file(dataset, user, make_upload("prices.csv", GOOD_CSV))

    assert entry.status == ImportStatus.COMPLETED
    assert entry.error_count == 0
    assert entry.row_count == 2
    assert entry.file_format == FileFormat.CSV
    assert entry.version is not None
    assert entry.version.status == VersionStatus.READY
    assert entry.version.row_count == 2
    assert entry.version.column_count == 5
    assert len(entry.checksum) == 64
    assert entry.imported_at is not None

    columns = list(DatasetColumn.objects.filter(version=entry.version))
    assert [column.name for column in columns] == ["name", "count", "price", "active", "when"]
    assert columns[1].data_type == ColumnDataType.INTEGER
    assert columns[4].data_type == ColumnDataType.DATE

    stored = Path(settings.MEDIA_ROOT) / entry.stored_path
    assert stored.exists()
    assert stored.resolve().is_relative_to(Path(settings.MEDIA_ROOT).resolve())
    assert AuditLog.objects.filter(action="dataset.imported", object_id=entry.pk).exists()


def test_import_failure_records_row_errors_without_version(user, dataset, media_root):
    entry = import_dataset_file(
        dataset,
        user,
        make_upload("broken.csv", b"a,b\n1,2\n3\n"),
    )

    assert entry.status == ImportStatus.FAILED
    assert entry.error_count == 1
    assert entry.errors[0]["row"] == 3
    assert "Expected 2 columns" in entry.errors[0]["message"]
    assert entry.version is None
    assert not DatasetVersion.objects.filter(dataset=dataset).exists()
    assert AuditLog.objects.filter(action="dataset.import_failed", object_id=entry.pk).exists()


def test_import_rejects_bad_extension_mime_and_size(user, dataset, media_root, settings):
    with pytest.raises(ImportValidationError, match="Unsupported file type"):
        import_dataset_file(dataset, user, make_upload("data.txt", b"a,b\n1,2\n"))

    with pytest.raises(ImportValidationError, match="content type"):
        import_dataset_file(
            dataset,
            user,
            make_upload("data.csv", b"a,b\n1,2\n", content_type="text/html"),
        )

    settings.DATASET_IMPORT_MAX_BYTES = 5
    with pytest.raises(ImportValidationError, match="too large"):
        import_dataset_file(dataset, user, make_upload("data.csv", b"a,b\n1,2\n"))


def test_import_sanitizes_traversal_filenames(user, dataset, media_root, settings):
    assert sanitize_filename("../../evil.csv") == "evil.csv"
    entry = import_dataset_file(
        dataset,
        user,
        make_upload("../../evil.csv", b"a,b\n1,2\n"),
    )
    assert entry.original_filename == "evil.csv"
    assert ".." not in entry.stored_path
    stored = (Path(settings.MEDIA_ROOT) / entry.stored_path).resolve()
    assert stored.is_relative_to(Path(settings.MEDIA_ROOT).resolve())
    assert stored.exists()


def test_import_requires_writer(dataset, other_user, media_root):
    with pytest.raises(PermissionDenied):
        import_dataset_file(
            dataset,
            other_user,
            make_upload("prices.csv", GOOD_CSV),
        )


# --- Views ------------------------------------------------------------------


def test_import_page_renders(auth_client, dataset):
    response = auth_client.get(reverse("dataset_import", args=[dataset.pk]))
    assert response.status_code == 200
    assert b"Import data" in response.content
    assert b".csv" in response.content


def test_import_post_success_shows_history(auth_client, user, dataset, media_root):
    response = auth_client.post(
        reverse("dataset_import", args=[dataset.pk]),
        {"file": make_upload("prices.csv", GOOD_CSV)},
    )
    assert response.status_code == 302
    assert response["Location"] == reverse("dataset_detail", args=[dataset.pk])

    detail = auth_client.get(reverse("dataset_detail", args=[dataset.pk]))
    assert b"prices.csv" in detail.content
    assert b"2 rows" in detail.content
    assert b"Report" in detail.content

    entry = dataset.imports.get()
    report = auth_client.get(reverse("dataset_import_report", args=[entry.pk]))
    assert report.status_code == 200
    assert b"No validation errors" in report.content


def test_import_post_failure_renders_row_report(auth_client, dataset, media_root):
    response = auth_client.post(
        reverse("dataset_import", args=[dataset.pk]),
        {"file": make_upload("broken.csv", b"a,b\n1,2\n3\n")},
    )
    assert response.status_code == 200
    assert b"Validation report" in response.content
    assert b"Expected 2 columns" in response.content
    assert b"Row" in response.content
    assert b">3<" in response.content


def test_import_report_requires_membership(auth_client, user, other_user):
    other_workspace = create_workspace(other_user, "Beta Lab")
    foreign_dataset = create_dataset(other_user, other_workspace, name="Secret")
    entry = import_dataset_file(
        foreign_dataset,
        other_user,
        make_upload("secret.csv", b"a,b\n1,2\n"),
    )
    assert auth_client.get(reverse("dataset_import_report", args=[entry.pk])).status_code == 403
    assert auth_client.get(reverse("dataset_import_report", args=[999_999])).status_code == 404


def test_viewer_cannot_open_import_page(client, user, other_user, dataset):
    add_member(dataset.workspace, other_user, ROLE_VIEWER, actor=user)
    client.force_login(other_user)
    assert client.get(reverse("dataset_import", args=[dataset.pk])).status_code == 403


def test_import_page_shows_oversize_error(auth_client, dataset, media_root, settings):
    settings.DATASET_IMPORT_MAX_BYTES = 5
    response = auth_client.post(
        reverse("dataset_import", args=[dataset.pk]),
        {"file": make_upload("prices.csv", GOOD_CSV)},
    )
    assert response.status_code == 200
    assert b"too large" in response.content
