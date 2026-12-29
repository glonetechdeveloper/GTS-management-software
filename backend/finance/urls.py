from django.urls import path

from .views import TransactionDetailView, TransactionListCreateView

urlpatterns = [
    path("transactions/", TransactionListCreateView.as_view(), name="finance-transactions"),
    path("transactions/<str:code_or_id>/", TransactionDetailView.as_view(), name="finance-transaction-detail"),
]
