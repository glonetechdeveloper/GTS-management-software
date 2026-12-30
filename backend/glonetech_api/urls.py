from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(_request):
    return JsonResponse({"status": "ok", "service": "glonetech-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("accounts.urls")),
    path("api/finance/", include("finance.urls")),
    path("api/invoices/", include("invoices.urls")),
    path("api/crm/", include("crm.urls")),
    path("api/projects/", include("projects.urls")),
    path("api/proposals/", include("proposals.urls")),
    path("api/assets/", include("dam.urls")),
    path("api/storyboards/", include("storyboards.urls")),
    path("api/portal/", include("portal.urls")),
    path("api/calendar/", include("content_calendar.urls")),
]
