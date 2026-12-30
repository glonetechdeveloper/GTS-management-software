from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User, UserRole
from accounts.views import log_audit, notify_users
from crm.models import Client
from dam.models import Asset
from dam.serializers import AssetSerializer
from invoices.models import Invoice
from invoices.serializers import InvoiceSerializer
from projects.models import Task, TaskComment
from projects.serializers import TaskSerializer


def resolve_client_for_request(request):
    user = request.user
    if user.role == UserRole.CLIENT:
        if user.client_id:
            c = Client.objects.filter(code=user.client_id).first()
            if c:
                return c
        c = Client.objects.filter(email__iexact=user.email).first()
        return c

    # Internal staff (Super Admin / Manager) may preview a specific client via ?clientId=
    cid = (request.query_params.get("clientId") or "").strip()
    if cid:
        return Client.objects.filter(code=cid).first()
    return Client.objects.first()


class PortalOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        client = resolve_client_for_request(request)

        if not client:
            return Response(
                {
                    "ok": True,
                    "client": None,
                    "availableClients": list(Client.objects.values("code", "name")) if user.role != UserRole.CLIENT else [],
                    "deliverables": [],
                    "assets": [],
                    "invoices": [],
                }
            )

        deliverables = (
            Task.objects.filter(client_id=client.code, status__in=["Client Review", "Approved"])
            .select_related("assignee", "assigned_by")
            .prefetch_related("subtasks", "links", "comments")
        )
        assets = Asset.objects.filter(client_id=client.code)
        invoices = Invoice.objects.filter(
            Q(client_id=client.code) | Q(client_name__iexact=client.name)
        ).prefetch_related("items")

        return Response(
            {
                "ok": True,
                "client": {
                    "id": client.code,
                    "name": client.name,
                    "contact": client.contact,
                    "email": client.email,
                },
                "availableClients": (
                    [{"id": c.code, "name": c.name} for c in Client.objects.all()]
                    if user.role != UserRole.CLIENT
                    else []
                ),
                "deliverables": TaskSerializer(deliverables, many=True).data,
                "assets": AssetSerializer(assets, many=True).data,
                "invoices": InvoiceSerializer(invoices, many=True).data,
            }
        )


class PortalDeliverableRespondView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        user = request.user
        client = resolve_client_for_request(request)
        task = Task.objects.filter(code=code).first()
        if not task:
            return Response({"ok": False, "error": "Deliverable not found."}, status=status.HTTP_404_NOT_FOUND)

        if user.role == UserRole.CLIENT and (not client or task.client_id != client.code):
            return Response({"ok": False, "error": "You do not have access to this deliverable."}, status=status.HTTP_403_FORBIDDEN)

        action = str(request.data.get("action") or "").strip().lower()
        comment_text = str(request.data.get("comment") or "").strip()

        if action == "approve":
            task.status = "Approved"
            task.save(update_fields=["status", "updated_at"])
            label = "Deliverable Approved"
            msg = f"{user.name} approved {task.code} ({task.title})."
            if comment_text:
                TaskComment.objects.create(task=task, author=user.name, text=f"[Client Approved] {comment_text}")
        elif action == "revisions":
            task.status = "In Progress"
            task.revisions = (task.revisions or 0) + 1
            task.save(update_fields=["status", "revisions", "updated_at"])
            label = "Revisions Requested"
            msg = f"{user.name} requested revisions on {task.code} ({task.title})."
            if comment_text:
                TaskComment.objects.create(task=task, author=user.name, text=f"[Revision Request] {comment_text}")
        else:
            return Response({"ok": False, "error": "Invalid action. Use 'approve' or 'revisions'."}, status=status.HTTP_400_BAD_REQUEST)

        log_audit(user, label, msg, module="Portal")

        # Notify assignee + Super Admins / Managers
        recipients = list(User.objects.filter(role__in=[UserRole.SUPER_ADMIN, UserRole.MANAGER], is_active=True))
        if task.assignee and task.assignee not in recipients:
            recipients.append(task.assignee)
        notify_users(recipients, label, msg, module="Portal", link="projects.html")

        return Response({"ok": True, "task": TaskSerializer(task).data})
