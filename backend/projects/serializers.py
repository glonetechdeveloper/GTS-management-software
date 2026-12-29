from rest_framework import serializers

from accounts.models import User
from .models import Task, TaskComment, TaskLink, TaskSubtask


class TaskSubtaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskSubtask
        fields = ["id", "label", "done"]


class TaskLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskLink
        fields = ["id", "label", "url"]


class TaskCommentSerializer(serializers.ModelSerializer):
    timestamp = serializers.DateTimeField(source="created_at", format="%Y-%m-%d %H:%M", read_only=True)

    class Meta:
        model = TaskComment
        fields = ["id", "author", "text", "timestamp"]


class TaskSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    assigneeId = serializers.PrimaryKeyRelatedField(
        source="assignee",
        queryset=User.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    assigneeName = serializers.CharField(source="assignee.name", read_only=True, default="Unassigned")
    assigneeRole = serializers.CharField(source="assignee.role", read_only=True, default="")
    assigneeInitials = serializers.CharField(source="assignee.initials", read_only=True, default="?")
    assignedByName = serializers.CharField(source="assigned_by.name", read_only=True, default="")
    dueDate = serializers.DateField(source="due_date", required=False, allow_null=True)
    internalApproved = serializers.BooleanField(source="internal_approved", required=False, default=False)
    hoursLogged = serializers.FloatField(source="hours_logged", required=False, min_value=0, default=0)
    handoverNote = serializers.CharField(source="handover_note", required=False, allow_blank=True, default="")
    subtasks = TaskSubtaskSerializer(many=True, required=False)
    links = TaskLinkSerializer(many=True, required=False)
    comments = TaskCommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "clientId",
            "assigneeId",
            "assigneeName",
            "assigneeRole",
            "assigneeInitials",
            "assignedByName",
            "status",
            "priority",
            "dueDate",
            "internalApproved",
            "revisions",
            "hoursLogged",
            "handoverNote",
            "subtasks",
            "links",
            "comments",
        ]

    def create(self, validated_data):
        subtasks_data = validated_data.pop("subtasks", [])
        links_data = validated_data.pop("links", [])
        task = Task.objects.create(**validated_data)
        for st in subtasks_data:
            TaskSubtask.objects.create(task=task, label=st.get("label", ""), done=bool(st.get("done", False)))
        for lk in links_data:
            TaskLink.objects.create(task=task, label=lk.get("label", ""), url=lk.get("url", ""))
        return task

    def update(self, instance, validated_data):
        subtasks_data = validated_data.pop("subtasks", None)
        links_data = validated_data.pop("links", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if subtasks_data is not None:
            instance.subtasks.all().delete()
            for st in subtasks_data:
                if str(st.get("label", "")).strip():
                    TaskSubtask.objects.create(task=instance, label=st["label"].strip(), done=bool(st.get("done", False)))
        if links_data is not None:
            instance.links.all().delete()
            for lk in links_data:
                if str(lk.get("url", "")).strip():
                    TaskLink.objects.create(task=instance, label=(lk.get("label") or lk["url"]).strip(), url=lk["url"].strip())
        return instance


class AssignableUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email", "role", "title", "initials"]
