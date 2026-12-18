"""Dataset import service: upload validation, artifact storage and lifecycle."""

from __future__ import annotations

import hashlib
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.text import get_valid_filename

from apps.audit.services import record
from apps.datasets.models import (
    DataImport,
    DatasetColumn,
    DatasetVersion,
    FileFormat,
    ImportStatus,
    VersionStatus,
)
from apps.datasets.parsers import DatasetParseError, parse_upload
from apps.workspace.services import require_writer

DEFAULT_MAX_BYTES = 10 * 1024 * 1024
DEFAULT_MAX_ROWS = 100_000


class ImportValidationError(Exception):
    """Raised when an upload is rejected before parsing."""


ALLOWED_EXTENSIONS: dict[str, str] = {
    ".csv": FileFormat.CSV,
    ".xlsx": FileFormat.XLSX,
    ".json": FileFormat.JSON,
}

ALLOWED_MIME_TYPES: dict[str, set[str]] = {
    ".csv": {
        "text/csv",
        "application/csv",
        "text/plain",
        "application/vnd.ms-excel",
        "application/octet-stream",
        "",
    },
    ".xlsx": {
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/octet-stream",
        "",
    },
    ".json": {
        "application/json",
        "text/json",
        "text/plain",
        "application/octet-stream",
        "",
    },
}


def sanitize_filename(name: str) -> str:
    base = Path(str(name or "")).name
    cleaned = get_valid_filename(base)[:200]
    if not cleaned:
        raise ImportValidationError("A file name is required.")
    return cleaned


def validate_upload(upload) -> tuple[str, str]:
    safe_name = sanitize_filename(getattr(upload, "name", ""))
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ImportValidationError("Unsupported file type. Upload a .csv, .xlsx or .json file.")

    size = getattr(upload, "size", 0) or 0
    if size <= 0:
        raise ImportValidationError("The uploaded file is empty.")
    max_bytes = getattr(settings, "DATASET_IMPORT_MAX_BYTES", DEFAULT_MAX_BYTES)
    if size > max_bytes:
        raise ImportValidationError(f"File is too large. The limit is {_format_size(max_bytes)}.")

    content_type = (getattr(upload, "content_type", "") or "").lower()
    if content_type not in ALLOWED_MIME_TYPES[extension]:
        raise ImportValidationError("Unsupported content type for this file.")
    return safe_name, ALLOWED_EXTENSIONS[extension]


def import_dataset_file(dataset, user, upload, *, request=None) -> DataImport:
    require_writer(dataset.workspace, user)
    safe_name, file_format = validate_upload(upload)
    relative_path, target = _storage_target(dataset.workspace_id, dataset.pk, safe_name)
    try:
        checksum, size = _write_upload(upload, target)
    except OSError as exc:
        raise ImportValidationError("The file could not be stored.") from exc

    entry = DataImport.objects.create(
        dataset=dataset,
        status=ImportStatus.PROCESSING,
        original_filename=safe_name,
        file_format=file_format,
        content_type=(getattr(upload, "content_type", "") or "")[:100],
        size_bytes=size,
        checksum=checksum,
        stored_path=str(relative_path),
        created_by=user,
    )

    max_rows = getattr(settings, "DATASET_IMPORT_MAX_ROWS", DEFAULT_MAX_ROWS)
    try:
        table = parse_upload(
            safe_name,
            target.read_bytes(),
            file_format,
            max_rows=max_rows,
        )
    except DatasetParseError as exc:
        _fail(entry, [{"row": None, "message": str(exc)}])
        _record_failure(entry, user, request)
        return entry

    if table.errors:
        _fail(entry, table.errors, row_count=table.row_count)
        _record_failure(entry, user, request)
        return entry

    with transaction.atomic():
        version = DatasetVersion.objects.create(
            dataset=dataset,
            status=VersionStatus.READY,
            row_count=table.row_count,
            column_count=table.column_count,
            checksum=checksum,
            artifact_path=str(relative_path),
            schema={
                "columns": [
                    {
                        "name": column.name,
                        "data_type": column.data_type,
                        "position": column.position,
                        "nullable": column.nullable,
                    }
                    for column in table.columns
                ],
                "source_format": file_format,
                "sheet_name": table.sheet_name,
                "skipped_empty_rows": table.skipped_empty_rows,
                "header_count": table.column_count,
            },
            notes=f"Imported from {safe_name}",
            created_by=user,
        )
        DatasetColumn.objects.bulk_create(
            [
                DatasetColumn(
                    version=version,
                    name=column.name,
                    data_type=column.data_type,
                    position=column.position,
                    nullable=column.nullable,
                )
                for column in table.columns
            ]
        )
        entry.version = version
        entry.status = ImportStatus.COMPLETED
        entry.row_count = table.row_count
        entry.error_count = 0
        entry.errors = []
        entry.imported_at = timezone.now()
        entry.save()

    record(
        "dataset.imported",
        user=user,
        workspace=dataset.workspace,
        description=f"Imported {table.row_count} rows into '{dataset.name}'",
        object_type="data_import",
        object_id=entry.pk,
        metadata={
            "filename": safe_name,
            "rows": table.row_count,
            "columns": table.column_count,
            "version": version.version,
            "format": file_format,
        },
        request=request,
    )
    return entry


def _storage_target(workspace_id: int, dataset_id: int, filename: str) -> tuple[Path, Path]:
    root = Path(settings.MEDIA_ROOT).resolve()
    relative = (
        Path("imports") / str(workspace_id) / str(dataset_id) / f"{uuid4().hex[:12]}-{filename}"
    )
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise ImportValidationError("Invalid upload path.")
    target.parent.mkdir(parents=True, exist_ok=True)
    return relative, target


def _write_upload(upload, target: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with target.open("wb") as handle:
        for chunk in upload.chunks():
            size += len(chunk)
            digest.update(chunk)
            handle.write(chunk)
    return digest.hexdigest(), size


def _fail(entry: DataImport, errors: list[dict], *, row_count: int = 0) -> None:
    entry.status = ImportStatus.FAILED
    entry.errors = errors
    entry.error_count = len(errors)
    entry.row_count = row_count
    entry.save()


def _record_failure(entry: DataImport, user, request) -> None:
    record(
        "dataset.import_failed",
        user=user,
        workspace=entry.dataset.workspace,
        description=f"Import failed for '{entry.dataset.name}'",
        object_type="data_import",
        object_id=entry.pk,
        metadata={
            "filename": entry.original_filename,
            "errors": entry.error_count,
        },
        request=request,
    )


def _format_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.1f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes} bytes"
