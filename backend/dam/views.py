from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import has_role_permission
from accounts.views import log_audit
from .models import Asset
from .serializers import AssetSerializer


class AssetListCreateView(APIView):
    def get(self, request):
        if not has_role_permission(request.user, "can_manage_dam"):
            return Response({"ok": False, "error": "Access denied to Asset Library."}, status=status.HTTP_403_FORBIDDEN)
        qs = Asset.objects.all()
        client_id = request.query_params.get("clientId")
        category = request.query_params.get("category")
        if client_id:
            qs = qs.filter(client_id=client_id)
        if category:
            qs = qs.filter(category=category)
        return Response({"ok": True, "assets": AssetSerializer(qs, many=True).data})

    def post(self, request):
        if not has_role_permission(request.user, "can_manage_dam"):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        serializer = AssetSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        asset = serializer.save(uploaded_by=request.user)
        log_audit(request.user, "Asset Added", f"Added {asset.code} ({asset.title}).", module="Assets")
        return Response({"ok": True, "asset": AssetSerializer(asset).data}, status=status.HTTP_201_CREATED)


class AssetDetailView(APIView):
    def patch(self, request, code):
        if not has_role_permission(request.user, "can_manage_dam"):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        asset = Asset.objects.filter(code=code).first()
        if not asset:
            return Response({"ok": False, "error": "Asset not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = AssetSerializer(asset, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        asset = serializer.save()
        log_audit(request.user, "Asset Updated", f"Updated {asset.code}.", module="Assets")
        return Response({"ok": True, "asset": AssetSerializer(asset).data})

    def delete(self, request, code):
        if not has_role_permission(request.user, "can_manage_dam"):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        asset = Asset.objects.filter(code=code).first()
        if not asset:
            return Response({"ok": False, "error": "Asset not found."}, status=status.HTTP_404_NOT_FOUND)
        title = asset.title
        asset.delete()
        log_audit(request.user, "Asset Deleted", f"Deleted {code} ({title}).", module="Assets")
        return Response({"ok": True, "deletedId": code})
