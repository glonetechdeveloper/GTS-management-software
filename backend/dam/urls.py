from django.urls import path

from .views import AssetDetailView, AssetListCreateView

urlpatterns = [
    path("", AssetListCreateView.as_view(), name="assets-list-create"),
    path("<str:code>/", AssetDetailView.as_view(), name="assets-detail"),
]
