from django.conf import settings
from django.db import models


class Storyboard(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    # 1. Project Header & Metadata
    title = models.CharField(max_length=220)
    client_id = models.CharField(max_length=64, blank=True, default="")
    client_name = models.CharField(max_length=200)
    aspect_ratio = models.CharField(max_length=40, default="9:16 Vertical")
    total_runtime = models.CharField(max_length=40, default="30s")
    deliverable_type = models.CharField(max_length=80, default="Organic Reel")
    version = models.CharField(max_length=20, default="v1.0")
    status = models.CharField(max_length=30, default="Draft")
    creative_objective = models.TextField(blank=True, default="")
    target_cta = models.CharField(max_length=200, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="storyboards",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]

    def _next_unique_code(self):
        num = max(103, 100 + (self.id or 0))
        while Storyboard.objects.filter(code=f"STB-{num}").exists():
            num += 1
        return f"STB-{num}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = self._next_unique_code()
            Storyboard.objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.code}: {self.title}"


class StoryboardFrame(models.Model):
    storyboard = models.ForeignKey(Storyboard, on_delete=models.CASCADE, related_name="frames")
    sort_order = models.PositiveIntegerField(default=0)
    # 3. Shot Identification & Timing
    scene_number = models.CharField(max_length=20, default="01")
    timecode_range = models.CharField(max_length=40, blank=True, default="0:00 - 0:03")
    duration_sec = models.FloatField(default=3.0)
    pacing_marker = models.CharField(max_length=40, blank=True, default="Hook")
    # 2. Visual Frame / Panel
    frame_image_url = models.TextField(blank=True, default="")
    framing_notes = models.TextField(blank=True, default="")
    key_elements = models.TextField(blank=True, default="")
    direction_arrow = models.CharField(max_length=80, blank=True, default="Push-In")
    show_safe_zone = models.BooleanField(default=True)
    # 4. Camera, Framing & Composition
    shot_size = models.CharField(max_length=60, blank=True, default="Close-Up")
    camera_angle = models.CharField(max_length=60, blank=True, default="Eye-Level")
    camera_movement = models.CharField(max_length=80, blank=True, default="Static")
    # 5. Action, Motion & Transition
    subject_action = models.TextField(blank=True, default="")
    motion_behavior = models.TextField(blank=True, default="")
    transition_out = models.CharField(max_length=80, blank=True, default="Cut")
    # 6. On-Screen Text (OST)
    ost_copy = models.TextField(blank=True, default="")
    ost_placement = models.CharField(max_length=60, blank=True, default="Center")
    ost_style = models.CharField(max_length=160, blank=True, default="")
    # 7. Audio Breakdown (3 tracks)
    audio_vo = models.TextField(blank=True, default="")
    audio_sfx = models.TextField(blank=True, default="")
    audio_music = models.TextField(blank=True, default="")
    # 8. Production & Art Direction
    lighting_mood = models.CharField(max_length=160, blank=True, default="")
    wardrobe_props = models.TextField(blank=True, default="")
    asset_checklist = models.JSONField(default=list, blank=True)
    reviewer_comment = models.TextField(blank=True, default="")
    approved = models.BooleanField(default=False)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.storyboard.code} Scene {self.scene_number}"
