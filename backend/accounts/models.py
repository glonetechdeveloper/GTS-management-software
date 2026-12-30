from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserRole(models.TextChoices):
    SUPER_ADMIN = "Super Admin", "Super Admin"
    MANAGER = "Manager", "Manager"
    TEAM_MEMBER = "Team Member", "Team Member"
    NEW_INTAKE = "New Intake", "New Intake"
    CLIENT = "Client", "Client"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("role", UserRole.SUPER_ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("force_password_reset", False)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, max_length=255)
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=32, choices=UserRole.choices, default=UserRole.TEAM_MEMBER)
    title = models.CharField(max_length=150, blank=True, default="")
    client_id = models.CharField(max_length=64, blank=True, default="")
    initials = models.CharField(max_length=4, blank=True, default="")
    force_password_reset = models.BooleanField(default=False)
    weekly_capacity = models.PositiveIntegerField(default=40)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    objects = UserManager()

    @property
    def status(self):
        if not self.is_active:
            return "Inactive"
        return "Pending Reset" if self.force_password_reset else "Active"

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        if not self.initials and self.name:
            parts = [p for p in self.name.split() if p]
            self.initials = "".join(p[0] for p in parts[:2]).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.email})"


class RolePermission(models.Model):
    role = models.CharField(max_length=32, choices=UserRole.choices, unique=True)
    can_view_finance = models.BooleanField(default=False)
    can_edit_finance = models.BooleanField(default=False)
    can_manage_invoices = models.BooleanField(default=False)
    can_assign_tasks = models.BooleanField(default=False)
    can_assign_to_admins = models.BooleanField(default=False)
    can_approve_deliverables = models.BooleanField(default=False)
    can_edit_crm = models.BooleanField(default=False)
    can_delete_leads = models.BooleanField(default=False)
    can_manage_dam = models.BooleanField(default=False)
    can_create_users = models.BooleanField(default=False)
    can_view_audit_logs = models.BooleanField(default=False)
    can_manage_calendar = models.BooleanField(default=False)

    def as_dict(self):
        return {
            "can_view_finance": self.can_view_finance,
            "can_edit_finance": self.can_edit_finance,
            "can_manage_invoices": self.can_manage_invoices,
            "can_assign_tasks": self.can_assign_tasks,
            "can_assign_to_admins": self.can_assign_to_admins,
            "can_approve_deliverables": self.can_approve_deliverables,
            "can_edit_crm": self.can_edit_crm,
            "can_delete_leads": self.can_delete_leads,
            "can_manage_dam": self.can_manage_dam,
            "can_create_users": self.can_create_users,
            "can_view_audit_logs": self.can_view_audit_logs,
            "can_manage_calendar": self.can_manage_calendar,
        }

    def __str__(self):
        return f"Permissions: {self.role}"


class AuthAuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")
    actor_label = models.CharField(max_length=150)
    action = models.CharField(max_length=100)
    module = models.CharField(max_length=60, default="Auth")
    detail = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.module}] {self.action} by {self.actor_label}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=220)
    message = models.TextField(blank=True, default="")
    module = models.CharField(max_length=60, default="System")
    link = models.CharField(max_length=160, blank=True, default="")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} -> {self.user.email}"
