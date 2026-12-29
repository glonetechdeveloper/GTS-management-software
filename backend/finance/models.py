from django.conf import settings
from django.db import models


class TransactionType(models.TextChoices):
    INFLOW = "Inflow", "Inflow"
    OUTFLOW = "Outflow", "Outflow"


class TransactionCategory(models.TextChoices):
    CLIENT = "Client", "Client"
    RETAINER = "Retainer", "Retainer"
    PROJECT = "Project", "Project"
    PAYROLL = "Payroll", "Payroll"
    SOFTWARE = "Software", "Software"
    OPERATIONS = "Operations", "Operations"


class Transaction(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    date = models.DateField()
    type = models.CharField(max_length=16, choices=TransactionType.choices)
    category = models.CharField(max_length=32, choices=TransactionCategory.choices)
    client_id = models.CharField(max_length=64, blank=True, default="")
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=14, decimal_places=2, help_text="Stored in base USD")
    deductible = models.BooleanField(default=False)
    tax_tag = models.CharField(max_length=100, blank=True, default="General")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="finance_transactions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = f"TXN-{500 + self.id}"
            super().save(update_fields=["code"])

    def __str__(self):
        return f"{self.code} ({self.type}: {self.amount})"


class MonthlyRevenue(models.Model):
    month = models.CharField(max_length=32, unique=True)
    sort_order = models.PositiveIntegerField(default=0)
    inflow = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    outflow = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.month
