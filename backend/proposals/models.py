from django.conf import settings
from django.db import models


class DocumentType(models.TextChoices):
    PROPOSAL = "Proposal", "Proposal"
    CONTRACT = "Contract", "Contract"
    LETTERHEAD = "Letterhead", "Letterhead"


class DocumentStatus(models.TextChoices):
    DRAFT = "Draft", "Draft"
    SENT = "Sent", "Sent"
    VIEWED = "Viewed", "Viewed"
    APPROVED = "Approved", "Approved"
    SIGNED = "Signed", "Signed"
    EXPIRED = "Expired", "Expired"


class ProposalDocument(models.Model):
    code = models.CharField(max_length=40, unique=True, blank=True)
    doc_type = models.CharField(max_length=20, choices=DocumentType.choices, default=DocumentType.PROPOSAL)
    contract_type = models.CharField(max_length=120, blank=True, default="Custom Project Contract")
    title = models.CharField(max_length=255)
    client_id = models.CharField(max_length=64, blank=True, default="")
    client_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True, default="")
    client_email = models.CharField(max_length=200, blank=True, default="")
    client_address = models.CharField(max_length=300, blank=True, default="")
    value = models.DecimalField(max_digits=14, decimal_places=2, default=0, help_text="Stored in selected currency")
    currency = models.CharField(max_length=8, default="NGN")
    payment_terms = models.CharField(max_length=220, blank=True, default="70% upfront, 30% on delivery")
    delivery_timeline = models.CharField(max_length=220, blank=True, default="14 business days from deposit")
    effective_date = models.DateField(null=True, blank=True)
    valid_until = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=DocumentStatus.choices, default=DocumentStatus.DRAFT)
    signature_status = models.CharField(max_length=40, default="Not Sent")
    font_family = models.CharField(max_length=64, default="Times New Roman")
    font_size = models.PositiveSmallIntegerField(default=14)
    scope = models.TextField(blank=True, default="")
    deliverables = models.TextField(blank=True, default="")
    notes = models.TextField(blank=True, default="")
    clauses = models.JSONField(default=list, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="proposal_documents",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]

    def _next_unique_code(self):
        if self.doc_type == DocumentType.CONTRACT:
            prefix = "CNT"
        elif self.doc_type == DocumentType.LETTERHEAD:
            prefix = "LTR"
        else:
            prefix = "PRP"
        num = max(301, 300 + (self.id or 0))
        while ProposalDocument.objects.filter(code=f"{prefix}-{num}").exists():
            num += 1
        return f"{prefix}-{num}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = self._next_unique_code()
            ProposalDocument.objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.code} ({self.doc_type}: {self.title})"


class LetterheadTemplate(models.Model):
    original_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    top_margin_inches = models.FloatField(default=1.65)
    bottom_margin_inches = models.FloatField(default=1.05)
    is_active = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return f"{self.original_name} ({'Active' if self.is_active else 'Archived'})"
