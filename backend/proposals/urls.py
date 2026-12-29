from django.urls import path

from .views import (
    LetterheadUploadView,
    ProposalDetailView,
    ProposalDocxExportView,
    ProposalListCreateView,
)

urlpatterns = [
    path("", ProposalListCreateView.as_view(), name="proposals-list-create"),
    path("letterhead/", LetterheadUploadView.as_view(), name="proposals-letterhead"),
    path("<str:code>/", ProposalDetailView.as_view(), name="proposals-detail"),
    path("<str:code>/export-docx/", ProposalDocxExportView.as_view(), name="proposals-export-docx"),
]
