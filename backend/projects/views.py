from datetime import date

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User, UserRole
from accounts.permissions import has_role_permission
from accounts.views import log_audit
from .models import Task, TaskComment
from .permissions import can_user_approve, can_user_assign_tasks, can_user_assign_to_target
from .serializers import AssignableUserSerializer, TaskCommentSerializer, TaskSerializer


def get_assignable_users_for(actor):
    qs = User.objects.filter(is_active=True).exclude(role=UserRole.CLIENT).order_by("name")
    if not can_user_assign_tasks(actor):
        return User.objects.none()
    if not has_role_permission(actor, "can_assign_to_admins"):
        qs = qs.exclude(role=UserRole.SUPER_ADMIN)
    return qs


class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Task.objects.select_related("assignee", "assigned_by").prefetch_related("subtasks", "links", "comments").all()
        client_id = request.query_params.get("clientId")
        status_f = request.query_params.get("status")
        if client_id:
            qs = qs.filter(client_id=client_id)
        if status_f:
            qs = qs.filter(status=status_f)

        assignable = get_assignable_users_for(request.user)
        return Response(
            {
                "ok": True,
                "tasks": TaskSerializer(qs, many=True).data,
                "assignableUsers": AssignableUserSerializer(assignable, many=True).data,
                "canAssignTasks": can_user_assign_tasks(request.user),
                "canApproveDeliverables": can_user_approve(request.user),
                "canAssignToAdmins": has_role_permission(request.user, "can_assign_to_admins"),
            }
        )

    def post(self, request):
        if not can_user_assign_tasks(request.user):
            return Response(
                {"ok": False, "error": "Only Super Admin and Manager roles can create and assign tasks."},
                status=status.HTTP_403_FORBIDDEN,
            )

        assignee_id = request.data.get("assigneeId")
        target_user = User.objects.filter(pk=assignee_id).first() if assignee_id else None
        allowed, reason = can_user_assign_to_target(request.user, target_user)
        if not allowed:
            return Response({"ok": False, "error": reason}, status=status.HTTP_403_FORBIDDEN)

        serializer = TaskSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        task = serializer.save(assigned_by=request.user)
        who = task.assignee.name if task.assignee else "Unassigned"
        log_audit(request.user, "Task Assigned", f"Created {task.code} ({task.title}) assigned to {who}.", module="Projects")
        return Response({"ok": True, "task": TaskSerializer(task).data}, status=status.HTTP_201_CREATED)


class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, code):
        return (
            Task.objects.select_related("assignee", "assigned_by")
            .prefetch_related("subtasks", "links", "comments")
            .filter(code=code)
            .first()
        )

    def patch(self, request, code):
        task = self._get(code)
        if not task:
            return Response({"ok": False, "error": "Task not found."}, status=status.HTTP_404_NOT_FOUND)

        is_assigner = can_user_assign_tasks(request.user)
        is_assignee = task.assignee_id == request.user.id

        if not is_assigner and not is_assignee:
            return Response(
                {"ok": False, "error": "You can only edit tasks assigned to you."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Hierarchy check when changing assignee
        if "assigneeId" in request.data and request.data.get("assigneeId") != task.assignee_id:
            if not is_assigner:
                return Response(
                    {"ok": False, "error": "Your role cannot reassign tasks."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            new_aid = request.data.get("assigneeId")
            target = User.objects.filter(pk=new_aid).first() if new_aid else None
            allowed, reason = can_user_assign_to_target(request.user, target)
            if not allowed:
                return Response({"ok": False, "error": reason}, status=status.HTTP_403_FORBIDDEN)

        # Approval gate check
        next_status = request.data.get("status", task.status)
        next_approved = request.data.get("internalApproved", task.internal_approved)
        if "internalApproved" in request.data and bool(next_approved) != task.internal_approved:
            if not can_user_approve(request.user):
                return Response(
                    {"ok": False, "error": "Only Managers or Super Admins can toggle the Internal Approval Gate."},
                    status=status.HTTP_403_FORBIDDEN,
                )
        if next_status == "Client Review" and not bool(next_approved):
            return Response(
                {"ok": False, "error": "Internal Approval Gate must be approved before moving to Client Review."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = TaskSerializer(task, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({"ok": False, "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        task = serializer.save()
        log_audit(request.user, "Task Updated", f"Updated {task.code} ({task.status}).", module="Projects")
        return Response({"ok": True, "task": TaskSerializer(task).data})

    def delete(self, request, code):
        task = self._get(code)
        if not task:
            return Response({"ok": False, "error": "Task not found."}, status=status.HTTP_404_NOT_FOUND)
        if not can_user_assign_tasks(request.user):
            return Response({"ok": False, "error": "Only Managers or Super Admins can delete tasks."}, status=status.HTTP_403_FORBIDDEN)
        title = task.title
        task.delete()
        log_audit(request.user, "Task Deleted", f"Deleted {code} ({title}).", module="Projects")
        return Response({"ok": True, "deletedId": code})


class TaskCommentCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, code):
        task = Task.objects.filter(code=code).first()
        if not task:
            return Response({"ok": False, "error": "Task not found."}, status=status.HTTP_404_NOT_FOUND)
        text = str(request.data.get("text") or "").strip()
        if not text:
            return Response({"ok": False, "error": "Comment text is required."}, status=status.HTTP_400_BAD_REQUEST)
        comment = TaskComment.objects.create(task=task, author=request.user.name, text=text)
        log_audit(request.user, "Task Comment", f"Commented on {task.code}.", module="Projects")
        return Response({"ok": True, "comment": TaskCommentSerializer(comment).data}, status=status.HTTP_201_CREATED)


class TeamCapacityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not can_user_assign_tasks(request.user):
            return Response(
                {"ok": False, "error": "Your role does not have access to Team & Capacity."},
                status=status.HTTP_403_FORBIDDEN,
            )

        today = date.today()
        members = User.objects.filter(is_active=True).exclude(role=UserRole.CLIENT).order_by("name")
        all_tasks = list(Task.objects.select_related("assignee").all())

        rows = []
        for m in members:
            my_tasks = [t for t in all_tasks if t.assignee_id == m.id]
            assigned = len(my_tasks)
            completed = sum(1 for t in my_tasks if t.status in ("Approved", "Completed"))
            open_count = assigned - completed
            hours = round(sum(float(t.hours_logged or 0) for t in my_tasks), 1)
            capacity = int(m.weekly_capacity or 40)
            util = min(100, round((hours / capacity) * 100)) if capacity > 0 else 0
            over = hours > capacity if capacity > 0 else False
            avg_rev = round(sum(int(t.revisions or 0) for t in my_tasks) / assigned, 1) if assigned else 0.0

            if assigned:
                on_time_count = sum(
                    1
                    for t in my_tasks
                    if t.status in ("Approved", "Completed") or not t.due_date or t.due_date >= today
                )
                on_time_rate = round((on_time_count / assigned) * 100)
            else:
                on_time_rate = 100

            rows.append(
                {
                    "id": m.id,
                    "name": m.name,
                    "email": m.email,
                    "role": m.role,
                    "title": m.title or m.role,
                    "initials": m.initials,
                    "weeklyCapacity": capacity,
                    "assignedTasks": assigned,
                    "openTasks": open_count,
                    "completedTasks": completed,
                    "hoursLogged": hours,
                    "utilizationPct": util,
                    "overCapacity": over,
                    "avgRevisions": avg_rev,
                    "onTimeRate": on_time_rate,
                }
            )

        return Response(
            {
                "ok": True,
                "members": rows,
                "summary": {
                    "totalMembers": len(rows),
                    "totalAssignedTasks": sum(r["assignedTasks"] for r in rows),
                    "totalHoursLogged": round(sum(r["hoursLogged"] for r in rows), 1),
                    "overCapacityCount": sum(1 for r in rows if r["overCapacity"]),
                },
            }
        )


class TeamCapacityUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, user_id):
        if not can_user_assign_tasks(request.user):
            return Response({"ok": False, "error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        member = User.objects.filter(pk=user_id).exclude(role=UserRole.CLIENT).first()
        if not member:
            return Response({"ok": False, "error": "Team member not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            cap = int(request.data.get("weeklyCapacity", member.weekly_capacity))
            if cap < 1 or cap > 100:
                raise ValueError()
        except (TypeError, ValueError):
            return Response({"ok": False, "error": "Weekly capacity must be between 1 and 100 hours."}, status=status.HTTP_400_BAD_REQUEST)
        member.weekly_capacity = cap
        member.save(update_fields=["weekly_capacity", "updated_at"])
        log_audit(request.user, "Capacity Updated", f"Set {member.name} weekly capacity to {cap}h.", module="Team")
        return Response({"ok": True, "id": member.id, "weeklyCapacity": cap})
