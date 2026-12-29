from django.urls import path

from .views import (
    TaskCommentCreateView,
    TaskDetailView,
    TaskListCreateView,
    TeamCapacityUpdateView,
    TeamCapacityView,
)

urlpatterns = [
    path("tasks/", TaskListCreateView.as_view(), name="projects-tasks"),
    path("tasks/<str:code>/", TaskDetailView.as_view(), name="projects-task-detail"),
    path("tasks/<str:code>/comments/", TaskCommentCreateView.as_view(), name="projects-task-comments"),
    path("team-capacity/", TeamCapacityView.as_view(), name="projects-team-capacity"),
    path("team-capacity/<int:user_id>/", TeamCapacityUpdateView.as_view(), name="projects-team-capacity-update"),
]
