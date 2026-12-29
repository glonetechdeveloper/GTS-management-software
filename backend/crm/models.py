from django.db import models


class LeadStage(models.TextChoices):
    LEAD = "Lead", "Lead"
    CONTACTED = "Contacted", "Contacted"
    PROPOSAL_SENT = "Proposal Sent", "Proposal Sent"
    NEGOTIATION = "Negotiation", "Negotiation"
    CLOSED_WON = "Closed-Won", "Closed-Won"
    CLOSED_LOST = "Closed-Lost", "Closed-Lost"


class Client(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    name = models.CharField(max_length=200)
    contact = models.CharField(max_length=150)
    email = models.EmailField(max_length=255)
    phone = models.CharField(max_length=60, blank=True, default="")
    retainer_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0, help_text="Stored in base USD")
    billing_cycle = models.CharField(max_length=40, default="Monthly")
    renewal_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=40, default="Active")
    social_handles = models.CharField(max_length=160, blank=True, default="")
    brand_kit_url = models.URLField(max_length=400, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"CLI-{self.id:02d}"
            super().save(update_fields=["code"])

    def __str__(self):
        return self.name


class ClientNote(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="notes")
    date = models.DateField(auto_now_add=True)
    author = models.CharField(max_length=150)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class Lead(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    company = models.CharField(max_length=200)
    contact = models.CharField(max_length=150)
    email = models.EmailField(max_length=255)
    source = models.CharField(max_length=60, default="Instagram")
    stage = models.CharField(max_length=40, choices=LeadStage.choices, default=LeadStage.LEAD)
    value = models.DecimalField(max_digits=14, decimal_places=2, default=0, help_text="Stored in base USD")
    follow_up_date = models.DateField(null=True, blank=True)
    owner = models.CharField(max_length=150, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"LED-{200 + self.id}"
            super().save(update_fields=["code"])

    def __str__(self):
        return f"{self.company} ({self.stage})"
