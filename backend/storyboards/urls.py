from django.urls import path

from .views import (
    StoryboardDetailView,
    StoryboardFrameCreateView,
    StoryboardFrameDetailView,
    StoryboardListCreateView,
    StoryboardReorderView,
)

urlpatterns = [
    path("", StoryboardListCreateView.as_view(), name="storyboards-list-create"),
    path("<str:code>/", StoryboardDetailView.as_view(), name="storyboards-detail"),
    path("<str:code>/frames/", StoryboardFrameCreateView.as_view(), name="storyboards-frame-create"),
    path("<str:code>/frames/<int:frame_id>/", StoryboardFrameDetailView.as_view(), name="storyboards-frame-detail"),
    path("<str:code>/reorder/", StoryboardReorderView.as_view(), name="storyboards-reorder"),
]
