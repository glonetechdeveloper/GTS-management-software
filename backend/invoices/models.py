from django.conf import settings
from django.db import models


class InvoiceStatus(models.TextChoices):
    DRAFT = "Draft", "Draft"
    SENT = "Sent", "Sent"
    VIEWED = "Viewed", "Viewed"
    PAID = "Paid", "Paid"
    OVERDUE = "Overdue", "Overdue"


class Invoice(models.Model):
    code = models.CharField(max_length=40, unique=True, blank=True)
    client_id = models.CharField(max_length=64, blank=True, default="")
    client_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150, blank=True, default="")
    project = models.CharField(max_length=255, blank=True, default="")
    issue_date = models.DateField()
    due_date = models.DateField(null=True, blank=True)
    payment_terms = models.CharField(max_length=200, blank=True, default="70% upfront, 30% on delivery")
    currency = models.CharField(max_length=8, default="NGN")
    status = models.CharField(max_length=20, choices=InvoiceStatus.choices, default=InvoiceStatus.DRAFT)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=7.5)
    discount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    bank_name = models.CharField(max_length=120, blank=True, default="GTBank")
    account_name = models.CharField(max_length=160, blank=True, default="SAKA OLADIPUPO TEMILADE")
    account_number = models.CharField(max_length=60, blank=True, default="0933264673")
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-issue_date", "-id"]

    def _next_unique_code(self):
        num = max(92, 82 + (self.id or 0))
        while Invoice.objects.filter(code=f"GTS-INV-2026-{num:03d}").exists():
            num += 1
        return f"GTS-INV-2026-{num:03d}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = self._next_unique_code()
            Invoice.objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.code} ({self.client_name})"


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    title = models.CharField(max_length=200, blank=True, default="")
    description = models.TextField(blank=True, default="")
    qty = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    rate = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.title or self.description[:40]} ({self.qty} x {self.rate})"


class RecurringSchedule(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    client_id = models.CharField(max_length=64, blank=True, default="")
    client_name = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=8, default="USD")
    frequency = models.CharField(max_length=32, default="Monthly")
    next_run_date = models.DateField()
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["next_run_date", "id"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"REC-{self.id:02d}"
            super().save(update_fields=["code"])


class ReminderSetting(models.Model):
    three_days_before = models.BooleanField(default=True)
    on_due_date = models.BooleanField(default=True)
    seven_days_overdue = models.BooleanField(default=True)


class ReminderLog(models.Model):
    date = models.DateField()
    invoice_id = models.CharField(max_length=40)
    rule = models.CharField(max_length=80)
    status = models.CharField(max_length=40, default="Simulated Sent")

    class Meta:
        ordering = ["-date", "-id"]
