from django.contrib import admin

from .models import Invoice, InvoiceItem, RecurringSchedule, ReminderLog, ReminderSetting


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("code", "client_name", "project", "currency", "status", "issue_date")
    list_filter = ("status", "currency")
    search_fields = ("code", "client_name", "project", "contact_person")
    inlines = [InvoiceItemInline]


@admin.register(RecurringSchedule)
class RecurringScheduleAdmin(admin.ModelAdmin):
    list_display = ("code", "client_name", "currency", "amount", "frequency", "next_run_date", "active")


@admin.register(ReminderSetting)
class ReminderSettingAdmin(admin.ModelAdmin):
    list_display = ("three_days_before", "on_due_date", "seven_days_overdue")


@admin.register(ReminderLog)
class ReminderLogAdmin(admin.ModelAdmin):
    list_display = ("date", "invoice_id", "rule", "status")
