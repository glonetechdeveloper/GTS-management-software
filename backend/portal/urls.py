from django.urls import path

from .views import PortalDeliverableRespondView, PortalOverviewView

urlpatterns = [
    path("", PortalOverviewView.as_view(), name="portal-overview"),
    path("deliverables/<str:code>/respond/", PortalDeliverableRespondView.as_view(), name="portal-deliverable-respond"),
]
