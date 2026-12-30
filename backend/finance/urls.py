from django.urls import path

from .views import MonthlyRevenueClearView, TransactionDetailView, TransactionListCreateView

urlpatterns = [
    path("transactions/", TransactionListCreateView.as_view(), name="finance-transactions"),
    path("transactions/<str:code_or_id>/", TransactionDetailView.as_view(), name="finance-transaction-detail"),
    path("monthly-revenue/", MonthlyRevenueClearView.as_view(), name="finance-monthly-revenue-clear"),
]
