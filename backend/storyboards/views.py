from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import log_audit
from .models import Storyboard, StoryboardFrame
from .serializers import StoryboardFrameSerializer, StoryboardSerializer


class StoryboardListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Storyboard.objects.prefetch_related("frames").all()
        client_id = request.query_params.get("clientId")
        status_f = request.query_params.get("status")
        if client_id:
            qs = qs.filter(client_id=client_id)
        if status_f:
            qs = qs.filter(status=status_f)
        return Response({"ok": True, "storyboards": StoryboardSerializer(qs, many=True).data})

    def post(self, request):
        serializer = StoryboardSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        sb = serializer.save(created_by=request.user)
        # Auto-create Scene 01 so the creative editor opens ready to use
        StoryboardFrame.objects.create(
            storyboard=sb,
            sort_order=0,
            scene_number="01",
            timecode_range="0:00 - 0:03",
            duration_sec=3.0,
            pacing_marker="Hook",
            shot_size="Close-Up",
            camera_angle="Eye-Level",
            camera_movement="Push-In",
            transition_out="Cut",
        )
        log_audit(request.user, "Storyboard Created", f"Created {sb.code} ({sb.title}).", module="Storyboards")
        return Response({"ok": True, "storyboard": StoryboardSerializer(sb).data}, status=status.HTTP_201_CREATED)


class StoryboardDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, code):
        return Storyboard.objects.prefetch_related("frames").filter(code=code).first()

    def get(self, request, code):
        sb = self._get(code)
        if not sb:
            return Response({"ok": False, "error": "Storyboard not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response({"ok": True, "storyboard": StoryboardSerializer(sb).data})

    def patch(self, request, code):
        sb = self._get(code)
        if not sb:
            return Response({"ok": False, "error": "Storyboard not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = StoryboardSerializer(sb, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        sb = serializer.save()
        log_audit(request.user, "Storyboard Updated", f"Updated {sb.code}.", module="Storyboards")
        return Response({"ok": True, "storyboard": StoryboardSerializer(sb).data})

    def delete(self, request, code):
        sb = self._get(code)
        if not sb:
            return Response({"ok": False, "error": "Storyboard not found."}, status=status.HTTP_404_NOT_FOUND)
        title = sb.title
        sb.delete()
        log_audit(request.user, "Storyboard Deleted", f"Deleted {code} ({title}).", module="Storyboards")
        return Response({"ok": True, "deletedId": code})


class StoryboardFrameCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        sb = Storyboard.objects.filter(code=code).first()
        if not sb:
            return Response({"ok": False, "error": "Storyboard not found."}, status=status.HTTP_404_NOT_FOUND)
        data = dict(request.data)
        next_order = sb.frames.count()
        if not data.get("sceneNumber"):
            data["sceneNumber"] = f"{next_order + 1:02d}"
        data["sortOrder"] = next_order
        serializer = StoryboardFrameSerializer(data=data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        frame = serializer.save(storyboard=sb)
        return Response({"ok": True, "frame": StoryboardFrameSerializer(frame).data}, status=status.HTTP_201_CREATED)


class StoryboardFrameDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, code, frame_id):
        frame = StoryboardFrame.objects.filter(storyboard__code=code, pk=frame_id).first()
        if not frame:
            return Response({"ok": False, "error": "Scene frame not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = StoryboardFrameSerializer(frame, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        frame = serializer.save()
        return Response({"ok": True, "frame": StoryboardFrameSerializer(frame).data})

    def delete(self, request, code, frame_id):
        frame = StoryboardFrame.objects.filter(storyboard__code=code, pk=frame_id).first()
        if not frame:
            return Response({"ok": False, "error": "Scene frame not found."}, status=status.HTTP_404_NOT_FOUND)
        frame.delete()
        return Response({"ok": True, "deletedId": frame_id})


class StoryboardReorderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        sb = Storyboard.objects.filter(code=code).first()
        if not sb:
            return Response({"ok": False, "error": "Storyboard not found."}, status=status.HTTP_404_NOT_FOUND)
        order = request.data.get("frameIds") or []
        for idx, fid in enumerate(order):
            StoryboardFrame.objects.filter(storyboard=sb, pk=fid).update(sort_order=idx, scene_number=f"{idx + 1:02d}")
        return Response({"ok": True})
