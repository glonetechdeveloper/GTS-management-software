from rest_framework import serializers

from .models import Invoice, InvoiceItem, RecurringSchedule, ReminderLog, ReminderSetting


class InvoiceItemSerializer(serializers.ModelSerializer):
    title = serializers.CharField(required=False, allow_blank=True, default="")
    description = serializers.CharField(required=False, allow_blank=True, default="")
    qty = serializers.FloatField(min_value=0)
    rate = serializers.FloatField(min_value=0)

    class Meta:
        model = InvoiceItem
        fields = ["id", "title", "description", "qty", "rate"]


class InvoiceSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    clientName = serializers.CharField(source="client_name")
    contactPerson = serializers.CharField(source="contact_person", required=False, allow_blank=True, default="")
    issueDate = serializers.DateField(source="issue_date")
    dueDate = serializers.DateField(source="due_date", required=False, allow_null=True)
    paymentTerms = serializers.CharField(source="payment_terms", required=False, allow_blank=True, default="70% upfront, 30% on delivery")
    taxRate = serializers.FloatField(source="tax_rate", min_value=0, default=7.5)
    discount = serializers.FloatField(min_value=0, default=0)
    bankName = serializers.CharField(source="bank_name", required=False, allow_blank=True, default="GTBank")
    accountName = serializers.CharField(source="account_name", required=False, allow_blank=True, default="SAKA OLADIPUPO TEMILADE")
    accountNumber = serializers.CharField(source="account_number", required=False, allow_blank=True, default="0933264673")
    items = InvoiceItemSerializer(many=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "clientId",
            "clientName",
            "contactPerson",
            "project",
            "issueDate",
            "dueDate",
            "paymentTerms",
            "currency",
            "status",
            "taxRate",
            "discount",
            "bankName",
            "accountName",
            "accountNumber",
            "notes",
            "items",
        ]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        invoice = Invoice.objects.create(**validated_data)
        for item in items_data:
            InvoiceItem.objects.create(invoice=invoice, **item)
        return invoice

    def update(self, instance, validated_data):
        items_data = validated_data.pop("items", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if items_data is not None:
            instance.items.all().delete()
            for item in items_data:
                InvoiceItem.objects.create(invoice=instance, **item)
        return instance


class RecurringScheduleSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    clientName = serializers.CharField(source="client_name")
    nextRunDate = serializers.DateField(source="next_run_date")
    amount = serializers.FloatField(min_value=0)

    class Meta:
        model = RecurringSchedule
        fields = ["id", "clientId", "clientName", "amount", "currency", "frequency", "nextRunDate", "active"]


class ReminderSettingSerializer(serializers.ModelSerializer):
    threeDaysBefore = serializers.BooleanField(source="three_days_before")
    onDueDate = serializers.BooleanField(source="on_due_date")
    sevenDaysOverdue = serializers.BooleanField(source="seven_days_overdue")

    class Meta:
        model = ReminderSetting
        fields = ["threeDaysBefore", "onDueDate", "sevenDaysOverdue"]


class ReminderLogSerializer(serializers.ModelSerializer):
    invoiceId = serializers.CharField(source="invoice_id")

    class Meta:
        model = ReminderLog
        fields = ["id", "date", "invoiceId", "rule", "status"]
