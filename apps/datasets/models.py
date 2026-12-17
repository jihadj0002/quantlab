"""Asset-agnostic dataset catalogue models.

The catalogue is independent of any domain: datasets hold metadata, their imports and
versioned schemas. Import artefacts and analysis-ready frames arrive on Days 7 and 8.
"""

from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_slug
from django.db import models
from django.utils.text import slugify


class DatasetType(models.TextChoices):
    NUMERICAL = "numerical", "Numerical"
    CATEGORICAL = "categorical", "Categorical"
    TIME_SERIES = "time_series", "Time series"
    MULTIVARIATE = "multivariate", "Multivariate"
    EVENT = "event", "Event"
    FINANCIAL_OHLCV = "financial_ohlcv", "Financial OHLCV"
    CUSTOM = "custom", "Custom"


class DatasetStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ACTIVE = "active", "Active"
    ARCHIVED = "archived", "Archived"


class VersionStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    READY = "ready", "Ready"
    FAILED = "failed", "Failed"


class ColumnDataType(models.TextChoices):
    INTEGER = "integer", "Integer"
    FLOAT = "float", "Float"
    STRING = "string", "String"
    BOOLEAN = "boolean", "Boolean"
    DATE = "date", "Date"
    DATETIME = "datetime", "Datetime"
    CATEGORY = "category", "Category"
    UNKNOWN = "unknown", "Unknown"


class MissingPolicy(models.TextChoices):
    NULL = "null", "Keep null"
    DROP = "drop", "Drop row"
    ZERO = "zero", "Fill zero"
    FORWARD_FILL = "forward_fill", "Forward fill"
    INTERPOLATE = "interpolate", "Interpolate"


class ImportStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class FileFormat(models.TextChoices):
    CSV = "csv", "CSV"
    XLSX = "xlsx", "Excel (XLSX)"
    JSON = "json", "JSON"
    OTHER = "other", "Other"


def generate_unique_slug(
    workspace,
    name: str,
    *,
    exclude_pk=None,
    max_length: int = 220,
) -> str:
    """Build a workspace-unique slug from a dataset name."""
    base = slugify(name)[:max_length] or "dataset"
    candidate = base
    suffix = 2
    queryset = Dataset.objects.filter(workspace=workspace)
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    while queryset.filter(slug=candidate).exists():
        tail = f"-{suffix}"
        candidate = f"{base[: max_length - len(tail)]}{tail}"
        suffix += 1
    return candidate


class DataSource(models.Model):
    workspace = models.ForeignKey(
        "workspace.Workspace",
        on_delete=models.CASCADE,
        related_name="data_sources",
    )
    name = models.CharField(max_length=200)
    provider = models.CharField(max_length=100, default="manual")
    description = models.TextField(blank=True)
    configuration = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="data_sources",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "name"],
                name="uniq_ws_source_name",
            )
        ]
        indexes = [models.Index(fields=["workspace", "provider"], name="dsrc_ws_provider_idx")]

    def __str__(self) -> str:
        return f"{self.name} ({self.provider})"


class Dataset(models.Model):
    workspace = models.ForeignKey(
        "workspace.Workspace",
        on_delete=models.CASCADE,
        related_name="datasets",
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, blank=True)
    description = models.TextField(blank=True)
    dataset_type = models.CharField(
        max_length=32,
        choices=DatasetType.choices,
        default=DatasetType.CUSTOM,
    )
    status = models.CharField(
        max_length=16,
        choices=DatasetStatus.choices,
        default=DatasetStatus.DRAFT,
    )
    source = models.ForeignKey(
        DataSource,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="datasets",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_datasets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["workspace", "slug"],
                name="uniq_dataset_workspace_slug",
            )
        ]
        indexes = [
            models.Index(fields=["workspace", "-updated_at"], name="ds_ws_updated_idx"),
            models.Index(fields=["workspace", "status"], name="ds_ws_status_idx"),
            models.Index(fields=["workspace", "dataset_type"], name="ds_ws_type_idx"),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(self.workspace, self.name, exclude_pk=self.pk)
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        self.name = (self.name or "").strip()
        if not self.name:
            raise ValidationError({"name": "Dataset name is required."})
        if self.slug:
            try:
                validate_slug(self.slug)
            except ValidationError as exc:
                raise ValidationError({"slug": exc.messages}) from exc

    @property
    def latest_version(self):
        return self.versions.order_by("-version").first()

    @property
    def status_tone(self) -> str:
        return {
            DatasetStatus.ACTIVE: "ok",
            DatasetStatus.DRAFT: "progress",
            DatasetStatus.ARCHIVED: "warn",
        }.get(self.status, "")


class DatasetVersion(models.Model):
    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    version = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=16,
        choices=VersionStatus.choices,
        default=VersionStatus.PENDING,
    )
    row_count = models.PositiveIntegerField(null=True, blank=True)
    column_count = models.PositiveIntegerField(default=0)
    checksum = models.CharField(max_length=64, blank=True)
    artifact_path = models.CharField(max_length=500, blank=True)
    schema = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="dataset_versions",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["dataset", "version"],
                name="uniq_dataset_version",
            )
        ]
        indexes = [
            models.Index(fields=["dataset", "-version"], name="dsv_dataset_version_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.dataset} v{self.version}"

    def save(self, *args, **kwargs):
        if not self.version:
            last = (
                DatasetVersion.objects.filter(dataset=self.dataset).aggregate(
                    models.Max("version")
                )["version__max"]
                or 0
            )
            self.version = last + 1
        super().save(*args, **kwargs)

    @property
    def is_ready(self) -> bool:
        return self.status == VersionStatus.READY

    @property
    def short_checksum(self) -> str:
        return self.checksum[:12]

    @property
    def status_tone(self) -> str:
        return {
            VersionStatus.READY: "ok",
            VersionStatus.PROCESSING: "progress",
            VersionStatus.PENDING: "warn",
            VersionStatus.FAILED: "danger",
        }.get(self.status, "")


class DatasetColumn(models.Model):
    version = models.ForeignKey(
        DatasetVersion,
        on_delete=models.CASCADE,
        related_name="columns",
    )
    name = models.CharField(max_length=200)
    data_type = models.CharField(
        max_length=32,
        choices=ColumnDataType.choices,
        default=ColumnDataType.UNKNOWN,
    )
    position = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=50, blank=True)
    timezone = models.CharField(max_length=64, blank=True)
    missing_policy = models.CharField(
        max_length=32,
        choices=MissingPolicy.choices,
        default=MissingPolicy.NULL,
    )
    nullable = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "name"],
                name="uniq_version_column",
            )
        ]
        indexes = [
            models.Index(fields=["version", "position"], name="dsc_version_pos_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.data_type})"


class DataImport(models.Model):
    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name="imports",
    )
    version = models.ForeignKey(
        DatasetVersion,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="imports",
    )
    source = models.ForeignKey(
        DataSource,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="imports",
    )
    status = models.CharField(
        max_length=16,
        choices=ImportStatus.choices,
        default=ImportStatus.PENDING,
    )
    original_filename = models.CharField(max_length=255, blank=True)
    file_format = models.CharField(
        max_length=16,
        choices=FileFormat.choices,
        default=FileFormat.CSV,
    )
    content_type = models.CharField(max_length=100, blank=True)
    size_bytes = models.PositiveBigIntegerField(default=0)
    checksum = models.CharField(max_length=64, blank=True)
    stored_path = models.CharField(max_length=500, blank=True)
    row_count = models.PositiveIntegerField(null=True, blank=True)
    error_count = models.PositiveIntegerField(default=0)
    errors = models.JSONField(default=list, blank=True)
    imported_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="data_imports",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["dataset", "-created_at"], name="dsi_dataset_created_idx"),
            models.Index(fields=["status"], name="dsi_status_idx"),
        ]

    def __str__(self) -> str:
        return f"Import #{self.pk} for {self.dataset} ({self.status})"

    @property
    def status_tone(self) -> str:
        return {
            ImportStatus.COMPLETED: "ok",
            ImportStatus.PROCESSING: "progress",
            ImportStatus.PENDING: "warn",
            ImportStatus.FAILED: "danger",
        }.get(self.status, "")
