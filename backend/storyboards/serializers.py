from rest_framework import serializers

from .models import Storyboard, StoryboardFrame


class StoryboardFrameSerializer(serializers.ModelSerializer):
    sortOrder = serializers.IntegerField(source="sort_order", required=False, default=0)
    sceneNumber = serializers.CharField(source="scene_number", required=False, default="01")
    timecodeRange = serializers.CharField(source="timecode_range", required=False, allow_blank=True, default="0:00 - 0:03")
    durationSec = serializers.FloatField(source="duration_sec", required=False, default=3.0)
    pacingMarker = serializers.CharField(source="pacing_marker", required=False, allow_blank=True, default="Hook")
    frameImageUrl = serializers.CharField(source="frame_image_url", required=False, allow_blank=True, default="")
    framingNotes = serializers.CharField(source="framing_notes", required=False, allow_blank=True, default="")
    keyElements = serializers.CharField(source="key_elements", required=False, allow_blank=True, default="")
    directionArrow = serializers.CharField(source="direction_arrow", required=False, allow_blank=True, default="")
    showSafeZone = serializers.BooleanField(source="show_safe_zone", required=False, default=True)
    shotSize = serializers.CharField(source="shot_size", required=False, allow_blank=True, default="Close-Up")
    cameraAngle = serializers.CharField(source="camera_angle", required=False, allow_blank=True, default="Eye-Level")
    cameraMovement = serializers.CharField(source="camera_movement", required=False, allow_blank=True, default="Static")
    subjectAction = serializers.CharField(source="subject_action", required=False, allow_blank=True, default="")
    motionBehavior = serializers.CharField(source="motion_behavior", required=False, allow_blank=True, default="")
    transitionOut = serializers.CharField(source="transition_out", required=False, allow_blank=True, default="Cut")
    ostCopy = serializers.CharField(source="ost_copy", required=False, allow_blank=True, default="")
    ostPlacement = serializers.CharField(source="ost_placement", required=False, allow_blank=True, default="Center")
    ostStyle = serializers.CharField(source="ost_style", required=False, allow_blank=True, default="")
    audioVo = serializers.CharField(source="audio_vo", required=False, allow_blank=True, default="")
    audioSfx = serializers.CharField(source="audio_sfx", required=False, allow_blank=True, default="")
    audioMusic = serializers.CharField(source="audio_music", required=False, allow_blank=True, default="")
    lightingMood = serializers.CharField(source="lighting_mood", required=False, allow_blank=True, default="")
    wardrobeProps = serializers.CharField(source="wardrobe_props", required=False, allow_blank=True, default="")
    assetChecklist = serializers.JSONField(source="asset_checklist", required=False, default=list)
    reviewerComment = serializers.CharField(source="reviewer_comment", required=False, allow_blank=True, default="")

    class Meta:
        model = StoryboardFrame
        fields = [
            "id", "sortOrder", "sceneNumber", "timecodeRange", "durationSec", "pacingMarker",
            "frameImageUrl", "framingNotes", "keyElements", "directionArrow", "showSafeZone",
            "shotSize", "cameraAngle", "cameraMovement", "subjectAction", "motionBehavior",
            "transitionOut", "ostCopy", "ostPlacement", "ostStyle", "audioVo", "audioSfx",
            "audioMusic", "lightingMood", "wardrobeProps", "assetChecklist", "reviewerComment", "approved",
        ]


class StoryboardSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="code", read_only=True)
    clientId = serializers.CharField(source="client_id", required=False, allow_blank=True, default="")
    clientName = serializers.CharField(source="client_name")
    aspectRatio = serializers.CharField(source="aspect_ratio", required=False, default="9:16 Vertical")
    totalRuntime = serializers.CharField(source="total_runtime", required=False, default="30s")
    deliverableType = serializers.CharField(source="deliverable_type", required=False, default="Organic Reel")
    creativeObjective = serializers.CharField(source="creative_objective", required=False, allow_blank=True, default="")
    targetCta = serializers.CharField(source="target_cta", required=False, allow_blank=True, default="")
    updatedDate = serializers.DateTimeField(source="updated_at", format="%Y-%m-%d", read_only=True)
    frameCount = serializers.SerializerMethodField()
    frames = StoryboardFrameSerializer(many=True, read_only=True)

    class Meta:
        model = Storyboard
        fields = [
            "id", "title", "clientId", "clientName", "aspectRatio", "totalRuntime",
            "deliverableType", "version", "status", "creativeObjective", "targetCta",
            "updatedDate", "frameCount", "frames",
        ]

    def get_frameCount(self, obj):
        return obj.frames.count()
