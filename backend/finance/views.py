from collections import defaultdict
from datetime import date

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import log_audit
from .models import MonthlyRevenue, Transaction
from .permissions import CanViewOrEditFinance
from .serializers import MonthlyRevenueSerializer, TransactionSerializer


def compute_monthly_revenue():
    """Aggregate real Inflow and Outflow per calendar month directly from Transaction rows."""
    buckets = defaultdict(lambda: {"inflow": 0.0, "outflow": 0.0})
    for txn in Transaction.objects.all():
        key = (txn.date.year, txn.date.month)
        if txn.type == "Inflow":
            buckets[key]["inflow"] += float(txn.amount or 0)
        else:
            buckets[key]["outflow"] += float(txn.amount or 0)

    if buckets:
        rows = []
        for year, month in sorted(buckets.keys()):
            label = date(year, month, 1).strftime("%b %Y")
            rows.append(
                {
                    "month": label,
                    "inflow": round(buckets[(year, month)]["inflow"], 2),
                    "outflow": round(buckets[(year, month)]["outflow"], 2),
                }
            )
        return rows

    # Fallback only if manual MonthlyRevenue records exist
    return MonthlyRevenueSerializer(MonthlyRevenue.objects.all(), many=True).data


class TransactionListCreateView(APIView):
    permission_classes = [CanViewOrEditFinance]

    def get(self, request):
        qs = Transaction.objects.all()
        txn_type = request.query_params.get("type")
        category = request.query_params.get("category")
        deductible = request.query_params.get("deductible")
        search = request.query_params.get("search")

        if txn_type in ("Inflow", "Outflow"):
            qs = qs.filter(type=txn_type)
        if category:
            qs = qs.filter(category=category)
        if deductible == "true":
            qs = qs.filter(deductible=True)
        if search:
            qs = qs.filter(description__icontains=search)

        return Response(
            {
                "ok": True,
                "transactions": TransactionSerializer(qs, many=True).data,
                "monthlyRevenue": compute_monthly_revenue(),
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = TransactionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        txn = serializer.save(created_by=request.user)
        log_audit(
            request.user,
            "Transaction Added",
            f"Logged {txn.code} ({txn.type}: {txn.description}, ${txn.amount}).",
            module="Finance",
        )
        return Response({"ok": True, "transaction": TransactionSerializer(txn).data}, status=status.HTTP_201_CREATED)


class TransactionDetailView(APIView):
    permission_classes = [CanViewOrEditFinance]

    def _get_object(self, code_or_id):
        txn = Transaction.objects.filter(code=code_or_id).first()
        if not txn and str(code_or_id).isdigit():
            txn = Transaction.objects.filter(pk=int(code_or_id)).first()
        return txn

    def patch(self, request, code_or_id):
        txn = self._get_object(code_or_id)
        if not txn:
            return Response({"ok": False, "error": "Transaction not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = TransactionSerializer(txn, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        txn = serializer.save()
        log_audit(request.user, "Transaction Updated", f"Updated {txn.code}.", module="Finance")
        return Response({"ok": True, "transaction": TransactionSerializer(txn).data}, status=status.HTTP_200_OK)

    def delete(self, request, code_or_id):
        txn = self._get_object(code_or_id)
        if not txn:
            return Response({"ok": False, "error": "Transaction not found."}, status=status.HTTP_404_NOT_FOUND)
        code = txn.code
        txn.delete()
        log_audit(request.user, "Transaction Deleted", f"Removed {code}.", module="Finance")
        return Response({"ok": True, "deletedId": code}, status=status.HTTP_200_OK)


class MonthlyRevenueClearView(APIView):
    permission_classes = [CanViewOrEditFinance]

    def delete(self, request):
        count, _ = MonthlyRevenue.objects.all().delete()
        log_audit(request.user, "Monthly Revenue Cleared", f"Cleared {count} monthly revenue rows.", module="Finance")
        return Response({"ok": True, "deletedCount": count}, status=status.HTTP_200_OK)
