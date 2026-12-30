from rest_framework import serializers

from .models import ContentItem


class ContentItemSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    contentType = serializers.CharField(source="content_type", required=False, default="Post")
    publishDate = serializers.DateField(source="publish_date")
    publishTime = serializers.CharField(source="publish_time", required=False, allow_blank=True, default="10:00")
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    clientName = serializers.CharField(source="client_name", required=False, allow_blank=True, default="")
    assigneeId = serializers.IntegerField(source="assignee_id", required=False, allow_null=True)
    assigneeName = serializers.SerializerMethodField()
    assetUrl = serializers.CharField(source="asset_url", required=False, allow_blank=True, default="")

    class Meta:
        model = ContentItem
        fields = [
            "id",
            "title",
            "platform",
            "contentType",
            "status",
            "publishDate",
            "publishTime",
            "clientId",
            "clientName",
            "assigneeId",
            "assigneeName",
            "caption",
            "assetUrl",
        ]

    def get_assigneeName(self, obj):
        return obj.assignee.name if obj.assignee else ""
