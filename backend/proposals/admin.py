from django.contrib import admin

from .models import LetterheadTemplate, ProposalDocument


@admin.register(ProposalDocument)
class ProposalDocumentAdmin(admin.ModelAdmin):
    list_display = ("code", "doc_type", "title", "client_name", "currency", "value", "status", "font_size")
    list_filter = ("doc_type", "status", "currency")
    search_fields = ("code", "title", "client_name")


@admin.register(LetterheadTemplate)
class LetterheadTemplateAdmin(admin.ModelAdmin):
    list_display = ("original_name", "top_margin_inches", "bottom_margin_inches", "is_active", "uploaded_at")
