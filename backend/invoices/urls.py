from django.urls import path

from .views import (
    InvoiceDetailView,
    InvoiceListCreateView,
    RecurringToggleView,
    ReminderSettingsView,
)

urlpatterns = [
    path("", InvoiceListCreateView.as_view(), name="invoices-list-create"),
    path("reminders/settings/", ReminderSettingsView.as_view(), name="invoices-reminder-settings"),
    path("recurring/<str:code>/", RecurringToggleView.as_view(), name="invoices-recurring-toggle"),
    path("<str:code>/", InvoiceDetailView.as_view(), name="invoices-detail"),
]
