from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import log_audit
from .models import Invoice, RecurringSchedule, ReminderLog, ReminderSetting
from .permissions import CanManageInvoices
from .serializers import (
    InvoiceSerializer,
    RecurringScheduleSerializer,
    ReminderLogSerializer,
    ReminderSettingSerializer,
)


def get_reminder_settings_obj():
    obj, _ = ReminderSetting.objects.get_or_create(pk=1)
    return obj


class InvoiceListCreateView(APIView):
    permission_classes = [CanManageInvoices]

    def get(self, request):
        status_filter = request.query_params.get("status")
        qs = Invoice.objects.prefetch_related("items").all()
        if status_filter and status_filter != "All":
            qs = qs.filter(status=status_filter)
        return Response(
            {
                "ok": True,
                "invoices": InvoiceSerializer(qs, many=True).data,
                "recurringSchedules": RecurringScheduleSerializer(RecurringSchedule.objects.all(), many=True).data,
                "reminderSettings": ReminderSettingSerializer(get_reminder_settings_obj()).data,
                "reminderLog": ReminderLogSerializer(ReminderLog.objects.all()[:50], many=True).data,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = InvoiceSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        inv = serializer.save(created_by=request.user)
        log_audit(request.user, "Invoice Created", f"Created {inv.code} for {inv.client_name}.", module="Invoices")
        return Response({"ok": True, "invoice": InvoiceSerializer(inv).data}, status=status.HTTP_201_CREATED)


class InvoiceDetailView(APIView):
    permission_classes = [CanManageInvoices]

    def _get(self, code):
        return Invoice.objects.prefetch_related("items").filter(code=code).first()

    def patch(self, request, code):
        inv = self._get(code)
        if not inv:
            return Response({"ok": False, "error": "Invoice not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = InvoiceSerializer(inv, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        inv = serializer.save()
        log_audit(request.user, "Invoice Updated", f"Updated {inv.code} ({inv.status}).", module="Invoices")
        return Response({"ok": True, "invoice": InvoiceSerializer(inv).data})

    def delete(self, request, code):
        inv = self._get(code)
        if not inv:
            return Response({"ok": False, "error": "Invoice not found."}, status=status.HTTP_404_NOT_FOUND)
        inv_code = inv.code
        inv.delete()
        log_audit(request.user, "Invoice Deleted", f"Deleted {inv_code}.", module="Invoices")
        return Response({"ok": True, "deletedId": inv_code})


class RecurringToggleView(APIView):
    permission_classes = [CanManageInvoices]

    def patch(self, request, code):
        rec = RecurringSchedule.objects.filter(code=code).first()
        if not rec:
            return Response({"ok": False, "error": "Schedule not found."}, status=status.HTTP_404_NOT_FOUND)
        if "active" in request.data:
            rec.active = bool(request.data["active"])
            rec.save(update_fields=["active"])
        return Response({"ok": True, "schedule": RecurringScheduleSerializer(rec).data})


class ReminderSettingsView(APIView):
    permission_classes = [CanManageInvoices]

    def patch(self, request):
        obj = get_reminder_settings_obj()
        serializer = ReminderSettingSerializer(obj, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response({"ok": True, "reminderSettings": serializer.data})
