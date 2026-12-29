from rest_framework.permissions import BasePermission

from accounts.permissions import has_role_permission


class CanViewOrEditFinance(BasePermission):
    """Read requires can_view_finance; write requires can_edit_finance."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return has_role_permission(request.user, "can_view_finance")
        return has_role_permission(request.user, "can_edit_finance")
