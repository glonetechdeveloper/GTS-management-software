from rest_framework.permissions import BasePermission

from .models import RolePermission, UserRole


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == UserRole.SUPER_ADMIN or request.user.is_superuser)
        )


def has_role_permission(user, perm_key):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.role == UserRole.SUPER_ADMIN:
        return True
    rp = RolePermission.objects.filter(role=user.role).first()
    if not rp:
        return False
    return bool(getattr(rp, perm_key, False))


class CanCreateUsers(BasePermission):
    def has_permission(self, request, view):
        return has_role_permission(request.user, "can_create_users")


class CanViewAuditLogs(BasePermission):
    def has_permission(self, request, view):
        return has_role_permission(request.user, "can_view_audit_logs")
