from django.contrib import admin

from .models import Storyboard, StoryboardFrame


class FrameInline(admin.TabularInline):
    model = StoryboardFrame
    extra = 1


@admin.register(Storyboard)
class StoryboardAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "client_name", "aspect_ratio", "total_runtime", "status", "version")
    list_filter = ("status", "aspect_ratio", "deliverable_type")
    inlines = [FrameInline]
