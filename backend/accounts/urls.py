from django.urls import path

from .views import (
    AuditLogsView,
    ForcePasswordResetView,
    LoginView,
    LogoutView,
    MeView,
    NotificationMarkReadView,
    NotificationsListView,
    NotificationsMarkAllReadView,
    RefreshView,
    RolePermissionsView,
    UserDetailView,
    UserResetView,
    UserRoleUpdateView,
    UsersView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", RefreshView.as_view(), name="auth-refresh"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("reset-password/", ForcePasswordResetView.as_view(), name="auth-reset-password"),
    path("users/", UsersView.as_view(), name="auth-users"),
    path("users/<int:user_id>/", UserDetailView.as_view(), name="auth-user-detail"),
    path("users/<int:user_id>/reset/", UserResetView.as_view(), name="auth-user-reset"),
    path("users/<int:user_id>/role/", UserRoleUpdateView.as_view(), name="auth-user-role"),
    path("permissions/", RolePermissionsView.as_view(), name="auth-permissions"),
    path("audit-logs/", AuditLogsView.as_view(), name="auth-audit-logs"),
    path("notifications/", NotificationsListView.as_view(), name="auth-notifications"),
    path("notifications/mark-read/", NotificationsMarkAllReadView.as_view(), name="auth-notifications-mark-read"),
    path("notifications/<int:notif_id>/read/", NotificationMarkReadView.as_view(), name="auth-notification-read"),
]
