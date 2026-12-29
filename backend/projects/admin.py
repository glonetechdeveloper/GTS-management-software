from django.contrib import admin

from .models import Task, TaskComment, TaskLink, TaskSubtask


class SubtaskInline(admin.TabularInline):
    model = TaskSubtask
    extra = 1


class LinkInline(admin.TabularInline):
    model = TaskLink
    extra = 1


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "assignee", "status", "priority", "due_date", "internal_approved")
    list_filter = ("status", "priority", "internal_approved")
    inlines = [SubtaskInline, LinkInline]


@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ("task", "author", "created_at")
