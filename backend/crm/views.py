from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import log_audit
from .models import Client, ClientNote, Lead
from .permissions import CanManageCRM
from .serializers import ClientNoteSerializer, ClientSerializer, LeadSerializer


class CrmOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "ok": True,
                "leads": LeadSerializer(Lead.objects.all(), many=True).data,
                "clients": ClientSerializer(Client.objects.prefetch_related("notes").all(), many=True).data,
            }
        )


class LeadListCreateView(APIView):
    permission_classes = [CanManageCRM]

    def get(self, request):
        return Response({"ok": True, "leads": LeadSerializer(Lead.objects.all(), many=True).data})

    def post(self, request):
        data = dict(request.data)
        if data.get("followUpDate") in ("", "N/A"):
            data["followUpDate"] = None
        serializer = LeadSerializer(data=data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        lead = serializer.save(owner=serializer.validated_data.get("owner") or request.user.name)
        log_audit(request.user, "Lead Created", f"Added lead {lead.company}.", module="CRM")
        return Response({"ok": True, "lead": LeadSerializer(lead).data}, status=status.HTTP_201_CREATED)


class LeadDetailView(APIView):
    permission_classes = [CanManageCRM]

    def _get(self, code):
        return Lead.objects.filter(code=code).first()

    def patch(self, request, code):
        lead = self._get(code)
        if not lead:
            return Response({"ok": False, "error": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
        data = dict(request.data)
        if data.get("followUpDate") in ("", "N/A"):
            data["followUpDate"] = None
        serializer = LeadSerializer(lead, data=data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        lead = serializer.save()
        log_audit(request.user, "Lead Updated", f"Updated {lead.company} ({lead.stage}).", module="CRM")
        return Response({"ok": True, "lead": LeadSerializer(lead).data})

    def delete(self, request, code):
        lead = self._get(code)
        if not lead:
            return Response({"ok": False, "error": "Lead not found."}, status=status.HTTP_404_NOT_FOUND)
        company = lead.company
        lead.delete()
        log_audit(request.user, "Lead Deleted", f"Deleted lead {company} ({code}).", module="CRM")
        return Response({"ok": True, "deletedId": code})


class ClientListCreateView(APIView):
    permission_classes = [CanManageCRM]

    def get(self, request):
        clients = Client.objects.prefetch_related("notes").all()
        return Response({"ok": True, "clients": ClientSerializer(clients, many=True).data})

    def post(self, request):
        serializer = ClientSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        client = serializer.save()
        log_audit(request.user, "Client Created", f"Added client {client.name}.", module="CRM")
        return Response({"ok": True, "client": ClientSerializer(client).data}, status=status.HTTP_201_CREATED)


class ClientDetailView(APIView):
    permission_classes = [CanManageCRM]

    def patch(self, request, code):
        client = Client.objects.filter(code=code).first()
        if not client:
            return Response({"ok": False, "error": "Client not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ClientSerializer(client, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        client = serializer.save()
        log_audit(request.user, "Client Updated", f"Updated client {client.name}.", module="CRM")
        return Response({"ok": True, "client": ClientSerializer(client).data})

    def delete(self, request, code):
        client = Client.objects.filter(code=code).first()
        if not client:
            return Response({"ok": False, "error": "Client not found."}, status=status.HTTP_404_NOT_FOUND)
        name = client.name
        client.delete()
        log_audit(request.user, "Client Deleted", f"Deleted client {name} ({code}).", module="CRM")
        return Response({"ok": True, "deletedId": code})


class ClientNoteCreateView(APIView):
    permission_classes = [CanManageCRM]

    def post(self, request, code):
        client = Client.objects.filter(code=code).first()
        if not client:
            return Response({"ok": False, "error": "Client not found."}, status=status.HTTP_404_NOT_FOUND)
        text = str(request.data.get("text") or "").strip()
        if not text:
            return Response({"ok": False, "error": "Note text is required."}, status=status.HTTP_400_BAD_REQUEST)
        note = ClientNote.objects.create(client=client, author=request.user.name, text=text)
        log_audit(request.user, "Client Note Added", f"Added note on {client.name}.", module="CRM")
        return Response({"ok": True, "note": ClientNoteSerializer(note).data}, status=status.HTTP_201_CREATED)
