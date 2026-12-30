from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import AuthAuditLog, Notification, RolePermission, User, UserRole


class UserSerializer(serializers.ModelSerializer):
    status = serializers.ReadOnlyField()
    forceReset = serializers.BooleanField(source="force_password_reset", read_only=True)
    clientId = serializers.CharField(source="client_id", read_only=True)
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "name",
            "email",
            "role",
            "title",
            "clientId",
            "initials",
            "status",
            "forceReset",
            "weekly_capacity",
            "permissions",
        ]

    def get_permissions(self, obj):
        perm = RolePermission.objects.filter(role=obj.role).first()
        return perm.as_dict() if perm else {}


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password", "")
        user = authenticate(request=self.context.get("request"), username=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email address or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account is inactive. Contact an administrator.")
        attrs["user"] = user
        return attrs


class ForcePasswordResetSerializer(serializers.Serializer):
    currentPassword = serializers.CharField(write_only=True)
    newPassword = serializers.CharField(write_only=True)
    confirmPassword = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["currentPassword"]):
            raise serializers.ValidationError({"currentPassword": "Current temporary password is incorrect."})
        if attrs["newPassword"] != attrs["confirmPassword"]:
            raise serializers.ValidationError({"confirmPassword": "New password and confirmation do not match."})
        validate_password(attrs["newPassword"], user=user)
        return attrs


class ProvisionUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    forceReset = serializers.BooleanField(source="force_password_reset", default=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")

    class Meta:
        model = User
        fields = ["name", "email", "role", "title", "password", "forceReset", "clientId"]

    def validate_email(self, value):
        normalized = value.strip().lower()
        if User.objects.filter(email=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate_role(self, value):
        if value not in UserRole.values:
            raise serializers.ValidationError("Invalid role.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class RolePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RolePermission
        fields = [
            "role",
            "can_view_finance",
            "can_edit_finance",
            "can_manage_invoices",
            "can_assign_tasks",
            "can_assign_to_admins",
            "can_approve_deliverables",
            "can_edit_crm",
            "can_delete_leads",
            "can_manage_dam",
            "can_create_users",
            "can_view_audit_logs",
            "can_manage_calendar",
        ]


class AuthAuditLogSerializer(serializers.ModelSerializer):
    timestamp = serializers.DateTimeField(source="created_at", format="%Y-%m-%d %H:%M")
    user = serializers.CharField(source="actor_label")

    class Meta:
        model = AuthAuditLog
        fields = ["id", "timestamp", "user", "action", "module", "detail"]


class NotificationSerializer(serializers.ModelSerializer):
    read = serializers.BooleanField(source="is_read")
    time = serializers.DateTimeField(source="created_at", format="%b %d, %H:%M")

    class Meta:
        model = Notification
        fields = ["id", "title", "message", "module", "link", "read", "time"]
