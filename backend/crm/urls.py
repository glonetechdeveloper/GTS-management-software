from django.urls import path

from .views import (
    ClientDetailView,
    ClientListCreateView,
    ClientNoteCreateView,
    CrmOverviewView,
    LeadDetailView,
    LeadListCreateView,
)

urlpatterns = [
    path("", CrmOverviewView.as_view(), name="crm-overview"),
    path("leads/", LeadListCreateView.as_view(), name="crm-leads"),
    path("leads/<str:code>/", LeadDetailView.as_view(), name="crm-lead-detail"),
    path("clients/", ClientListCreateView.as_view(), name="crm-clients"),
    path("clients/<str:code>/", ClientDetailView.as_view(), name="crm-client-detail"),
    path("clients/<str:code>/notes/", ClientNoteCreateView.as_view(), name="crm-client-notes"),
]
