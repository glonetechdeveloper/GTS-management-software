from rest_framework import serializers

from .models import Client, ClientNote, Lead


class ClientNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientNote
        fields = ["id", "date", "author", "text"]


class ClientSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    retainerAmount = serializers.FloatField(source="retainer_amount", min_value=0, default=0)
    billingCycle = serializers.CharField(source="billing_cycle", required=False, default="Monthly")
    renewalDate = serializers.DateField(source="renewal_date", required=False, allow_null=True)
    socialHandles = serializers.CharField(source="social_handles", required=False, allow_blank=True, default="")
    brandKitUrl = serializers.CharField(source="brand_kit_url", required=False, allow_blank=True, default="")
    notes = ClientNoteSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "contact",
            "email",
            "phone",
            "retainerAmount",
            "billingCycle",
            "renewalDate",
            "status",
            "socialHandles",
            "brandKitUrl",
            "notes",
        ]


class LeadSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    value = serializers.FloatField(min_value=0, default=0)
    followUpDate = serializers.DateField(source="follow_up_date", required=False, allow_null=True)

    class Meta:
        model = Lead
        fields = [
            "id",
            "company",
            "contact",
            "email",
            "source",
            "stage",
            "value",
            "followUpDate",
            "owner",
        ]
