import secrets
import string

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from .models import AuthAuditLog, Notification, RolePermission, User, UserRole
from .permissions import CanCreateUsers, CanViewAuditLogs, IsSuperAdmin
from .serializers import (
    AuthAuditLogSerializer,
    ForcePasswordResetSerializer,
    LoginSerializer,
    NotificationSerializer,
    ProvisionUserSerializer,
    RolePermissionSerializer,
    UserSerializer,
)


def log_audit(user, action, detail="", module="Auth"):
    AuthAuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        actor_label=user.name if user and user.is_authenticated else "System",
        action=action,
        module=module,
        detail=detail,
    )


def notify_users(users, title, message="", module="System", link=""):
    objs = [
        Notification(user=u, title=title, message=message, module=module, link=link)
        for u in users
        if u is not None and getattr(u, "is_active", True)
    ]
    if objs:
        Notification.objects.bulk_create(objs)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            msg = serializer.errors.get("non_field_errors", ["Invalid credentials."])[0]
            return Response({"ok": False, "error": str(msg)}, status=status.HTTP_401_UNAUTHORIZED)

        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        log_audit(user, "User Login", f"{user.email} signed in via JWT.")

        return Response(
            {
                "ok": True,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass
        log_audit(request.user, "User Logout", f"{request.user.email} signed out.")
        return Response({"ok": True}, status=status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"ok": True, "user": UserSerializer(request.user).data})


class ForcePasswordResetView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ForcePasswordResetSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        user.set_password(serializer.validated_data["newPassword"])
        user.force_password_reset = False
        user.save(update_fields=["password", "force_password_reset", "updated_at"])
        log_audit(user, "Password Reset", f"{user.email} updated temporary password.")
        return Response({"ok": True, "user": UserSerializer(user).data})


class UsersView(APIView):
    permission_classes = [CanCreateUsers]

    def get(self, request):
        users = User.objects.all().order_by("name")
        return Response({"ok": True, "users": UserSerializer(users, many=True).data})

    def post(self, request):
        serializer = ProvisionUserSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        log_audit(request.user, "Account Provisioned", f"Created {user.email} ({user.role}).", module="Admin")
        return Response({"ok": True, "user": UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class UserDetailView(APIView):
    permission_classes = [IsSuperAdmin]

    def delete(self, request, user_id):
        user = User.objects.filter(id=user_id).first()
        if not user:
            return Response({"ok": False, "error": "Account not found."}, status=status.HTTP_404_NOT_FOUND)
        if user.id == request.user.id:
            return Response(
                {"ok": False, "error": "You cannot delete the Super Admin account you are currently signed in with."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = user.email
        role = user.role
        user.delete()
        log_audit(request.user, "Account Deleted", f"Deleted {email} ({role}).", module="Admin")
        return Response({"ok": True, "deletedId": user_id}, status=status.HTTP_200_OK)


class UserResetView(APIView):
    permission_classes = [IsSuperAdmin]

    def post(self, request, user_id):
        user = User.objects.filter(id=user_id).first()
        if not user:
            return Response({"ok": False, "error": "Account not found."}, status=status.HTTP_404_NOT_FOUND)
        temp_password = str(request.data.get("temporaryPassword") or "").strip()
        if not temp_password:
            digits = "".join(secrets.choice(string.digits) for _ in range(4))
            temp_password = f"Gts{digits}!"
        user.set_password(temp_password)
        user.force_password_reset = True
        user.save(update_fields=["password", "force_password_reset", "updated_at"])
        log_audit(
            request.user,
            "Account Reset",
            f"Reset password for {user.email} and flagged force reset on next login.",
            module="Admin",
        )
        return Response(
            {
                "ok": True,
                "user": UserSerializer(user).data,
                "temporaryPassword": temp_password,
            },
            status=status.HTTP_200_OK,
        )


class UserRoleUpdateView(APIView):
    """Promote or demote a user between the 5 role tiers (Super Admin only)."""

    permission_classes = [IsSuperAdmin]
    TIER_ORDER = [
        UserRole.CLIENT,
        UserRole.NEW_INTAKE,
        UserRole.TEAM_MEMBER,
        UserRole.MANAGER,
        UserRole.SUPER_ADMIN,
    ]

    def patch(self, request, user_id):
        user = User.objects.filter(id=user_id).first()
        if not user:
            return Response({"ok": False, "error": "Account not found."}, status=status.HTTP_404_NOT_FOUND)
        if user.id == request.user.id:
            return Response(
                {"ok": False, "error": "You cannot promote or demote your own active Super Admin account."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_role = str(request.data.get("role") or "").strip()
        mode = str(request.data.get("mode") or "").strip().lower()
        if new_role not in self.TIER_ORDER:
            return Response({"ok": False, "error": "Invalid target role."}, status=status.HTTP_400_BAD_REQUEST)

        current_idx = self.TIER_ORDER.index(user.role) if user.role in self.TIER_ORDER else 0
        target_idx = self.TIER_ORDER.index(new_role)
        if target_idx == current_idx:
            return Response({"ok": False, "error": "User is already in that tier."}, status=status.HTTP_400_BAD_REQUEST)
        if mode == "promote" and target_idx <= current_idx:
            return Response({"ok": False, "error": "Promotion target must be above the current tier."}, status=status.HTTP_400_BAD_REQUEST)
        if mode == "demote" and target_idx >= current_idx:
            return Response({"ok": False, "error": "Demotion target must be below the current tier."}, status=status.HTTP_400_BAD_REQUEST)

        old_role = user.role
        user.role = new_role
        user.is_staff = new_role == UserRole.SUPER_ADMIN
        user.is_superuser = new_role == UserRole.SUPER_ADMIN
        user.save(update_fields=["role", "is_staff", "is_superuser", "updated_at"])

        action_label = "Account Promoted" if target_idx > current_idx else "Account Demoted"
        detail = f"{user.email} changed from {old_role} to {new_role}."
        log_audit(request.user, action_label, detail, module="Admin")
        notify_users([user], action_label, f"Your role was updated from {old_role} to {new_role}.", module="Admin", link="dashboard.html")
        return Response({"ok": True, "user": UserSerializer(user).data}, status=status.HTTP_200_OK)


class RolePermissionsView(APIView):
    permission_classes = [CanCreateUsers]

    def get(self, request):
        rows = RolePermission.objects.all()
        return Response({"ok": True, "permissions": RolePermissionSerializer(rows, many=True).data})

    def patch(self, request):
        role = request.data.get("role")
        perm_key = request.data.get("permission")
        value = request.data.get("value")
        rp = RolePermission.objects.filter(role=role).first()
        if not rp or not hasattr(rp, perm_key) or perm_key == "role":
            return Response({"ok": False, "error": "Invalid role or permission key."}, status=status.HTTP_400_BAD_REQUEST)
        setattr(rp, perm_key, bool(value))
        rp.save()
        log_audit(
            request.user,
            "Permission Updated",
            f"{role}: {perm_key} set to {'Enabled' if value else 'Disabled'}",
            module="Admin",
        )
        return Response({"ok": True, "permission": RolePermissionSerializer(rp).data})


class AuditLogsView(APIView):
    permission_classes = [CanViewAuditLogs]

    def get(self, request):
        logs = AuthAuditLog.objects.all()[:200]
        return Response({"ok": True, "logs": AuthAuditLogSerializer(logs, many=True).data})


class NotificationsListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Notification.objects.filter(user=request.user)[:30]
        unread = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response(
            {
                "ok": True,
                "notifications": NotificationSerializer(qs, many=True).data,
                "unreadCount": unread,
            }
        )


class NotificationsMarkAllReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"ok": True, "unreadCount": 0})


class NotificationMarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, notif_id):
        notif = Notification.objects.filter(pk=notif_id, user=request.user).first()
        if not notif:
            return Response({"ok": False, "error": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)
        notif.is_read = True
        notif.save(update_fields=["is_read"])
        unread = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({"ok": True, "unreadCount": unread})
