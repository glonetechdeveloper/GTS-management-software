from rest_framework import serializers

from .models import LetterheadTemplate, ProposalDocument


class ProposalDocumentSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    docType = serializers.CharField(source="doc_type", required=False, default="Proposal")
    contractType = serializers.CharField(source="contract_type", required=False, allow_blank=True, default="Custom Project Contract")
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    clientName = serializers.CharField(source="client_name")
    contactPerson = serializers.CharField(source="contact_person", required=False, allow_blank=True, default="")
    clientEmail = serializers.CharField(source="client_email", required=False, allow_blank=True, default="")
    clientAddress = serializers.CharField(source="client_address", required=False, allow_blank=True, default="")
    value = serializers.FloatField(min_value=0, default=0)
    paymentTerms = serializers.CharField(source="payment_terms", required=False, allow_blank=True, default="70% upfront, 30% on delivery")
    deliveryTimeline = serializers.CharField(source="delivery_timeline", required=False, allow_blank=True, default="14 business days from deposit")
    effectiveDate = serializers.DateField(source="effective_date", required=False, allow_null=True)
    validUntil = serializers.DateField(source="valid_until", required=False, allow_null=True)
    signatureStatus = serializers.CharField(source="signature_status", required=False, default="Not Sent")
    fontFamily = serializers.CharField(source="font_family", required=False, default="Times New Roman")
    fontSize = serializers.IntegerField(source="font_size", min_value=10, max_value=22, default=14)
    updatedDate = serializers.DateTimeField(source="updated_at", format="%Y-%m-%d", read_only=True)

    class Meta:
        model = ProposalDocument
        fields = [
            "id",
            "docType",
            "contractType",
            "title",
            "clientId",
            "clientName",
            "contactPerson",
            "clientEmail",
            "clientAddress",
            "value",
            "currency",
            "paymentTerms",
            "deliveryTimeline",
            "effectiveDate",
            "validUntil",
            "status",
            "signatureStatus",
            "fontFamily",
            "fontSize",
            "scope",
            "deliverables",
            "notes",
            "clauses",
            "updatedDate",
        ]


class LetterheadTemplateSerializer(serializers.ModelSerializer):
    originalName = serializers.CharField(source="original_name")
    topMarginInches = serializers.FloatField(source="top_margin_inches")
    bottomMarginInches = serializers.FloatField(source="bottom_margin_inches")
    uploadedAt = serializers.DateTimeField(source="uploaded_at", format="%Y-%m-%d %H:%M")

    class Meta:
        model = LetterheadTemplate
        fields = ["id", "originalName", "topMarginInches", "bottomMarginInches", "uploadedAt"]
