import os
from pathlib import Path

from django.conf import settings
from django.http import HttpResponse
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import has_role_permission
from accounts.views import log_audit
from .clauses import CONTRACT_TYPES, DEFAULT_CLAUSES
from .docx_export import build_proposal_docx_bytes
from .models import LetterheadTemplate, ProposalDocument
from .serializers import LetterheadTemplateSerializer, ProposalDocumentSerializer


def _can_manage(user):
    return has_role_permission(user, "can_edit_crm")


class ProposalListCreateView(APIView):
    def get(self, request):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Access denied to Proposals & Contracts."}, status=status.HTTP_403_FORBIDDEN)
        doc_type = request.query_params.get("docType")
        status_f = request.query_params.get("status")
        qs = ProposalDocument.objects.all()
        if doc_type in ("Proposal", "Contract"):
            qs = qs.filter(doc_type=doc_type)
        if status_f:
            qs = qs.filter(status=status_f)

        active_lh = LetterheadTemplate.objects.filter(is_active=True).first()
        return Response(
            {
                "ok": True,
                "documents": ProposalDocumentSerializer(qs, many=True).data,
                "defaultClauses": DEFAULT_CLAUSES,
                "contractTypes": CONTRACT_TYPES,
                "letterhead": LetterheadTemplateSerializer(active_lh).data if active_lh else None,
            }
        )

    def post(self, request):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        data = dict(request.data)
        if not data.get("clauses"):
            data["clauses"] = DEFAULT_CLAUSES
        serializer = ProposalDocumentSerializer(data=data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        doc = serializer.save(created_by=request.user)
        log_audit(request.user, f"{doc.doc_type} Created", f"Created {doc.code} ({doc.title}) for {doc.client_name}.", module="Proposals")
        return Response({"ok": True, "document": ProposalDocumentSerializer(doc).data}, status=status.HTTP_201_CREATED)


class ProposalDetailView(APIView):
    def _get(self, code):
        return ProposalDocument.objects.filter(code=code).first()

    def get(self, request, code):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        doc = self._get(code)
        if not doc:
            return Response({"ok": False, "error": "Document not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"ok": True, "document": ProposalDocumentSerializer(doc).data})

    def patch(self, request, code):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        doc = self._get(code)
        if not doc:
            return Response({"ok": False, "error": "Document not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProposalDocumentSerializer(doc, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        doc = serializer.save()
        log_audit(request.user, f"{doc.doc_type} Updated", f"Updated {doc.code} ({doc.status}).", module="Proposals")
        return Response({"ok": True, "document": ProposalDocumentSerializer(doc).data})

    def delete(self, request, code):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        doc = self._get(code)
        if not doc:
            return Response({"ok": False, "error": "Document not found."}, status=status.HTTP_404_NOT_FOUND)
        label = f"{doc.code} ({doc.title})"
        doc.delete()
        log_audit(request.user, "Document Deleted", f"Deleted {label}.", module="Proposals")
        return Response({"ok": True, "deletedId": code})


class ProposalDocxExportView(APIView):
    def get(self, request, code):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        doc = ProposalDocument.objects.filter(code=code).first()
        if not doc:
            return Response({"ok": False, "error": "Document not found."}, status=status.HTTP_404_NOT_FOUND)
        letterhead = LetterheadTemplate.objects.filter(is_active=True).first()
        content = build_proposal_docx_bytes(doc, letterhead=letterhead)
        safe_title = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in doc.code)
        resp = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        resp["Content-Disposition"] = f'attachment; filename="Glonetech_{safe_title}.docx"'
        return resp


class LetterheadUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        upload = request.FILES.get("file")
        if not upload or not upload.name.lower().endswith(".docx"):
            return Response({"ok": False, "error": "Please upload a valid Word (.docx) letterhead file."}, status=status.HTTP_400_BAD_REQUEST)

        media_dir = Path(settings.BASE_DIR) / "media" / "letterheads"
        media_dir.mkdir(parents=True, exist_ok=True)
        dest = media_dir / "active_letterhead.docx"
        with open(dest, "wb") as f:
            for chunk in upload.chunks():
                f.write(chunk)

        top_m = float(request.data.get("topMarginInches") or 1.65)
        bottom_m = float(request.data.get("bottomMarginInches") or 1.05)

        LetterheadTemplate.objects.filter(is_active=True).update(is_active=False)
        lh = LetterheadTemplate.objects.create(
            original_name=upload.name,
            file_path=str(dest),
            top_margin_inches=top_m,
            bottom_margin_inches=bottom_m,
            is_active=True,
        )
        log_audit(request.user, "Letterhead Uploaded", f"Uploaded letterhead {upload.name}.", module="Proposals")
        return Response({"ok": True, "letterhead": LetterheadTemplateSerializer(lh).data}, status=status.HTTP_201_CREATED)

    def delete(self, request):
        if not _can_manage(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        LetterheadTemplate.objects.filter(is_active=True).update(is_active=False)
        return Response({"ok": True})
