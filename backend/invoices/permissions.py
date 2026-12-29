from rest_framework.permissions import BasePermission

from accounts.permissions import has_role_permission


class CanManageInvoices(BasePermission):
    def has_permission(self, request, view):
        return has_role_permission(request.user, "can_manage_invoices")
