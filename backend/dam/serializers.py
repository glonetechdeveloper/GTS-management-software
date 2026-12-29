from rest_framework import serializers

from .models import Asset


class AssetSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    uploadDate = serializers.DateField(source="upload_date", read_only=True)

    class Meta:
        model = Asset
        fields = ["id", "title", "clientId", "category", "format", "version", "uploadDate", "url", "notes"]
