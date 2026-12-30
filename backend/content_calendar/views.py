from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import RolePermission, User, UserRole
from accounts.views import log_audit, notify_users
from crm.models import Client

from .models import ContentItem
from .serializers import ContentItemSerializer


def user_can_manage_calendar(user):
    if user.role == UserRole.SUPER_ADMIN:
        return True
    if user.role == UserRole.CLIENT:
        return False
    rp = RolePermission.objects.filter(role=user.role).first()
    return bool(rp and rp.can_manage_calendar)


class ContentCalendarListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role == UserRole.CLIENT:
            return Response(
                {"ok": False, "error": "Clients do not have access to the internal contents calendar."},
                status=status.HTTP_403_FORBIDDEN,
            )

        items = ContentItem.objects.select_related("assignee", "created_by").all()
        staff = [
            {"id": u.id, "name": u.name, "role": u.role}
            for u in User.objects.filter(is_active=True).exclude(role=UserRole.CLIENT).order_by("name")
        ]
        clients = [{"id": c.code, "name": c.name} for c in Client.objects.all().order_by("name")]
        return Response(
            {
                "ok": True,
                "items": ContentItemSerializer(items, many=True).data,
                "canManage": user_can_manage_calendar(user),
                "staff": staff,
                "clients": clients,
            }
        )

    def post(self, request):
        user = request.user
        if not user_can_manage_calendar(user):
            return Response(
                {"ok": False, "error": "You do not have permission to add calendar items."},
                status=status.HTTP_403_FORBIDDEN,
            )

        data = request.data.copy()
        if data.get("clientId") and not data.get("clientName"):
            c = Client.objects.filter(code=data.get("clientId")).first()
            if c:
                data["clientName"] = c.name

        serializer = ContentItemSerializer(data=data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        item = serializer.save(created_by=user)
        log_audit(user, "Calendar Event Created", f"Scheduled {item.code}: {item.title} ({item.platform}).", module="Calendar")
        if item.assignee and item.assignee.id != user.id:
            notify_users(
                [item.assignee],
                "Content Assigned",
                f"{user.name} assigned {item.platform} content '{item.title}' for {item.publish_date}.",
                module="Calendar",
                link="calendar.html",
            )
        return Response({"ok": True, "item": ContentItemSerializer(item).data}, status=status.HTTP_201_CREATED)


class ContentCalendarDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, code):
        user = request.user
        if not user_can_manage_calendar(user):
            return Response(
                {"ok": False, "error": "You do not have permission to edit calendar items."},
                status=status.HTTP_403_FORBIDDEN,
            )

        item = ContentItem.objects.filter(code=code).first()
        if not item:
            return Response({"ok": False, "error": "Calendar item not found."}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        if data.get("clientId"):
            c = Client.objects.filter(code=data.get("clientId")).first()
            if c:
                data["clientName"] = c.name

        serializer = ContentItemSerializer(item, data=data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        prev_assignee = item.assignee_id
        item = serializer.save()
        log_audit(user, "Calendar Event Updated", f"Updated {item.code}: {item.title}.", module="Calendar")
        if item.assignee and item.assignee_id != prev_assignee and item.assignee_id != user.id:
            notify_users(
                [item.assignee],
                "Content Assigned",
                f"{user.name} assigned {item.platform} content '{item.title}' for {item.publish_date}.",
                module="Calendar",
                link="calendar.html",
            )
        return Response({"ok": True, "item": ContentItemSerializer(item).data})

    def delete(self, request, code):
        user = request.user
        if not user_can_manage_calendar(user):
            return Response(
                {"ok": False, "error": "You do not have permission to delete calendar items."},
                status=status.HTTP_403_FORBIDDEN,
            )

        item = ContentItem.objects.filter(code=code).first()
        if not item:
            return Response({"ok": False, "error": "Calendar item not found."}, status=status.HTTP_404_NOT_FOUND)

        title = item.title
        item.delete()
        log_audit(user, "Calendar Event Deleted", f"Deleted {code}: {title}.", module="Calendar")
        return Response({"ok": True, "deletedId": code})
