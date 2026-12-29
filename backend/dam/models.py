from django.conf import settings
from django.db import models


class AssetCategory(models.TextChoices):
    BRAND_KITS = "Brand Kits", "Brand Kits"
    LOGOS = "Logos", "Logos"
    RAW_FOOTAGE = "Raw Footage", "Raw Footage"
    WORKING_FILES = "Working Files", "Working Files"
    FINAL_EXPORTS = "Final Exports", "Final Exports"


class Asset(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    title = models.CharField(max_length=220)
    client_id = models.CharField(max_length=64, blank=True, default="")
    category = models.CharField(max_length=40, choices=AssetCategory.choices, default=AssetCategory.FINAL_EXPORTS)
    format = models.CharField(max_length=20, default="MP4")
    version = models.CharField(max_length=24, default="v1.0")
    upload_date = models.DateField(auto_now_add=True)
    url = models.URLField(max_length=500)
    notes = models.TextField(blank=True, default="")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dam_assets",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-upload_date", "-id"]

    def _next_unique_code(self):
        num = max(707, 700 + (self.id or 0))
        while Asset.objects.filter(code=f"AST-{num}").exists():
            num += 1
        return f"AST-{num}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = self._next_unique_code()
            Asset.objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.code}: {self.title}"
