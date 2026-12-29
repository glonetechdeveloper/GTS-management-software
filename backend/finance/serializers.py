from rest_framework import serializers

from .models import MonthlyRevenue, Transaction


class TransactionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    dbId = serializers.IntegerField(source="pk", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    taxTag = serializers.CharField(source="tax_tag", required=False, allow_blank=True, default="General")
    amount = serializers.FloatField(min_value=0)

    class Meta:
        model = Transaction
        fields = [
            "id",
            "dbId",
            "date",
            "type",
            "category",
            "clientId",
            "description",
            "amount",
            "deductible",
            "taxTag",
        ]


class MonthlyRevenueSerializer(serializers.ModelSerializer):
    inflow = serializers.FloatField()
    outflow = serializers.FloatField()

    class Meta:
        model = MonthlyRevenue
        fields = ["month", "inflow", "outflow"]
