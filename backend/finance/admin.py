from django.contrib import admin

from .models import MonthlyRevenue, Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("code", "date", "type", "category", "description", "amount", "deductible")
    list_filter = ("type", "category", "deductible")
    search_fields = ("code", "description", "tax_tag")


@admin.register(MonthlyRevenue)
class MonthlyRevenueAdmin(admin.ModelAdmin):
    list_display = ("month", "sort_order", "inflow", "outflow")
    ordering = ("sort_order",)
