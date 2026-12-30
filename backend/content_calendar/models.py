from django.conf import settings
from django.db import models


class ContentPlatform(models.TextChoices):
    INSTAGRAM = "Instagram", "Instagram"
    FACEBOOK = "Facebook", "Facebook"
    YOUTUBE = "YouTube", "YouTube"
    TIKTOK = "TikTok", "TikTok"
    LINKEDIN = "LinkedIn", "LinkedIn"


class ContentStatus(models.TextChoices):
    IDEA = "Idea", "Idea"
    DRAFTING = "Drafting", "Drafting"
    SCHEDULED = "Scheduled", "Scheduled"
    APPROVED = "Approved", "Approved"
    PUBLISHED = "Published", "Published"


class ContentItem(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    title = models.CharField(max_length=220)
    platform = models.CharField(max_length=32, choices=ContentPlatform.choices, default=ContentPlatform.INSTAGRAM)
    content_type = models.CharField(max_length=40, default="Post")
    status = models.CharField(max_length=32, choices=ContentStatus.choices, default=ContentStatus.IDEA)
    publish_date = models.DateField()
    publish_time = models.CharField(max_length=16, blank=True, default="10:00")
    client_id = models.CharField(max_length=64, blank=True, default="")
    client_name = models.CharField(max_length=160, blank=True, default="")
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_content_items",
    )
    caption = models.TextField(blank=True, default="")
    asset_url = models.CharField(max_length=500, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_content_items",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["publish_date", "publish_time", "id"]

    def save(self, *args, **kwargs):
        if not self.code:
            last = ContentItem.objects.order_by("-id").first()
            n = (last.id if last else 0) + 1
            candidate = f"CNT-{n:03d}"
            while ContentItem.objects.filter(code=candidate).exists():
                n += 1
                candidate = f"CNT-{n:03d}"
            self.code = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code}: {self.title} ({self.platform})"
