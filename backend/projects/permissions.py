from accounts.models import UserRole
from accounts.permissions import has_role_permission


def can_user_assign_tasks(user):
    """Only users with can_assign_tasks (Super Admin & Manager by default) can assign."""
    return has_role_permission(user, "can_assign_tasks")


def can_user_assign_to_target(actor, target_user):
    """Enforces assignment tier hierarchy:
    - Super Admin (or can_assign_to_admins) can assign to Super Admin, Manager, Team Member, New Intake.
    - Manager can assign to Manager, Team Member, New Intake (NOT Super Admin).
    - Nobody else can assign tasks.
    """
    if not can_user_assign_tasks(actor):
        return False, "Your role does not have permission to assign tasks."
    if target_user is None:
        return True, ""
    if target_user.role == UserRole.CLIENT:
        return False, "Tasks cannot be assigned directly to external Client accounts."
    if target_user.role == UserRole.SUPER_ADMIN and not has_role_permission(actor, "can_assign_to_admins"):
        return False, "Your role cannot assign tasks to a Super Admin."
    return True, ""


def can_user_approve(user):
    return has_role_permission(user, "can_approve_deliverables")
