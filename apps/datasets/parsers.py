"""Parsers and validation for dataset imports (CSV, XLSX, JSON)."""

from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import dataclass, field
from datetime import date, datetime

from openpyxl import load_workbook

from apps.datasets.models import ColumnDataType, FileFormat

MAX_ROWS = 100_000
MAX_HEADER_LENGTH = 200
MAX_ERRORS = 100
SNIFF_BYTES = 4096


class DatasetParseError(Exception):
    """Raised when a file cannot be parsed or contains no usable table."""


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    data_type: str
    position: int
    nullable: bool


@dataclass
class ParsedTable:
    headers: list[str]
    rows: list[list[str | None]]
    columns: list[ColumnSpec]
    errors: list[dict] = field(default_factory=list)
    skipped_empty_rows: int = 0
    source_format: str = ""
    sheet_name: str = ""

    @property
    def row_count(self) -> int:
        return len(self.rows)

    @property
    def column_count(self) -> int:
        return len(self.headers)

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_upload(
    filename: str,
    content: bytes,
    file_format: str,
    *,
    max_rows: int = MAX_ROWS,
) -> ParsedTable:
    if file_format == FileFormat.CSV:
        return parse_csv(content, max_rows=max_rows)
    if file_format == FileFormat.XLSX:
        return parse_xlsx(content, max_rows=max_rows)
    if file_format == FileFormat.JSON:
        return parse_json(content, max_rows=max_rows)
    raise DatasetParseError(f"Unsupported file format for '{filename}'.")


def parse_csv(content: bytes, *, max_rows: int = MAX_ROWS) -> ParsedTable:
    text = _decode_text(content)
    if not text.strip():
        raise DatasetParseError("File is empty.")
    delimiter = _sniff_delimiter(text)
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter, strict=True))
    except csv.Error as exc:
        raise DatasetParseError(f"CSV could not be parsed: {exc}.") from exc
    return _table_from_rows(rows, source_format=FileFormat.CSV, max_rows=max_rows)


def parse_xlsx(content: bytes, *, max_rows: int = MAX_ROWS) -> ParsedTable:
    try:
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception as exc:  # noqa: BLE001 - openpyxl raises many error types
        raise DatasetParseError("Could not read the Excel workbook.") from exc
    try:
        sheet = workbook.active
        rows = [list(row) for row in sheet.iter_rows(values_only=True)]
        sheet_name = sheet.title
    finally:
        workbook.close()
    return _table_from_rows(
        rows,
        source_format=FileFormat.XLSX,
        max_rows=max_rows,
        sheet_name=sheet_name,
    )


def parse_json(content: bytes, *, max_rows: int = MAX_ROWS) -> ParsedTable:
    text = _decode_text(content)
    if not text.strip():
        raise DatasetParseError("File is empty.")
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DatasetParseError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."
        ) from exc

    headers, rows = _json_table(payload)
    return _table_from_rows(
        [headers, *rows],
        source_format=FileFormat.JSON,
        max_rows=max_rows,
    )


def _decode_text(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DatasetParseError("File must be UTF-8 encoded text.") from exc


def _sniff_delimiter(text: str) -> str:
    try:
        return csv.Sniffer().sniff(text[:SNIFF_BYTES], delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def _table_from_rows(
    rows: list[list],
    *,
    source_format: str,
    max_rows: int,
    sheet_name: str = "",
) -> ParsedTable:
    header_index = next(
        (index for index, row in enumerate(rows) if _row_has_value(row)),
        None,
    )
    if header_index is None:
        raise DatasetParseError("File has no header row.")
    headers = _normalize_headers(rows[header_index])

    raw_data = rows[header_index + 1 :]
    if len(raw_data) > max_rows:
        raise DatasetParseError(f"File exceeds the maximum of {max_rows} rows.")

    normalized: list[list[str | None]] = []
    errors: list[dict] = []
    skipped_empty_rows = 0
    for row_number, row in enumerate(raw_data, start=header_index + 2):
        cells = [_cell_value(cell) for cell in row]
        if not any(cell is not None for cell in cells):
            skipped_empty_rows += 1
            continue
        if len(cells) != len(headers):
            errors.append(
                {
                    "row": row_number,
                    "message": f"Expected {len(headers)} columns, found {len(cells)}.",
                }
            )
            continue
        normalized.append(cells)

    if errors:
        errors = _limit_errors(errors)
    if not normalized and not errors:
        raise DatasetParseError("File has no data rows.")

    return ParsedTable(
        headers=headers,
        rows=normalized,
        columns=_infer_columns(headers, normalized),
        errors=errors,
        skipped_empty_rows=skipped_empty_rows,
        source_format=source_format,
        sheet_name=sheet_name,
    )


def _row_has_value(row: list) -> bool:
    return any(_cell_value(cell) is not None for cell in row)


def _normalize_headers(raw: list) -> list[str]:
    headers: list[str] = []
    for position, cell in enumerate(raw, start=1):
        name = _cell_value(cell)
        if not name:
            raise DatasetParseError(f"Header row has an empty column name at position {position}.")
        if len(name) > MAX_HEADER_LENGTH:
            raise DatasetParseError(
                f"Column name '{name[:40]}…' exceeds {MAX_HEADER_LENGTH} characters."
            )
        headers.append(name)

    seen: set[str] = set()
    for name in headers:
        key = name.casefold()
        if key in seen:
            raise DatasetParseError(f"Duplicate column name: '{name}'.")
        seen.add(key)
    return headers


def _limit_errors(errors: list[dict]) -> list[dict]:
    if len(errors) <= MAX_ERRORS:
        return errors
    limited = errors[:MAX_ERRORS]
    limited.append(
        {
            "row": None,
            "message": f"Too many validation errors; showing the first {MAX_ERRORS}.",
        }
    )
    return limited


def _cell_value(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return str(value)
    text = str(value).strip()
    return text or None


def _infer_columns(headers: list[str], rows: list[list[str | None]]) -> list[ColumnSpec]:
    columns: list[ColumnSpec] = []
    for position, name in enumerate(headers):
        values = [row[position] for row in rows]
        columns.append(
            ColumnSpec(
                name=name,
                data_type=_infer_type(values),
                position=position,
                nullable=any(value is None for value in values),
            )
        )
    return columns


def _infer_type(values: list[str | None]) -> str:
    present = [value for value in values if value is not None]
    if not present:
        return ColumnDataType.UNKNOWN
    if all(_is_boolean(value) for value in present):
        return ColumnDataType.BOOLEAN
    if all(_is_integer(value) for value in present):
        return ColumnDataType.INTEGER
    if all(_is_float(value) for value in present):
        return ColumnDataType.FLOAT
    kinds = {_temporal_kind(value) for value in present}
    if kinds == {"datetime"}:
        return ColumnDataType.DATETIME
    if kinds == {"date"}:
        return ColumnDataType.DATE
    return ColumnDataType.STRING


def _is_boolean(value: str) -> bool:
    return value.casefold() in {"true", "false", "yes", "no"}


def _is_integer(value: str) -> bool:
    try:
        int(value)
    except ValueError:
        return False
    return True


def _is_float(value: str) -> bool:
    try:
        number = float(value)
    except ValueError:
        return False
    return math.isfinite(number)


def _temporal_kind(value: str) -> str | None:
    try:
        date.fromisoformat(value)
    except ValueError:
        pass
    else:
        return "date"
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return "datetime"


def _json_table(payload) -> tuple[list, list[list]]:
    if isinstance(payload, list):
        if not payload:
            raise DatasetParseError("JSON array is empty.")
        if all(isinstance(item, dict) for item in payload):
            headers = _json_headers(payload)
            rows = [[item.get(header) for header in headers] for item in payload]
            return headers, rows
        if all(isinstance(item, list) for item in payload):
            return payload[0], payload[1:]
        raise DatasetParseError("JSON array must contain objects or rows.")

    if isinstance(payload, dict) and isinstance(payload.get("data"), list):
        data = payload["data"]
        if not data:
            raise DatasetParseError("JSON 'data' array is empty.")
        columns = payload.get("columns")
        if columns is not None:
            if not isinstance(columns, list) or not all(
                isinstance(column, str) for column in columns
            ):
                raise DatasetParseError("JSON 'columns' must be a list of strings.")
            headers = columns
        elif all(isinstance(item, dict) for item in data):
            headers = _json_headers(data)
        else:
            raise DatasetParseError("JSON 'data' must contain objects when 'columns' is omitted.")
        rows = [
            [item.get(header) for header in headers] if isinstance(item, dict) else item
            for item in data
        ]
        return headers, rows

    raise DatasetParseError("JSON must be an array or an object with a 'data' array.")


def _json_headers(items: list[dict]) -> list[str]:
    headers: list[str] = []
    seen: set[str] = set()
    for item in items:
        for key in item:
            if key not in seen:
                seen.add(key)
                headers.append(key)
    if not headers:
        raise DatasetParseError("JSON objects contain no fields.")
    return headers
