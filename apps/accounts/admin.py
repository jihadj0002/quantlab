from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import User


@admin.register(User)
class QuantLabUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("QuantLab", {"fields": ("display_name",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("QuantLab", {"fields": ("display_name", "email")}),)
    list_display = ("username", "email", "display_name", "is_staff", "is_active")
