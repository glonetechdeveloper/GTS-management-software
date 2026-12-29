from rest_framework.permissions import BasePermission

from accounts.permissions import has_role_permission


class CanManageCRM(BasePermission):
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return bool(request.user and request.user.is_authenticated)
        if request.method == "DELETE":
            return has_role_permission(request.user, "can_delete_leads")
        return has_role_permission(request.user, "can_edit_crm")
