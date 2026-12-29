from django.core.management.base import BaseCommand

from accounts.models import RolePermission, User, UserRole

DEFAULT_PERMISSIONS = {
    UserRole.SUPER_ADMIN: {
        "can_view_finance": True,
        "can_edit_finance": True,
        "can_manage_invoices": True,
        "can_assign_tasks": True,
        "can_assign_to_admins": True,
        "can_approve_deliverables": True,
        "can_edit_crm": True,
        "can_delete_leads": True,
        "can_manage_dam": True,
        "can_create_users": True,
        "can_view_audit_logs": True,
    },
    UserRole.MANAGER: {
        "can_view_finance": True,
        "can_edit_finance": False,
        "can_manage_invoices": True,
        "can_assign_tasks": True,
        "can_assign_to_admins": False,
        "can_approve_deliverables": True,
        "can_edit_crm": True,
        "can_delete_leads": False,
        "can_manage_dam": True,
        "can_create_users": False,
        "can_view_audit_logs": False,
    },
    UserRole.TEAM_MEMBER: {
        "can_view_finance": False,
        "can_edit_finance": False,
        "can_manage_invoices": False,
        "can_assign_tasks": False,
        "can_approve_deliverables": False,
        "can_edit_crm": False,
        "can_delete_leads": False,
        "can_manage_dam": True,
        "can_create_users": False,
        "can_view_audit_logs": False,
    },
    UserRole.NEW_INTAKE: {
        "can_view_finance": False,
        "can_edit_finance": False,
        "can_manage_invoices": False,
        "can_assign_tasks": False,
        "can_approve_deliverables": False,
        "can_edit_crm": True,
        "can_delete_leads": False,
        "can_manage_dam": False,
        "can_create_users": False,
        "can_view_audit_logs": False,
    },
    UserRole.CLIENT: {
        "can_view_finance": False,
        "can_edit_finance": False,
        "can_manage_invoices": False,
        "can_assign_tasks": False,
        "can_approve_deliverables": False,
        "can_edit_crm": False,
        "can_delete_leads": False,
        "can_manage_dam": False,
        "can_create_users": False,
        "can_view_audit_logs": False,
    },
}

DEMO_USERS = [
    {
        "email": "admin@glonetech.agency",
        "name": "Daniel Okafor",
        "role": UserRole.SUPER_ADMIN,
        "title": "Agency Director",
        "password": "Password123!",
        "force_password_reset": False,
        "is_staff": True,
        "is_superuser": True,
        "weekly_capacity": 40,
    },
    {
        "email": "manager@glonetech.agency",
        "name": "Amara Mensah",
        "role": UserRole.MANAGER,
        "title": "Creative Producer",
        "password": "Password123!",
        "force_password_reset": False,
        "weekly_capacity": 40,
    },
    {
        "email": "member@glonetech.agency",
        "name": "Tunde Adeyemi",
        "role": UserRole.TEAM_MEMBER,
        "title": "Senior Video Editor",
        "password": "Password123!",
        "force_password_reset": False,
        "weekly_capacity": 40,
    },
    {
        "email": "chloe@glonetech.agency",
        "name": "Chloe Bennett",
        "role": UserRole.TEAM_MEMBER,
        "title": "Brand Designer",
        "password": "Password123!",
        "force_password_reset": False,
        "weekly_capacity": 35,
    },
    {
        "email": "intake@glonetech.agency",
        "name": "Samuel Park",
        "role": UserRole.NEW_INTAKE,
        "title": "Account Coordinator",
        "password": "TempPass2026!",
        "force_password_reset": True,
        "weekly_capacity": 35,
    },
    {
        "email": "client@northstarcoffee.co",
        "name": "Rachel Alvarez",
        "role": UserRole.CLIENT,
        "title": "Marketing Director, Northstar Coffee",
        "client_id": "CLI-01",
        "password": "Password123!",
        "force_password_reset": False,
        "weekly_capacity": 0,
    },
]


class Command(BaseCommand):
    help = "Seed default role permissions and demo Glonetech Solutions accounts."

    def handle(self, *args, **options):
        for role, perms in DEFAULT_PERMISSIONS.items():
            RolePermission.objects.update_or_create(role=role, defaults=perms)
        self.stdout.write(self.style.SUCCESS("Seeded RolePermission matrix."))

        created_count = 0
        for item in DEMO_USERS:
            data = dict(item)
            email = data.pop("email")
            password = data.pop("password")
            user, created = User.objects.get_or_create(email=email, defaults=data)
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
                created_count += 1
        self.stdout.write(
            self.style.SUCCESS(f"Seed complete: {created_count} new user(s) created, {len(DEMO_USERS) - created_count} already existed.")
        )
