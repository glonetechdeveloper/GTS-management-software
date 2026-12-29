from django.contrib import admin

from .models import Client, ClientNote, Lead


class ClientNoteInline(admin.TabularInline):
    model = ClientNote
    extra = 1


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "contact", "retainer_amount", "renewal_date", "status")
    inlines = [ClientNoteInline]


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("code", "company", "contact", "source", "stage", "value", "follow_up_date")
    list_filter = ("stage", "source")
    search_fields = ("company", "contact", "email")
