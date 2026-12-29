from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import AuthAuditLog, RolePermission, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "name", "role", "force_password_reset", "is_active")
    list_filter = ("role", "force_password_reset", "is_active")
    search_fields = ("email", "name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("name", "title", "role", "client_id", "initials", "weekly_capacity")}),
        ("Security", {"fields": ("force_password_reset", "is_active", "is_staff", "is_superuser")}),
        ("Permissions", {"fields": ("groups", "user_permissions")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "name", "role", "password1", "password2", "force_password_reset"),
            },
        ),
    )


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = (
        "role",
        "can_view_finance",
        "can_edit_finance",
        "can_manage_invoices",
        "can_assign_tasks",
        "can_create_users",
    )


@admin.register(AuthAuditLog)
class AuthAuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor_label", "module", "action")
    list_filter = ("module", "action")
    search_fields = ("actor_label", "detail")
