"""The shared DatasetService: the only path for engines and views to read data."""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from django.conf import settings

from apps.datasets.models import DatasetVersion, VersionStatus
from apps.datasets.normalization import column_metadata
from apps.datasets.services import get_dataset_for_user


class DatasetFrameError(Exception):
    """Raised when a version artifact cannot be read or selected."""


class DatasetService:
    def __init__(self, user):
        self.user = user

    def get_dataset(self, dataset_id, *, write: bool = False):
        return get_dataset_for_user(dataset_id, self.user, write=write)

    def _resolve_version(self, dataset_id, version=None, *, write: bool = False):
        dataset = self.get_dataset(dataset_id, write=write)
        queryset = dataset.versions.select_related("created_by").prefetch_related("columns")
        if version is None:
            entry = queryset.order_by("-version").first()
            if entry is None:
                raise DatasetVersion.DoesNotExist("Dataset has no versions.")
            return dataset, entry
        try:
            entry = queryset.get(version=version)
        except DatasetVersion.DoesNotExist as exc:
            raise DatasetVersion.DoesNotExist(f"Dataset version {version} does not exist.") from exc
        return dataset, entry

    def get_version(self, dataset_id, version=None, *, write: bool = False):
        return self._resolve_version(dataset_id, version=version, write=write)[1]

    def get_schema(self, dataset_id, version=None) -> dict:
        dataset, entry = self._resolve_version(dataset_id, version=version)
        columns = list(entry.columns.order_by("position", "id"))
        return {
            "dataset_id": dataset.pk,
            "version": entry.version,
            "status": entry.status,
            "checksum": entry.checksum,
            "artifact_path": entry.artifact_path,
            "row_count": entry.row_count,
            "column_count": entry.column_count,
            "columns": [column_metadata(column) for column in columns],
            "schema": entry.schema,
        }

    def get_frame(
        self,
        dataset_id,
        version=None,
        columns: list[str] | None = None,
    ) -> pa.Table:
        entry = self.get_version(dataset_id, version=version)
        return load_version_table(entry, columns=columns)


def load_version_table(entry: DatasetVersion, columns: list[str] | None = None) -> pa.Table:
    if entry.status != VersionStatus.READY:
        raise DatasetFrameError("Dataset version is not ready.")
    path = _artifact_path(entry)
    try:
        table = pq.read_table(path)
    except Exception as exc:  # noqa: BLE001 - pyarrow raises several error types
        raise DatasetFrameError("Dataset artifact could not be read.") from exc
    if columns is not None:
        requested = [str(column) for column in columns]
        missing = [name for name in requested if name not in table.column_names]
        if missing:
            raise DatasetFrameError(f"Unknown column(s): {', '.join(missing)}.")
        table = table.select(requested)
    return table


def preview_version(entry: DatasetVersion, *, limit: int = 10) -> dict:
    columns = list(entry.columns.order_by("position", "id"))
    names = [column.name for column in columns]
    table = load_version_table(entry, columns=names or None)
    truncated = table.slice(0, limit)
    rows = [[_format_cell(row.get(name)) for name in names] for row in truncated.to_pylist()]
    stats = []
    for column in columns:
        null_count, minimum, maximum = _column_stats(table, column.name)
        stats.append(
            {
                **column_metadata(column),
                "data_type_label": column.get_data_type_display(),
                "missing_policy_label": column.get_missing_policy_display(),
                "null_count": null_count,
                "min": minimum,
                "max": maximum,
            }
        )
    return {
        "columns": stats,
        "rows": rows,
        "row_count": table.num_rows,
        "preview_limit": limit,
    }


def _artifact_path(entry: DatasetVersion) -> Path:
    if not entry.artifact_path:
        raise DatasetFrameError("Dataset version has no stored artifact.")
    root = Path(settings.MEDIA_ROOT).resolve()
    path = (root / entry.artifact_path).resolve()
    if not path.is_relative_to(root):
        raise DatasetFrameError("Dataset artifact is outside storage.")
    if not path.is_file():
        raise DatasetFrameError("Dataset artifact is missing.")
    return path


def _column_stats(table: pa.Table, name: str):
    column = table.column(name)
    null_count = column.null_count
    minimum = maximum = None
    if (
        pa.types.is_integer(column.type)
        or pa.types.is_floating(column.type)
        or pa.types.is_date(column.type)
        or pa.types.is_timestamp(column.type)
    ):
        try:
            result = pc.min_max(column).as_py()
        except pa.ArrowException, ValueError:
            result = None
        if result:
            minimum = _format_cell(result.get("min"))
            maximum = _format_cell(result.get("max"))
    return null_count, minimum, maximum


def _format_cell(value) -> str:
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "true" if value else "false"
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)
