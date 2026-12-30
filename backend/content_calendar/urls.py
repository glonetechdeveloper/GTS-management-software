from django.urls import path

from .views import ContentCalendarDetailView, ContentCalendarListCreateView

urlpatterns = [
    path("", ContentCalendarListCreateView.as_view(), name="calendar-list-create"),
    path("<str:code>/", ContentCalendarDetailView.as_view(), name="calendar-detail"),
]
