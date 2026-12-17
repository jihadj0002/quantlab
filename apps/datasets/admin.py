from django.contrib import admin

from apps.datasets.models import (
    DataImport,
    Dataset,
    DatasetColumn,
    DatasetVersion,
    DataSource,
)


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ("name", "provider", "workspace", "created_at")
    list_filter = ("provider", "workspace")
    search_fields = ("name", "description")


class DatasetColumnInline(admin.TabularInline):
    model = DatasetColumn
    extra = 0


@admin.register(DatasetVersion)
class DatasetVersionAdmin(admin.ModelAdmin):
    list_display = ("dataset", "version", "status", "row_count", "column_count", "created_at")
    list_filter = ("status",)
    search_fields = ("dataset__name",)
    inlines = [DatasetColumnInline]


class DatasetVersionInline(admin.TabularInline):
    model = DatasetVersion
    extra = 0
    fields = ("version", "status", "row_count", "column_count")
    readonly_fields = ("version",)
    show_change_link = True


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ("name", "workspace", "dataset_type", "status", "updated_at")
    list_filter = ("dataset_type", "status", "workspace")
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [DatasetVersionInline]


@admin.register(DatasetColumn)
class DatasetColumnAdmin(admin.ModelAdmin):
    list_display = ("name", "version", "data_type", "position", "unit", "timezone")
    list_filter = ("data_type", "missing_policy")
    search_fields = ("name", "version__dataset__name")


@admin.register(DataImport)
class DataImportAdmin(admin.ModelAdmin):
    list_display = (
        "dataset",
        "status",
        "file_format",
        "original_filename",
        "row_count",
        "created_at",
    )
    list_filter = ("status", "file_format")
    search_fields = ("dataset__name", "original_filename")
