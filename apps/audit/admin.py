from django.contrib import admin

from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "workspace", "action", "description")
    list_filter = ("action", "workspace")
    search_fields = ("description", "action", "user__username")
    readonly_fields = (
        "user",
        "workspace",
        "action",
        "description",
        "object_type",
        "object_id",
        "metadata",
        "ip_address",
        "created_at",
    )

    def has_add_permission(self, request):
        return False
