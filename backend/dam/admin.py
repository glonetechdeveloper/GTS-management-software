from django.contrib import admin

from .models import Asset


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "client_id", "category", "format", "version", "upload_date")
    list_filter = ("category", "format")
    search_fields = ("code", "title")
