"""Normalize parsed imports into typed Arrow tables and Parquet artifacts."""

from __future__ import annotations

import io
from datetime import UTC, date, datetime

import pyarrow as pa
import pyarrow.parquet as pq

from apps.datasets.models import ColumnDataType, MissingPolicy
from apps.datasets.parsers import ParsedTable

_TRUE_TOKENS = {"true", "1", "yes", "y", "t"}
_FALSE_TOKENS = {"false", "0", "no", "n", "f"}


class DatasetNormalizationError(Exception):
    """Raised when parsed rows cannot be converted to typed columns."""


def normalize_table(table: ParsedTable) -> pa.Table:
    arrays: list[pa.Array] = []
    fields: list[pa.Field] = []
    for column in table.columns:
        arrow_type = _arrow_type(column.data_type)
        values = [row[column.position] for row in table.rows]
        try:
            converted = [_convert(value, column.data_type) for value in values]
            array = pa.array(converted, type=arrow_type)
        except (ValueError, TypeError, OverflowError, pa.ArrowException) as exc:
            raise DatasetNormalizationError(
                f"Column '{column.name}' could not be normalized: {exc}"
            ) from exc
        arrays.append(array)
        fields.append(pa.field(column.name, arrow_type, nullable=column.nullable))
    return pa.Table.from_arrays(arrays, schema=pa.schema(fields))


def parquet_bytes(table: pa.Table) -> bytes:
    sink = io.BytesIO()
    pq.write_table(table, sink)
    return sink.getvalue()


def build_schema_payload(
    columns,
    *,
    source_format: str = "",
    sheet_name: str = "",
    skipped_empty_rows: int = 0,
    header_count: int = 0,
) -> dict:
    return {
        "columns": [column_metadata(column) for column in columns],
        "source_format": str(source_format or ""),
        "sheet_name": sheet_name or "",
        "skipped_empty_rows": skipped_empty_rows,
        "header_count": header_count,
    }


def column_metadata(column) -> dict:
    return {
        "name": column.name,
        "data_type": str(column.data_type),
        "position": column.position,
        "unit": getattr(column, "unit", "") or "",
        "timezone": getattr(column, "timezone", "") or "",
        "missing_policy": str(
            getattr(column, "missing_policy", MissingPolicy.NULL) or MissingPolicy.NULL
        ),
        "nullable": bool(column.nullable),
        "description": getattr(column, "description", "") or "",
    }


def _arrow_type(data_type: str) -> pa.DataType:
    if data_type == ColumnDataType.INTEGER:
        return pa.int64()
    if data_type == ColumnDataType.FLOAT:
        return pa.float64()
    if data_type == ColumnDataType.BOOLEAN:
        return pa.bool_()
    if data_type == ColumnDataType.DATE:
        return pa.date32()
    if data_type == ColumnDataType.DATETIME:
        return pa.timestamp("us")
    return pa.string()


def _convert(value, data_type: str):
    if value is None:
        return None
    if data_type == ColumnDataType.INTEGER:
        return int(value)
    if data_type == ColumnDataType.FLOAT:
        return float(value)
    if data_type == ColumnDataType.BOOLEAN:
        token = str(value).strip().casefold()
        if token in _TRUE_TOKENS:
            return True
        if token in _FALSE_TOKENS:
            return False
        raise ValueError(f"invalid boolean value {value!r}")
    if data_type == ColumnDataType.DATE:
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        return date.fromisoformat(str(value))
    if data_type == ColumnDataType.DATETIME:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(UTC).replace(tzinfo=None)
        return parsed
    return str(value)
